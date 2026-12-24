---
name: mars-hpcc-sageattention
description: 维护 sageattention-mars 仓库（SageAttention 2.0.1 量化注意力 → Mars HTHPCC）：Triton 量化器（hcTriton）+ htcore 原生重写内核（hctlass cute）、上游 SM80 手写 PTX MMA 内核架构性不兼容、INT8 量化走 FP16-MMA+FP32 累加精确整数收缩路线（零新硬件依赖）、厂商 wheel 仅作目标形态参照。触发词：sageattention-mars 维护、SageAttention Mars、量化注意力移植、QK INT8 PV FP8、sageattn 绑定。
---

# mars-hpcc-sageattention —— sageattention-mars 仓库维护

> 维护 `mzyuan-metax/sageattention-mars`（tag/Release v2.0.1）——SageAttention
> （量化注意力：QK INT8 量化 + PV FP8/FP16；thu-ml/SageAttention v2.0.1，fa1d103，
> Apache-2.0）→ Mars HTHPCC。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/sageattention-mars（tag v2.0.1） |
| Mars 版本标识 | `sageattention2.0.1-hpcc3.10.2.6`（`SAGEATTN_LOCAL_VERSION` 可覆盖） |
| 目标栈 | htcore1000（64-lane warp、16x16x16 原生 MMA、64KB smem/block）/ htcore1500；SDK 3.10.2.6 + torch 2.13.0+mars + Python 3.12 |
| 工作树 | dsh-space `sage-mars-work/sageattention-mars/` |

## 依赖关系

**运行依赖**：Mars 版 torch；hcTriton（量化器）；hctlass（cute 内核底座）。
**移植参照**：厂商预编 wheel `sageattention-2.0.1+mars3.10.2.6torch2.13`
——仅作**目标形态参照**，非直接使用物。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-attention` | cute 底座范式来源（FA2 2.6.3 类底座） |
| `mars-hpcc-dev-frameworks` | hcTriton 知识 |
| `mars-hpcc-offline-build` | 厂商 wheel 取证四件套方法论 |

## 移植经验（路线决策与证据）

**决策：Triton 量化器（hcTriton）+ htcore 原生重写内核（hctlass cute）。**

1. **厂商参照 wheel 解包分析**：Python 5 模块（675 行）量化全走 Triton
   （per_block_int8、FP8 e4m3 量化器）；原生扩展仅 4 绑定（int8-QK/fp16-PV、
   int8-QK/fp8-PV、fp8-QK/bf16-PV、构建标志）。原生 `.so` 符号面：
   `Flash_fwd_sage_params` + `run_mha_fwd` + `Flash_fwd_kernel_traits<...Arch1000/1500>`
   + hctlass cute 模板——厂商基于 FA2.6.3-mars 类 cute 底座 + hctlass 的重写。
2. **上游 kernel 范式勘察**：`csrc/qattn/` 为手写 PTX MMA 内核（SM80 32-lane、
   16x16x32 int8 MMA / 16x16x16 fp16 MMA、cp.async、swizzled smem）——与 X201
   执行模型**架构性不兼容**（同 flash-moba / block-sparse-attn / flash-attn-3 先例）。
3. **量化路径硬件门控实测（关键洞察）**：INT8 16x16x16 MMA 内建可用但**非必要**——
   **FP16 MMA + FP32 累加对 INT8/e4m3 源给出逐位等价的精确整数收缩**
   （源值在 FP16 中精确可表、FP32 累加无舍入）→ 采用 FP16-MMA 路线
   （复用已验证的 htcore cute 范式，零新硬件依赖）。
4. **Python 接口面与厂商参照逐模块一致**：`sageattn` / `sageattn_varlen` /
   `sageattn_fp8` / `sage_attn_cuda` 四绑定 / `is_htcore1600_built`。

## 编译

cu-bridge 链 + hctlass cute 内核编译；口径见工作树 AGENTS.md（构建节）。

## 测试与验证

- 双轨：vs torch 参考注意力（精度判据）+ vs 厂商 wheel oracle（行为对照）；
- 量化路径（INT8-QK / FP8-PV）逐模块验证；`is_htcore1600_built` 门控行为核验。

## 更新说明

- v2.0.1（12-20 发布）：htcore 原生重写路线落地；FP16-MMA 精确整数收缩路线实证。

## SDK 兼容

htcore 世代绑定（Arch1000/1500 kernel traits；htcore1600 走 `is_htcore1600_built`
标志门控）；换 SDK 复核 cute atom 面与 hctlass 模板，重跑双轨验证。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
