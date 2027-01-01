---
name: mars-hctlass-dsl
description: 维护 mars-hctlass-dsl 仓库（CuTeDSL 风格 kernel DSL → Mars HTHPCC + fa4/ FlashAttention-4 API 独立实现子包）：DSL → backend trait 层 → SDK hctlass/cute codegen → htcc 编译链、硬件能力门禁诚实拒绝（wgmma/TMA/mbarrier/cluster/cp_async/fp8 → 编译期 BackendFeatureError）、P→A 寄存器重解释实证（htcore 16×16×16 MMA，P 无 smem 往返）、byte_perm 工具链不可靠定界、fa4 子包 47/47 PASS 7.79 TFLOPS（FA4 谱系起点，后演进为 flash-attn-4-mars 独立仓）、门禁套件 105/105 + 一键 runner 真机终验。触发词：mars-hctlass-dsl 维护、hctlass DSL、CuTeDSL Mars、FA4 原型谱系、fa4 子包、kernel DSL codegen、BackendFeatureError 门禁。
---

# mars-hctlass-dsl —— mars-hctlass-dsl 仓库维护

> 维护 `mzyuan-metax/mars-hctlass-dsl`——面向 Mars HTHPCC（hpcc）栈的 **CuTeDSL 风格
> kernel DSL（设计 + 可运行原型）** 与 **`fa4/` 子包（FlashAttention-4 公共 API 的
> 独立 kernel 实现）**。上游 FA4 CuTeDSL 在本硬件无可运行形态（TMA/wgmma/mbarrier/
> cluster 依赖），故为**独立设计实现**而非源码转换；kernel 经 SDK `hctlass`/`cute`
> 惯用法 codegen 交 `htcc` 编译（与 FA2-Mars 442 个生产 kernel 同源路径）。
> **谱系定位**：`fa4/` 子包首发 7.79 TFLOPS，后演进为
> [flash-attn-4-mars](https://github.com/mzyuan-metax/flash-attn-4-mars) 独立仓
> （v0.1.0/v0.2.0，21.16 TFLOPS，原型作 API 基线 2.17×）——本仓 fa4/ 保留为原型
> 基线与 API 对照，维护技能 `mars-hpcc-flash-attn-4` 承载独立仓线。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/mars-hctlass-dsl |
| 定位 | FA4 CuTeDSL 向 Mars 栈适配的**设计 + 可运行原型**（DESIGN.md 419 行，含 op 映射表与路线图）+ `fa4/` 独立 kernel 实现子包 |
| 上游基线 | 上游 FA4 `flash_attn/cute/`（设计分析对象，非代码移植源；SM80 路径为模板参考） |
| 分支 | `main` = 设计/原型/fa4 子包主线（增量提交，Conventional） |
| 发布状态 | tag `v0.1.0`（设计+原型，参考 kernel 真卡验证）→ `v0.2.0`（DSL 门禁/配置/API 覆盖）→ `v0.3.0`（fa4 FA4 API 实现，varlen/window/softcap/GQA/LSE/combine）；Release 无附件（纯源码包） |
| 形态 | 纯 Python DSL 包（codegen 生成 C++ 交 htcc）+ 参考 kernel（C++）+ fa4 子包（`flash_attn_4_mars`，FA4 兼容 API） |
| 文档 | README 中英双版（十节）+ DESIGN.md（设计权威）+ mars/reports/（API_COVERAGE / FA4_API_COVERAGE / PERFORMANCE / FA4_PERFORMANCE + charts + 四态清单） |
| 工作树 | dsh-space `mars-hctlass-dsl/`（仓库树）；fa4 探针工程在工作区 `fa4-mars-work/probe/` |

## 依赖关系

- **SDK**：`hctlass` / `cute`（htcore 16×16×16 MMA 惯用法）、`htcc` 编译链
  （`-x hpcc`）；参考 kernel 编译需 `-I hctlass/include -I hcr`。
- **运行时**：Mars torch（device/stream 张量互操作）+ ctypes 装载 .so；
  `RemoteMarsRuntime` 需调用方提供 host（或 `MARS_HOST` 环境变量），**不含硬编码端点**。
- **不路由**：fa4 子包**不路由 flash_attn/FA2、不调用任何厂商注意力库**——独立
  codegen kernel（立项依据即上游 CuTeDSL 在本硬件无可运行形态）。
- **生态关系**：fa4/ 子包 → flash-attn-4-mars 独立仓（交付谱系，见
  `mars-hpcc-flash-attn-4`）；htcore MMA 峰值基线出处见 `mars-hpcc-deepjit`；
  硬件约束核算见 `mars-hpcc-gpu-specs` / DESIGN.md §4。

## 移植经验

1. **P→A 寄存器重解释成立**（htcore 16×16×16）：QK 的 C-fragment 经
   `NumericArrayConverter` 转 fp16 后**直接**作 PV 的 A-fragment
   （`make_tensor(rmem_ptr, acc_S.layout())`），无需 smem 往返 / lane 重排——
   与早先「C-frag 是 A-frag 转置、必须重排」的推断相反（该推断基于对 ALayout
   的误读；GEMM/attention 对拍 + 逐 stage dump 实证）。smem 往返是正确性兜底，非必需。
2. **`__builtin_htc_byte_perm` 在本工具链不可靠**：确定性输入下 64/64 lane 输出
   与任何字节选择语义不符 → **禁止使用**；V 转置改用标量 16-bit smem 存储
   （bank conflict 为已记录优化目标）。FA2-Mars 的 byte_perm V 路径在本工具链
   行为存疑。
3. **softcap 双重 scale 陷阱**：FA4 语义 = 先 `x = raw·scale`，再
   `s' = cap·tanh(x/cap)`（自然空间），log2 空间换算**只乘 log2(e)**；误乘
   `scale·log2(e)`（scale 应用两次）→ 输出偏差 ∝ cap。LSE = `row_max·ln2 +
   log(row_sum)`（row_max 为 log2 空间）。定位手段 = 逐 stage dump（acc_S→P→rP→acc_O）。
4. **`__builtin_htc_ldg_b128` 首参为 `void*`（非 const）**：const 源指针须去
   const 转换。
5. **Q 装载必须按 M-tile 偏移**（`q_base + m_row0*q_rs`）：缺失时每个 M-tile
   重复计算 tile 0（输出 row64 ≡ row0）；诊断 = 按行对比参考 + 查「o64 是否等于
   ref0」。多块失败先排除该因子。
6. **codegen 首轮真机编译三真 bug**（静态检查全漏）：① traits 几何经特化限定名
   访问模板参数非法（暴露为 `static constexpr` 成员）；② `const float` + 设备端
   memcpy 传 scale 非法（launcher 直接 `float` 形参）；③ auto 自引用初始化
   （`auto x = x.get_thread_slice(...)`）。教训：**codegen 输出与手写 kernel
   「逻辑一致」的静态比对不等于可编译；首次真机编译必须跑通至少一个 GEMM +
   一个 attention 配置再扩展**。
7. **bf16 正确性判据用相对误差**：bf16 8-bit 尾数输出舍入 ~2^-8，绝对阈会误报
   （M128³ 实测 max|diff|≈0.12 ≈ 1 ulp@|C|~32–47）。
8. **Mars torch 的 einsum 会重排输出轴**：`einsum("nsbh,nsbhd->bshd")` 实测返回
   轴序与预期不符 → combine 改显式广播求和 `(wn.unsqueeze(-1)*op).sum(0)`。
9. **硬件能力门禁诚实拒绝**：TMA/wgmma/mbarrier/cluster/cp_async/fp8 → 编译期
   `BackendFeatureError`（DSL 包）或 `NotImplementedError`+原因（fa4 包，13 类
   门禁参数）；`can_implement_*` 返回 False+reason——**绝不静默接受或错误编译**。

## 编译（运行形态）

- DSL 包纯 Python（无编译）；参考 kernel 与 fa4 kernel 经 codegen 生成 C++ →
  `htcc -x hpcc` → `.so` → ctypes + torch stream 启动。
- **门禁套件无需 GPU**（任何机器可跑）：`prototype/mars_kernel_tests/test_gates.py`。
- 一键 runner：`bash mars/tests/run_all.sh`（flock + `PYTHONPATH=$REPO/prototype`
  + 结构自检 + 参考 kernel `.so` 缺失时自 htcc 自编译 + 测毕 ht-smi 复核）；
  `DSL_SKIP_GPU=1` 仅门禁（无 GPU 机器）。
- `mars/tests/` 副本相对层级不含 prototype 包路径——runner 已 export PYTHONPATH，
  直跑单套件须自行带上。

## 测试与验证

真卡验证（2026-12-23/25，runner 一键终验 ALL PASS）：

| 套件 | 结果 | 口径 |
|---|---|---|
| 门禁套件 `test_gates.py` | **105/105 PASS** | 7 硬件拒绝 + dense/causal 接受 + 6 roadmap 拒绝 + 10 can_implement 用例（本地 Python + Mars 各一遍） |
| DSL 扩展配置 `test_dsl_configs.py` | **12/12 PASS** | GEMM 128×128×32/8w；attention D=128 / BN=128 / BM=128/8w |
| 手写参考 kernel | GEMM **6/6** + attn **8/8 PASS** | vs fp32 torch（GEMM rel ~3e-4；attn D=64 S=64–256 ≤1e-3） |
| DSL 端到端 `demo_dsl.py` | **18/18 PASS** | 门禁矩阵 + fp16/bf16 GEMM + attention（≤2e-2；bf16 按相对误差判） |
| fa4 子包 `test_fa4_mars.py` | **47/47 PASS** | fp16/bf16 × D64/D128 × causal/非 causal × 尾块 × LSE × window × softcap × GQA × 交叉注意力 × qkvpacked × varlen × combine × 门禁 |

- 性能（单卡实测，共享机器 run-to-run 波动，正式对比须固定时钟+多轮中位数）：
  GEMM 最佳 21.9（fp16）/22.1（bf16）TFLOPS @4096³（9.2% 峰值 239；hcBLAS 参考
  192–195）；DSL attention D=64 最佳 3.5–3.6 TFLOPS；DSL codegen vs 手写 ±3%
  （codegen 开销 ≈0）；fa4 最佳 **7.79 TFLOPS**（B1 H8 S2048 D64 dense fp16；
  同次 FA2 56.3）。
- 四态覆盖清单：`mars/reports/api-coverage.md`（DSL 包 24/50=48%）+
  `ops-coverage.md`（2/11）+ `FA4_API_COVERAGE.md`（fa4 支持/门禁拒绝/ no-op 三分）。
- GPU 纪律：测试前 `ht-smi` 确认卡空闲（曾被邻居任务占用）；测毕复核
  Process 段 `no process found`。

## 更新说明

- **v0.1.0**（设计+原型）：CuTeDSL 风格 DSL 设计与原型、参考 kernel（tiled
  GEMM / 单头 attention 前向）真卡验证。
- **v0.2.0**：两级后端门禁、更多验证配置、API 覆盖与性能文档。
- **v0.3.0**：`fa4/` 子包——FA4 公共 API 独立实现（dense/varlen 前向、combine、
  scheduler stub；window/softcap/GQA/LSE/交叉注意力/尾块），47/47 真卡验证。
- **2026-12-25**：一键 runner 入库 + README 中英双版 + mars/ 文档树 + 真机终验
  ALL PASS；四态清单核验在位。
- **谱系演进**：fa4/ 原型 → flash-attn-4-mars 独立仓（内置 codegen + 两级 KV 环 +
  寄存器预取，21.16 TFLOPS）；本仓 fa4/ 保留为原型基线。
- **2027-01-01**：维护技能新建 + org-profile §3 入册（EXTRA_REPOS 扩围，老板决定，
  Orca item 117）。

## SDK 兼容

- 目标栈 Mars HTHPCC（hpcc）；GPU 架构 htcore1000/1500（64-lane warp、原生
  16×16×16 MMA）；当前校准 SDK 3.10.2.6 口径。
- **性能上限为 FA2 级**：本硬件无 wgmma 异步流水 / TMA / mbarrier /
  warp-specialization / cluster——FA3/FA4 级特性硬件不可实现（DESIGN.md §1/§5
  逐项核算）；FA2 级 30–50% 区间需流水优化（2-stage KV ring + 预取 + 向量化装载，
  fa4 子包已部分落地）。
- **fp8 无内核**（htcore1000/1500 gated，backend 拒绝）；输入 dtype 仅 fp16/bf16
  （fp32 无 MMA atom，仅累加/存储）。
- tile 约束：head_dim / tile 须 16 的倍数（MMA atom 粒度）；attention
  `tile_m == 16*num_warps`；GEMM v1 仅方阵 tile 且 `tile_k == 32`、M/N/K 须为
  tile 整数倍（无尾块谓词）；attention 无尾块问题（guarded 装载 + 输出谓词，S
  任意值已验证）。
- DSL 包门禁未实现面（varlen/paged_kv/dropout/softcap/pack_gqa/split_kv/local/
  LSE/backward——roadmap 原因拒绝）；fa4 子包已实现 varlen/softcap/local/LSE/
  causal 块跳过（qv/MLA、learnable_sink、score_mod、block-sparsity、pack_gqa、
  num_splits>1、fp8、backward 仍门禁拒绝）。

## 待验证 / 已知缺口

- [ ] V 转置标量 smem 存储的 bank conflict 优化（byte_perm 不可靠后的既定优化目标；验证条件 = 真卡 bench 对比标量 vs 向量化替代路径）
- [ ] DSL v1 GEMM 单级同步 copy 循环 9.2% 峰值 → P2 流水优化空间（2-stage + 预取；fa4 线已实证部分收益，DSL 通用路径未做）
- [ ] GEMM 矩形 tile / 非 32 K 步长（roadmap；当前 v1 精确平铺不变量限制）
- [ ] fa4 D=128 smem 预算自动降级路径的性能上限（AGENTS 记录降级机制，未见专项 bench 数据）
