---
name: mars-hpcc-mamba-ssm
description: 维护 mamba-ssm-mars 仓库（state-spaces/mamba 2.2.4 selective_scan → Mars HTHPCC，纯 CUDA extension 经 cu-bridge）：MAMBA_FORCE_BUILD 离线构建、MAMBA_LOCAL_VERSION 版本戳、ninja PATH 要求、真卡工具链适配验证。触发词：mamba-ssm-mars 维护、Mamba SSM Mars、selective_scan 移植、MAMBA_FORCE_BUILD。
---

# mars-hpcc-mamba-ssm —— mamba-ssm-mars 仓库维护

> 维护 `mzyuan-metax/mamba-ssm-mars`（tag v2.2.4）——state-spaces/mamba v2.2.4
> （commit 95d8aba）→ Mars X201 / HTHPCC 3.10.2.6。纯 CUDA extension
> （`selective_scan_cuda`，csrc/ 下 selective-scan kernels）+ Python/Triton 代码；
> **无厂商标识源码需翻译——移植 = 工具链级适配 + 真卡验证**。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/mamba-ssm-mars（tag v2.2.4，12-19 已发布） |
| 上游 | state-spaces/mamba tag v2.2.4（commit 95d8aba）= source of truth |
| 版本线 | `2.2.4+mars3.10.2.6torch2.13`（`MAMBA_LOCAL_VERSION` 注入，对齐厂商参照 wheel） |
| 工作树 | dsh-space `mamba-ssm-mars-work/mamba/`（AGENTS.md 为权威详情） |

## 依赖关系

**运行依赖**：Mars 版 torch（2.13.0+mars3.10.2.6）、Python 3.12、einops（常用）。
**构建依赖**：HPCC SDK（/opt/hpcc）、cu-bridge 工具链（`$HOME/fa-cudir`：
bin/nvcc、bin/gnu wrappers → cucc → htcc）、**ninja 二进制在 PATH**（构建 venv bin）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座（本包构建口径即其范式） |
| `mars-hpcc-causal-conv1d` | 同族 CUDA extension 移植（causal-conv1d 为 mamba 生态伴生算子） |

## 移植经验

1. **无源码翻译**：上游无厂商分叉——工作全在构建层（cu-bridge 翻译 nvcc flag）。
2. **版本戳机制**：`MAMBA_LOCAL_VERSION=mars<SDK>torch<torch版本>` → wheel 版本
   `2.2.4+mars3.10.2.6torch2.13`（与厂商参照 wheel 同栈对齐）。

## 编译（离线真卡机）

```bash
export CUDA_HOME=$HOME/fa-cudir HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:/opt/hpcc/bin:$HOME/fa-venv/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
export MAX_JOBS=16
export PYTORCH_NVCC=$HOME/fa-cudir/bin/nvcc
export MAMBA_FORCE_BUILD=TRUE                        # 必须：否则 setup.py 去 GitHub 下载预编轮（离线必败）
export MAMBA_LOCAL_VERSION=mars3.10.2.6torch2.13     # -> 2.2.4+mars3.10.2.6torch2.13
cd mamba && python setup.py bdist_wheel -d <wheel-dir>
```

**坑**：ninja 不在 PATH → 回退串行 distutils（极慢）；把构建 venv 的 bin 加进 PATH。

## 测试与验证

- 真卡功能测试（Mars X201 ×2）：selective_scan 前向/反向 vs 参考，精度判据见工作树 AGENTS.md。
- 厂商参照 wheel（mamba_ssm-2.2.4，厂商 wheel 库在列）可作行为 oracle。

## SDK 兼容

换 SDK：MAMBA_LOCAL_VERSION 随新 SDK 更新；重跑真卡功能测试；cu-bridge flag 翻译复核。