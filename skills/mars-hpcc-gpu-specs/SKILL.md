---
name: mars-hpcc-gpu-specs
description: Mars 通用计算 GPU 产品规格与开发优化速查。覆盖 X201（PCIe 卡，htcore1000）与 X203（OAM1.5/OAM2.0 模块，htcore1500）两个型号：算力（FP64/FP32/TF32/FP16/BF16/INT8 与 INT4 量化 AWQ/W4A16/GPTQ-INT4）、显存（64GB HBM2e 1.8TB/s）、PCIe/SRIOV、MarsLink 互联与 Bridge 卡、功耗供电、散热、过温保护、外形尺寸与订购料号、选型对照；另含 CUDA kernel 移植与调优优化指南（warp 64、MMA 能力矩阵、内存层次、编译口径、踩坑清单、实测基线）。触发词：Mars GPU 规格、X201、X203、htcore1000、htcore1500、OAM1.5、OAM2.0、产品规格书、MarsLink、Bridge 卡、HBM2e、板卡功耗、散热风量、过温保护、设备 ID 0x7801/0x7800、XCP-X00201、XCP-X0203A、INT4、AWQ、W4A16、GPTQ、CUDA kernel 优化、warp 64、htcc 编译。
---

# mars-hpcc-gpu-specs —— Mars GPU 产品规格与开发优化速查（X201 / X203）

## 适用范围（重要）

- **当前仅支持 X201、X203 两个型号**；X203 分 **OAM1.5** 与 **OAM2.0** 两种形态。
- 其他型号**暂不考虑、不在支持范围**。

## 型号与架构规则（约定）

| 规则 | 内容 |
|---|---|
| 命名关系 | **X201 既是芯片代号也是 GPU 型号**；**X203 是 GPU 型号（其芯片也是 X201）** |
| 架构对应 | X201 → **htcore1000**；X203 → **htcore1500** |
| 软件栈 | 两型号**共用同一 HTHPCC 软件栈**——编程模型、移植方法论、构建链通用 |
| 架构选择 | 编译 / offload-arch 按上表对应；区域、版本编译细节不在本技能范围（只记约定） |

## 量化与 INT4 支持

- **INT4 量化推理已支持**：如 **AWQ、W4A16、GPTQ-INT4**。
- INT8 峰值见速查表（X201 480 TOPS / X203 560 TOPS）；量化 kernel 的实现约束
  （MMA 能力、`__dp4a` 无原生实现）见优化指南 §7。

## 一分钟速查

| 项目 | X201（PCIe 卡） | X203（OAM1.5 / OAM2.0） |
|---|---|---|
| 形态 | PCIe 全高全长，风冷双槽 / 液冷单槽 | OCP OAM 1.5 / 2.0 风冷模块 |
| 架构 | htcore1000 | htcore1500 |
| FP64 vector / matrix | 15 / 30 TFLOPS | 18 / 36 TFLOPS |
| FP32 vector / matrix | 15 / 30 TFLOPS | 18 / 36 TFLOPS |
| TF32 | 120 TFLOPS | 140 TFLOPS |
| FP16 / BF16 | 240 TFLOPS | 280 TFLOPS |
| INT8 | 480 TOPS | 560 TOPS |
| 显存 | 64 GB HBM2e，4096-bit，1.8 TB/s | 同左 |
| 板卡功耗 | 最大 350 W | 450 W |
| 供电 | 2× PCIe 8-Pin（+12V）；金手指 +12V/+3.3V | P48V（+48~54V ≤9.4A）+ P3V3 |
| MarsLink | 3 口，384 GB/s 双向；Bridge 卡组 2/4 卡 | 7 口，896 GB/s 双向；8 卡 Fully Connected |
| PCI 设备 ID | 0x7801（厂商 0x2020） | 0x7800（厂商 0x2020） |
| 工作温度 | 0°C–50°C | 0°C–35°C |
| MTBF（40°C） | 953,272 h | 266,185 h |
| 订购料号 | XCP-X00201（风冷）、XCP-X20102（液冷） | XCP-X0203A（OAM1.5）、XCP-X0203B（OAM2.0） |

共性：PCIe Gen5 x16/x8（通道/极性反转支持，Completion Timeout 不支持）；SRIOV 1/2/4/8 VF；ECC；MSI/MSI-X；BAR0 64 GB（VF 32 GB）/ BAR2 8 MB / BAR5 1 MB；VBIOS 16 Mbit 无 UEFI；视频解码 160 路 1080p@30FPS、编码 16 路；GPU SMBus 0x55（7-bit）；被动散热；产地中国。

**过温保护**：GPU 结温 >108°C 或 HBM >120°C（X203 另加 PCB >85°C）→ 停机；>100°C / >95°C（PCB >75°C）→ 主动降频；≤100°C / ≤95°C（PCB ≤75°C）→ 长期运行。

## 开发优化指南（X 系列 GPU）

- **`references/x201-optimization-guide.md`**：CUDA kernel 移植与调优指南——
  与 C500 的三条硬差异（htcc 编译器 / warp 64 / `__HPCC_ARCH__` 架构宏）、内存层次优化、
  warp/block 级优化、MMA 能力矩阵（f16/bf16/tf32/i8 16×16×16 可用，i8 16×16×32 htcore1000 不支持）、
  编译口径（`-offload-arch native`，`sm_80` 非法）、踩坑清单、实测性能基线（读带宽 1465 GB/s、
  MMA 吞吐、llama.cpp 端到端）。
- **Host dispatch 调优模式（attention 类库实测，跨 kernel 库可复用）**：当预生成 kernel 库提供多个已编译
  tile config 与多种 grid 维度映射时，host 侧「config selector + per-shape 表 + grid 维度顺序默认档」
  可在**不重编 device kernel** 的前提下取得显著收益（htcore1000 注意力实测：前向 tile m64n64→m128n64 峰值
  +38%、grid 顺序调优均值 +9%、反向 tile 切换 fwdbwd +12~36%）。详见 `references/x201-optimization-guide.md` §14。
- **CUDA graph capture/replay 可用（2026-12-27 推理框架实证）**：torch CUDA 兼容面的
  graph capture + replay 在本栈确定且稳定（hybrid linear-attention 模型 decode 路径，
  数百 kernel/step，replay 逐位确定；单流吞吐 2.26×，launch 开销主导的小 kernel bound
  路径为首要受益面）。来源：sglang-mars 波次 1（decode graph 38→86 tok/s，8/8 格
  无回退无崩溃；长时/VLM/tp=2 形态扩展验证入库前默认保持关）。
- **受限 smem 下 triton tile 调优须实测 sweep，勿按 smem 算术外推**：64KB/块约束下
  「按 smem 比例缩 tile」的直觉口径未必最优——head_dim 256 attention 实测窄 N tile
  （BLOCK_N 32→16，BLOCK_M 不变）比缩半口径快 2.7–2.9×（更大 tile 反而 OOR/更慢，
  个别 N tile 触发 hcTriton 编译缺口）。来源：sglang-mars 波次 1（H1）。
- **X203（htcore1500）共用软件栈与优化方法论**；微架构差异以真机探针先行为准
  （clang 头证据显示 i8 16×16×32 MMA 以 `__HPCC_ARCH__ >= 1500` 门控——X203 支持性待真机确认）。

## 何时读哪个文件

| 需求 | 读取 |
|---|---|
| X201 完整参数、散热曲线、电源/管脚、Bridge 卡、订购 | `references/X201.md` |
| X203 OAM1.5 完整参数、散热、电气、订购 | `references/X203-OAM15.md` |
| X203 OAM2.0 完整参数、散热、电气、订购 | `references/X203-OAM20.md` |
| 三型号横向对照与选型要点 | `references/specs-summary.md` |
| CUDA kernel 移植/调优（编译、warp、MMA、内存层次、踩坑） | `references/x201-optimization-guide.md` |
| Host dispatch config / grid 布局调优、FA2 split-KV trap 判据 | `references/x201-optimization-guide.md` §14 |

## 使用注意

- 选型/部署要点：X201 用 PCIe 8-Pin，**不可用 CPU 8-Pin 电缆**；X201 支持左右双向气流，需按进风温度满足 CFM/压强曲线（或液冷：入水 5–50°C、≥0.8 L/min、压降 ≤10 kPa、25% 乙二醇或去离子水）。X203 工作温度上限只有 35°C，散热要求更高（97/90 CFM @35°C）。
- 规格书只给理论峰值与板级参数，不含 SM 数 / warp 宽度 / 指令集；软件栈与编程细节请查 `mars-hpcc-dev-*` 系列技能，真机属性核对见 `mars-hpcc-dev-overview/references/host-calibration-3.10.2.6.md`；kernel 级优化见 `references/x201-optimization-guide.md`。
- 真机实测（X201，SDK 3.10.2.6）：2×X201、64 GB HBM（可用 65120 MiB）、104 SM、warpSize 64、CC 10.0，与规格书一致。

## 待验证 / 已知缺口
- [ ] htcore Partialreduce64 行归约：htcore 16x16 fragment 行分布≠NVIDIA m16n8——跨 lane 行归约需专门模式（sage 批 INT8-QK 行归约实证）；验证条件：htcore MMA fragment 布局文档/探针；来源：sageattention-mars（第 2 项目复现：spargeattention-mars INT8→FP16-MMA+FP32 收缩路线实证，晋升计数 +1）
- [ ] hctlass ALayout==CLayout 约束与 FP16-MMA+FP32 累加 INT8/e4m3 精确整数收缩路线（零新硬件依赖）——跨项目 ≥2 晋升候选（bitsandbytes INT8 GEMM IMMA 路径同族）；验证条件：收缩路线误差界复验；来源：sageattention-mars
- [ ] FP8/FP4 硬件执行单元缺失（平台硬件事实，多项目互证）：FP8 家族 API 仅能走软件量化/语义路径（Float8Tensor 软件量化存储 + torch._scaled_mm 软件 FP8 路径实证；CC 取证口径定界）；FP4 入口须显式 HardwareGapError 门控——静默别名（packed FP4 按 FP8 解释不报错数值全错）缺陷教训（deep-gemm 335d38e 修复，已发布版本不回填）；影响面=sageattention/spargeattention fp8/fp4 双缺、transformer-engine FP8 家族诚实门控、deep-gemm FP8 双口径；验证条件：硬件门控判据（CC / 指令面 / intrinsic 存在性）复验；来源：transformer-engine-mars / deep-gemm-mars / sageattention-mars / spargeattention-mars

- [x] **32 位 shfl/ballot 掩码在 64-lane warp 的行为主张冲突待裁决**：`references/x201-optimization-guide.md` §4 记载 llama.cpp 移植实测「0xffffffff（32 位掩码）只覆盖前 32 lane，后 32 lane 静默算错」；另有兄弟仓勘察传递「mask=0xffffffff→独立 32 组」主张。两者对「32 线程子组内部分参与 shfl」场景结论不同。验证条件：真机最小探针 kernel（0xffffffff vs 0xffffffffffffffffULL 掩码 × 全 warp/半 warp 参与 × shfl_sync/__any_sync/__ballot），SDK 3.10.2.6 / htcore1000。
  - **裁决结论（2026-12-24，AutoDock-GPU 移植步①探针，真机 Mars X201/htcore1000，8 测试全过）**：**H1「独立 32 组」成立**——`__shfl_sync(0xffffffff, v, (lane&31)^1)` blockDim=64 呈段相对寻址（lane i 读 ((i&~31)|((i&31)^1))，lane32 读 lane33 值）；`__any_sync` 两种掩码全 64 lane 组内 OR 一致；**半 warp 参与**（发散分支内仅 lane<32 执行 shfl；AutoDock kernel4 warpID==0 场景）**无死锁、值正确**；部分 warp（blockDim=32）值正确；策略 A 5 步蝶形（32 掩码）两组各自正确归约，策略 B（64 位掩码+width 64+6 步蝶形）亦验证可用作兜底。
  - **§4 主张修正范围**：「0xffffffff 只覆盖前 32 lane，后 32 lane 静默算错」在 **shfl/any 子组参与场景不成立**（本探针裁决，cv-cuda-mars 同结论跨项目 2/2）；§4 正文修正属推翻既有平台结论 → **用户已批（2026-12-24）+ §4 正文已修正**（x201-optimization-guide.md §4：区分 shfl/any 独立 32 组可用 vs ballot/all/reduce 静默错，对齐 §4.1 实证表）。
  - **遗留子项裁决（2026-12-24，cudf-mars W7 探针 w7_probe_warp/w7_probe_validif，真机 Mars X201/htcore1000）**：`__ballot_sync` 掩码行为已实证——**32 位 `__ballot_sync(0xffffffff,·)` 对所有 lane 返回低 32-lane 的 ballot**（上 32-lane 子组拿不到自己的谓词，跨项目 2/2：cudf-mars valid_if_kernel 奇数 word 损坏 + cv-cuda）；**64 位 `__ballot_sync(0xffffffffffffffff,·)` 正确**（bit k = 硬件 lane k 谓词，全 lane 一致，n=1…65537 含 partial 末 warp 实证）；`__all_sync` 恒假（any 正常）；`__reduce_add_sync` 按 32-lane 子组归约。**「每 32-lane 写一个 word/做集合操作」的 kernel（bitmask 打包、validity、warp 聚合）在 warp64 硬件须用 64 位 ballot 或显式子组切分**（cudf P87 修复范式：64 位 ballot + 双子组 leader 各写各字）。
- [x] **`__match_any_sync` / `__shfl_sync` 64-lane 语义实证 + 32 位截断原语模式（跨项目 2/2 → 晋升候选）**：cudf-mars W8 探针（w7_probe_matchany/shflmask，真机 Mars X201/htcore1000）——**match_any 跨 64-lane warp 正确**：`__match_any_sync(activemask/64 位掩码, v)` 返回 bit k = 硬件 lane k 同值谓词（bits 32-63 有效，跨 32-lane 子组正确）；**shfl_sync 64 位部分掩码广播正确**（含跨子组 leader→peers、上/下子组独立、partial warp）。**坑（32 位截断原语模式）**：`__ffs`/`__popc`（32 位实参）截断 64-lane peers 掩码高位（bits 32-63 丢失）、`lane = tid % 32` 丢硬件 lane 身份、`uint32{1}<<lane` rank 掩码漏上子组 → **leader-follower 计数/scatter 算法**（hash CSR join build 等）上子组行全丢。**修复范式**：`threadIdx.x & 63` + `__builtin_ctzll`/`__builtin_popcountll`（0-based——注意 `__ffs` 是 1-based=ctz+1，移植勿再 `-1`）+ uint64 rank 掩码；`__HPCCCC__` 门控。**跨项目 2/2**：cudf-mars P89b（hash_csr_kernels.cuh，join 欠行数修复）+ raft-mars S16（同款模式）→ 晋升正文门槛达标（正文晋升待审批窗口；项目层结论已实证）。
- [x] **返回 `T&&` 的 functor 经迭代器适配层 htcc 误编译（cudf-mars W8 P88a）**：`cast_fn<T>::operator()(T&&)` 返回临时量 `T&&` 引用——htcc 在**嵌套 `cuda::transform_iterator`**（`operator[]` = invoke(func, iter()[n]) 递归下标）实例化中误编译为**全 0 读**（float/bool 等右值重载 viable 时；单层迭代器/无右值重载/输入类型 not viable 均正常——cudf 归约 int 链免损、float 链全损的根因）。**规避**：`__HPCCCC__` 门控移除右值重载（模板重载按值返回，值消费点语义不变）。**诊断范式**：单层 vs 嵌套 × 有/无右值重载 × 类型 viable 性矩阵层隔离（探针 w7_probe_reduce2/3）。跨项目计数 1/2（raft-mars 未见同型——其 functor 无 T&& 返回；待第二项目复现晋升）。
- [x] **诚实 trap 条件宽度纪律（cudf-mars W8 P88b）**：为 int128 加的 `if constexpr (sizeof(T) > 8) __builtin_trap()` 会误伤 **>8B 复合累加器**（如 fused_sums<double>/var_std<double> 24B）→ 合法路径 device-trap CRASH（hcruntime api disabled → 运行时 abort）。**trap 条件须类型精确**（`is_same_v<remove_cv_t<T>, __int128/__uint128_t>`），勿用尺寸代理；复合类型含 int128 的不可达路径由上游 dispatch 阻断（第二道防线）+ 编译错兜底（显性）。
- [x] **上游 32-lane warp 硬编码模式的移植适配清单（跨项目模式，晋升候选计数 +1）**：来源项目 AutoDock-GPU 勘察（2026-12-24，静态读源核实）——典型形态：① warpmask/warpbits 运行时常量硬编码 31/5（单点设置，改 63/6 即可）；② `__shfl_sync/__any_sync(0xffffffff)` + XOR 蝶形 ^1..^16 五步归约（32-lane 假设，64-lane 需第 6 步 ^32 + width 64）；③ 两级归约的 warp 槽数组 [32] + `blockDim.x/32` + 「warp 0 收尾」；④ `__CUDA_ARCH__==NNN` 条件编译（改 HPCC_ARCH 或固定分支）。适配策略二选一：A 保 32 组语义（依赖上一条探针裁决）/ B 64-lane 全适配（llama.cpp 已实测模式，推荐默认）。验证条件：AutoDock-GPU 移植落地时真卡对拍（输入 5 系统 + 参考 .dlg 输出）。来源项目 + 复现计数：AutoDock-GPU（1/2，待第二项目复现晋升正文）。
  - **落地结论（2026-12-24，AutoDock-GPU 移植）**：**策略 A 落地并真卡验证通过**——warp 逻辑零改动（warpmask=31/warpbits=5 原样、REDUCE 5 步蝶形原样、kernel4 两级归约原样），依赖上条探针的独立 32 组实证；`__CUDA_ARCH__==750` 条件在目标工具链自然走 #else 分支（launch_bounds minBlocks 被忽略=良性）；5 系统 + 4 参考 .dlg 结果级对拍通过（1stp 预算匹配全局最小差 ≤0.02 kcal/mol）；REPRO 确定性 100/100。**复现计数 = 2/2（cv-cuda-mars + AutoDock-GPU）→ 晋升正文门槛达标**；**用户已批（2026-12-24）+ 正文晋升已落地**（32-lane 适配模式清单 + 策略 A/B + AutoDock 落地结论 + §4 冲突主张修正，入 x201-optimization-guide.md §4）。
  - **补充适配点（AutoDock-GPU 实测）**：设备侧真正的移植改动不在 warp 面而在——内联 PTX mov.b64（htcc asm 仅 32 位整型→memcpy 替代）、遗留 `ulong` typedef→uint64_t、死依赖 curand 摘除、`__constant__` ToSymbol/FromSymbol 经兼容层直接可用（首验通过）。
- [x] **64-lane 全 warp shuffle/归约须经 cooperative_groups（2026-12-26 faiss-mars 实证，GAPS #23 转支持）**：原始 `__shfl_*_sync` 32 位掩码无法命名 64 lane → 64-lane 蝶形归约静默算错（期望 2080 实得 64）或越界 `memory violation`；处置 = `cg::tiled_partition<64>` shfl 族（首选）或 64 位掩码 + width=64 六步蝶形（兜底——与上条「独立 32 组」裁决兼容，场景不同：彼为 32-lane 子组语义、此为 64-lane 全 warp 语义）；faiss/gpu `WarpShuffles.cuh` 单点改写实证 → GpuIndexFlatL2 + IVFFlat 真卡对拍 CPU PASS（`v1.16.1-gpu` / `v1.10.0` Release）；资产配方 = `mars-hpcc-sdk-patches recipes/htcc-warp64-cooperative-groups.md`；RAPIDS/cuGraph 等 warp kernel 移植同理适用。来源：faiss-mars
- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
- [ ] **host dispatch 调优模式向 GEMM/卷积等预生成多配置 kernel 库推广验证**：注意力已验证（+38%）；假设：凡存在多 tile 实例化且默认 config 非自适应的 kernel 库均适用；验证条件：在 hcBLASLt/卷积自定义 dispatch 上用相同「env override + 24 形状网格 + 重复取中位」方法扫描。
