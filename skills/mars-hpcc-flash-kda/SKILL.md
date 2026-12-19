---
name: mars-hpcc-flash-kda
description: 维护 flash-kda-mars 仓库（MoonshotAI FlashKDA 0.0.1 → Mars HTHPCC，纯 Python+Triton）：SM90 CUDA 内核轨死路定论、fla fused_recurrent_kda 内核路线（chunk_kda 编译失败实证）、上游 API 契约与 torch_ref 判据、厂商 wheel 噪声级一致验证。触发词：flash-kda-mars 维护、FlashKDA Mars、KDA 算子、fused_recurrent_kda。
---

# mars-hpcc-flash-kda —— flash-kda-mars 仓库维护

> 维护 `mzyuan-metax/flash-kda-mars`（tag v0.0.1）——MoonshotAI/FlashKDA 0.0.1
> （基线 b8a96a6）在 Mars HTHPCC 的移植树。**纯 Python + Triton 包，无 CUDA C++/native
> extension**，wheel 为 `py3-none-any`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-kda-mars（tag v0.0.1，12-19 已发布） |
| 上游 | MoonshotAI/FlashKDA@b8a96a6（v0.0.1，与厂商版本线一致） |
| wheel | `flash_kda-0.0.1+mars<SDK版本>torch<torch版本>-py3-none-any.whl`（12 文件） |
| 工作树 | dsh-space `flash-kda-mars-work/flash-kda-mars/`（wheel 在 flash-kda-wheels/） |

## 依赖关系

**运行依赖**：Mars 版 torch（2.13.0+mars）、hcTriton（3.6.0+mars）、Python 3.12。
**内核来源**：flash-linear-attention 0.5.0 的 `fused_recurrent_kda` Triton kernel
（MIT，vendored 于 `flash_kda/_vendor/`：op/softplus 最小依赖 + compat.py 内联 shim）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-linear-attention` | vendored 内核来源（fla 0.5.0） |
| `mars-hpcc-offline-build` | 离线真卡机 runbook |

## 移植经验（路线决策——三步定论）

1. **上游 SM90 源码经 cu-bridge = 死路（实证）**：上游 csrc 为 SM90-only CUTLASS/cute
   （TMA+GMMA+warp 特化，仅 90a/100a/103a/120a）；htcc 设备端 asm 仅 `r` 约束
   （f/d/h/l 全 invalid），mma.sync/wgmma/ldmatrix 报 invalid instruction，
   cp.async.bulk.tensor/mbarrier 报 unexpected token；SDK cute 的 SM 硬件路径全是
   CUTE_RUNTIME_ASSERT 桩（强制 CUTE_ARCH_* 宏无效）。X201 无 TMA 引擎、无 WGMMA。
2. **fla chunk_kda Triton 路径也不可行**：核心 kernel 在全部 12 个 autotune 配置下
   触发 `custom op 'hpcc.shfl.sync' is unknown`（MLIR→LLIR 翻译层未注册；触发面=
   bf16/fp32 tile 乘积 feeding tl.trans/tl.dot 的布局转换，与 dtype/配置/加载方式无关）；
   hcTriton 无源码级稳定绕法（fp32 提升/积后置 trans/去掩码/arange 加载/配置裁剪均试过）。
3. **选定：fla `fused_recurrent_kda`**（token 级递归单 kernel，fp32 状态）——结构更简单，
   X201 直接编译通过，与厂商原生 wheel 输出 **bf16 噪声级一致**；数学语义与上游 chunked
   实现完全等价（同一 KDA delta-rule 前向）。
4. **契约与判据**：采用上游 **API 契约**（fwd/get_workspace_size 语义与参数面）与
   **测试判据**（tests/torch_ref.py 算法参考）。

## 编译

无需 GPU、无需 cu-bridge，任何有 setuptools 的机器可构建（纯 Python+Triton）。

## 测试与验证

- 验证环境：Mars X201（htcore1000，64-lane warp）真卡，SDK 3.10.2.6，
  torch 2.13.0+mars，hcTriton 3.6.0+mars，Python 3.12——真卡功能验证全部通过。
- 判据：上游 torch_ref.py 算法参考 + 厂商 wheel 输出对照（bf16 噪声级一致）。

## 更新说明与已知限制

- v0.0.1（12-19 发布）；仅前向语义（fwd + get_workspace_size，与上游一致）。
- 若后续立项 htcore 原生重写：wmma 16x16x16 atom 与 KDA mma_m16n16 数学结构对齐
  （探测产物在 flash-kda-mars-work/probes/）；上游 tests/torch_ref.py + test_fwd.py 判据可复用。

## SDK 兼容

纯 Python+Triton 层随 hcTriton 版本走；换 SDK 重验 hcTriton 编译（fused_recurrent 路径）
+ torch_ref 对拍。