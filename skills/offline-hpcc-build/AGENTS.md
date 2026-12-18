# AGENTS.md —— 离线真卡机 venv 编译运行 runbook

> 本文件是 `offline-hpcc-build` 技能的详细运维手册。**仅供本地使用**；离线机 IP/密码等只在此（及本技能脚本的环境变量默认值）出现，**严禁抄进任何项目/仓库的 AGENTS.md 或会被 git 推送的文件**。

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