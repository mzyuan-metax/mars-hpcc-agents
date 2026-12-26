---
name: mars-hpcc-apex
description: 维护 apex-mars 仓库（NVIDIA apex → Mars HTHPCC，12 扩展 --cpp_ext --cuda_ext 构建）：APEX_TORCH_LOCATION 定位 torch、GCC≤9.4 约束、group_norm/fast_layer_norm 缺口（htcc 不支持 'l' 寄存器约束）、FusedLayerNorm/FusedAdam 真卡对拍。触发词：apex-mars 维护、apex Mars 编译、FusedLayerNorm Mars、fused_dense 扩展、syncbn。
---

# mars-hpcc-apex —— apex-mars 仓库维护

> 维护 `mzyuan-metax/apex-mars`（NVIDIA/apex → Mars HTHPCC）。
> 编译链 nvcc/gnu → cu-bridge(cucc) → htcc；产物 12 个扩展 .so。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/apex-mars |
| 发布 | Release v0.1 |
| wheel | `apex-0.1+mars<SDK版本>torch<torch版本>-cp312-...whl`（12 扩展） |
| 版本后缀 | `BUILD_VERSION`（默认 0.1+<git-sha>） |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（CUDA DispatchKey，`device='cuda'` 即 GPU）；Python 3.12 venv。
**构建依赖**：HPCC SDK（htcc/cu-bridge）；**GCC ≤ 9.4**（更高版本可能触发头文件兼容问题）；
packaging/wheel/ninja/setuptools（`packaging.version` 直接使用，不依赖废弃的 pkg_resources）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-frameworks` | hcApex 融合算子背景（FusedDense/FusedLayerNorm/FusedRMSNorm） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（相对上游的修改）

1. **`setup.py` / `hpcc_fake_torch_extension.py`**：构建扩展适配 hpcc 栈——CUDA_HOME 探测
   cu-bridge、cucc 编译器、HPCC_PATH 口径、**APEX_TORCH_LOCATION** 定位 torch 头/库。
2. **pkg_resources 修复**：`pkg_resources.packaging` → 直接 `import packaging.version`
   （兼容 setuptools ≥82 / Python 3.12）。
3. **csrc/mlp.cpp**：dispatch 宏 `Tensor.type()` → `Tensor.scalar_type()`（torch 2.x 已移除隐式转换）。

## 编译

```bash
export HPCC_PATH=/opt/hpcc HPCC_CLANG_PATH=$HPCC_PATH/htgpu_llvm/bin
export CUDA_HOME=$HPCC_PATH/tools/cu-bridge     # 含 bin/cucc、include、lib
export PATH=$CUDA_HOME/bin:$HPCC_PATH/bin:$HPCC_PATH/htgpu_llvm/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/lib:$HPCC_PATH/htgpu_llvm/lib:$HPCC_PATH/ompi/lib:$VIRTUAL_ENV/lib/python3.12/site-packages/torch/lib:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3 MAX_JOBS=32
export APEX_TORCH_LOCATION=$VIRTUAL_ENV/lib/python3.12/site-packages/torch
export BUILD_VERSION="0.1+mars<SDK版本>torch<torch版本>"
python setup.py bdist_wheel --cpp_ext --cuda_ext
# 产物 12 扩展：amp_C、apex_C、fused_dense_cuda、fused_layer_norm_cuda、
# fused_rotary_positional_embedding、fused_weight_gradient_mlp_cuda、
# generic_scaled_masked_softmax_cuda、mlp_cuda、scaled_masked_softmax_cuda、
# scaled_softmax_cuda、scaled_upper_triang_masked_softmax_cuda、syncbn
```

## 测试与验证

```bash
pip install --no-index --find-links <wheels-dir> dist/apex-*.whl
CUDA_VISIBLE_DEVICES=0 python test_apex_mars.py   # 脚本随本仓存档
```

真卡全过：FusedLayerNorm 前向 fp16 1.8e-3 / 反向 fp16 3.3e-3 / 前向 fp32 7.2e-7；
FusedRMSNorm fp16 1.9e-3；FusedAdam vs torch.optim.Adam（20 步）4.8e-7；FusedSGD 0。

## 已知边界

1. **group_norm_cuda、fast_layer_norm（contrib）未纳入**：内核用 `red.release.gpu`/`ld.global.acquire`
   屏障内联汇编与 `"l"`（64 位）寄存器约束，htcc 不支持（`invalid input constraint 'l' in asm`）
   ——需工具链支持或内核级移植。
2. grouped_gemm_cuda、fused_swiglu_cuda 不在本仓库源码范围（上游较新快照才引入）。
3. syncbn 已编译，但 SyncBatchNorm 验证需多卡分布式环境，未覆盖。

## SDK 兼容

换 SDK 复核：GCC 版本约束、cu-bridge 对 apex 内核的 flag 翻译、重跑 test_apex_mars.py 全 6 项。

## 性能优化波次（2026-12-26 轮 #19 闭环）

- **mars/PERF.md 在位**：FusedAdam step **0.49x** AdamW（融合收益兑现）；FusedLayerNorm
  **1.72x** 慢于 torch 原生 LN（移植核非栈内最优 LN 路径——选型结论：优化器用
  FusedAdam、LN 走栈内 torch 路径）；两核亚毫秒非瓶颈面。
- 复现：`CUDA_VISIBLE_DEVICES=<gpu> python mars/benchmarks/mars_perf.py`。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
