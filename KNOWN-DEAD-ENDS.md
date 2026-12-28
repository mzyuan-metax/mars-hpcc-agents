# mars-hpcc 已知死路台账（KNOWN-DEAD-ENDS.md）

> **定位**：mars-hpcc 生态跨项目死路结论的**唯一台账**——sdk-patches 层面解决不了
> （缺口三分类之「死路诚实门控」）的模块/API 路径在此入册。各 item 关闭时的死路结论
> 由 Boss 通知入册（执行通道：mars-agents）。建立于 2026-12-27（Boss item 24 指示：
> 「既然 sdk-patches 都解决不了，就加入 mars-hpcc 已知死路」）。
> **脱敏**：本文件不含凭据、真机 IP 与内网地址（资产库 AGENTS.md §3 铁律）。

## 维护规则

1. **条目必含字段**：日期 / 对象 / 死路结论 / 证据等级 / 门控配方 / 来源项目与 item /
   交叉链接（GAPS/技能）/ 状态。
2. **证据等级**：对齐四级证据分级（[本地实测] / [技能校准] / [静态推断] / [台账实测]），
   逐条标注「静态可证」或「实证」；**死路也须定界证据**——支持判定纪律的反向适用：
   无证据不判定，未实测不升级为死路。
3. **状态流转**：`死路` → 平台级更新（驱动/SDK/厂商包）后按重定界纪律复评；缺口消失
   按探针协议「初判不支持→转支持」改状态为 `已转支持` 并留证据链接；`待复评` =
   非死路、终判在途（防误读占位，不入死路计数）；`已转可行` = 待复评项经真机终判
   确认可行（shim/替代线），退出占位转正式条目或关闭。
4. **交叉链接**：GAPS 条目链 sdk-patches `GAPS.md`；技能条目链对应技能
   「待验证 / 已知缺口」节。
5. **与技能的关系**：各技能内既有死路表述保持不动；本台账为死路结论的权威源
   （逐步收敛为另一单，不在本台账建立单内顺手改技能）。

## 台账

### DE-001 nvJitLink LTOIR 输入路径（jitLto 主线）

- **日期**：2026-12-27
- **对象**：nvJitLink LTOIR 输入路径（`AddData`/`GetLinkedLTOIR`/`GetLinkedLTOIRSize`
  等 LTOIR 族 API；cuda-samples jitLto 样例主线）
- **死路结论**：`hcJitInputType` 无 LTOIR 类型且无 LTOIR 生成面——LTOIR 路径在
  本平台无实现面。
- **证据等级**：**静态可证**（nvJitLink 调研 item 16 阶段 0+1；本地 /opt/hpcc
  3.10.2.6 实测枚举 5 型、无 LTOIR 成员）[本地实测 + 静态推断]
- **门控配方**：`AddData(LTOIR)` → `NVJITLINK_ERROR_LTO_NOT_ENABLED`（或
  `INVALID_INPUT`）；`GetLinkedLTOIR`/`GetLinkedLTOIRSize` → `NOT_FOUND`；
  族 README 记边界 + 互链。
- **来源项目与 item**：cuda-samples（jitLto 真缺口）；Boss item 16（调研）、
  item 24（入册指示）
- **交叉链接**：sdk-patches GAPS #24（nvJitLink 段，双段口径 PR 在评审）；
  mars-hpcc-cuda-samples 技能「待验证 / 已知缺口」节
- **状态**：死路

### DE-002 libNVVM 全族（nvvmCompileProgram 等 10 函数）

- **日期**：2026-12-27
- **对象**：libNVVM 全族（`nvvmCompileProgram`/`nvvmLinkProgram` 等 10 函数；
  cuda-samples 7_libNVVM 样例族）
- **死路结论**：htcc 无公开 IR 输入面（`.ll`/`.bc` 默认输入走 host 路径、设备 triple
  被重写；`-fatbc`/`-device-bc` 对 IR 静默无产物；device-lib 注入槽消费 `.bc` 但
  NVVM 约定 IR 函数 0 存活）——libNVVM 族在本平台无编译路径。
- **证据等级**：**实证**（探针 C1 判负，2026-12-27；对照组 `-x hpcc` × `-fatbc`
  正常出产物）[台账实测（探针实证）]
- **门控配方**：nvvm shim 全族返回 `NVVM_ERROR_LIBRARY`（或头桩 inline 同族处理）+
  族 README 记死路边界 + 与 GAPS #24 互链；诚实文档。
- **消费面评估**：7_libNVVM 样例台账已记不支持；torch/triton/cupy 零 libNVVM 消费。
- **来源项目与 item**：cuda-samples（7_libNVVM 样例族）；Boss item 16/18（调研）、
  item 24（入册指示）
- **交叉链接**：sdk-patches GAPS #24（libNVVM 同族段）；mars-hpcc-cuda-samples
  （7_libNVVM 样例族）
- **状态**：死路

### DE-004 NV PTX 文本/CUBIN 输入消费死路

- **日期**：2026-12-27
- **对象**：nvJitLink shim「NVIDIA PTX 文本作为平台 JIT 链接输入消费」路径
  （`hcLinkAddData(hcJitInputBitcode, PTX 文本)`）；及相邻「NVIDIA CUBIN 输入
  执行消费」路径（ISA 级）。
- **死路结论**：平台链接器无 PTX 前端，PTX 文本不可作为 `hcJitInputBitcode`
  消费；NV CUBIN 与 htcore 目标 ISA 不同，链接产物不可在 Mars GPU 执行。
  **可行面 = 源码/bitcode 路径＋诚实拒绝**（可行面本身不入册——GAPS #24 ②段
  shim 线由在途 PR#8 另案落库，见本台账 DE-P1）。
- **证据等级**：**实证（D 级）+ 静态（E 级）**——D：探针 B 2026-12-27 真机：
  NV PTX 文本 → 内容嗅探拒绝（`GetDataType input data type is unknown`）、
  显式 INTERNAL 失败、无静默假成功；DeviceObject/Object 类型拒绝（hcError
  200）[实证]。E：libhcruntime.so 无 PTX 解析器痕迹（strings 仅 ptxVersion
  结构字段）；ROCm 同型断层（`hipJitInputPtx` 标注 "Cuda only"、实际支持面仅
  LLVM bitcode 族）；仓内先例 `recipes/ptx-rocm-cxx-substitution.md`（htcc/
  cu-bridge 无 PTX 指令级翻译）。性质 = 指令级（PTX 前端/输入面）＋物理约束
  （ISA 断层）。[台账实测（探针实证）+ 静态推断]
- **门控配方**：诚实拒绝（显式失败码，无静默假成功——真 PTX 文本 → INTERNAL
  实测口径）＋引导消费方走源码/bitcode 路径（平台 rtc/AOT 预转容器形态：
  专有头 magic＋偏移 16 LLVM bitcode magic）。
- **复评条件**：① 厂商平台级更新引入 PTX 前端（新 SDK → 探针套件重跑，旧结论
  不自动外推）；② 出现可信 PTX→LLVM IR 第三方前端并过实证闸（死路收窄为
  「无前端」而非「不可实现」）。
- **来源项目与 item**：cuda-samples（jitLto 族；nvJitLink 调研 item 16，已关）；
  Boss item 27-B（ROCm 参照调研）＋ item 28（DE-004 入册确认＋入册 PR 整改
  指示，2026-12-27）。
- **交叉链接**：sdk-patches `DO-NOT-EXECUTE.md` DE-004 入册 PR（定稿、口径
  权威源）：https://github.com/mzyuan-metax/mars-hpcc-sdk-patches/pull/9 ；
  sdk-patches `GAPS.md` #24（②段 shim 线确证可行，不入册）；本台账 DE-001/
  DE-002（同族 LTOIR 段 / libNVVM 段）、DE-P1（bitcode 容器可行面）；27-B
  报告 §4 提案稿存档（`REPORT-27B-rocm-jit-link-reference.md`，仅文件名引用）；
  `recipes/ptx-rocm-cxx-substitution.md`（指令轴替代策略）；mars-hpcc-dev-runtime
  技能（hcrtc/hcLink API 面）。
- **状态**：死路

### DE-005 无可见设备 hctlassEx 句柄创建路径（hctlassExHandleCreate segfault）

- **日期**：2026-12-28
- **对象**：libhctlassEx.so `hctlassExHandleCreate` 无可见设备初始化路径
  （`GetModule()` → `ModuleManager::ModuleManager()` 构造链）。
- **死路结论**：厂商二进制无源码——设备枚举失败（`utils.cpp:10 get device failed,
  ret=no HPCC-capable device is detected`）后构造路径未检查失败即解引用，无设备场景
  必然 SIGSEGV（应返回 `HCTLASS_EX_STATUS_*` 错误码优雅失败）；消费侧无法达成优雅
  失败，只能预检门控。优雅失败需厂商修复（构造路径失败检查）。设备枚举只认
  `HPCC_VISIBLE_DEVICES`（HC/CUDA/HIP_VISIBLE_DEVICES 变体均不生效——真机变体矩阵
  实证）。
- **证据等级**：**实证（探针实证）**——2026-12-28 真机：`HPCC_VISIBLE_DEVICES=""`
  → SIGSEGV core，与 vllm-mars issue #4 证据包（bench-nogpu-segfault.log，
  utils.cpp:10 同签名）一致；20 行 C++ 最小复现 `probes/probe-noh-device-segfault/`
  （evidence/ 原始输出在案）。[台账实测（探针实证）]
- **门控配方**：消费侧设备可见性预检门控——import/调用 hctlassEx 前探测设备，
  无设备优雅降级；配方入 sdk-patches `recipes/htkw-queueblock-teardown-contention.md`
  （与 GAPS #25 同文件附节）。
- **复评条件**：① 厂商平台级更新引入 hctlassEx 构造路径优雅失败（新 SDK → 重跑
  最小复现探针，旧结论不自动外推）；② 厂商提供源码或替代接口面并过实证闸。
- **来源项目与 item**：vllm-mars issue #4 证据包（移交附带缺陷）；mars-torch RSI
  反哺派单（2026-12-28）；sdk-patches GAPS #26 / PR#12（已合并）。
- **交叉链接**：sdk-patches `GAPS.md` #26、`probes/probe-noh-device-segfault/`；
  mars-hpcc-dev-libraries / mars-hpcc-sdk-patches 技能「待验证 / 已知缺口」节；
  GAPS #25（同证据包争用缺陷——**非死路不入本台账**：争用窗内路径可收敛、有门控
  配方，非死路 API 路径，见 dev-runtime/dev-overview 技能缺口节与配方）。
- **状态**：死路

## 复评项（非死路，防误读）

### DE-P1 nvJitLink PTX/cubin shim 线

- **状态**：**已转可行**（2026-12-27 探针 B 真机确证；非死路，不入死路计数）。
- **证据**：真机 e2e PASS×2（hcrtc 编译 → bitcode 容器 → shim AddData → Complete →
  GetLinkedCubin → hcModuleLoadData → launch → 数值对拍 65536 元素 mismatches=0）；
  18 符号全导出、cmake find_library 命中、与 cu-bridge 零符号冲突、cuSolverDn 回归
  PASS。[台账实测（探针实证）]
- **关键语义发现**：平台 JIT 链接接受面 = 平台 bitcode 容器（非 PTX 文本/裸 ELF）；
  消费方持真 NV PTX 须先经平台 rtc/AOT 转容器形态。
- **后续**：GAPS #24 ②段终判（sdk-patches 侧落库中）+ shim 补丁族提案。
- **交叉链接**：sdk-patches GAPS #24 nvJitLink 段 ② 条件可行档。
