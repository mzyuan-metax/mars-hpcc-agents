---
name: mars-hpcc-flash-attn-4
description: 维护 flash-attn-4-mars 仓库（FlashAttention-4 公共 API 的 Mars GPU 独立 kernel 实现，版本线 0.1.0/0.2.0）：内置 codegen（CuTeDSL 风格 DSL → C++ → htcc）+ SDK hctlass/cute（htcore 16×16×16 MMA）、不路由 FA2 不调厂商库、P→A 寄存器重解释 + 128-bit KV 装载 + 两级 KV 环执行模型、真卡 47/47 PASS、21.16 TFLOPS（FA2 级上限）；交付谱系起于 mars-hctlass-dsl fa4/ 子包；上游 FA4 CuTeDSL 在 Mars 无可运行形态（独立实现立项依据）。触发词：flash-attn-4-mars 维护、FA4 Mars、flash_attn_4_mars、FA4 kernel Mars、fa4 codegen、FA4 谱系、mars-hctlass-dsl。
---

# mars-hpcc-flash-attn-4 —— flash-attn-4-mars 仓库维护

> 维护 `mzyuan-metax/flash-attn-4-mars`（tag v0.1.0 / v0.2.0）——`flash_attn_4_mars`：
> FlashAttention-4 公共 API 在 Mars GPU 上的**独立 kernel 实现**。真实 kernel，经内置
> codegen（CuTeDSL 风格 DSL → C++ → `htcc`）编译；使用 SDK `hctlass`/`cute`（htcore
> 16×16×16 MMA）。**不路由到 flash_attn/FA2，不调用厂商注意力库。**

## 项目背景与交付谱系（避免混淆）

- **上游 FA4（CuTeDSL）在 Mars 无可运行形态——独立 kernel 实现的立项依据**：上游
  `flash_attn/cute/` 为按架构重写的全栈（SM80 cp.async+mma.sync / SM90 wgmma+TMA+
  warp-specialization / SM100+ tcgen05），依赖 NVIDIA 专有机制；Mars GPU 上报 capability
  10.0（cu-bridge 呈现值、**非 NVIDIA 语义**），底层 ISA 是 htcore（64-lane warp /
  16×16×16 MMA / 无 TMA/wgmma/tcgen05）。证据：`mars/reports/FA4_STANDALONE_AND_RUST_ANALYSIS.md` §1
  + `CROSS_IMPL_ATTENTION_BENCH_MARS.md` §6（FA4=N/A 定界）。
- **交付谱系**：首发 = `mars-hctlass-dsl` 仓 `fa4/` 子包（`flash_attn_4_mars`，FA4 公共 API
  经 DSL codegen → hctlass/cute → htcc，47/47 PASS，初期版 7.79 TFLOPS）→ 后演化为独立仓
  flash-attn-4-mars v0.1.0/v0.2.0（smem swizzle + LDS 软件预取 + D=128 BN=32/2-stage，
  21.16 TFLOPS，tag/Release 各就位）。当前仓 = 独立仓形态；mars-hctlass-dsl fa4/ 原型作
  API 基线（20 形状网格均值 7.8 vs 本仓 17.0，**2.17×**，`FA4_FAMILY_COMPARISON.md`）。
- **宿主语言定界（适用本线）**：Rust host FFI vs Python ctypes 调同一 C API 141.9 vs
  140.8 TFLOPS（~0.8% 噪声内）→ **宿主语言不提升 kernel 性能**；证据与口径见
  mars-hpcc-flash-attn-3「宿主语言定界」条（`RUST_HOST_EVIDENCE.md` 两仓在案）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-attn-4-mars |
| 版本线 | 0.1.0（首发）/ 0.2.0（当前）；tag v0.1.0、v0.2.0（各 1 Release） |
| Mars 版本标识 | `flash-attn-40.1.0-hpcc3.10.2.6`（版本标识由 tag/Release 承载；README 不含 SDK 版本） |
| 形态 | 纯 Python 包 + 运行时 `htcc` 编译（无预编译扩展）；py3-none-any wheel |
| 依赖 | torch（Mars 构建，2.13）；HTHPCC SDK（htcc + cute/hctlass 头 + 运行时库） |
| 工作树 | dsh-space `flash-attn-4-mars/` |

## 依赖关系

**架构**（flash_attn_4_mars/）：interface.py（公共 API flash_attn_func/varlen/qkvpacked +
门禁 + window 解析）、fa4_codegen.py（C++ emitter：tiled MMA、P→A 寄存器重解释、KV 环、
masking）、fa4_kernel.py（spec/编译缓存/launch handle，ctypes）、combine.py
（flash_attn_combine 纯 torch 上游语义）、scheduler.py（文档化 stub）、_dsl/（vendored：
backend trait / DType / htcc 编译+launch runtime）。
**执行模型**（FA2 级；Mars 无 wgmma/TMA/mbarrier/cluster/cp.async）：P→A 寄存器重解释
（QK 的 C-fragment 直接作 PV 的 A-fragment，无 P smem 往返）、Q fragment 寄存器常驻、
128-bit KV 装载（`__builtin_htc_ldg_b128`，行守卫）+ V 转置存 smem [D,N]、D≤64 两级 KV 环
+ 寄存器预取（D=128 自动降 1 级 smem 预算）、causal 块跳过、64-lane quad 行统计归约
（xor 48/32/16）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-attn-3` / `mars-hpcc-flash-attention` | FA3/FA2 Mars 栈（性能参照与生态位关系） |
| `mars-hpcc-gpu-specs` | Mars GPU 规格与 MMA 能力矩阵 |
| `mars-hpcc-dev-cpp` | htcc/hctlass/cute 编程口径 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（bring-up 实证坑）

1. **Q 装载必须按 M-tile 偏移**：`fa4_gmem_load(q_base + m_row0*q_rs, ...)`——缺
   `m_row0*q_rs` 时每个 M-tile 重复计算 tile 0（row 0–63 对、row 64+ 全错）。诊断：
   按行对比 o[0,row] vs 参考，查「o64 是否等于 ref0」。
2. **stages=1 分支掩码变量**：单级分支须用 `win_off`（causal `gc > gr + win_off`；
   local `gr + win_off ± win_*`）——曾用未声明 `off` 致编译错/掩码错。
3. **`__builtin_htc_byte_perm` 本工具链不可靠**：确定性输入下输出与字节选择语义不符
   → 禁止使用；V 转置用标量 16-bit smem 存储（bank conflict 为优化目标）。
4. **softcap 双重 scale 陷阱**：FA4 语义 = 先 `x = raw·scale`，再 `s' = cap·tanh(x/cap)`
   （自然空间）；log2 空间换算只乘 log2(e)。
5. **`__builtin_htc_ldg_b128` 首参为 void\*（非 const）**：const 源指针需去 const。
6. **Mars torch 的 einsum 会重排输出轴**：`einsum("nsbh,nsbhd->bshd", ...)` 返回错序
   → combine 改显式广播求和 `(wn.unsqueeze(-1)*op).sum(0)`。
7. **测试参考布局**：varlen 参考传 `q[lo:lo+L][None]`（[1,L,H,D]）；LSE 参考 lb[0] 为 [H,L]。
8. **GPU 纪律**：测试前 ht-smi 确认空闲卡；毕确认无残留进程；不抢卡、不 pkill -f。

## 编译

```bash
python -m pip wheel . --no-index --no-deps --no-build-isolation -w dist/
# 版本线默认 0.1.0+mars3.10.2.6torch2.13；可覆盖：FA4_WHEEL_VERSION 整体，
# 或 MARS_HPCC_VERSION / FA4_TORCH_VERSION 分量
```

真卡运行：source /etc/profile.d/hpcc.sh + LD_LIBRARY_PATH（ompi/lib64/lib）+
CUDA_VISIBLE_DEVICES（ht-smi 先查空闲）→ `mars/tests/test_fa4_mars.py [--smoke]` +
`bench_fa4_mars.py`。Kernel 首次调用经 htcc 编译（~10–12 s/配置），缓存
`FA4_MARS_CACHE`（默认 ~/fa4-mars/cache）复用 .so。

## 测试与验证

- **一键 runner（2026-12-25 入库）**：`bash mars/tests/run_all.sh`（GPU1 + flock +
  hpcc.sh/htcc PATH + 仓库结构自检 + 测毕 ht-smi 复核；`FA4_SMOKE=1` 冒烟、
  `FA4_BENCH=1` 追加基准）；真机终验 ALL PASS（47/47，205s）。§5A 命名四态摘要：
  `mars/reports/api-coverage.md`（4/5=80%）+ `ops-coverage.md`（11/17=64.7%）。
- **test_fa4_mars.py 47/47 PASS**（真卡）：fp16/bf16 × D64/D128 × causal/非 causal ×
  S 尾块（100/192）× LSE × sliding window × softcap（15/30/50）× GQA × 交叉注意力 ×
  qkvpacked × varlen × combine（3 splits）× 7 项门禁 + deterministic。精度：fp16
  max|diff| ≤1e-3、bf16 ≤6e-3、LSE ≤1e-6、combine O 3.6e-7 / LSE 4.8e-7；
- **bench_fa4_mars.py**：最佳 **21.16 TFLOPS**（B1 H8 S4096 D64 dense fp16）/ 20.31
  （S4096 D128）；同次 FA2 79.09 / 72.22；较 v1 基线 8.71 提升 2.43×（已做优化：
  smem swizzle +90%、LDS 软件预取 +28%、D=128 BN=32 + 2-stage）；
- **20 形状网格多实现对比（`mars/reports/FA4_FAMILY_COMPARISON.md`，12-24，fp16，S≤8192）**：
  本仓峰值 **22.0** / 均值 **17.0**（S≤4096 均值 16.0）= mars-hctlass-dsl 原型 **2.17×**；
  与原生 FA2/FA3（同轮均值 97.8/74.4）仍差较大——独立 codegen 路线定位 = API 兼容 +
  可定制（形状特化/特殊 mask/融合 epilogue），非绝对吞吐（报告诚实口径，不声称 parity）；
- 覆盖清单：mars/reports/FA4_API_COVERAGE.md；性能：FA4_PERFORMANCE.md + charts/。

## 已知限制 / 边界

- **性能上限为 FA2 级**（Mars 无 wgmma 异步流水/TMA/mbarrier/warp-specialization/cluster）；
  当前 21.16 TFLOPS = MMA 峰值 8.9%；同栈 FA2 ~102 TFLOPS（d=128 峰值）是现实上限参照；
  剩余方向：V 转置向量化（byte_perm 不可用）、更深流水、warp specialization 等价物；
- fp8 无内核（htcore1000/1500 gated）；输入 dtype 仅 fp16/bf16（fp32 无 MMA atom）；
- head_dim/tile 须 16 的倍数（MMA atom 粒度）；attention tile_m == 16*num_warps；
- 已实现：varlen/softcap/local window/LSE/causal 块跳过；**未实现**：paged_kv、dropout、
  pack_gqa、split_kv、backward（门禁拒绝并附原因）；
- smem ≤ 64KB（Q + stages·(K+Vᵀ)；P 在寄存器）；D=128 自动降 1-stage；
- 共享机性能测量 run-to-run 波动（单次口径；正式对比须固定时钟 + 多轮中位数）。

## 更新说明

- 2026-12-23：v0.1.0 首发 + v0.2.0 当前线（tag/Release 各就位）；维护技能建立。

## SDK 兼容

以 hpcc SDK 3.10.2.6 + Mars torch 2.13 校准；kernel 依赖 htcore1000/1500 MMA 原子
（16×16×16）与 `__builtin_htc_*` 内建——换架构世代须重验 byte_perm/ldg_b128 可靠性结论。

## 待验证 / 已知缺口

- [x] ~~<本技能待真机验证的适配/性能结论>~~（性能上限=FA2 级 / 21.16 TFLOPS=MMA 峰值 8.9% /
  剩余方向 V 转置向量化·更深流水·warp specialization 等价物——已在「已知限制/边界」节，
  12-24 实测；api 4/5=80% + ops 11/17=64.7% 四态与 mars-ops 核对一致防漂移，RSI 复核 12-27）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
