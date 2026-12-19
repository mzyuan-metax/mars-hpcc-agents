# causal-conv1d-mars —— 移植与编译指南

> 拿到本文档 + Mars HTHPCC SDK 环境即可编译与测试运行；SDK 版本差异见文末兼容说明。

## 基本信息

| 项 | 值 |
|---|---|
| 上游源 | Dao-AILab/causal-conv1d v1.7.0 |
| 我方仓库 | mzyuan-metax/causal-conv1d-mars（Release v1.7.0，无 wheel 附件） |
| 已发布版本 | 1.7.0 |
| wheel | `causal_conv1d-1.7.0-cp312-cp312-linux_x86_64.whl` |
| 形态 | 纯 CUDA extension（无厂商 fork），经 cu-bridge 编译 |
| 验证环境 | Mars X201、HPCC SDK 3.10.2.6、torch 2.13、Python 3.12 |

## 移植经验

1. **无源码适配**：causal-conv1d 是纯 CUDA extension、无厂商分叉——移植工作全部在构建层：
   cu-bridge（`nvcc→cucc→htcc`）负责翻译裸 `htcc` 拒绝的 nvcc 专属 flag
   （`--expt-relaxed-constexpr`、`--use_fast_math`、`-gencode`、`--threads`）。
2. **构建开关**：`CAUSAL_CONV1D_FORCE_BUILD=TRUE` 强制走源码编译（否则 setup.py 尝试下载预编轮）。
3. **编译器包装目录**：与 flash-attention-mars 相同的 `<fa-cudir>` 模式
   （`bin/nvcc`、`bin/gnu` → `cucc`），见 flash-attention-mars/README.md「编译器包装目录」节。

## 编译经验

```bash
export CUDA_HOME=$HOME/fa-cudir        # bin/nvcc,gnu wrappers -> cucc -> htcc
export HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
export CAUSAL_CONV1D_FORCE_BUILD=TRUE

python setup.py bdist_wheel -d dist
# → dist/causal_conv1d-1.7.0-cp312-cp312-linux_x86_64.whl
```

## 测试运行

```bash
pytest tests/test_causal_conv1d.py -q
```

- 真卡结果（X201）：**9404 passed / 81 failed / 3888 skipped**。
- 判据：forward、输入梯度 `dx`、偏置梯度 `dbias` 与 PyTorch 参考 `<1e-6`——全部满足。
- **81 个失败全部是 `test_causal_conv1d_varlen` 的权重梯度（dweight）**：varlen 反向
  dweight 与参考差至 ~2e-3（绝对），超过测试 `atol=1e-3` 在小幅值权重元素上的容差；
  forward/dx/dbias 不受影响，非 varlen 反向全过。
- 疑似根因：varlen reduction 中 `--use_fast_math` 累加或 htcore reduction 顺序。
  修复方向：检查 varlen 反向 dweight 累加（可能对该 kernel 关闭 `--use_fast_math`）。已列 follow-up。

## 更新说明

- v1.7.0（12-16 发布）：上游 1.7.0 源码 + cu-bridge 构建，真卡验证后发 Release
  （注意：厂商参照包内是 causal_conv1d-**1.5.4**，本树为源码 1.7.0，版本更新）。

## 相关技能

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座（cu-bridge 环境搭建 runbook） |
| `mars-hpcc-convert` | 命名替换 CLI（本包无需——纯上游源码，仅构建层适配） |

## SDK 版本兼容注意

- 版本后缀：本包 wheel 未带 `+mars` 戳（上游 setup.py 口径）；换 SDK 重编主要复核
  cu-bridge flag 翻译表与 `--use_fast_math` 相关的数值行为。
- 检查清单：① `ht-smi` GPU；② cu-bridge conf.json 在位（flag 翻译）；
  ③ `CAUSAL_CONV1D_FORCE_BUILD=TRUE`（离线环境必须，防止下载预编轮失败）；
  ④ varlen dweight 精度限制换 SDK 后复测（跑同一 pytest 对比失败集是否变化）。