---
name: mars-hpcc-flash-attention
description: 维护 flash-attention-mars 仓库（FlashAttention-2 → Mars HTHPCC 栈）：仓库与发布约定、依赖关系、移植经验、442 kernel 预生成构建、4 个 fa-subs 子包独立 wheel、真卡验证与已知坑。触发词：flash-attention-mars、FlashAttention 维护、fa-subs、fused_dense_lib、xentropy、dropout_layer_norm、rotary_emb 子包、FlashAttention-2 Mars。
---

# mars-hpcc-flash-attention —— flash-attention-mars 仓库维护

> 维护 `mzyuan-metax/flash-attention-mars`（FlashAttention-2 2.6.3，含 csrc/ 下 4 个 fa-subs 子包）。
> 详细移植/编译指南另见 mars-hpcc-agents 仓库 `hpcc-ai/flash-attention-mars/README.md`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-attention-mars（分支 main 基线 + 2.25.2 版本分支） |
| 发布 | Release v2.6.3，**5 附件**：主包 + 4 子包 wheel |
| 主包 wheel | `flash_attn-2.6.3+torch2.13-cp312-...whl`（839MB，含 flash_attn_2_cuda 扩展） |
| 子包 wheel | fused_dense_lib-2.6.3 / xentropy_cuda_lib-0.1 / dropout_layer_norm-0.1 / rotary_emb-0.1（均 `+mars<SDK>torch<ver>` 后缀） |
| 提交形态 | 孤儿单提交 `Port FlashAttention to Mars HTHPCC`（作者 flash-attention-mars <dev@flash-attention-mars.org>） |

## 依赖关系

**上游/运行依赖**：FlashAttention-2 v2.6.3 源码；Mars 版 torch（基线 2.13.0+mars，cp312，隔离 venv）。
**构建依赖**：HPCC SDK（`/opt/hpcc`：htcc、cu-bridge、hcblas/hcruntime/hctlass）、cmake、ninja、make、gcc。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-convert` | 边界感知命名替换 CLI（scan/apply/verify）；本包案例在其 `references/flash-attention-mars-case.md` |
| `mars-hpcc-vllm` | 权威规则表 `references/rules.json`（exact/prefix + DNR） |
| `mars-hpcc-offline-build` | 离线真卡机 venv 编译运行 runbook（本包真卡构建遵循此技能） |
| `mars-hpcc-github` | 发布规范（孤儿单提交/Release/禁串审计） |

## 移植经验

1. **定性**：两栈同源同构，迁移 = 边界感知命名迁移 + 按包构建脚本对齐，非重写。
   覆盖：前缀/符号/编译器宏/运行时头目录/GPU 架构名/CUTLASS 移植库名/flash C-API 类型名。
2. **架构名**：统一 htcc 合法的 `htcore1000/1500`（--offload-arch、架构宏、full_kernels 目录、CMake target 一致转换）。
3. **铁律**：源码含厂商子串必须重命名（案例：EMACallback 含 "MACa" → ExponentialMovingAverageCallback，
   含 yaml `_target_` 同步），全树复扫 0 命中。
4. **fused_dense_lib 专属适配**（其余 3 子包零源码修改）：
   - hcBLAS 版本编码（MAJOR*10+MINOR=10）与 cuBLAS 不可比 → `#if CUBLAS_VERSION>=11600` 改 `#if defined(CUBLAS_VERSION)`；
   - hcblasLt DGELU_BGRAD/DRELU_BGRAD epilogue 在 X201 数值错误（diff≈2.1）→ ATen 回退实现。

## 编译

**主包**（预生成 kernel 模式，重资源）：

```bash
# 编译器包装目录（关键）：cu-bridge/bin/gnu 缺 gnu_wrapper、bin/nvcc 不存在（真实命令 cucc）
# <fa-cudir>/bin/nvcc 与 bin/gnu → exec /opt/hpcc/tools/cu-bridge/bin/cucc "$@"；include/ → cu-bridge 头
export HPCC_PATH=/opt/hpcc CUCC_PATH=$HPCC_PATH/tools/cu-bridge
export HPCC_CLANG_PATH=$HPCC_PATH/htgpu_llvm/bin CUCC_CMAKE_ENTRY=2
export CUDA_PATH=<fa-cudir>
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3   # 关键：无 GPU 时架构探测 3s 超时防挂起
make kernel MHA_NUM_JOBS=<并行度>          # 442 个重型 CUTLASS kernel → build_kernel/*.a
python setup.py bdist_wheel
```

**坑**：① 442 kernel 单编译单元峰值数 GB——全量需 ≥32GB 机器，低内存 `MHA_NUM_JOBS=1` 或
子集冒烟 `make kernel HDIM=64 DTYPE=fp16 MHA_NUM_JOBS=2`；② setup.py 的 lib_dir 随 CUDA_HOME
层级解析——确保指向 /opt/hpcc/lib（如 ln -s）；③ mock nvcc 仅过 cmake 探测，真编走 cucc→htcc。

**4 子包**（纯源码，不依赖 make kernel；需整棵树就位——fused_dense 读 ../../flash_attn/__init__.py 取版本号）：

```bash
export CUDA_HOME=<fa-cudir> HPCC_PATH=/opt/hpcc MAX_JOBS=16
export PYTORCH_NVCC=$CUDA_HOME/bin/nvcc CORE_MODULE_HPCC_VERSION=<SDK版本>
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64
cd csrc/<子包> && python setup.py bdist_wheel -d <输出目录>
```

PATH 无 ninja 时回退串行 distutils（layer_norm 57 单元 ~40min vs ninja ~6min）。

## 测试与验证

- **主包**：真卡前向（non-causal/causal）、反向梯度、bf16/fp16 vs 参考 `softmax(QKᵀ/√d)V`（fp16 max|diff|≈5e-4）。
- **4 子包**：`tools/test_fa_subs.py`（缺省全部），50/50 通过（fp16/bf16/fp32 vs torch 参考）。
- 判例：rotary fp16 ≈1.6e-3；xentropy fp32 loss ≈1.9e-6；layer_norm hidden=1024 fp16 fwd ≈1.9e-3；fused_dense wgrad ≈2.6e-4。

## 更新说明

- 2.6.3 主线 + 2.25.2 版本分支；Release 重建为 5 附件（铁律修复以孤儿提交重写方式清理历史）。
- 已知限制：hcblasLt DGELU/DRELU_BGRAD 不可用（ATen 绕过，失去单 kernel 融合收益）；
  dropout_layer_norm 仅预编译 14 个 hidden 宽度（256…8192），其它宽度需新增 kernel 文件并登记 setup.py。

## SDK 兼容

版本后缀随 SDK（`CORE_MODULE_HPCC_VERSION`）；换 SDK 复核：cu-bridge conf.json flag 翻译表、
hcblas/hctlass 在位、重跑 test_fa_subs.py 作门禁。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
