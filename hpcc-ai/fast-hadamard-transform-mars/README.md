# fast-hadamard-transform-mars —— 移植与编译指南

> 拿到本文档 + Mars HTHPCC SDK 环境即可编译与测试运行；SDK 版本差异见文末兼容说明。

## 基本信息

| 项 | 值 |
|---|---|
| 上游源 | Dao-AILab/fast-hadamard-transform v1.1.0 |
| 我方仓库 | mzyuan-metax/fast-hadamard-transform-mars（Release v1.1.0，无 wheel 附件） |
| 已发布版本 | 1.1.0 |
| wheel | `fast_hadamard_transform-1.1.0-cp312-cp312-linux_x86_64.whl` |
| 形态 | 纯 CUDA extension（快速 Walsh–Hadamard 变换，无厂商 fork），经 cu-bridge 编译 |
| 验证环境 | Mars X201、HPCC SDK 3.10.2.6、torch 2.13、Python 3.12 |

## 移植经验

1. **无源码适配**：纯 CUDA extension、无厂商分叉——移植工作全部在构建层：
   cu-bridge（`nvcc→cucc→htcc`）翻译裸 `htcc` 拒绝的 nvcc 专属 flag
   （`--expt-relaxed-constexpr`、`--use_fast_math`、`-gencode`、`--threads`）。
2. **构建开关**：`FAST_HADAMARD_TRANSFORM_FORCE_BUILD=TRUE`——**离线环境必须**，
   否则 setup.py 尝试从 GitHub 下载预编轮并失败。
3. **编译器包装目录**：与 flash-attention-mars 相同的 `<fa-cudir>` 模式
   （`bin/nvcc`、`bin/gnu` → `cucc`），见 flash-attention-mars/README.md。

## 编译经验

```bash
export CUDA_HOME=$HOME/fa-cudir        # bin/nvcc,gnu wrappers -> cucc -> htcc
export HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
export FAST_HADAMARD_TRANSFORM_FORCE_BUILD=TRUE   # 离线必须

python setup.py bdist_wheel -d dist
# → dist/fast_hadamard_transform-1.1.0-cp312-cp312-linux_x86_64.whl
```

## 测试运行

```bash
pip install scipy   # 仅测试参考依赖（kernel 本身不需要）
pytest tests/ -q
# 51 passed
```

- 判据：前向/反向 Hadamard 变换与 scipy 参考在 float32 / float16 / bfloat16、
  dims 1…32768 全范围一致——**无已知限制**。

## 更新说明

- v1.1.0（12-16 发布）：上游 v1.1.0 源码 + cu-bridge 构建，真卡 51 passed 后发 Release。

## 相关技能

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座（cu-bridge 环境搭建 runbook） |
| `mars-hpcc-convert` | 命名替换 CLI（本包无需——纯上游源码，仅构建层适配） |

## SDK 版本兼容注意

- 版本后缀：wheel 未带 `+mars` 戳（上游 setup.py 口径）；换 SDK 重编复核 cu-bridge
  flag 翻译与 `--use_fast_math` 数值行为。
- 检查清单：① `ht-smi` GPU；② cu-bridge conf.json 在位；
  ③ `FAST_HADAMARD_TRANSFORM_FORCE_BUILD=TRUE`（离线必须）；④ scipy 可用（测试依赖）。