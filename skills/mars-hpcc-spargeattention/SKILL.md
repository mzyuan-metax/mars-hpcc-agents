---
name: mars-hpcc-spargeattention
description: 维护 spargeattention-mars 仓库（SpargeAttention 2.0.1 块稀疏量化注意力 → Mars HTHPCC）：hcTriton 融合量化器（厂商代码逐行保留）+ htcore 原生重写内核、均值池化/余弦相似度/top-cdf 块选择管线、厂商 .so 仅 Arch1000 符号、NHD-only 断言与 head_dim padding 契约。触发词：spargeattention-mars 维护、SpargeAttn Mars、块稀疏量化注意力、spargeattn_qk_int8_pv_fp16、top-cdf 块选择。
---

# mars-hpcc-spargeattention —— spargeattention-mars 仓库维护

> 维护 `mzyuan-metax/spargeattn-mars`（tag/Release v2.0.1）——SpargeAttention
> （块稀疏量化注意力：均值池化/余弦相似度/top-cdf 块选择 + INT8-QK + FP16-PV；
> thu-ml/SpargeAttn，Apache-2.0）→ Mars HTHPCC。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/spargeattn-mars（tag v2.0.1） |
| Mars 版本标识 | `spargeattention2.0.1-hpcc3.10.2.6`（`SPARGE_LOCAL_VERSION` 可覆盖；setuptools local 段 `-`→`.` 规范化，wheel 文件名实测可解析） |
| 目标栈 | htcore1000（64-lane warp、16x16x16 原生 MMA、64KB smem/block）；SDK 3.10.2.6 + torch 2.13.0+mars + Python 3.12 |
| 工作树 | dsh-space `sparge-mars-work/spargeattention-mars/` |

## 依赖关系

**运行依赖**：Mars 版 torch；hcTriton（融合量化器）；hctlass（cute 内核底座）。
**移植参照**：厂商预编 wheel `spargeattention-2.0.1+mars3.10.2.6torch2.13`
——仅作目标形态参照。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-sageattention` | 同族范式（量化注意力 htcore 重写路线，取证方法论同源） |
| `mars-hpcc-flash-attention` | cute 底座范式来源 |
| `mars-hpcc-offline-build` | 厂商 wheel 取证四件套 |

## 移植经验（路线决策与证据）

**决策：Triton 量化器（hcTriton，厂商代码逐行保留）+ htcore 原生重写内核。**

1. **厂商参照 wheel 取证四件套**（解包读契约 / nm -D 符号形态 / 隔离 venv oracle
   同输入对比 / 边缘语义探针）：
   - Python 5 模块（~21.7KB）：`spargeattn` 接口（**NHD-only 断言 + head_dim
     padding 逻辑**）、`spargeattn_qk_int8_pv_fp16`（quantize → block-map → 单绑定）、
     融合 Triton 量化器（`triton_bmm_pool_sim_simmean_fuse_quant`：块均值池化 +
     行 L2 归一 + 余弦 Gram 相似度 + sm_scale 烘焙 + per-block int8 量化一体）、
     块选择（pooled-score softmax → top-(topk·nk) ∪ 低相似块 ∪ causal ∪ sink）、logger；
   - 原生 `.so`（1.77MB）：单 pybind `qk_int8_sv_f16_accum_f32_attn`；
     `Flash_fwd_sparge_params` + `run_sparge` + `Flash_fwd_kernel_traits<...>`
     ——厂商基于 flash-attention-mars 类 cute 底座 + hctlass 的重写（与 sageattention
     厂商 wheel 同族范式）；**仅 Arch1000 符号**（无 1500/1600 变体）。
2. **上游 kernel 范式勘察**：`csrc/qattn/` 手写 PTX MMA 内核——与 X201 执行模型
   架构性不兼容（同族先例结论）。
3. **Triton 量化器逐行保留厂商实现**（hcTriton 可编译）；原生内核 htcore 重写。

## 编译

cu-bridge 链 + hctlass cute 内核编译；口径见工作树 AGENTS.md（构建节）。

## 测试与验证

- 双轨：vs torch 参考（dense 对拍）+ vs 厂商 wheel oracle；
- 块选择管线语义（top-cdf / sink / causal / 低相似块并集）边缘探针；
- NHD-only 断言与 head_dim padding 行为对照厂商契约。

## 更新说明

- v2.0.1（12-20 发布）：量化器逐行保留 + 内核原生重写路线落地。

## SDK 兼容

厂商参照仅 Arch1000 符号——htcore1500/1600 行为为自有实现口径；换 SDK 复核
cute atom 面与 hctlass 模板，重跑双轨验证。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
