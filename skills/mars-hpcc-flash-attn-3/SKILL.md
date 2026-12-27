---
name: mars-hpcc-flash-attn-3
description: 维护 flash-attn-3-mars 仓库（FlashAttention-3 公共 API 的 Mars HTHPCC 源码实现）：当前主线 v3.1.0 经 ctypes 直绑 SDK HCFLASH 原生内核（libhcFlashAttn.so），支持前向+反向与纯 torch combine（超集厂商 forward-only）；历史 v3.0.0 线走 FA2 路由 API 适配层。含性能基线（145 TFLOPS 级）、厂商二进制对照、自编译 FA3 路线结论、多轮对比带结构（d=128 causal 优势带 / d=64 弱带）与 Rust 宿主死路定界。触发词：flash-attn-3-mars 维护、FA3 Mars、flash_attn_3 包、FA3 API、HCFLASH 绑定、FA3 自编译、FA3 性能对比、Rust 宿主死路。
---

# mars-hpcc-flash-attn-3 —— flash-attn-3-mars 仓库维护

> 维护 `mzyuan-metax/flash-attn-3-mars`（tags `v3.0.0` / `v3.0.0-hcflash` / `v3.1.0`）——FlashAttention-3 公共 API 的
> Mars HTHPCC 栈源码实现。**自研 FA3 API 实现，不是厂商二进制重打包，也不依赖厂商 FA3 二进制**。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-attn-3-mars（tag v3.0.0 / v3.0.0-hcflash / v3.1.0 / v3.1.0-optimized；**锚点口径：tag 锚功能优化点、main 承载测试增量**——v3.1.0-optimized 锚定 varlen 路由 + 热路径归档优化点，main 头另有一键 runner（run_all.sh）测试提交；SHA 随提交漂移，不写死） |
| 形态 | **纯 Python 包**（无自有编译扩展），`py3-none-any` wheel |
| 版本线 | `3.0.0+mars<SDK版本>torch<torch版本>`（对齐厂商 wheel 命名） |
| 版本线代际 | **v3.0.0 = API 适配层**（forward-only 契约镜像，路由 FA2 三入口——本技能正文所述形态）；**v3.0.0-hcflash / v3.1.0 = 原生 HCFLASH 内核代际**（12-23 发布：ctypes 调用 Mars SDK 原生 HCFLASH 注意力内核，forward+backward、dense/varlen/kvcache；v3.1.0 另加纯 torch attention combine + 全网格性能报告 mars/reports/VERSIONS_PERFORMANCE.md）。hcflash 代际的构建/验证细节以仓库 README/AGENTS.md 为准 |
| 工作树 | dsh-space `fa3-port-work/flash-attn3-mars/`（wheel 在 fa3-port-wheels/） |

## 依赖关系

**运行时依赖（out-of-band，不在本 wheel 内声明）**：
- **flash_attn 2.6.3 (hpcc)**——FlashAttention-2 内核（flash-attention-mars 源码树产物，
  `flash_attn_2_cuda` C++ 扩展提供 fwd/varlen_fwd/fwd_kvcache）；
- Mars 版 torch + HPCC SDK。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-attention` | 底座 FA2 移植（本包路由目标） |
| `mars-hpcc-github` | 发布规范 |
| `mars-hpcc-audit` | 红线审计门禁（调用 `audit.sh`） |

## 移植经验（架构设计）

1. **定位**：以厂商 flash_attn_3 wheel 内可读 Python 层为 **API 契约 + 行为参照**（蓝图），
   在自有 FA2 HPCC 移植**之上**构建实现层。
2. **路由**（`_flash_attn_forward` 内部）：厂商版是单一 C++ 入口（fa3_fwd）多路复用；
   本包按参数形态路由到 FA2 三个入口（fwd / varlen_fwd / fwd_kvcache）。
3. **forward-only**：反向传播、`flash_attn_combine`、`get_scheduler_metadata` 抛
   `NotImplementedError`——与厂商版在此平台的 forward-only 行为一致。
4. **API 面**（6 函数 re-export）：flash_attn_func（布局 [B,S,H,D]）/ qkvpacked /
   varlen（cu_seqlens+seqused）/ with_kvcache（page_table+rotary+scheduler_metadata）/
   combine / get_scheduler_metadata；fp8 走 q/k/v_descale(e4m3)——**fp8 需 htcore1600 系**
   （htcore1000 运行时报错，报错一致性已验证）。
5. **行为 oracle**：厂商 wheel（sha256 e664c068…，98.5MB）装隔离 venv 作对照；
   真机 e2e vs fp32 SDPA：fp16 D64/128 max|diff| 2.0e-4~9.9e-4、bf16 1.3e-3~8.5e-3、
   varlen fp16 8.9e-4、cos≈1。

## 编译

纯 Python 构建（无 cu-bridge、无 GPU 要求）：setuptools 打 `py3-none-any` wheel。
版本戳经环境变量注入（对齐 `3.0.0+mars<SDK>torch<torch>` 线）。

## 测试与验证

- API 对齐/缺口清单 + 已知限制见工作树 AGENTS.md（§4 起）。
- 真机验证矩阵：fp16/bf16 × D64/128 × forward/transposed + varlen，vs fp32 SDPA；
  fp8 报错一致性；厂商 oracle 双对比。

## SDK 兼容

纯 Python 层不直接绑 SDK 版本；能力边界随底座 FA2（htcc/hctlass）与硬件世代
（fp8 需 htcore1600 系）；换 SDK 重验底座 flash-attention-mars 后跑 e2e 矩阵。

## 后端代际与真机实测结论（2026-12-23/24，真卡验证）

本包有两条并存的内核路线，**FA3 公共 API 层完全自持**：

| 代际 | tag / 版本 | 计算后端 | 前/反向与特性 | 真卡性能（fp16，上游网格） |
|---|---|---|---|---|
| FA2 路由线（历史保留） | `v3.0.0` | 自编译 `flash_attn`（FA2 hpcc）三入口 | forward-only 契约镜像（backward/combine 抛 NotImplementedError）；split-KV 曾强制 1 | d=128 峰值 102.2 / d=64 93.8；全网格均值 ~100 |
| **HCFLASH 原生线（当前主线）** | `v3.0.0-hcflash` / `v3.1.0`（`main`） | SDK 正式组件 `libhcFlashAttn.so`（HCFLASH 2.0.0，`extern "C"` C API，经 `flash_attn_3/_hcflash.py` ctypes 直绑） | **前向 + 反向**（`mha_bwd`/`mha_varlen_bwd`）、kvcache split-KV（1..128 实装）、`v3.1.0` 增纯 torch `flash_attn_combine` | 独立全网格峰值 d=128 **145.2** / causal **145.3**、d=64 114.4–116.4；同轮对比 141.1 峰值 / 100.3 均值 |

关键工程事实（真机取证）：

1. **为什么 FA3 公共 API 用 HCFLASH 内核而不移植上游 `hopper/` 源码**：上游 FA3 hopper kernel 深绑 SM90
   `wgmma`/`TMA`/`cluster`/`mbarrier`/`PDL` 与 CUTLASS 4.x 内联汇编约束，htcore1000 ISA 级不可移植（3 轮构建
   证据链完整，详见维护工作区 `FA3_GAP_ANALYSIS.md` 结论；SDK cute sm90 头也被宏门控关闭）。
   HCFLASH 是 SDK 的 torch 无关 C API 发行版（deb 包 `hcflashattn` 仅含 `flash_attn.h` + `libhcFlashAttn.so`），
   属合法干净的正式组件；Tensor 分配/释放全在 .so 内（`make_tensorNd`/`release_tensor`），ctypes 调用内存安全。
2. **厂商预编译 FA3 二进制（`flash_attn_3_cuda.so`）取证**：
   - 位于厂商 wheel `flash_attn_3-3.0.0+mars...`（257MB torch 扩展），源码路径串
     `.../hcCoreModule/FlashAttention2/csrc/flash_attn_3/`——是厂商在 FA2 代码库内单独做的 FA3 API kernel 实现
     （6714 个 `Flash_fwd_kernel_traits` 符号，含 `SingleTileScheduler` 与 `PageType` 模板参数）；
   - **不含 host tuning/scheduler 层**（无 `MHA_SOLUTION_PATH`、`hcKernelScheduler`、`tuning_table` 字符串），
     d=64 存在明显性能回退（均值 ~61 TFLOPS）；与 SDK `libhcFlashAttn.so`（有 tuning table + scheduler、
     峰值 145）不是同一条性能路径。
   - 厂商参照 wheel 还存在 **softcap 输出损坏**、**kvcache 忽略传入 k/v**、**`seqused_q` 静默 NaN**
     等绑定层缺陷；本包对前两者按文档语义实现并真卡验证（正确性更优），对 `seqused_q` 显式抛错避免静默错误。
3. **反向实现细节（C API 契约要求调用方适配）**：
   - GQA/MQA 反向 dk/dv 按 `h_q` 头写出，后端必须做 **group-reduce** 到 `h_k`（已内建，maxdiff ≤9.7e-4，显存峰值略增）；
   - varlen 的 LSE 在内核布局 `[B,H,max_sq]` 与 FA3 契约 `[H,total_q]` 间需 gather/scatter 转换；
   - head_dim 非 8 倍数做零填充补齐再切回（数学中性）；deterministic 路径需预分配 `dq_accum` 分区 zeros；
   - `varlen_bwd + seqused_k` C API 无参数支持 → 显式抛 `NotImplementedError`。
4. **split-KV 对照（重要平台事实）**：HCFLASH 的 kvcache split-KV 在 htcore1000 **正常无 trap**
   （num_splits 1..128，fp32 accumulator 真值，maxdiff 3e-5），与开源 FA2 的 `flash_fwd_splitkv_kernel`
   **全 config 触发 Xnack/ATU trap** 形成鲜明对照（二者走了不同 launch/kernel 路径）。
5. **「自编译 FA3」与厂商二进制的 5 实现实测对比（2026-12-24 同机同次，24 形状点 fp16）**：

   | 实现 | 峰值 TFLOPS | 24 点均值 TFLOPS | 定位 |
   |---|---|---|---|
   | FA3-Mars (HCFLASH)（本包主线） | **141.1** | 100.3 | FA3 API + SDK HCFLASH 内核 |
   | FA2-Mars (tuned) | 137.1 | **104.0** | 调优后 FA2 直调 |
   | Torch native SDPA | 137.2 | 100.8 | torch 自带 SDPA |
   | Self-built FA3（FA3 API + 自编译 FA2 内核，即 v3.0.0 形态） | 138.1 | 100.9 | **完全自持（不含厂商二进制）的 FA3** |
   | FA3 vendor binary（厂商预编译） | 131.5 | 78.7 | 仅作对照基线 |

   - 本包主线相对厂商二进制均值 **1.36×**（23/24 点 ≥ 厂商）；自编译 FA3（v3.0.0 线）相对厂商二进制 **1.28×**，
     但 S512 小序列因 Python 适配层开销略低（D64 c0 71.9 vs FA2 直调 95.7）。
   - 因此「参考 FA2 自行实现 FA3 并自编译」的结论：**FA3 API 可完全自实现并自持；device 性能上限受平台 ISA 约束在
     FA2 级（~140 TFLOPS）；在生产上要更高 d=128 吞吐则用 SDK HCFLASH 内核后端**。

6. **多轮对比补遗与带结构（12-23/24 仓内报告，与上表受控轮为不同场次，带结构结论两轮一致）**：
   - **7 实现 168 点全矩阵**（`mars/reports/CROSS_IMPL_ATTENTION_BENCH_MARS.md`，12-23，前向，0 FAIL）：
     **FA3 HCFLASH 全场最快**——d=128 峰值 **146.2**（causal s=16384）/ 144.8（non-causal）、
     d=64 峰值 115.8/114.6，达 FP16 理论峰值 240 的 **48–61%**；hcTriton/TileLang DSL 实现约
     **1/4–1/5** 于原生 kernel（未做档位级调优，生态现状非正确性问题，数值 ≤1.4e-3）；
     **原生 SDPA 与 FA2 2.6.3 输出逐位一致**（24 点 max|diff| 逐位相同、TFLOPS 差 ≤1——Mars torch
     fp16 SDPA 走同源 flash 内核路径，平台判型/基线判型有用）；上游 2.8.3 d=64 causal s=16384
     稳定 **−17% 回退**（84.2→69.3/复测 69.8，host 调优后消除，见 mars-hpcc-flash-attention）。
   - **4 实现带结构**（`mars/reports/FA3_FAMILY_COMPARISON.md`，12-24，顺序轮）：两条自研路线均胜
     厂商 FA3 二进制（FA3-Mars 均值 96.8 = **1.31×** 厂商；FA2 路由自研线均值 100.3 = **1.38×**）；
     **d=128 causal 是主要优势带**（FA3-Mars d=128 均值 109.7 vs 厂商 96.1；S16384 causal
     **135.9 vs 111.1**）；**d=64 中小 S 是弱带**（HCFLASH 内核短板：S512 52.0 vs 厂商 56.9；
     d=64 网格 FA2 路由/FA2 原生 ~90.7/91.5 > HCFLASH 83.9）。功能超集：反向 32/32 + combine
     （厂商二进制 forward-only）。
   - **FA2 路由线路由优化**（`mars/reports/FA3_OPTIMIZATION_ARCHIVE.md`）：varlen D64 c0 S512
     55.6→72.2（+30%）等；d=128 c0 S4096 保留 HCFLASH 避开 FA2 回退（路由生效后 FA2 与
     HCFLASH 同值）。`VERSIONS_PERFORMANCE.md` = v3.1.0 全网格报告（版本线代际表已引）。
7. **宿主语言定界（Rust 死路，`mars/reports/RUST_HOST_EVIDENCE.md`，真卡）**：Rust host FFI 与
   Python ctypes 调**同一** libhcFlashAttn C API（mha_fwd，B4 S4096 H16 D128 fp16）：**141.9 vs
   140.8 TFLOPS（~0.8%，测量噪声内）** → **宿主语言不提升 kernel 性能**（宿主只影响 µs 级
   dispatch，kernel 时间 ms 级由 device 侧决定）；且 Mars 无 rustc/cargo 工具链、rustc 332 目标
   无 Mars/htcore 目标（不能生成设备码）。性能提升正解 = device 侧 kernel 优化或厂商原生内核；
   可复现脚本 `~/dsh-space/rust-hcflash-host/src/main.rs`。该结论**同样适用于 FA4 线**
   （交叉链接 mars-hpcc-flash-attn-4「项目背景与交付谱系」）。

## 构建与验证口径（HCFLASH 代际）

- 纯 Python `py3-none-any` wheel（无需 GPU/编译器）：`python -m pip wheel . --no-index --no-deps --no-build-isolation -w dist/`；
  版本戳默认 `3.1.0+mars3.10.2.6torch2.13`（env `FA3_WHEEL_VERSION` 可整体覆盖）。
- `libhcFlashAttn.so` 为 out-of-band SDK 运行时依赖，**不写入 `install_requires`**（保证离线 `--no-index` 可装）；
  首次调用进程级懒加载（~1.5GB .so，数秒），不静默降级 FA2。
- 运行 `LD_LIBRARY_PATH` 须包含 `/opt/hpcc/ompi/lib:/opt/hpcc/lib64:/opt/hpcc/lib` 与 torch lib 目录（缺 ompi 会报 `libmpi.so.40`）。
- 真卡回归门禁：`tests/fa3_e2e.py` **32/32**、`tests/fa3_backward.py` **32/32**、`fa3_error_parity.py` 报错契约；
  `mars/tests/` 为同步副本；Demo `mars/samples/dense-fwd-bwd/`。
- **一键 runner（2026-12-25 入库）**：`bash mars/tests/run_all.sh`（GPU1 + flock +
  PYTHONPATH=<repo> 测仓库树 + HCFLASH 运行时库路径 + 测毕 ht-smi 复核）；真机终验
  ALL PASS（e2e 32/0 + backward 32/0 + parity，venv-fa3-310）。
- 纯 torch `flash_attn_combine` 语义：`lse = logsumexp(lse_partial, dim=0)`，按 `exp(lse_s - lse)` 加权求和
  `out_partial`（dense `[ns,B,S,H,D]` 与 varlen `[ns,total,H,D]` 两种布局均支持），实测与 fp32 手工参考 maxdiff 0.0。

## 仓库规范化（2026-12-24）

本仓已按 `mars-hpcc-github` §6A 重整 `mars/`（`README.md`/`QUICK_START.md`/`ENV.md`/`PERF.md`/`benchmarks/`/`docs/`/`ops/`/`samples/`），
根 README 改为英文十节规范；同步镜像 GitHub + Gitee（`gitee` remote 已配）。

## 待验证 / 已知缺口

- [ ] **dense/varlen split-KV 在 HCFLASH 主线落地**：当前仅 kvcache 路径实装 `num_splits`，dense/varlen 因 C API 内部恒 1 为 no-op。验证条件：确认 HCFLASH 是否有暴露 dense/varlen num_splits 的内部符号或延长 C API，避免私自改库。
- [x] **v3.0.0（FA2 路由线）S512 小序列 Python 包装开销——已解决/被架构取代**（2026-12-25 真机热路径剖析，`mars/reports/FA3_OPTIMIZATION_ARCHIVE.md` §6）：fa3-301 dense 路由快路径 0.6716 ms vs FA2 直调 0.6717 ms、`_use_fa2_route` 检查仅 0.0016 ms → **Python 层开销已完全消除**（与 fa2-283 剩余 ~1% 差距 = 测量噪声/形状分布差异，非 Python 开销）；原 v3.0.0 线 S512 问题（71.9 vs 95.7，假设 `FlashAttnFunc.apply` autograd 上下文开销）被当前 main **按形状路由表**取代（小序列路由自编译 FA2 内核，包装层实测成本 ≈ 0）。varlen 侧同类路由收益：D64 c0 S512 55.6→72.2（+30%）、D64 c1 S512 40.0→47.1（+18%）；`FA3_ROUTE_D64_FA2=0` 一键回退；e2e/backward 32/32 PASS。v3.0.0 属历史线——剖析法与原验证条件（inference_mode/no_grad）不同但问题已被回答，不按旧口径重测（mars-ops 判定）。
- [ ] **`get_scheduler_metadata` 支持路径**：C API 无入口；若需该接口，可参照上游 `mha_fwd_get_scheduler_metadata` 语义以纯 Python 计算 tile/split 调度表实现并双轨对拍厂商输出。
- [x] ~~<本技能待真机验证的适配/性能结论>~~（已回填 HCFLASH 代际与 5 实现对比实测结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
