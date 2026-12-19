---
name: mars-hpcc-qwen-sparse-attn
description: 维护 qwen-sparse-attn-mars 仓库（Qwen4 QSA 稀疏分页 GQA 注意力 → Mars HTHPCC，纯 Python+hcTriton）：路线 A=移植 vLLM-mars Qwen4Exp Triton 参考 kernel、厂商 wheel 为 API 契约与行为 oracle、split-K 稀疏 GQA + packed 选择缓冲语义。触发词：qwen-sparse-attn-mars 维护、QSA 移植、qsa_sparse_paged_attention、Qwen4 稀疏注意力。
---

# mars-hpcc-qwen-sparse-attn —— qwen-sparse-attn-mars 仓库维护

> 维护 `mzyuan-metax/qwen-sparse-attn-mars`（tag v1.0.1）——QSA（稀疏分页 GQA 注意力）
> 在 Mars X201 / HTHPCC 的源码移植树。**纯 Python + Triton（hcTriton），无 native
> extension、无 cu-bridge 编译**，wheel 为 `py3-none-any`（~8KB）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/qwen-sparse-attn-mars（tag v1.0.1，12-19 已发布） |
| API 契约 | 与厂商 wheel `qwen_sparse_attn-1.0.1+mars<SDK>torch<torch>` 一致 |
| 工作树 | dsh-space `qwen-sparse-attn-mars-work/`（AGENTS.md 为权威详情） |

## 依赖关系

**运行依赖**：Mars 版 torch（2.13.0+mars）、hcTriton（3.6.0+mars）、Python 3.12。
**来源关系**：实现移植自 **vLLM-mars Qwen4Exp Triton 参考 kernel**
（`vllm_mars/models/qwen4_exp/mars/ops/qsa.py`，Apache-2.0）；厂商 wheel 自述其数据流
"matching the dataflow of the Triton qsa_sparse_paged_attention reference kernel"。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-vllm` | 参考 kernel 来源（vLLM-mars 树内 Qwen4Exp QSA） |
| `mars-hpcc-flash-mla` | 同族稀疏注意力背景（厂商实现 Adapted from FlashMLA） |

## 移植经验（路线决策）

**API 契约**（厂商 wheel 一致）：`qsa_sparse_paged_attention(q, k_cache, v_cache,
logical_indices, block_table, token_to_req, use_prefill_config, out=None,
compress_ratio=None, selection_count_hint=None)`——BF16，packed 选择缓冲（末列=行有效项数）。

| 路线 | 结论 | 依据 |
|---|---|---|
| **A. hcTriton 移植 Triton 参考 kernel** | **采用** | 参考 kernel 已在 vLLM-mars 树内且带 HPCC 调优（N tile≤16、M tile≥16、num_stages=1）；远端 bench 日志示 QWEN4_EXP_QSA_TRITON 后端已在 X201 跑过 Qwen4 基准；flash-prefill/flash-kda 先例已证纯 Python+Triton 路线可行 |
| B. FlashMLA 系 C++/hctlass 扩展适配 | 否决 | 厂商实现为私有树（.so 内嵌源文件名 qsa_paged_hdim256_m16n16_bf16_*_htcore*.cu + run_qsa_fwd.cpp），**源码不可得**；从零写 CuTe 稀疏分页 GQA kernel = 全部工作量所在，高风险长周期 |

**移植范围**（保留）：split-K 稀疏 GQA kernel + merge kernel 完整数据流、packed 选择缓冲
语义（末列计数=tile 循环上界）、HPCC 配置表与调优约束、int64 物理页地址防溢出、
无效项掩码（logical_token≥0 且 logical_page<PAGE_TABLE_WIDTH 且物理页在界内）。
**刻意裁剪**：BF16 only（厂商契约 "only support bf16 q/k/v for now"；FP8-e4m3 缓存不支持）等。

## 编译

纯 Python 构建（无 GPU/cu-bridge 要求）；setuptools 打 py3-none-any wheel。

## 测试与验证

- 验证环境：Mars X201（htcore1000）真卡，SDK 3.10.2.6，torch 2.13.0+mars，
  hcTriton 3.6.0+mars，Python 3.12——真卡验证全部通过。
- 判据：**vs FP32 PyTorch 参考语义 + vs 厂商 wheel oracle** 双对照。
- 上游核查：GitHub 无公开 qsa_sparse_paged_attention 参考实现——Triton 参考以
  vLLM-mars 树内版本为准。

## SDK 兼容

纯 Python+Triton 随 hcTriton 走；换 SDK 重跑双对照验证。关联 vLLM-mars qsa_indexer
工作（Goal-2 系）——Qwen4 模型线演进时同步评估。