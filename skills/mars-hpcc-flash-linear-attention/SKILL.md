---
name: mars-hpcc-flash-linear-attention
description: 维护 flash-linear-attention-mars 仓库（fla 0.5.0 → Mars HTHPCC，纯 Python+Triton）：372 个 .py 与厂商 wheel 逐文件对齐、native 扩展 fla_hpcc 仅 4 函数无源码（Triton 回退 is_hpcc_kernel_capable 门控）、GDN chunk 管线性能面；功能测试闭环（算子 29/32、API 253/255、STATIC_WARPS 转支持、hcTriton 缺口清单）。触发词：flash-linear-attention-mars 维护、fla Mars、线性注意力移植、fla_hpcc native 扩展、STATIC_WARPS、shfl.sync。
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

## 功能测试闭环（2026-12-24 轮结论）

三套件一键复现：`bash mars/tests/run_all.sh`（真机 GPU1+flock 纪律；脚本自动
export HPCC_PATH 先于 import torch）。上游 pytest 子集矩阵（14 文件，逐文件
超时隔离）：`TEST_FILES=... bash mars/tests/run_upstream.sh`；矩阵结果入
`mars/reports/ops-coverage.md` 补充轨道小节（项目文档承载数据，技能只载结论）。

| 套件 | 结果 | 说明 |
|---|---|---|
| test_ops_numeric | 111 PASS / 0 FAIL / 1 EXPECTED_FAIL / 6 GAP / 5 SKIP | 32 算子族 + 通用原语数值对拍（float64 err_ratio 度量，分 dtype 阈值）；EXPECTED_FAIL=KDA chunk 反向（常驻用例） |
| test_api_contract | 37 PASS / 0 FAIL / 2 GAP | 255 符号 API 契约全过 + GDN 模型 E2E；GAP=RWKV6/7 层（LAPACK） |
| test_gating_fallback | 10 PASS / 0 FAIL | 门控决策表全对；native 触发 shape 上 Triton 回退与 enable_hpcc_kernel=False 逐位一致 |

**上游 pytest 矩阵（补充轨道，14 文件子集）**：371 通过 / 40 失败 / 15 跳过；
7 文件全过。失败主体 = **fp16 chunk 路径数值缺口（待深挖，跨 6 族）**+ KDA 已知
缺口复确认 + linear_attn fp32 split-resume 1 例 + gated_delta 退出段错误 1 例
（用例全过）。矩阵结果与定性入 `mars/reports/ops-coverage.md` 补充轨道小节。

**覆盖率结论**：算子 29/32 族 = 90.6%（`mars/reports/ops-coverage.md`）；
API 253/255 符号 = 99.2%（`mars/reports/api-coverage.md`）。
四态 + 转支持机制见 `mars-hpcc-github` §5A；逐项明细在 `mars/docs/`。

### 新坑清单（本轮取证，均为真卡实证）

1. **STATIC_WARPS 常量残留（转支持 ⬆️）**：`modules/fused_kl_div.py` /
   `fused_linear_cross_entropy.py` 硬编码 `STATIC_WARPS = 32`——64-lane warp 下
   2048 线程 > 1024 上限，launch 报 `invalid configuration argument`。与 32-warp
   autotune 裁剪同族，但是**常量而非 autotune 列表**，批量扫描遗漏。改 16 后
   前向+反向通过。**教训：32-warp 排查须同时扫 autotune 配置列表与 STATIC_WARPS
   类常量（grep `STATIC_WARPS\|num_warps.*32`）**。
2. **`hpcc.shfl.sync` 未注册缺口新命中面**：`chunk_dplr_delta_rule`（fp32/fp16）
   与 `chunk_rwkv7`（fp32/bf16）——此前仅 flash-kda-mars 的 KDA chunk intra 有
   先例。**触发面是特定布局转换（tile 乘积 feeding tl.trans/tl.dot），非 chunk
   家族普遍问题**：GDN chunk 全系 kernel（kkt_solve/fwd_h/fwd_o/dv_local/dhu/
   dqkwg/prepare_wy/recompute_w_u）全部编译通过。两族 recurrent 路径不受影响。
   （已按 §0.11 跨项目 ≥2 命中晋升平台级候选，目标 `mars-hpcc-dev-cpp`/
   gpu-specs 编译器缺口节。）
3. **`chunk_log_linear_attn` PassManager 缺口**：hcTriton
   `TritonGPUReduceDataDuplication` pass 失败（PassManager::run failed，
   fp32/fp16 均命中）；包内 naive 参考可用。
4. **外部 flash-attn 依赖面**：`parallel_moba`（调用契约不匹配，ValueError
   expected 4）与 `deltaformer_attn`（环境未安装，ImportError）——两族 Triton
   路径受阻于外部依赖，非本树 kernel 问题；需匹配版 flash-attn 环境解锁。
5. **`mean_pooling` 上游包装缺陷**：`MeanPoolingFunction.apply` 参数计数不匹配
   （ValueError expected 4 got 3）；池化需求用 torch 原语。
6. **公共 API kwargs 不转发**：`chunk_gated_delta_rule` 等公共入口的 `**kwargs`
   吞掉 `chunk_size`/`enable_hpcc_kernel`，门控内部调用恒见默认值。本树无 native
   扩展，功能无影响；门控行为测试须直调内部函数。
7. **RWKV6/RWKV7 层初始化缺 LAPACK**：平台 torch 构建无 LAPACK（`torch.geqrf`
   不可用）→ 层实例化（正交初始化路径）失败；算子层 fused_recurrent/chunk
   不受影响。
8. **KDA g 形状契约**：g 为逐维 `[B,T,HV,K]`（naive 参考与 chunk 断言一致）；
   fused_recurrent 对 `[B,T,HV]` 的宽容路径不保证语义——测试统一用 `[B,T,HV,K]`。
9. **fp16 chunk 路径数值缺口（上游矩阵新发现，待深挖）**：simple_gla/gla/
   linear_attn/retention/rwkv6/gsa 的 fp16 chunk（含 varlen）前向和/或反向
   超容差或 NaN（bwd dq/dk NaN、err ratio 2-8.5%、个别 fwd o NaN/4.5-7.2%），
   **fp32/bf16 同形状全过** → fp16 特有（范围/精度，65504 上限疑点）；D100（非
   2 幂 head dim）varlen fp16 为高发面。聚焦套件的 fp16 结论仅覆盖已测范围
   （fwd/跨实现），不含 chunk bwd 全形状——做 fp16 相关结论时注意口径。

既有绕法（12-19 批次，持续有效）：bf16 tile 归约 lowering 缺口 → fp32 提升
（dqkwg）；private memory 4KB/线程上限 → autotune 配置空间整体裁入安全区
（activations/layernorm；hcTriton 对 launch 期 private memory 错误不逐配置捕获，
任一配置溢出即整个 autotune 失败）；FLALayer 补 `get_max_length()`（transformers
5.x ABC）；`fi_chunk_gated_delta_rule` 返回契约 bug 修复。

## SDK 兼容

纯 Python+Triton 随 hcTriton 走；换 SDK 重跑 op 级真卡验证。GDN chunk 管线的 native
加速面（fla_hpcc）源码不可得——如后续 SDK 提供源码可补齐（Triton 回退已保功能）。

## 待验证 / 已知缺口

- [x] bf16 tile 归约 fp32 提升绕法（dqkwg）：真卡验证有效（梯度 vs fp32 参考
  err_ratio ≤ 5.1e-3）——已闭环，结论入上方「既有绕法」。
- [x] STATIC_WARPS=32→16 转支持（fused_kl_div / fused_linear_cross_entropy）：
  真卡前向+反向通过（api 契约套件 37/0）——已闭环（转支持记录入
  `mars/docs/PORT-HISTORY.md`）。
- [ ] `hpcc.shfl.sync` 触发边界未系统测绘：本轮实证命中 chunk_dplr/chunk_rwkv7、
  GDN chunk 全系不命中；哪些布局转换模式必触发/必不触发待专项 probe（验证条件：
  构造最小 Triton kernel 矩阵；涉及版本：hcTriton 当前 SDK 线）。平台级候选已记
  `mars-hpcc-dev-cpp`「待验证 / 已知缺口」。
- [ ] 厂商 native GDN 加速面（fla_hpcc）与 Triton 路径的峰值性能差距未量化
  （无源码、无法同机对照 native；数值等价已证）。如后续 SDK 提供源码再测。
- [ ] `FLA_USE_CUDA_GRAPH`（CUDA graph 路径）在 Mars GPU 未验证（默认关闭；
  torch.compile/inductor 缺口先例见 flash-prefill/flash-kda）。
- [ ] **fp16 chunk 路径数值缺口**（上游矩阵新发现）：6 族 fp16 chunk 前向/反向
  超容差或 NaN（fp32/bf16 全过）；深挖方向 = fp16 中间量范围/kernel 配置/D100
  padding 路径；深挖后按 §5A 转支持机制回写 ops-coverage.md（验证条件：fp16 全
  形状 vs naive fp32 参考 err_ratio 达阈值）。
- [ ] linear_attn fp32 normalize split-resume 不一致 1 例（两段 split + state 续跑
  vs 整段跑）；深挖 = split-resume 状态传递路径。
- [ ] test_gated_delta 62 用例全过后退出阶段 segfault（teardown；torch 升级后新
  现象，12-19 批次无）；观察项——复现则查 hcTriton/torch 上下文清理。