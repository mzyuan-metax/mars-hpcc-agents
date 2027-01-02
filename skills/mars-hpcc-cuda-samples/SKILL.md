---
name: mars-hpcc-cuda-samples
description: 维护 cuda-samples-mars 仓库（NVIDIA cuda-samples 官方示例集 → Mars HTHPCC 适配与全 case 覆盖测试）：12 分支=6 上游版本线（11.6/12.8/12.9/13.2/12.1/main）×官方原样/适配两态、逐 case 编译与真机运行覆盖率报告、warp 64-lane 适配原则、harness 四阶段测试工具、图形互操作/CDP/cuSolver 稀疏等已知缺口、共享真机硬件不稳（NMI/GHES）应对与 nmi-breaker 熔断、重负载排除集与串行纪律。触发词：cuda-samples-mars 维护、CUDA samples Mars、示例集覆盖率、vectorAdd Mars、NMI 熔断、硬件不稳、重负载排除集。
---

# mars-hpcc-cuda-samples —— cuda-samples-mars 仓库维护

> 维护 `mzyuan-metax/cuda-samples-mars`——NVIDIA cuda-samples 官方示例集适配到
> Mars HTHPCC（htcc + cu-bridge CUDA 兼容层 + Mars GPU）：对全部示例逐 case 执行编译与
> 真机运行测试，在各分支 README 记录覆盖率与不支持清单。
> **12 分支 = 6 上游版本线（11.6 / 12.8 / 12.9 / 13.2 / 12.1 / main）× 源码原样 / 适配两态**；
> 源码分支上游零修改（仅新增规范文档/mars 目录），作基线对照；适配分支承载最小侵入修复。
> main 为最新线：中英双版 README + 全版本矩阵（新版本在前）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/cuda-samples-mars |
| 上游 | NVIDIA/cuda-samples（BSD 3-Clause） |
| Mars 版本标识 | `cuda-samplesmain-hpcc3.10.2.6`（main 线无上游版本号，按 §3 名称+版本拼接模式；各 -mars 分支 AGENTS §1 实载 `cuda-samples<ver>-hpcc<SDK>`） |
| tag/分支 | 每版本线两分支：`<ver>`（源码原样）与 `<ver>-mars`（适配修复）；分支共 12（12.1/12.1-mars 2026-12-27 接入，已推送）；tag 同名（11.6/12.8/12.9/13.2/main 及各 -mars，另 12.1/12.1-mars 2026-12-27 补建，共 12 在位）；**版本分支命名不带 v 前缀**（用户决定 2026-12-25，与存量 11.6/12.8/13.2 风格对齐；上游 tag 为 v12.9，本仓分支/tag 用 12.9——项目约定优先于 §1A 字面规则）；main 为上游 master 线 + 中英双版 README + 全版本矩阵（新版本在前） |
| 发布 | 每版本 tag + GitHub Release 各一（12 tag / 12 Release 在位；12.1/12.1-mars 2026-12-27 补建，notes 沿基线/适配两模板先例） |
| Gitee 镜像 | gitee.com/mzyuan-metax/cuda-samples-mars：12 分支/tag/Release 与 GitHub 对齐（双端 24 refs 全量一致）、默认分支=main（12.1 双分支 + main 矩阵增量 2026-12-27 已同步）；纯源码仓无二进制附件，Gitee 自动附带源码包（zip/tar.gz）；超限或上传失败附件按总规范默认「正文挂 GitHub 链接」处置 |

## 依赖关系

**构建依赖**：Mars HTHPCC SDK（对应版本线）+ cu-bridge 编译链（nvcc/gnu→cucc→htcc）+
兼容工具包（CUDA_PATH 指向含 bin/nvcc + include + lib64 的目录）；示例逐 case 编译
（make 树逐目录 make，cmake 树逐 sample 独立 configure+build）。
**测试工具**：`harness/harness.py`（enumerate/build/run/agg 四阶段，失败隔离）+
`harness/gen_readme.py`（结果 JSONL + reasons.json → README 覆盖率章节）；
13.2+ 线读上游自带 `run_tests.py` / `test_args.json`（skip/args/runs）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-dev-cpp` | 设备端语言扩展（示例源码阅读基准） |
| `mars-hpcc-dev-libraries` | hcBLAS/hcFFT/hcRAND 等库示例后端映射 |
| `mars-hpcc-github` | 分支/tag/Release 规范 |

## 移植经验（核心资产——适配五原则，`<ver>-mars` 分支最小侵入）

1. **warp 宽度**：目标栈 warp=64 lane。凡硬编码 32-lane 假设（`__shfl_*_sync` 32 位掩码、
   `warpSize==32` 常量、tiled_partition 之外的 warp 归约）须改为设备属性查询或
   cooperative_groups `tiled_partition<32>` 等价重写。
2. **头文件守卫顺序**：`helper_cuda.h` 的 checkCudaErrors/findCudaDevice 受
   `__DRIVER_TYPES_H__` 守卫，使用方须先包含 `cuda_runtime.h`/`cuda.h`。
3. **SDK 头文件声明缺口**：如 curandCreateGeneratorHost 未随 SDK curand 头发布——样例内补
   extern 声明（符号经 cu-bridge 重命名至 hcrand*，libhcrand 导出）。
4. **内联 PTX/汇编**：`%%laneid`、vabsdiff4、system-scope ld.acquire.sys/st.release.sys 等
   不被 htcc 支持——改可移植 C++ 等价实现（语义不变处）或记录不支持。
5. **编译/链接标志**：`-ewp` 等不被 htcc 接受的标志移除；cu-bridge 编译对象引用 hc* 运行时
   入口（__hcRegisterVar、wcuda* 等），绕过 nvcc 的链接（mpicxx 直链）须补
   `-lhccompiler -lruntime_cu -lsymbol_cu -lToolsExt_cu -L$(HPCC_PATH)/lib64` 与 `-no-pie`
   （cu-bridge device stub 非 PIC）。
6. **符号重写机制**：cu-bridge 在对象级将 CUDA 库 API 名重写为 hc* 名（cublas*→hcblas*、
   curand*→hcrand* 等；libhcblas/libhcrand 等导出对应 hc* 符号）；**源码保持 CUDA 命名**。

## 测试与验证

- 逐 case 编译 + 真机运行；覆盖率与不支持清单记录在各分支 README（全分支汇总见 main
  分支 README，新版本在前）；
- 支持面：CUDA 运行时 API 核心面（设备/流/事件/内存/内核启动）经 cu-bridge 运行；
  库示例 cuBLAS→hcBLAS / cuRAND→hcRAND / cuFFT→hcFFT / cuSolver 稠密→hcSolver /
  NPP→兼容库；shared memory、warp 级原语（64-lane 适配）、cooperative groups
  （tiled_partition）、纹理/表面、UM/zero-copy、streams/events、C++11/14/17。
- 四态口径补充（2026-12-27，12.1 线实证）：基线分支 build 失败 + reasons.json 台账
  `status=fixed`（源码级缺陷、-mars 分支已修复）→ 归「不支持」（附根因 + 修复指向），
  **不归「初判不支持」**——已深度调研定根因的失败不满足「尚未经深度调研」定义
  （gen_reports.py 增 fixed-status triage 分支实现）。

## 环境层修复（harness 承载，不入源码树）

- **culibos 空桩**：`-lculibos` 为 NVIDIA 内部库、SDK 无对应物；harness 对每个
  mock lib64 生成空归档桩（simpleCUFFT_callback 等链接通过）。
- **__macro_htcc.h 补链**：设备编译内建 `#__include_macros "__macro_htcc.h"` 需要
  该桥接头在 -isystem 根；mock 工具包不 stage 它（fp16ScalarProduct 设备编译失败）；
  harness 从真实 cu-bridge CUDA_DIR/include 软链进 mock include 根。
- **mock nvcc/gnu 探测限制**：cmake_mock 的 bin/nvcc 仅模拟 CMake 探测（真实编译
  no-op）；configure 后须替换为真实 cu-bridge 包装器，bin/g++ 须注入 hc* 链接闭包
  与 -no-pie。
- **make 树的 mock 晋升前提（2026-12-25 实证）**：兼容工具包 CUDA_DIR/bin/nvcc 本体是
  mock（`mock_nvcc.py`，仅响应探测、真实编译 no-op、退出码 0 假成功）——cmake 模式由
  harness 自动晋升，**make 模式（11.6 线）make 直用 CUDA_PATH/bin/nvcc，须先手动把
  工具包 nvcc 替换为真实 cu-bridge 包装器（nvcc→cucc→htcc），否则 .o 不生成、链接空产物**。
  cucc 中间脚本写 `$HOME/_nvcc/`，受限 HOME 场景须可写重定向。
- **并发约束**：编译 ≤5、运行 ≤2（对齐 2 卡）；htcc 默认无限线程会过订阅宿主机。

## 共享真机硬件不稳应对（NMI/GHES）与重负载纪律（2026-12-27 实证）

> 校准：HTHPCC SDK 3.10.2.6 线 / Mars X201 共享真机。定性：**慢性既有硬件不稳 +
> 12-27 重负载窗口劣化为崩溃**——非孤立事件、非测试代码缺陷；GHES/APEI firmware-first
> 源（内核证据 = NMI reason 30/20 + "strange power saving mode" 提示 + ghes_notify NMI
> 超时 18.8ms），指向电源/固件层（PSU 功率瞬态承载 / BMC / BIOS 电源管理）。

- **慢性特征**：硬件级 NMI/GHES 错误自 12-22 起全周期持续（Dec22/24/26 三天累计数万次，
  协调器/独立复核两口径量级一致），期间扛住 11.6/12.8/12.9 等版本线全量 harness 未崩；
  12-27 两次崩溃（~05:56 / ~06:20 UTC）均在重 GPU 负载窗口（UnifiedMemoryPerf 两次均在跑）。
- **nmi-breaker 熔断**（`work/nmi-breaker.sh`，重负载测试伴生安全网）：journalctl -k
  错误关键字轮询（10s）+ **boot 良性行白名单排除**（BENIGN：`APEI firmware first mode` /
  `NMI watchdog: Enabled`——不误杀）+ 启动基线计数（只判**新增**错误）→ 命中即现场存档
  （NMI 行 + ht-smi Process 段 + 目标进程树快照 = 当时在跑用例）→ 进程组优先 kill
  （回退 PID+子进程树；禁 pkill -f）→ fired 标记（跨段守卫）→ 一次性熔断不自动恢复。
- **验证法（Test A/B）**：动作链自测通过 + 检测链经真实历史窗口验证——崩溃窗 boot=9 命中 /
  干净 boot=0 零误报 / BENIGN 良性行不误触发；伴跑期间零误杀。
- **重负载排除集（10 例，协调器核定 2026-12-27）**：Tier1+2 共 8 例（UnifiedMemoryPerf /
  simpleCUFFT_MGPU / simpleCUFFT_2d_MGPU / simpleMultiGPU / simpleP2P / systemWideAtomics /
  conjugateGradientMultiDeviceCG / MonteCarloMultiGPU——300s+ 超时不收敛 + 重 GPU 负载，
  崩溃实证/高危）+ 安全排除 2 例（simpleCUBLASXT——12-26 实测 8.5-9.4s 正常完成非肇事者、
  因指示排除；sortingNetworks——崩溃现场在跑 + 计算密集）。四态归因 = **skipped_hw**
  （本机口径不支持）。**健康机复测解锁**：机房排查恢复健康后重跑排除集——前 8 例健康机
  仍超时不支持，后 2 例预期经「初判不支持→转支持」机制（mars-hpcc-github 四态口径）解锁。
- **串行 runner 纪律**：jobs=1 全串行、一卡一任务（老板 2026-12-27 定，平台口径见
  mars-hpcc-offline-build）；fired 标记跨段守卫（熔断触发即停后续段）；重跑幂等覆盖。
- **gpu-run 令牌共卡风险（改进建议，未实施）**：gpu-run.sh 令牌只计卡数不钉物理卡
  （无 CUDA_VISIBLE_DEVICES 分配）→ 两个 `-g 1` 任务可能落同一张卡（争用 + 功率叠加，
  硬件劣化窗口风险放大）；建议 = 按令牌分配 CUDA_VISIBLE_DEVICES（1 卡任务钉 0/1 各半）。
- **崩溃/失联处置纪律**：不强行操作（进程按 PID 管理）；崩溃后**停手待裁决**（不硬跑，
  重试/等待由协调器与 Boss 裁决）；build 数据（137/207、145/207）与历史一致可复现、
  未受崩溃影响，run 数据待机器稳定后重跑。**OUTAGE-TIMELINE 取证**：失联/崩溃事件留
  时间线（UTC/UTC+8 双标 + 每事件证据列：last reboot / journalctl -b -1 / ht-smi /
  日志时间戳）+ 关键观察（崩溃窗与负载关系）+ 排查方向（PSU 功率瞬态 / BMC SEL /
  BIOS C-state/ASPM / 单卡 vs 双卡对照）；此类文件含内网敏感信息**不入库**，仅本地
  `work/analysis/` 存档（OUTAGE-TIMELINE-2026-12-27.md 先例）。

## 已知限制 / 边界

- 图形 API 互操作（Direct3D*/OpenGL*/GLES/EGL/Vulkan）：平台无显示环境/相应栈；
- 动态并行（CDP）、PTX JIT / NVRTC 驱动模块加载、`-ptx` 生成：目标工具链缺口；
- cuSolver 稀疏（cusolverSp*）、libNVVM 系列：SDK 兼容层缺口；
- 依赖第三方库的示例（FreeImage、NvSci、Vulkan loader）：平台未提供；
- cuDLA（无 DLA 硬件）、cuHook（上游 glibc 约束）、压缩内存/持久 L2/内存池 P2P 样例
  自行豁免——逐 case 清单与原因见各分支 README。
- 重负载排除集 10 例（本机口径不支持，skipped_hw 归因）——见「共享真机硬件不稳应对」节；
  健康机复测可解锁其中非超时项（simpleCUBLASXT / sortingNetworks 预期转支持）。

## 更新说明

- 2026-12-27（续 2·硬件不稳应对，item 3 关闭反哺）：12.1 全量 harness 期间遭遇重负载窗口
  两次崩溃（慢性 GHES/NMI 劣化）→ nmi-breaker 熔断建成并验证（Test A/B：崩溃窗 9 命中 /
  干净 boot 零误报 / BENIGN 不误杀）+ 10 例重负载排除集（skipped_hw 归因）+ jobs=1 串行
  重跑（12.1 批次完成：113 pass/129）；OUTAGE-TIMELINE-2026-12-27 取证存档（本地
  work/analysis，不入库）+ 停手待裁决纪律；健康机复测解锁入册（前 8 例超时不支持、后 2 例
  预期转支持）。详见「共享真机硬件不稳应对」节。**平台晋升**：熔断/排队纪律经 cuda-samples
  + sglang wave-1 伴跑（零触发）两项目实证 → 入 mars-hpcc-offline-build 平台口径（2/2）。
- 2026-12-27：12.1 版本线接入与发布（双分支 12.1 / 12.1-mars，共 12 分支；同日双 tag +
  双 Release + Gitee 同步完成）。make 树基线孤儿单提交导入（b7b90de / b45abce）；适配修复集复用 11.6/12.8/13.2
  线 warp64 集（9 源码文件跨分支 md5 逐字节一致，12.1 基线与 11.6 基线这 9 文件亦
  逐字节一致→直接复用成立）+ 5 处 Makefile 修复：simpleMPI 链接闭包（-lhccompiler
  -lruntime_cu -lsymbol_cu -lToolsExt_cu）+ -no-pie、MersenneTwister -lcurand_static
  -lculibos→-lcurand、conjugateGradientMultiDeviceCG -ewp 移除、LargeKernelParameter
  -D__grid_constant__=空宏（平台补丁 mars-hpcc-sdk-patches recipe
  htcc-grid-constant-keyword，GAPS #15，make 树接线点=sample Makefile NVCCFLAGS；
  cmake 树接线点=harness CMAKE_CUDA_FLAGS）、cuSolverDn_LinearSolver -lnvJitLink 移除
  （**12.1 make 树特有发现**：12.1 起该样例 Makefile 新增 -lnvJitLink 遗留链接标志，
  样例源码未用任何 nvJitLink API，SDK 无 libnvJitLink→链接失败；12.8+ cmake 树无此
  标志、各线均通过——make 树线接入须逐样例核查遗留链接标志）。真机全量 harness
  （权威 main-mars 版）：基线编译 137/207（66.2%）、运行 113/207（54.6%）；适配编译
  145/207（70.0%）、运行 122/207（58.9%，已编译口径 84.1%；运行净增 9 = 编译失败
  转好 6 + 运行失败转好 3，编译净增 8 另含 2 例硬件豁免转 skipped）。四态（适配）：
  支持 119 / 转支持 3 / 不支持 85 / 初判 0；基线四态
  pending=4（MersenneTwisterGP11213/inlinePTX/simpleMPI/stereoDisparity）经台账
  status=fixed 归类不支持（见「测试与验证」四态口径补充）。main 全版本矩阵同步
  （PR #4 merged → 74f3b67，中英双版）。__grid_constant__ 面核验：12.1 仅
  LargeKernelParameter 一处（与 12.8/12.9/13.2/main 同族）；<cuda/cmath> 面：12.1
  为 0（兼容头不适用，与 11.6/12.8/12.9/13.2 同）。**发布收尾（同日，老板裁决后）**：
  tag `12.1` @ b7b90de / `12.1-mars` @ b45abce（与分支同名、无 v 前缀，显式 SHA 打标
  + 全 refspec 推送防同名歧义）；Release notes 沿既有两模板（基线「Upstream
  cuda-samples sources with...」/ 适配「cuda-samples adapted for...」），audit.sh
  --text/--names 过、双树 git archive 导出 AUDIT PASS；Gitee 按 2026-12-27 新规
  「仅正式发布同步 Gitee」同步：双分支 + main 矩阵增量（74f3b67 快进）+ 双 tag +
  双 Release（id 1524596/1524597，target_commitish=tag SHA）；双端回读核验 24 refs
  全量一致、Release 正文逐字一致；Projects #1 版本状态/#3 计划同步回写（当时机制=跟踪 issue；现行=看板 Draft item，2027-01-02 迁移）。
- 2026-12-25（深夜·续）：13.2 线 grid_constant 回灌 + randomFog 取证 + sdk-patches 0.2.0。
  **回灌图谱**（grid_constant recipe 适用面）：12.8/12.9/13.2/main 各有 LargeKernelParameter
  用 `__grid_constant__`（同款 `unknown type name` 错误）；cmath 兼容头仅 main 适用（3 样例用
  `<cuda/cmath>`，其余线 0）。**已全部回灌**（均真机 build+run 双 pass，四态再生，main 矩阵同步）：
  main（100/91）、13.2（134/121，305c245）、12.9（137/121，85ccd8c）、12.8（135/120，0c43549）；
  11.6 无 LargeKernelParameter 不适用。
  **randomFog 取证**（结论 ③ 跨厂商 RNG 边界，非缺陷）：hcRAND XORWOW（device 缓冲）产合法
  均匀值且确定性复现——RNG 正常；QA oracle 要求与 NVIDIA cuRAND 逐位一致，hcRAND 流不逐位等于
  NVIDIA → 35% 失配。**教训**：curand 生成函数探针须用 device 缓冲（GPU generator + host 指针
  → kernel 写 host 地址 → Xnack/ATU 0x8 故障，hcruntime 暂禁用后自愈）——hcrandGenerateUniform
  文档明示 outputPtr 可 device/host，GPU generator 须配 device。
  **sdk-patches 0.2.0**：cmath 头 + grid_constant recipe + GAPS #14–#22 入权威仓 main（e336d20）
  + sdk-3.10.2.6 分支 0.2.0（1ac1ffc，.run 重打包双端 Release）。**GitHub REST asset 上传 404
  （环境限制）→ gh CLI 上传可用**。
- 2026-12-25（深夜，真机闭环）：main-mars 接入 `mars-hpcc-sdk-patches` 两项平台补丁，
  覆盖率编译 97→100/167（59.9%）、运行 88→91/167（54.5%，已编译口径 91.0%）。
  ① `<cuda/cmath>` libcu++ 兼容头（补丁族 mars-compat-headers，GAPS #14）+ ②
  `__grid_constant__` 空宏（recipe htcc-grid-constant-keyword，GAPS #15）→ 修复
  vectorAdd/simpleAtomicIntrinsics/LargeKernelParameter（真机 build+run 双 pass）。
  **关键机制**：cucc wrapper 经 CUDA_PATH 解析 `<cuda/...>`（非 mock include 根），故兼容头
  须以 per-sample compat 目录 + `-isystem` 注入 CMAKE_CUDA_FLAGS（对齐 /opt/hpcc-patches
  include 模型），仅 stage 进 mock include 不可见。harness 改动入仓 main-mars
  `mars/tests/harness.py`（052258a），AGENTS §2 注明补丁归属。**预研定界**：WS3 链接错误
  15 例 = 图形互操作注册符号缺口（cu-bridge 无 `wcudaGraphicsGLRegister*`，③）；WS6 运行
  失败 9 例 = 3 硬件特性豁免 + PTX JIT + driver 私有内存限制 + 2 超时 + randomFog 数值不符
  （待取证）+ IPC；GAPS #14–#22 入册（sdk-patches）。真机 `~/cu-bridge/CUDA_DIR`（CUDA_PATH）
  曾整体为空（环境回归），从 cubridge-home 恢复。
- 2026-12-25（晚）：main README 版本矩阵改版——以适配分支结果为主列（编译/运行通过数 +
  占全部可测 case 百分比，口径=run/总数，与各分支 README/四态清单一致），基线压缩为对照列，
  已编译口径运行通过率入脚注（各线 87.8%–90.7%）；README_CN 表格中文化、两版同口径。
  **Gitee 运维陷阱（实证）**：① 删 tag 会连带删除关联 Release（删后重推 tag 成功但 release
  消失，须按 GitHub 同文案重建）；② 仓超免费配额时 tag 强推（force update）被拒、
  delete+新建 ref 可过——配额累积源于多次 force-push 不可达对象，网页端 GC 释放。
- 2026-12-25（续）：版本分支 README 版本节小表统一改版（8 版本分支 + main-mars，增量
  Conventional Commit `docs:` 不重打 tag，§1.2 发布后文档修复口径）——本分支对小表以
  `-mars` 行**前置加粗为主**（编译/运行通过数·占全部可测 case 百分比）+ 基线行对照 + 本线
  已编译口径脚注；全版本矩阵仅 main 分支承载（§1A），main-mars 旧全矩阵改为本分支对小表。
- 2026-12-25（改名）：v12.9 版本线分支/tag 更名 **v12.9→12.9、v12.9-mars→12.9-mars**
  （用户决定，与存量分支命名风格对齐）：两树重建为孤儿单提交（含全树引用同步：README/
  AGENTS/QUICK_START/PORT-HISTORY 更名记录/PORT-DIFF/UPSTREAM-TRACK/gen_summary ORDER；
  上游版本语义的 v12.9 保留）；main 矩阵行同步；GitHub Release PATCH 改挂 tag_name
  （id 不变）；Gitee 按 §9.19/20 顺序处置（先新 refs→Release PATCH 改挂→再删旧；
  main tag 删建连带删 release 后重建 id 1512238）；双端 refs IDENTICAL + 10/10 Release
  ALL ALIGNED + 10/10 AUDIT PASS。
- 2026-12-25：新规范全分支落地 + 双分支模型补全（v12.9 源码版 + v12.9-mars 适配版，
  共 10 分支/10 tag/10 Release）：十节 README（禁 SDK 版本号）、mars/ 目录、四态报告
  （转支持=官方基线不可建/跑而适配后通过）、AGENTS 审计 ledger、main 中英双版+全版本矩阵；
  Gitee 镜像收尾完成（当日）：此前免费配额 1024MB 阻塞（仓 1183MB）解除后全量 refs 推送
  成功，10 分支/tag SHA 对齐 + 10/10 Release 标题正文对齐（补建 v12.9-mars、对齐 v12.9
  正文）；**默认分支陷阱**：Gitee 默认分支停留在首推分支（11.6），镜像收尾须显式 PATCH
  修正为 main（form 编码，JSON body 报 name is missing）；纯源码仓无二进制附件，Gitee
  自动附带源码包（zip/tar.gz 实测可下载），未触发「正文挂 GitHub 链接」替代策略。
- 2026-12-24：v12.9 版本线接入（新约定 §1A 单分支模型首版）：分支 `v12.9` =
  上游 tag 基线孤儿导入 + 适配增量提交（不再建伴生 -mars 分支）；编译 136/188、
  运行 120/188（四态：支持 119 / 转支持 1 / 不支持 68）；Gitee 镜像同步；
  harness 新增 culibos 空桩与 __macro_htcc.h 补链两项环境修复（见下）。
- 2026-12-22：8 分支 tag 与 Release 全部就位（各分支 README 含覆盖率报告）；
  从 Features「无 tag」升级为 Release 登记；维护技能建立。

## SDK 兼容

各版本线（11.6/12.8/12.9/13.2/main）按对应 SDK 的 cu-bridge 兼容面校准；新 SDK 发布须重跑
harness 覆盖测试并更新分支 README 覆盖率章节。

## 待验证 / 已知缺口

- [x] v12.9 无 CUDA-13 API 增量（CTX 4 参/CUFFT 新枚举/UMP cudaMemLocation 均不存在；
  UMP 预取为 3 参调用 SDK 默认可编译）——v12.9 基线零源码补丁实证（2026-12-24 真卡）
- [x] culibos 空桩与 __macro_htcc.h 补链有效性——v12.9 simpleCUFFT_callback /
  fp16ScalarProduct 真卡编译通过实证（2026-12-24）
- [ ] mock nvcc/gnu 包装模式晋升 offline-build 候选：当前 1/2（cuda-samples）；
  待第二个 cmake 树项目复现后晋升（§0.11 跨项目门槛）
- [x] warp64 修复集全版本线复验闭环（2026-12-25）：① 静态等价——5 个 -mars 分支修复
  文件跨分支逐字节一致（v12.9 拆分前后一致，真卡运行记录直接对应当前树）；
  ② 编译复验 19/19 PASS（拆分后树 × 真实 htcc 工具链；simpleOccupancy 上游 main 已
  移除，main-mars 3 用例外其余 4 用例×4 线）；③ 真卡运行记录 19/19 pass（历史全量，
  证据归档 analysis/warp64-recompile-2026-12-25.jsonl）。修复集无需再回灌——各 -mars
  分支自始即含同款修复，v12.9 线为最晚接入而非修复来源反转。
- [x] warp64 修复集 12.1 线复用——12.1 基线与 11.6 基线 9 修复文件逐字节一致（md5
  核验），修复集直接复用成立（2026-12-27 静态核验；真机运行记录见 12.1-mars 分支
  四态清单）
- [x] cuSolverDn_LinearSolver -lnvJitLink 遗留标志——12.1 make 树移除后真机
  build+run 双 pass（2026-12-27 定论）
- [x] libnvJitLink / nvJitLink.h 平台缺口入 GAPS 台账候选——已落定（2026-12-27）：
  sdk-patches GAPS #24 全面落定（libNVVM 同族合并判定经新立 #24 条目承载，双段口径
  PR#5 已合并）；死路结论 DE-001（LTOIR 段）/DE-002（libNVVM 段）入册，DE-004（NV
  PTX/CUBIN 输入消费）入册——平台台账 KNOWN-DEAD-ENDS.md；shim 补丁族 PR#8 已合并，
  生产化细化在跑。jitLto 样例真缺口（nvJitLink.h file not found）由 GAPS #24 规避
  口径承载（遗留 -lnvJitLink 标志移除，真机 build+run 双 pass 已验证）。
