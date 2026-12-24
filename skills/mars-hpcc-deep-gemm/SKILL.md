---
name: mars-hpcc-deep-gemm
description: 维护 deep-gemm-mars 仓库（DeepGEMM FP8/BF16 GEMM + MQA 打分算子库 → Mars HTHPCC，已发布 tag v0.5.0）：版本线 0.5.0=厂商参考包自有线（上游谱系 1.0.0→2.x 无 0.5.0，git log -S 全史核实）、移植基线=厂商集成对应的上游功能代际（2.6.x–2.9.x API 面）、纯 Python wheel（PyTorch tensor core 路径无 JIT 无 native）。触发词：deep-gemm-mars、DeepGEMM Mars、FP8 GEMM 移植、MQA logits、fp8_gemm_nt。
---

# mars-hpcc-deep-gemm —— deep-gemm-mars（在建）

> deepseek-ai/DeepGEMM（FP8/BF16 GEMM + MQA 打分算子库，MIT）→ Mars HTHPCC 源码移植。
> **状态：已发布**（mzyuan-metax/deep-gemm-mars，tag v0.5.0，12-20 核实）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/deep-gemm-mars（main + v0.5.0 版本分支，与 tag 同名） |
| Mars 版本标识 | `DeepGEMM0.5.0-hpcc3.10.2.6`；wheel 实测形态 `deep_gemm-0.5.0+deepgemm0.5.0.hpcc3.10.2.6-py3-none-any.whl`（大写归一小写、连字符归一点，pip install/show 实测一致） |
| 目标栈 | htcore（X201=htcore1000 / X203=htcore1500） |
| 工作树 | dsh-space `deepgemm-mars-work/deep-gemm-mars/` |

## 依赖关系

**执行层**：PyTorch（hcBLAS backing）tensor core 路径——**无 JIT 编译、无 native 扩展**
（纯 Python wheel，py3-none-any）。
**技能依赖**：`mars-hpcc-github`（发布规范）、`mars-hpcc-offline-build`（取证方法论）。

## 移植经验（版本线考据——重要教训）

1. **版本 0.5.0 = 厂商参考包的自有版本线**：上游仓库历史中**不存在 0.5.0**
   （上游谱系 1.0.0 → 2.x；经 `git log -S"0.5.0"` 全史核实）——移植版本线以厂商参照包为准，
   不可想当然按上游 tag 对齐。
2. **移植基线 = 厂商栈集成代码对应的上游功能代际**（2.6.x–2.9.x API 面）：
   `fp8_gemm_nt` recipe 接口、`fp8_m_grouped_gemm_nt_masked` 别名、mqa logits 家族、
   `tf32_hc_prenorm_gemm`、`transform_sf_into_required_layout`、mega_moe 家族名称
   + 厂商扩展面（backend 调度 kwarg、`workers_per_sm`、INT8/BF16 mqa logits 变体、
   INT8 paged sparse schedule）。

## 编译

纯 Python 构建（无设备编译链）。

## 测试与验证

- 真机 GEMM/MQA 打分验证（数据见工作树 AGENTS.md）。

## 发布状态

- ✅ 已发布：deep-gemm-mars tag v0.5.0（12-20 核实）；版本线 0.5.0（厂商参考包自有线）已落地。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
