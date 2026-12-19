---
name: mars-hpcc-causal-conv1d
description: 维护 causal-conv1d-mars 仓库（Dao-AILab causal-conv1d 1.7.0 → Mars HTHPCC，纯 CUDA extension 经 cu-bridge）：FORCE_BUILD 构建口径、varlen dweight 精度已知限制、pytest 门禁。触发词：causal-conv1d-mars、causal_conv1d 维护、因果卷积算子 Mars、varlen dweight。
---

# mars-hpcc-causal-conv1d —— causal-conv1d-mars 仓库维护

> 维护 `mzyuan-metax/causal-conv1d-mars`（Dao-AILab/causal-conv1d v1.7.0 → Mars HTHPCC）。
> 纯 CUDA extension、无厂商 fork——移植工作全部在构建层（cu-bridge 翻译 nvcc 专属 flag）。
> 详细指南见 mars-hpcc-agents 仓库 `hpcc-ai/causal-conv1d-mars/README.md`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/causal-conv1d-mars |
| 发布 | Release v1.7.0（当前无 wheel 附件，可补） |
| wheel | `causal_conv1d-1.7.0-cp312-cp312-linux_x86_64.whl`（上游 setup.py 口径，无 +mars 戳） |
| 版本对照 | 厂商参照包内是 causal_conv1d-**1.5.4**；本树为源码 1.7.0（更新） |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（基线 2.13+mars，cp312）。
**构建依赖**：HPCC SDK（htcc/cu-bridge）；编译器包装目录 `<fa-cudir>`（bin/nvcc、bin/gnu → cucc）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座（cu-bridge 环境 runbook） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **零源码适配**：cu-bridge（nvcc→cucc→htcc）翻译裸 htcc 拒绝的 flag
   （--expt-relaxed-constexpr、--use_fast_math、-gencode、--threads）。
2. **构建开关**：`CAUSAL_CONV1D_FORCE_BUILD=TRUE` 强制源码编译（否则 setup.py 尝试下载预编轮）。

## 编译

```bash
export CUDA_HOME=$HOME/fa-cudir        # bin/nvcc,gnu wrappers -> cucc -> htcc
export HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
export CAUSAL_CONV1D_FORCE_BUILD=TRUE
python setup.py bdist_wheel -d dist
```

## 测试与验证

```bash
pytest tests/test_causal_conv1d.py -q
```

真卡结果：**9404 passed / 81 failed / 3888 skipped**。forward、dx、dbias 与 PyTorch 参考 <1e-6（全满足）。

**已知限制（81 个失败全部为 varlen dweight）**：varlen 反向权重梯度与参考差至 ~2e-3
（超测试 atol=1e-3 在小幅值元素上）；疑似 --use_fast_math 累加或 htcore reduction 顺序；
修复方向=检查 varlen 反向 dweight 累加（可能对该 kernel 关 --use_fast_math）。forward/dx/dbias
不受影响，非 varlen 反向全过。

## SDK 兼容

换 SDK 复核：cu-bridge flag 翻译表、`CAUSAL_CONV1D_FORCE_BUILD=TRUE`（离线必须）、
重跑 pytest 对比 varlen dweight 失败集是否变化。