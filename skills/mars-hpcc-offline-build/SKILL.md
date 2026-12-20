---
name: mars-hpcc-offline-build
description: 在离线真卡机（air-gapped、无 docker、无外网）上编译运行 HPCC/Mars 栈项目（flash-attention-mars、triton-mars、torchvision-mars 等）：conda-py312+venv 离线装依赖、cu-bridge(nvcc/gnu→cucc→htcc) 编译链、make kernel 全量 GPU kernel + setup.py 出 wheel、ht-smi 查 GPU + 真卡功能测试。触发词：离线机编译、真卡编译运行、离线安装依赖、venv 编译、HPCC 离线编译、mars 真卡、真卡验证、离线编译 flash-attention/triton/torchvision、cu-bridge 编译环境、无 docker 编译、offline build、realcard test。
---

# mars-hpcc-offline-build —— 离线真卡机 venv 编译运行

在**离线（air-gapped）真 GPU 机**上，把迁移好的 HPCC/Mars 栈源码包编译成 wheel 并真卡跑通功能测试。
不用 docker、不联网——所有依赖本地预下载后 rsync 带入。

## 何时用

- 需要在离线真卡机上编译验证迁移后的 HPCC 栈包（flash-attention-mars / triton-mars / torchvision-mars / torchaudio-mars / apex-mars …）
- 本地机无 GPU / 内存不足以编全量 kernel，但本地能上 PyPI 且能 SSH 到离线机
- 离线机已有：HPCC SDK（`/opt/hpcc`）+ cu-bridge + gcc + GPU；缺 conda/python3.12/cmake/torch

## 与其它技能的分工

| 技能 | 角色 |
|---|---|
| `mars-hpcc-convert` | 通用 maca→hpcc 符号盲替换 |
| `mars-hpcc-vllm` / `mars-metax-vllm` | vLLM 专属迁移管线（源码适配） |
| **本技能** | 迁移**之后**的离线真卡机**编译 + 真卡运行验证** |

## 核心流程（详细命令见 `AGENTS.md`）

1. **备料**（本地）：下齐全部离线依赖轮子——torch 轮子（包内）+ cmake/ninja + 构建依赖（packaging/wheel）+ 包运行依赖（einops/PyYAML/numpy 等）
2. **传输**：rsync/scp `conda-py312 环境 + torch 轮子 + 依赖轮子 + 源码` 到离线机（ssh 加 `-F /dev/null` 绕开损坏的 ssh_config）
3. **环境**：sudo 解压 conda 到 `/opt/conda` → 建 venv → 离线 `pip install --no-index --find-links`
4. **编译链**：cu-bridge 包装器（`nvcc`/`gnu`→`cucc`）+ include 软链 + HPCC 环境变量 + `HTCC_TOOLCHAIN_PROGRAM_TIMEOUT`
5. **构建**：`make kernel`（全量 GPU kernel）→ `setup.py bdist_wheel`
6. **真卡运行**：`ht-smi` 查 GPU 空闲 → 装 wheel → 功能测试（前向/反向 vs 参考注意力）

## 已知坑（详见 `AGENTS.md`）

- `setup.py` 的 `lib_dir=Path(CUDA_HOME).parent.parent/"lib"` 随 fa-cudir 目录层级解析到不同位置（`/home/lib` vs `~/lib`）→ 需软链对应目录到 `/opt/hpcc/lib`
- 离线缺构建/运行依赖（packaging/wheel/einops/PyYAML/numpy）→ 本地下齐带入（torch 不依赖 triton，可省）
- SDK 的 cu-bridge `gnu` 坏（缺 `gnu_wrapper`）、`bin/nvcc` 不存在 → 自建 `nvcc`/`gnu`→`cucc` 包装器
- paramiko `exec_command` 跑长命令/nohup 会超时 → 用 `nohup+setsid` detach + 轮询，或本地后台 watcher
- 真卡功能测试的参考注意力必须 permute `[B,S,H,D]→[B,H,S,D]`（否则比对是错的）
- cu-bridge 驱动依赖自身目录定位 `conf.json` → **不要软链 cucc/nvcc 进中转目录**，`CUDA_HOME` 直接指 `$HPCC_PATH/tools/cu-bridge` 本尊（apex-mars 教训）
- 老源码 `setup.py` 的 `pkg_resources` 导入在 setuptools≥82/py3.12 下必炸 → 改 `importlib.metadata`+`packaging.version`（apex/torchvision 均踩）
- 框架 JIT CUDA 内核在 htcc 下（sglang-mars 实战）：拒 `=f`/`=h` asm 输出约束 + `%%laneid` warp PTX（本栈 warp=64）+ libdevice `__nv_*` 符号（`__nv_erff` 等，链接期 undefined）→ 相关 SGL_DEVICE 助手加 `__HPCC__` 软件回退/改标准设备数学；64KB smem/块需降 Triton tile/num_stages
- 逐包适配要点（apex-mars / torchvision-mars / torchaudio-mars / sglang-mars 实战）→ 见 `AGENTS.md` §7.1
- hcTriton 缺口（2026-12 批次实证）：bf16 tile `tl.sum` lowering 失败（绕=fp32 累加）、`hpcc.shfl.sync` 未注册（chunk 型 kernel 全灭，绕=token 递归）、private memory 4KB/线程溢出文案 "32 bit too large" 具误导（真因=寄存器溢出区超限）
- htcc asm 约束仅 32 位整型寄存器（=f/=d/=h/=l 全 invalid）；cu-bridge 仅 flag 级翻译、**无 PTX 指令级翻译**（mma.sync/wgmma/TMA 全拒）
- 硬件门控：fp8 attention 需 htcore1600 系列；splitkv kernel htcore1000 num_splits>1 即 ATU trap；64-lane warp 下 32-warp 配置（2048 线程）必超限
- 厂商 wheel 取证四件套 + A-lite 路线决策树 + htcore 原生重写件套 + GitHub 发布工具链教训（9 包批次方法论）→ 见 `AGENTS.md` §7.2
- 删 tag 重建后旧 release 可能不自动消失——重写式发布后必查 release 数并清理

## 文件导览

- `AGENTS.md` —— **详细 runbook**（完整命令、全部坑与修复、凭据处理、逐包适配、验证清单）
- `references/dependency-wheels.md` —— 离线依赖轮子清单（怎么凑齐、易漏项）
- `scripts/remote_run.py` —— paramiko SSH 运行器（离线机跑命令/传文件）
- `scripts/setup_cubridge.sh` —— cu-bridge 包装器 + include + 环境搭建
- `scripts/build_offline.sh` —— 构建脚本模板（环境 + make kernel + setup.py）
- `scripts/test_flash_attn.py` —— 真卡功能测试模板（前向/causal/反向/bf16 vs 参考）
- `scripts/watch_build.sh` —— 构建完成监视器（轮询远程日志，完成即退）

## 凭据与安全（重要）

本技能供**本地使用**（`~/.dsh/skills/`，不随任何仓库推送）。离线机 host/user/password 用环境变量 `RH`/`RU`/`RP` 注入（默认指向已知离线真卡机，见 `AGENTS.md`）。

**严禁**把离线机 IP/密码/内网路径写进任何项目或仓库的 `AGENTS.md`、README、会被 git 提交/推送的文件——那些会随仓库泄露。运维知识只留在本技能（本地）里。