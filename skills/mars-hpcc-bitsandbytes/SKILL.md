---
name: mars-hpcc-bitsandbytes
description: 维护 bitsandbytes-mars 仓库（bitsandbytes 0.45.2 k-bit 量化库 → Mars HTHPCC）：上游源码直移+构建系统适配（非符号重写）、纯 ctypes 共享库不链接 torch、INT8 GEMM 经 cublasLt→hcBLASLt 适配头落 IMMA 路径、build_mars.sh 构建 + verify_mars.py 双轨验证。触发词：bitsandbytes-mars 维护、bitsandbytes Mars、4-bit 量化 Mars、LLM.int8 移植、NF4 FP4 量化。
---

# mars-hpcc-bitsandbytes —— bitsandbytes-mars 仓库维护

> 维护 `mzyuan-metax/bitsandbytes-mars`（tag/Release v0.45.2）——bitsandbytes
> （k-bit 优化器与矩阵乘法库：LLM.int8()、8-bit 优化器、8/4-bit 量化）→ Mars HTHPCC。
> 上游源码直移 + 构建系统适配，**非符号重写**（不适用 convert 的 scan/apply/verify）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/bitsandbytes-mars（main 基线 + 0.45.2 版本分支） |
| Mars 版本标识 | `bitsandbytes0.45.2-hpcc3.10.2.6`（版本源 `bitsandbytes/__init__.py` 的 `__version__`） |
| 目标栈 | htcore1000（构建目标经 `CUCC_TARGETS` 指定） |
| 工作树 | dsh-space `bitsandbytes-mars-work/repo-bitsandbytes-mars/` |

## 依赖关系

**运行依赖**：Mars 版 torch（API 面消费方）；原生库为**纯 ctypes 共享库（不链接 torch）**。
**构建依赖**：HPCC SDK（htcc/cu-bridge/hcBLASLt/hcSPARSE/hccub）；`$HOME/fa-cudir` 包装目录
（nvcc/gnu → cucc）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机构建方法论（厂商参考包取证四件套/双轨验证/cu-bridge 链） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **原生库落点**：INT8 GEMM 经 SDK 的 cublasLt→hcBLASLt 适配头落到 hcBLASLt（IMMA 路径）；
   稀疏 matmul 落 hcSPARSE；CUB 落 SDK 的 hccub（**保留 `namespace cub`**）。
2. **Python API 面与上游 0.45.2 对齐**；少量适配点带 "Mars HTHPCC adaptation" 注释
   （`triton/triton_utils.py`、`functional.py`、`autograd/_functions.py`、`csrc/` 原生源码）。
3. **构建双轨**：上游构建文件（CMakeLists/setup.py/pyproject，NVIDIA 路径）原样保留；
   Mars 路径走 `build_mars.sh`（cu-bridge 编译 + wheel）。

## 编译

```bash
export HPCC_PATH=/opt/hpcc
export CUDA_HOME=$HOME/fa-cudir        # nvcc/gnu -> cucc 包装器目录
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:$HPCC_PATH/bin:$PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
export CUCC_TARGETS=htcore1000         # 目标架构（多架构逗号分隔）
# 构建：build_mars.sh（cu-bridge 编译原生库 + 打 wheel）
```

## 测试与验证

- `verify_mars.py`：双轨验证探针（vs torch 参考 + 独立量化 oracle）。
- `tests/`：上游测试套件原样保留（未改动）。

## 更新说明

- v0.45.2（12-21 发布）：上游源码直移 + 构建系统适配；纯 ctypes 共享库形态。

## SDK 兼容

cu-bridge flag 翻译与 hcBLASLt IMMA 路径随 SDK 升级复核；`CUCC_TARGETS` 按目标 GPU 世代
（htcore1000/1500）调整；换 SDK 重跑 verify_mars.py 双轨验证。