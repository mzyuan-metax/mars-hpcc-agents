---
name: mars-hpcc-fast-hadamard
description: 维护 fast-hadamard-transform-mars 仓库（Dao-AILab fast-hadamard-transform 1.1.0 → Mars HTHPCC，纯 CUDA extension 经 cu-bridge）：FORCE_BUILD 离线构建、scipy 参考全 dtype/维度验证、无已知限制。触发词：fast-hadamard-mars、fast_hadamard_transform 维护、Hadamard 变换算子 Mars。
---

# mars-hpcc-fast-hadamard —— fast-hadamard-transform-mars 仓库维护

> 维护 `mzyuan-metax/fast-hadamard-transform-mars`（Dao-AILab/fast-hadamard-transform v1.1.0
> → Mars HTHPCC）。纯 CUDA extension（快速 Walsh–Hadamard 变换）、无厂商 fork——移植全在构建层。
> 详细指南见 mars-hpcc-agents 仓库 `hpcc-ai/fast-hadamard-transform-mars/README.md`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/fast-hadamard-transform-mars |
| 发布 | Release v1.1.0（当前无 wheel 附件，可补） |
| wheel | `fast_hadamard_transform-1.1.0-cp312-cp312-linux_x86_64.whl`（无 +mars 戳，上游口径） |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（基线 2.13+mars，cp312）；scipy（仅测试参考，kernel 不需要）。
**构建依赖**：HPCC SDK（htcc/cu-bridge）；编译器包装目录 `<fa-cudir>`（bin/nvcc、bin/gnu → cucc）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **零源码适配**：cu-bridge（nvcc→cucc→htcc）翻译 nvcc 专属 flag
   （--expt-relaxed-constexpr、--use_fast_math、-gencode、--threads）。
2. **构建开关**：`FAST_HADAMARD_TRANSFORM_FORCE_BUILD=TRUE`——**离线必须**，
   否则 setup.py 从 GitHub 下载预编轮失败。

## 编译

```bash
export CUDA_HOME=$HOME/fa-cudir
export HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
export FAST_HADAMARD_TRANSFORM_FORCE_BUILD=TRUE
python setup.py bdist_wheel -d dist
```

## 测试与验证

```bash
pip install scipy   # 测试参考依赖
pytest tests/ -q    # 51 passed
```

前向/反向 Hadamard 变换与 scipy 参考在 float32/float16/bfloat16、dims 1…32768 全范围一致——
**无已知限制**。

## SDK 兼容

换 SDK 复核 cu-bridge flag 翻译与 --use_fast_math 数值行为；重跑 pytest 作门禁。