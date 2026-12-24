---
name: mars-hpcc-flash-linear-attention
description: 维护 flash-linear-attention-mars 仓库（fla 0.5.0 → Mars HTHPCC，纯 Python+Triton）：372 个 .py 与厂商 wheel 逐文件对齐、native 扩展 fla_hpcc 仅 4 函数无源码（Triton 回退 is_hpcc_kernel_capable 门控）、GDN chunk 管线性能面。触发词：flash-linear-attention-mars 维护、fla Mars、线性注意力移植、fla_hpcc native 扩展。
---

# mars-hpcc-flash-linear-attention —— flash-linear-attention-mars 仓库维护

> 维护 `mzyuan-metax/flash-linear-attention-mars`（tag v0.5.0）——fla-org/flash-linear-attention
> 0.5.0（基线 tag v0.5.0，commit 3a9ce1c，MIT）→ Mars X201 / HTHPCC。
> **纯 Python + Triton 包（hcTriton JIT），无 CUDA C++/native extension**。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-linear-attention-mars（tag v0.5.0，12-19 已发布） |
| 上游 | fla-org/flash-linear-attention tag v0.5.0（commit 3a9ce1c，MIT） |
| wheel | `flash_linear_attention-0.5.0+mars<SDK版本>torch<torch版本>-cp312-...whl` |
| 工作树 | dsh-space `fla-mars-work/flash-linear-attention-mars/`（AGENTS.md 为权威详情） |

## 依赖关系

**运行依赖**：Mars 版 torch（2.13.0+mars，hcPyTorch）、hcTriton（3.6.0+mars）、Python 3.12；
transformers（模型层 import 链需要；op 级验证不依赖）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-kda` | 下游消费方（vendored 本包 fused_recurrent_kda 内核） |
| `mars-hpcc-dev-frameworks` | hcTriton 后端知识 |

## 移植经验（厂商 wheel 勘察 → 路线决策）

1. **目标面 = 全库**：厂商 wheel 378 条目 = 完整 fla 包（372 个 .py：layers/models/modules/ops
   全量，与上游 v0.5.0 文件清单一致）+ 1 个 native 扩展 + dist-info——**不是子集裁剪**。
2. **Python/Triton 面逐文件对齐**：372 个 .py 与厂商 wheel 全量一致 + 厂商新增文件。
3. **native 扩展 fla_hpcc（45.8MB .so）勘察结论**：仅 4 个导出函数，全属 GDN chunk 管线
   性能加速（chunk_fwd_o / chunk_gated_delta_rule_fwd_h / _bwd_dhu / _fwd_kkt_solve；
   模板内核 HpccChunkForwardOI 等，pybind11 绑定）；**无源码随附**（wheel 内无 csrc、
   .so 无调试信息）。
4. **native 调用面与回退**：Python 侧仅 3 个文件 import fla_hpcc（chunk_delta_h/chunk_o/
   chunk_fwd），每处都有完整 Triton 回退分支——`is_hpcc_kernel_capable()` 门控
   （enable_hpcc_kernel 默认开，但仅 bf16 + chunk_size=64 + K∈{128,256}（bwd_dhu 另需
   h0/dht 为 None）才走 native；其余一切 shape/dtype 走 Triton）。
   **本树不含 native 扩展 = 全 Triton 路径，功能等价、GDN 性能面降级**。

## 编译

纯 Python 构建（无 cu-bridge、无 GPU 要求）；wheel 版本戳 `+mars<SDK>torch<torch>`。

## 测试与验证

- 验证环境：Mars X201（htcore1000，64-lane warp，64KB smem）真卡 ×2，SDK 3.10.2.6，
  torch 2.13.0+mars，hcTriton 3.6.0+mars，Python 3.12（conda base）——真卡功能验证全部通过。
- 判据：op 级 vs torch 参考；模型层（transformers 5.22.2）import 链验证。

## SDK 兼容

纯 Python+Triton 随 hcTriton 走；换 SDK 重跑 op 级真卡验证。GDN chunk 管线的 native
加速面（fla_hpcc）源码不可得——如后续 SDK 提供源码可补齐（Triton 回退已保功能）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
