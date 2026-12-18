# AGENTS.md —— 离线真卡机 venv 编译运行 runbook

> 本文件是 `mars-hpcc-offline-build` 技能的详细运维手册。**仅供本地使用**；离线机 IP/密码等只在此（及本技能脚本的环境变量默认值）出现，**严禁抄进任何项目/仓库的 AGENTS.md 或会被 git 推送的文件**。

在离线（air-gapped）、带真实 GPU（沐曦 Mars，HPCC 栈）的机器上，把迁移好的 HPCC 栈源码包编译成 wheel 并真卡跑通。全程无 docker、无外网。

---

## 0. 角色与前提

| 机器 | 角色 | 需要 |
|---|---|---|
| **本地机**（跑 agent） | 备料 + 中转 | 能上 PyPI / github；能 SSH 到离线机；有迁移好的源码 + 官方 torch 轮子包 |
| **离线机**（真卡） | 编译 + 真卡运行 | HPCC SDK `/opt/hpcc`（含 `tools/cu-bridge`）+ gcc/g++/make + GPU；**缺** conda/python3.12/cmake/torch；docker 可用但本方案不用 |

关键认知：**沐曦 MACA 与 Mars HTHPCC 两栈同源同构**，SDK 内 `cu-bridge` 把 `nvcc/gnu` 调用桥接到 `cucc→htcc`。编译链 = `nvcc/gnu → cucc → htcc`（`--offload-arch=htcore1000/1500`）。

### 凭据（环境变量注入，勿硬编码进仓库文件）

```bash
export RH=<真机内网IP>        # 离线机 host（默认值=已知真卡机）
export RU=test                # 离线机 user（属 sudo+docker+video 组）
export RP='<离线机密码>'   # 凭据经环境变量注入，勿写死
export SSHOPT="-F /dev/null -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -i $HOME/.ssh/id_ed25519"
```

- `-F /dev/null` **必须**：本地 `/etc/ssh/ssh_config.d/20-systemd-ssh-proxy.conf` 权限损坏，不加会 `Bad owner or permissions`。
- 先设 SSH 免密（一次）：用 paramiko 把本地 `~/.ssh/id_ed25519.pub` 追加到离线机 `~/.ssh/authorized_keys`（见 `scripts/remote_run.py --setup-key`），之后 rsync/scp/ssh 走密钥。

---

## 1. 备料（本地机）

### 1.1 官方 torch 轮子包
MetaX 官方 `hpcc-pytorch<X>-py312-<sdkver>-x86_64.tar.xz`（如 `hpcc-pytorch2.13-py312-3.10.2.6`）。解包后关键目录：
- `.layerspec/conda-py312-x86_64.tar` —— **python3.12 conda 环境**（含 pip/numpy 及 torch 运行依赖 filelock/fsspec/jinja2/markupsafe/mpmath/networkx/sympy/typing_extensions，**含 ninja**；不含 torch、不含 cmake）
- `wheel/` —— `torch-<ver>+mars<sdkver>-cp312...whl`、`triton-...`、预编译 `flash_attn-...` 等
- `.layerspec/install.sh` —— 官方装法参考（解压 conda→装系统包→`pip install wheel/*.whl`）

### 1.2 离线依赖轮子（本地 `pip download` 带入）
torch 轮子**不依赖 triton**（可省 triton 大件）。需另下构建/运行依赖（离线无 PyPI）：
```bash
mkdir -p wheels && cd wheels
python3 -m pip download cmake ninja \
  sympy networkx filelock jinja2 fsspec typing-extensions setuptools \
  markupsafe mpmath packaging wheel einops PyYAML numpy -d .
```
- `packaging`+`wheel`：flash-attention `setup.py` 直接 import（`from packaging.version import ...`、`from wheel.bdist_wheel import ...`）——**不是 torch 依赖，极易漏**。
- `einops`/`PyYAML`/`numpy`：flash_attn `install_requires`（torch/einops/packaging/ninja/PyYAML）+ numpy 消 torch 警告。
- 完整清单与易漏项见 `references/dependency-wheels.md`。

### 1.3 源码
迁移好的包源码（如 `flash-attn-mars`）。离线机不上 github → 本地 `tar` 打包源码（排除 `.git`/build 产物）随包传。

---

## 2. 传输（本地 → 离线机）

```bash
# 大文件用 rsync（可续传、快；LAN 实测 ~117MB/s）
rsync -a --partial $SSHOPT conda-py312-x86_64.tar   $RU@$RH:~/fa-offline/
rsync -a --partial $SSHOPT torch-*.whl              $RU@$RH:~/fa-offline/
rsync -a --partial $SSHOPT wheels/                  $RU@$RH:~/fa-offline/wheels/
rsync -a --partial $SSHOPT <pkg>-src.tar            $RU@$RH:~/fa-offline/
```
- scp 的 glob **注意大小写**（轮子名是小写 `pyyaml-*.whl`，写成 `PyYAML-*` 会静默不匹配、`&& echo 已传` 因管道退出码误报成功——传完务必在远端 `ls` 核实）。

---

## 3. 离线机环境（venv）

```bash
# 3.1 conda → /opt/conda（顶层是 conda/，解到 /opt 得 /opt/conda；/opt 需 root → sudo）
echo "$RP" | sudo -S tar -C /opt -xf ~/fa-offline/conda-py312-x86_64.tar
/opt/conda/bin/python3.12 --version          # → Python 3.12.x

# 3.2 建 venv（用户态、干净；conda python 能正常 bootstrap venv+pip）
/opt/conda/bin/python3.12 -m venv ~/fa-venv

# 3.3 离线装 torch + 构建工具（--no-index --find-links 全离线）
~/fa-venv/bin/pip install --no-index \
  --find-links ~/fa-offline/wheels --find-links ~/fa-offline \
  ~/fa-offline/torch-*.whl cmake ninja
# 3.4 装包的运行依赖（按 install_requires 补；缺哪个装哪个）
~/fa-venv/bin/pip install --no-index --find-links ~/fa-offline/wheels \
  packaging wheel einops PyYAML numpy
```

---

## 4. cu-bridge 编译链（关键）

SDK 的 `cu-bridge/bin` 有 `cucc`/`gnu`/`gohtccbin`，但 **`gnu` 坏**（引用不存在的 `gnu_wrapper`）、**`bin/nvcc` 不存在**。torch cpp_extension 与 cmake 找的是 `nvcc`/`gnu` → 必须自建包装器指向 `cucc`。

`bash scripts/setup_cubridge.sh` 会建好 `~/fa-cudir`：
- `bin/nvcc`、`bin/gnu` → `exec /opt/hpcc/tools/cu-bridge/bin/cucc "$@"`
- `include` → 软链到 cu-bridge 头文件目录（`~/cu-bridge/CUDA_DIR/include` 或 `/opt/hpcc/tools/cu-bridge/include`，需含 `__macro_htcc.h` + `cuda_fp16.h`）

### 环境变量（编译 + 运行都要）
```bash
export HPCC_PATH=/opt/hpcc
export CUCC_PATH=/opt/hpcc/tools/cu-bridge
export CUCC_CMAKE_ENTRY=2                 # cmake 走 cu-bridge 入口
export HPCC_CLANG_PATH=/opt/hpcc/htgpu_llvm/bin
export CUDA_PATH=$HOME/fa-cudir           # 包装器目录（conf 用 ${CUDA_PATH}/include）
export PATH=$HOME/fa-cudir/bin:$HOME/fa-venv/bin:/opt/hpcc/htgpu_llvm/bin:/opt/hpcc/bin:/opt/hpcc/tools/cu-bridge/tools:/opt/hpcc/tools/cu-bridge/bin:$PATH
export LD_LIBRARY_PATH=/opt/hpcc/lib:/opt/hpcc/htgpu_llvm/lib:/opt/hpcc/ompi/lib:$HOME/fa-venv/lib/python3.12/site-packages/torch/lib:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3   # 防 htcc 探测 GPU 挂起（无卡/共享机必设）
export MAX_JOBS=32                        # setup.py/ninja 并行
```

---

## 5. 构建（make kernel + setup.py）

```bash
tar -xf ~/fa-offline/<pkg>-src.tar -C ~/fa-build/<pkg> && cd ~/fa-build/<pkg>
# 5.1 全量 GPU kernel（128 核/2TB 可高并行；单 kernel 数 GB，内存小的机器务必降 MHA_NUM_JOBS）
make kernel MHA_NUM_JOBS=64               # 产出 build_kernel/lib*Htcore1000/1500Static.a + HostStatic.a
# 5.2 wheel（编译宿主 .cpp + 链接 kernel .a + torch）
~/fa-venv/bin/python setup.py bdist_wheel # 产出 dist/*.whl
```

### ⚠️ lib_dir 坑（必查）
`setup.py` 里 `lib_dir = Path(CUDA_HOME).parent.parent / "lib"`，链接时直接引用 `<lib_dir>/libhcblas.so`。**它随 `CUDA_PATH` 的目录层级变**：
- `CUDA_PATH=~/fa-cudir`（`/home/<user>/fa-cudir`，1 层）→ `parent.parent=/home` → 找 **`/home/lib/libhcblas.so`**
- `CUDA_PATH=~/dsh-space/fa-cudir`（2 层）→ `parent.parent=~` → 找 `~/lib/libhcblas.so`

修复（按解析到的位置软链到 SDK lib）：
```bash
# 若解析到 /home/lib：
echo "$RP" | sudo -S bash -c '[ -e /home/lib ] || ln -s /opt/hpcc/lib /home/lib'
# 若解析到 ~/lib：
[ -e ~/lib ] || ln -s /opt/hpcc/lib ~/lib
```
> 排查：链接报 `No such file .../libhcblas.so` 时，看链接命令里那个绝对路径，把它的目录软链到 `/opt/hpcc/lib`。

### 长构建用 nohup detach + 轮询
`make kernel` 数十分钟。paramiko `exec_command` 直接跑会超时/挂 channel → 远程 `nohup setsid bash build.sh >build.log 2>&1 </dev/null &` detach，再轮询 `build.log`（见 `scripts/watch_build.sh`；判据用日志里的完成标记如 `ALLDONE`/`WHEEL_EXIT=`，别用 `pgrep` 判完成——ssh 命令自身会被 pgrep 误match）。

---

## 6. 真卡运行验证

```bash
# 6.1 查 GPU 占用（多项目共享！空闲才跑，占用则等）
ht-smi 2>&1 | tail -22        # 看 GPU-Util / Memory-Usage / "Process: no process found"
# 6.2 装 wheel（--no-index，依赖已在 venv）
~/fa-venv/bin/pip install --no-index --find-links ~/fa-offline/wheels ~/fa-build/<pkg>/dist/<pkg>.whl
# 6.3 功能测试（带运行环境；CUDA_VISIBLE_DEVICES 选空闲卡）
CUDA_VISIBLE_DEVICES=0 ~/fa-venv/bin/python test_flash_attn.py
```

### 功能测试要点（`scripts/test_flash_attn.py`）
- mars torch 用 **CUDA DispatchKey**：`device='cuda'` 即 Mars GPU（`torch.cuda.get_device_name(0)` → `Mars X201`，capability `(8,0)`）。
- **参考注意力必须 permute**：q/k/v 是 `[B,S,H,D]`，算 `softmax(QK^T/√d)V` 前要转 `[B,H,S,D]`，算完转回 `[B,S,H,D]`。漏了 permute → 比对必错（曾误判 FAIL）。
- 判过：fp16 `max|diff| vs ref ≲ 2e-2`、causal 同理、反向梯度非 NaN 且 >0、bf16 `≲3e-2`。
- 运行环境需 `LD_LIBRARY_PATH` 含 `/opt/hpcc/lib`（`.so` 的 RPATH 是 `/opt/conda/lib`，找不到 hbruntime/libhcblas → 靠 LD_LIBRARY_PATH 补）。

---

## 7. 逐包适配（triton / torchvision / torchaudio / apex …）

本 runbook 与具体包解耦。换包时只改：
1. **源码 tar**（迁移好的包）+ 该包 `setup.py`/`CMakeLists` 的构建目标（是否 `make kernel`、kernel 目录名）。
2. **运行依赖**：读该包 `install_requires`，把缺的轮子本地下齐带入（flash-attn 是 einops/PyYAML/numpy/packaging/wheel；别的包各异）。
3. **功能测试**：换成该包的验证脚本（测试范式同上：真卡前向/反向 vs 参考）。
4. torch/cmake/ninja/cu-bridge/lib_dir/HTCC_TIMEOUT 这些**底座不变**。

> triton 最难（编译期+运行期都重度依赖 SDK），放最后；torchvision/torchaudio/apex 与 flash-attention 同构，可直接套。

### 7.1 已验证包适配要点（2026-12-16 实战沉淀）

**apex-mars**（源 MetaX-MACA/mcApex，`setup.py bdist_wheel --cpp_ext --cuda_ext` → 12 扩展 .so）
- `CUDA_HOME` 必须指向 `$HPCC_PATH/tools/cu-bridge` 本尊：setup.py 直接调 `$CUDA_HOME/bin/cucc -V`
  解析版本。**不要**软链 cucc 进 fa-cudir 之类中转目录——cu-bridge 驱动依赖自身目录定位
  `conf.json`，经软链调用会找错目录（报 `cat: .../bin/conf.json: No such file`）且 `-V` 输出变形。
- `APEX_TORCH_LOCATION=<venv>/lib/python3.12/site-packages/torch`：MetaX 构建扩展模块的
  `_TORCH_PATH` 默认按「模块位置往上两级」猜，pip 安装布局下必错，靠此 env 纠正
  （否则 `torch/extension.h: No such file`）。
- 版本后缀：`BUILD_VERSION="0.1+mars<SDK版本>torch<torch版本>"`（对齐官方 wheel 命名）。
- 源码兼容修复：`pkg_resources`→`packaging.version`；`Tensor.type()`→`.scalar_type()`（dispatch 宏）。
- 已知差距：`group_norm`/`fast_layer_norm` 内核用 `red.release.gpu`/`ld.global.acquire` 屏障 asm +
  `"l"` 寄存器约束，htcc 不支持（`invalid input constraint 'l' in asm`）→ 不构建；
  `grouped_gemm`/`fused_swiglu` 不在公开源码内。

**torchvision-mars**（源 MetaX-MACA/mcVision，`setup.py bdist_wheel` → `_C.so`+`image.so`+`video_reader.so`）：
- mars 版 torch 的 `torch.utils.cpp_extension` **原生回退** `CUDA_HOME=$HPCC_PATH/tools/cu-bridge`
  （只设 `HPCC_PATH` 即可，无需显式 CUDA_HOME）——与 apex 的 fake-extension 机制不同。
- `CUCC_TARGETS=htcore1000`（cu-bridge 目标架构，MetaX 构建脚本默认值）。
- PATH/LD_LIBRARY_PATH 需含 `$HPCC_PATH/ffmpeg/bin` 与 `$HPCC_PATH/ffmpeg/{lib,thirdparty/lib}`。
- **nvJPEG 媒体头在 SDK 里**（2026-12-16 修正此前误判——`find /opt/hpcc` 不加 `-L` 不跟符号链接
  `/opt/hpcc → /opt/hpcc-3.10.2`，会误报"缺头文件"）：包含链
  cu-bridge `nvjpeg.h` → `include/hcjpeg/hcjpeg.h` → `include/hcimage/hc_g2d_api.h` +
  `include/hcr/hc_vpu_api.h`/`hc_runtime.h` → 设
  `TORCHVISION_INCLUDE=$HPCC_PATH/include/hcjpeg:$HPCC_PATH/include/hcimage:$HPCC_PATH/include/hcr`。
- **图像后端第三方库**（系统无 dev 头时离线自建到 `$HOME/tv-deps`）：zlib（libpng 依赖，autotools）
  + libjpeg-turbo/libpng/libwebp（cmake，`-DCMAKE_INSTALL_PREFIX`）；libpng-config 进 PATH 供探测。
- **视频解码扩展**：`TORCHVISION_USE_FFMPEG=1`（默认 0！）+ PATH 有 ffmpeg 二进制
  （库路径自动从二进制位置推导 `<root>/{include,lib}`）；ffmpeg 5 库 SDK 自带
  （`$HPCC_PATH/ffmpeg/`，n4.4.3）。ffmpeg 二进制缺 libxcb-shm/shape/xfixes 时从 Ubuntu deb
  `dpkg -x` 解出进 LD_LIBRARY_PATH（仅影响二进制本身，video_reader.so 直接链 libav* 不受影响）。
- `VideoReader` 运行需 pyav（`av` wheel 离线带入）；帧格式 `{'data': tensor, 'pts': float}`。
- hcjpeg 保真度特性：YUV→RGB 转换在极端值像素与 libjpeg 有局部差异（合成梯度角部 max ~92、
  均值 ~2.1），色度上采样用快速滤波器（vs libjpeg fancy）——**测试图用平滑图案、按 mean/p99 判过，
  别用 max、别用随机噪声图**（噪声+4:2:0 是上采样差异最坏情况）。
- 源码兼容修复：`pkg_resources`→`importlib.metadata`+`packaging.version`；
  `roi_align_kernel.cu` `__builtin_mxc_rcpf`→`__builtin_htc_rcpf`（SDK `include/common` 有对应内建）。
- 真卡测试坑：`ps_roi_align/pool` 的 `output_size` 即 pooling 网格（要求 `channels%(ph*pw)==0`，
  输出 `[K, C/(ph*pw), ph, pw]`）；`deform_conv2d` 的 offset 形状 `(N, 2*kH*kW, H, W)`；
  `deform_conv2d` 在 `torchvision.ops`（不在 `torch.nn.functional`）。

**通用**：`htcc` 内建/库符号有疑问时，先在 SDK `include/` 下 grep 对应 hpcc 符号再下结论；
`pgrep` 判远程构建完成不可靠（ssh 命令自身会被 match），以日志里的 `WHEEL_EXIT=` 标记为准。

**torchaudio-mars**（源 MetaX-MACA/mcAudio，cmake 架构：`setup.py bdist_wheel` → 8 个 .so）：
- 构建走 `cmake_hpcc`/`make_hpcc`/`ninja_hpcc` 包装器（`$HPCC_PATH/tools/cu-bridge/tools`，
  需 `CUCC_CMAKE_ENTRY=2` + `CUCC_TARGETS=htcore1000`），与 torch cpp_extension 路线不同。
- **cmake 4.x 必须 `USE_OPENMP=0`**：FindOpenMP 在 CUDA 使能时自动探测 OpenMP_CUDA，
  cucc 过不了探测 → `Could NOT find OpenMP_CUDA` 配置失败（MetaX pin cmake<=3.31 即此因）。
- `FFMPEG_ROOT=$HPCC_PATH/ffmpeg/` → torio 走 single 路径（系统 ffmpeg，不联网）；
  不设则走 multi 路径从 pytorch S3 拉预编译 ffmpeg（离线机必挂）。
- `enable_language(CUDA)` 不会把 CUDA include 传给 CXX 目标，而 `TorchAudioHelper.cmake`
  用 `CUDA_TOOLKIT_INCLUDE`（旧式 find_package(CUDA) 才设置）→ 需 `-DCUDA_TOOLKIT_INCLUDE=$CUDA_HOME/include`
  （已在 extension.py 加 `CUDA_HOME` env 透传）。
- **sox 离线**：`third_party/sox` 从 sourceforge FetchContent 下载 sox-14.4.2 源码，离线机必挂
  → 本地下好 tar 包带入，`TORCHAUDIO_SOX_SRC_DIR` env 透传为
  `-DFETCHCONTENT_SOURCE_DIR_SOX_SRC`（标准覆盖机制，已在 extension.py 实现）。
- **sox stub 陷阱**：仓库 `libsox.so` 是仅链接 stub（全函数返回 -1/NULL），运行时调用即段错误
  （且是 import torchaudio 时就崩，grep 管道缓冲会吞输出、误判为无输出）。真 libsox 用
  sox-14.4.2 源码 `configure && make` 自建（与头文件同版本 ABI 兼容），取
  `src/.libs/libsox.so.*` 复制为 `libsox.so` 进 `LD_LIBRARY_PATH`/`torchaudio/lib/`。
  官方 wheel 同样 NEEDED libsox.so 且 RUNPATH 指向不存在的构建目录 → 官方也靠环境提供。
- 真卡测试坑：`cuda_ctc_decoder` 返回 `List[List[CUCTCHypothesis]]`（每样本 nbest 个）；
  发射序列要构造**每帧 one-hot**（非目标帧全 -20 会 log_softmax 成均匀分布，beam search 引入歧义）；
  sox `speed=0.8` 输出 sr=12800、长度行为以实现为准（别硬断言长度）。

---

## 8. 验证清单（每次编译运行后自查）

- [ ] `make kernel` 退出码 0，`build_kernel/*.a` 齐全（Htcore1000/1500/Host）
- [ ] `setup.py bdist_wheel` 退出码 0，`dist/*.whl` 非空
- [ ] `ht-smi` 确认目标 GPU `Available` 且 `no process found`（或仅自己的进程）后才跑
- [ ] 功能测试 ALL PASS（前向/causal/反向/bf16，diff 在精度内）
- [ ] 离线机 IP/密码**没有**出现在任何 git 跟踪文件里（只在本技能 + 环境变量）

---

## 9. 清理（可选，共享机注意）

构建产物大（源码+build_kernel+1.8GB .so+840MB wheel+venv ≈ 15GB）。盘紧时清 `~/fa-build/*/build`、`~/fa-offline`（保留 `dist/*.whl` 与 `~/fa-venv` 可复用）。**勿动** `/opt/hpcc`、`/opt/conda`（若他项目共用）、`~/cu-bridge`（SDK 临时目录）。