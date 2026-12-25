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
export RH=<真机IP>        # 离线机 host（默认值=已知真卡机）
export RU=test                # 离线机 user（属 sudo+docker+video 组）
export RP='<离线机密码>'          # 离线机密码（sudo 用；务必按需轮换/保护）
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

**sglang-mars**（源 sgl-project/sglang 官方 tag v0.5.23 / v1.0.0，纯 Python wheel + 运行期 JIT 内核；
也适配过 MetaX-MACA/sglang@release/v0.5.21 厂商源转 hpcc）。sgl_kernel **不在树内构建**——由 hpcc 栈
（hcoplib._C 注册 `torch.ops.sgl_kernel.*`）提供，薄纯 Python 包前端封装；Gemma 系 norm
（`gemma_rmsnorm`/`rmsnorm`/`gemma_fused_add_rmsnorm`，Qwen3.5/Qwen4 用 `(1+w)` norm）hcoplib 没有，
用 torch 补齐。安装 `pip install --no-build-isolation --no-deps`（`SETUPTOOLS_SCM_PRETEND_VERSION=X.Y.Z+mars<SDK>`
+ `SGLANG_BUILD_RUST_EXTS=none` 跳 Rust 扩展）。**JIT CUDA/htcc 兼容是核心**（`kernels/jit/`，经
cu-bridge `nvcc→cucc→htcc`，`CUDA_HOME` 指 cu-bridge）：
- 运行时判定 `is_hpcc_runtime()` = `"mars" in torch.__version__`（torch 构建带 `+mars<SDK>` 后缀）。
- `kernels/jit/utils/arch.py` 注入 `-D__grid_constant__=`（htcc 无此限定符；它只是参数提示，按值传递）。
- `kernels/jit/utils/compile/toolchain.py` `base_link_flags` 改链 `-lruntime_cu`（`$HPCC_PATH/lib`），
  非 NVIDIA `libcudart`（本栈无）。
- **htcc 拒 inline-PTX 的 `=f`/`=h` asm 输出约束 + `%%laneid` warp PTX（32-lane 假设，本栈 warp=64）**
  → 相关 SGL_DEVICE 助手加 `__HPCC__` 软件回退（`ex2_approx_ftz`→`exp2f`、`div_full`→`a/b`、
  `sqrt_approx_ftz`→`sqrtf`、qsa_indexer `eager_round` 软件 round-trip）；activation JIT（`%%laneid`）
  整条路用 `srt/layers/activation.py` `_jit_act_supported` 对 hpcc 返 False → 走 hcoplib sgl_kernel。
- **libdevice `__nv_*` 符号缺口**：`include/sgl_kernel/activation.cuh` 的 `libdevice::exp/log1p/tanh/erf`
  调 `__nv_expf/__nv_log1pf/__nv_tanhf/__nv_erff`，htcc 运行时**不导出**（链接期
  `lld: undefined protected symbol: __nv_erff`，GELU 触发）→ `__HPCC__` 门控改调标准设备数学
  `expf/log1pf/tanhf/erff`（htcc 原生支持，编译后无未定义符号）。**判别法**：先写最小 .cu 用
  `nvcc -c` 编一个调目标函数的 kernel + `nm` 看未定义符号，即知 htcc 是否原生支持某数学函数。
- **64KB smem/块**（报 cap 8.0 但每 block 仅 64KB，vs NVIDIA sm80 160KB+）：Triton 注意力降 tile/
  `num_stages`——`extend_attention.py` `_is_hpcc` 分支（降 BLOCK_M/N）、`decode_attention.py` grouped
  `BLOCK=16`+`num_stages=1`、QSA `sparse_attn.py` `_get_best_config` `min(block_n,32)`+`num_stages=1`、
  GDN 用上游 env `SGLANG_GDN_CHUNK_H_NUM_STAGES=1`。超了报
  `triton.runtime.errors.OutOfResources: shared memory Required>65536`。
- **必需运行 env**：`SGLANG_IS_FLASHINFER_AVAILABLE=false`（hpcc flashinfer 0.2.6 早于 sglang 所需
  NVFP4/MXFP4/comm.mnnvl 等 API）、`SGLANG_SKIP_SGL_KERNEL_VERSION_CHECK=1`（sgl_kernel 来自 hcoplib
  非 PyPI）、`SGLANG_GDN_CHUNK_H_NUM_STAGES=1`、venv `bin` 入 PATH（triton JIT 调 ninja）。
- **启动 flag**：`--disable-fast-image-processor`（前端进程 GPU 图像预处理在驱动 `htos_wait_event`
  无限阻塞饿死健康检查）+ `--disable-cuda-graph`。**sglang 1.0 改了 CLI**：`--disable-cuda-graph`
  移除→`--disable-decode-cuda-graph --disable-prefill-cuda-graph`；`--disable-fast-image-processor`
  移除→`--image-processor-backend pil`。Qwen4-MoE checkpoint 需 `--trust-remote-code`。
- **Qwen4-moe 映射**：`qwen4_moe`/`Qwen4MoeForConditionalGeneration` checkpoint 经 hf_transformers
  （common.py 注册 `_Qwen4MoeConfig(Qwen4ExpConfig)` + config.py 架构重写）落到原生 `qwen4_exp`。
- 1.0 新依赖 `blake3>=1.0.0`（`srt/multimodal/cache/digest.py` 无条件 import，离线须带入）。
- **GitHub 推送保护误报**：`Mistral3ForConditionalGeneration`（32 字符类名）触发 Mistral API Key
  误报 → EntryClass 拆多行 + llava/test 改模块别名导入 `import ... as _m3`；公开文档/README 不得
  出现厂商标识与设备型号（X201 等），`gpuDirectRDMACapable` 是已知误报（含 "MACa" 子串）。
- 真卡验证：Qwen3.5-4B（tp=1）+ Qwen4-35B-A3B（tp=2，106GB MoE+GDN+QSA）`/generate` 与
  `/v1/chat/completions` 连贯即通过；少数 JIT CUDA 助手（utils.cuh lane-id 等）htcc 编译失败时
  sglang 自动回退 Triton/torch（生成仍正确，非致命）。

### 7.2 已验证包适配要点（2026-12-18/19 批次：9 包 + 厂商 wheel 取证方法论）

**厂商 wheel 取证四件套**（本批标配，由此发现 5 个厂商 wheel 的缺陷/限制）：
1. 解包读契约（Python 层=精确 API 面，如 FA3 interface 815 行、qsa_interface 3.5KB）；
2. `nm -D` 符号形态（实现体量/范式推断，如 flash_kda 厂商版 1.25MB=轻量原生）；
3. 隔离 venv oracle 同输入对比（dump/compare 双跑，位级一致可证）；
4. 边缘语义探针（报错文案/非法输入/硬件门控 ground truth）。
取证结论入台账+AGENTS.md（调用方须知）。**厂商 wheel=源码移植蓝图，非直接使用物**。

**A-lite 路线决策树**（原生/SM90 源死路时，三先例）：
flash_prefill（上游纯 Triton→hcTriton 直移植）/ flash_kda（SM90 cu-bridge 三层实证死路→
fla fused_recurrent_kda token 递归绕 shfl.sync 缺口）/ qwen_sparse_attn（厂商私有 C++ 不可得→
移植 vLLM-mars 树内已 HPCC 调优的 Triton 参考）。决策树：厂商 wheel 契约面→上游/参照源范式勘察
（Triton？CUDA cute？私有？）→选路；路线不通=缺口报告即合格交付。fla 案例补充：厂商 native 扩展
（fla_hpcc.so 无源码）不可重建时，查库内 Triton 回退分支是否数值等价（实证 max_abs 1.2e-4 级）。

**hcTriton 后端缺口清单**：
- bf16 tile `tl.sum`→MLIR `unrealized_conversion_cast i16→bf16` 失败（fp16 正常；绕法=fp32 累加）。
- **`hpcc.shfl.sync` 未注册**（MLIR→LLIR 层、SDK mlir-translate 无此 op；chunk 型 kernel 全灭、
  fp32 提升/后置 trans/配置裁剪全无效；绕法=token 级递归；修复后可切 chunked 提速）。
  命中案例：KDA chunk bwd（kda/chunk_bwd.py:125，fwd 可编译）。
- private memory 4KB/线程上限：溢出报错文案 "memory size or pointer value too large to fit in 32 bit"
  **具误导性（真因=寄存器溢出区超限）**；绕法=activations 每线程元素上限/num_stages=1/配置裁剪。
- 64-lane warp：32-warp 配置=2048 线程超限→批量移除/改写（fla 18 文件先例）。
- torch.compile 不可用（mars torch inductor 缺 hpcc 配置）→回退 eager（语义不变）。

**htcc 工具链事实（全谱）**：
- asm 约束**仅 32 位整型寄存器**（=r/r；=f/=d/=h/=l 全 invalid——apex group_norm 'l' 墙是全谱一例）。
- cu-bridge conf.json=**flag 级翻译**（-gencode→-D__CUDA_ARCH__=700、--use_fast_math/
  --expt-relaxed-constexpr/--threads、-lcuda*→-lhcruntime 全套可译）；**无 PTX 指令级翻译**
  （mma.sync/wgmma/ldmatrix/stmatrix=invalid instruction；TMA/mbarrier=unexpected token）。
- SDK cute：SM90/SM80 头**函数体已整体替换为 assert 桩**（强制定义宏无实现可激活）；
  缺 make_gather_tensor/IndexedGather（CUTLASS 3.5+；moba 先例=自研 gather_copy_to/from）。
- 硬件门控：fp8 attention 需 **htcore1600 系列**（htcore1000 运行时报错）；splitkv kernel 在
  htcore1000 num_splits>1 即 **ATU trap**（Memory Violation(0x4) 负偏移，含 num_splits=0 启发式）。
- hcblasLt DGELU_BGRAD/DRELU_BGRAD epilogue X201 数值错误（fused_dense→ATen 回退先例）；
  hcBLAS GEMM 跨调用非确定性（~1.5e-5）+fast_math 累积放大——此类临界失败先逐级诊断
  （conv bit-exact→scan 容差内 0 违规）再归因，勿直接判移植缺陷。

**htcc 设备代码约束与 mars torch 构建技巧（2026-12-20 deep_ep/torchcodec 实证）**：
- **内核可达内联 PTX 全拒**（trap/fence/bar.sync/mma.sync 等；独立 device 函数宽松通过=**探针假阴性陷阱**）——设备代码一律用内建：__trap/__threadfence*/__stcg/__ldcg/atomicAdd*（deep_ep 全量替代后双卡 16/16 通过）。
- **对 mars torch 构建（CMake）**：torch::cudart 守卫——预建该 imported target（指向 libruntime_cu+libhcruntime），torch `public/cuda.cmake` 的 `if(TARGET torch::cudart) return()` 短路绕过 CUDA 工具链探测+补全链接闭包（torchcodec 实证；cu-bridge nvcc 过不了 CMake 4.x CUDA 语言识别）。配套：conda FindPython3 需缓存注入；SDK include 必须显式列举（GLOB 全目录会让 thrust/limits.h 劫持 <limits.h>）。
- **fa-cudir bridge wrapper 链的宿主编译**：cuda.h→__cuda_runtime.h→cuda_driver_wrapper.h 链需要 SDK hc 头（hc_runtime_types.h 等）——宿主 g++ 编译路径（非 htcc）无 SDK include → **CPLUS_INCLUDE_PATH 指向 SDK 头目录全量集**（hcr/include/hcblas/hcdnn/hcrand/hcfft/hccl + common/hcsolver/hcsparse/hctx/htsml 等——**12 目录全量、wrapper 174 个外部头依赖全枚举核对**，仅构建期）（ORT 实证 2026-12-21）。
- **mars torch H2D 语义**：厂商基线（≤2.13.0）4D 连续 CPU→CUDA `.to()`/`.cuda()` 隐式 ChannelsLast（PYTORCH_DEFAULT_NCHW 未设时）=语义偏离（值对布局错→连续布局假设 kernel trap）；**pytorch-mars 2.13.1 已修复**（plumbing 孤儿 d210ab63b；fa-venv 基线已对齐）。遇 4D `.to("cuda")` 布局异常先查 torch 版本。

**主机侧 C++ 工程 USE_CUDA 构建面（2026-12-24 mooncake transfer engine 实证）**：
- cu-bridge CUDA 兼容运行时的**主机侧链接面**：`/opt/hpcc/lib64/libsymbol_cu.so` 导出 291 个
  `cuda*` 符号（cudaMalloc/cudaMemcpy(Async)/cudaStreamCreate/cudaLaunchHostFunc/
  cudaPointerGetAttributes 等全在位，nm 导出计数实证）——主机侧 C++ 工程可直接链接
  CUDA runtime API 面，无需设备代码。
- 构建侧适配三件套：兼容头（fa-cudir：cuda.h/cuda_runtime.h/bridge/*）+ `libcudart.so`
  替身（→ libhcruntime.so/libsymbol_cu.so）+ 上游硬编码 `/usr/local/cuda/include` 与
  裸名链接（`cuda cudart rt mlx5` 类）的 `-I/-L` 适配 + 缺失依赖库存根（如 mlx5 存根）
  ——据此 USE_CUDA=ON 可通过 CMake **配置**。
- **可配置 ≠ 可构建**：止步点通常不在 runtime API，而在构建携带的**设备传输/IPC 组件的
  CUDA driver API 命名面**（CUmemFabricHandle/export_handle 等与 cu-bridge 头命名不一致
  → 编译失败；mooncake p2p_device_transport 实证——该组件 Mars 架构性排除且上游构建无
  门控可单独剔除）。USE_CUDA 构建前先枚举构建携带组件的 driver API 依赖并评估可剔除/
  门控性；不可行则按四态「初判不支持」定界登记（§5A 机制），支持方向=构建侧门控/裁剪 +
  driver API 命名适配（或 SDK cu-bridge 头补齐命名面）。

**htcore 原生 kernel 重写件套**（block-sparse/moba 两役定型）：
HPCC_16x16x16 MMA 原子、kNThreads=kNWarps×64、LDSM→DefaultCopy（SDK LDSM 仿真仅 lane<32）、
cp.async 关闭、64-lane 索引全链路（tidx/64、行=lane%16、列段=lane/16）、Partialreduce64 行归约、
64KB smem 重切 tile（hdim32 bwd 保 kBlockM=128 防 ATOM_M=1）。
- 架构差异陷阱：上游按 NVIDIA **4 槽 smem+epilogue quad-reduce** 设计的 thread-local 部分和
  （reduce_sum 类）在 htcore 单槽行统计布局下须改**完全跨 lane 归约**（moba 教训：非因果路径
  勉强过门、因果路径大错）。
- convert_type 悬空指针修复模式：上游返回函数局部 frag 视图，htcc 栈帧复用致 dropout 后 NaN→
  owning 张量 1:1 拷贝。
- philox mul.wide.u32 / cvt.rn.relu PTX→可移植 C++（64 位积拆高低位；ReLU+转换+打包 lo=x.x hi=x.y，
  与 PTX cvt.*.f16x2/bf16x2.f32 语义对齐）。

**跨 GPU IPC 语义与设备侧信令约束（2026-12-20 deep_ep 实证——平台级）**：
- **内核内自旋轮询对端写入的 IPC 内存=永久死锁**：缓存行仅在内核边界刷新；对端写有传播延迟（≤200ms 实测可覆盖）；htcc 无真正 bypass 读原语（__ldcv/__ldcg=plain deref、volatile 同、atomicAdd_system 另有陈旧视图）。陈旧恢复矩阵 20/20：新内核重读全恢复。
- 影响面：**任何跨 GPU 自旋信令 kernel（MoE EP dispatch/combine、P2P 同步）设备侧不可行**——DeepEP 式 FIFO barrier 全 flavor 实证死锁；厂商同款 kernel 亦会遇到（=运行时语义约束、非移植缺陷）。
- 可行路线=**主机侧编排**：torch.distributed（HCCL 后端）Python 层（all_gather_object 尺寸+all_to_all_single 字节流+torch 算子 pack/unpack/归约）——deep_ep 以此交付（双卡门禁 16/16）。
- 原始 hccl* C++ 直连 torch 缓冲：AllGather 通、**AllToAllv LL 协议 ATU fault→SIGSEGV**（HCCL_PROTO=simple 无效）——避开 LL 协议、走 torch.distributed 层。
- HTKW "ioctl create queue block timeout（gpu_id 垃圾值）"=**驱动级瞬态竞争态（可自愈：重试 ~5min 生效）**，非永久 wedge；诱因=多进程并发上下文创建（单进程不触发）——运维：先等重试自愈；双进程测试启动错峰（time.sleep(local_rank*N)）；长期不自愈=叠加显存泄漏（`sudo ht-smi --kill-all-process` 清残留上下文——⚠️ 共享机注意：杀所有租户进程，用前确认无其他租户；用户 test 账号 sudo 需密码，需用户侧执行或配 NOPASSWD）。

**GitHub 发布工具链教训**（本批新增）：
- bash 传输层会 redact 凭据关联模式（`TOKEN=$(...)`/`$(bash ...)`→***；write 工具写的脚本文件
  内容不受影响）→ GitHub API 操作一律走辅助脚本文件。
- 沙箱 /tmp 不跨调用共享→跨步骤状态文件放 workspace。
- 大文件上传空响应=瞬态→幂等重试（--retry+响应落盘诊断）；**删 tag 重建后旧 release 可能不
  自动消失**（flash-attention-mars 双 v2.6.3 教训——重写式发布后必查 release 数并清理）。
- 禁串审计必须**子串级**（EMACallback 含 "MACa"、gpuDirectRDMASupport 同族——均已更名先例）。
- 上游 clone 带历史的仓（mamba/moba/flagtree/fla 类）发布=孤儿单提交（git checkout --orphan）
  +上游同名 tag 强制重打+origin 改址。

### 7.3 框架线构建坑——平台级通用项（pytorch-mars 2.13/2.14/2.15 线，2026-12-24/25 实证）

大型框架（PyTorch 类）离线构建中跨项目可复用的平台事实（框架层细节见 `mars-hpcc-torch`
技能 references/pitfalls.md）：

1. **gitlink 子模块物化纪律**：离线包/上游 tarball 中 gitlink-only 子模块是占位目录。
   上游新版本线的 cmake 前置步骤会遍历 .gitmodules 全部 path 检查「目录须含
   CMakeLists.txt/LICENSE 等」，未物化即 FATAL_ERROR（oneDNN/android 专用库类连续拦截案例）。
   处置：按 .gitmodules 对应 gitlink pin 物化命中目录（上游 tarball 经传输注入），仅物化
   检查命中的、不必全量；`git submodule status` 全量核对（勿只抽查大子模块）。
   **嵌套依赖同坑**：已物化子模块自身的嵌套依赖（kineto 的 fmt/googletest/json/dynolog 类）
   不随其 tarball 携带，需按嵌套 pin 逐个物化，或评估关闭对应特性开关。
   **残留陷阱**：configure 失败后残留半配置 build/ 目录（CMakeCache）→ 重跑跳过 configure
   直接 make 报「No rule to make target install」、打包链路仍 exit 0 产出十几 MB 骨架 wheel——
   重跑前必须 `rm -rf build dist`。
2. **SDK hcpti 为 CUPTI ~11.6 世代**：上游 profiling 组件（kineto 类，pytorch/kineto pin 版）
   的元数据字段目录（MetadataFieldCatalog.h 静态头）与 CUPTI 为 12.x 世代——世代错配。
   处置：消费侧字段级降级（同步活动 id 宏占位、HCPTI 哨兵值、barrier 项门控）；**编译定义
   必须传播进该组件的 CMake（如 libkineto CMakeLists 的 KINETO_DEFINITIONS 追加），否则树内
   全部 #ifdef 门控静默失效**；组件 shim 移除新版 pin 已不存在的活动类型/字段引用。
3. **SDK 版本头可能虚高（hccl）**：HCCL_VERSION_CODE 可达 23004（消费侧 `nccl.version()`
   报 (2,30,4)）满足上游阈值门控，但 hcclConfig 结构仍为 v21400（仅 11 字段），弹性/信号类
   API（CommGrow/CommSuspend/CommRevoke/PutSignal 等）缺席——函数面却部分到位
   （DevCommCreate/WindowRegister/TeamLsa/MemAlloc 实有）。处置：**config 字段访问独立门控
   （勿信版本头）**；API 面判断用 nm 探 libhccl.so 实符号定论（前缀 grep 会得出相反结论）；
   上游新后端引用的缺失 API 逐个 `!defined(USE_HPCC)` 门控或映射 hccl 对应物
   （HCCL_CONFIG_UNDEF_INT/hcclMaxRedOp 类）；传统集合通信后端路径保持可用作兜底。
4. **cu-bridge cmake 入口吞 make 退出码**（B12 同族，框架线高频）：`cmake_hpcc` wrapper 使
   make 失败仍 BUILD_RC=0、wheel 打包旧库——门禁不能只信 RC：日志级 `\] Error [0-9]+` 检测 +
   关键 .so mtime 新鲜度 + wheel 内容抽检（_C.so/nm 符号）。
5. **宿主 g++ 的 SDK include 全子目录**：htcc 有内置 include 兜底、g++ 没有——宿主 TU 需
   `CPLUS_INCLUDE_PATH`/`C_INCLUDE_PATH` 覆盖 `$HPCC_PATH/include` 全子目录；但须排除
   thrust/hctlass（thrust/limits.h 遮蔽系统 limits.h 级联错误）。htcc 实在
   `$HPCC_PATH/htgpu_llvm/bin/`（不在 `bin/`）——`which htcc` 失败 ≠ SDK 缺件。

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

**GPU 残留进程/显存释放**：`sudo ht-smi --kill-all-process`（杀全部 GPU 进程——用户 2026-12-20 确认可用）。适用：测试被杀/会话停止后残留上下文占显存、queue block 竞争不自愈。⚠️ 共享机注意：会杀掉**所有租户**的进程——用前确认无其他租户（或与用户协调）。