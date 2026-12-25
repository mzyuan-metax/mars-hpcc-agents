---
name: mars-hpcc-torch
description: 框架级源码（PyTorch/大型框架）移植到 Mars HTHPCC（Mars X201 GPU / hpcc SDK）的完整方法论：命名空间适配（maca/MetaX→hpcc/Mars、CUDA 兼容语义保留）、离线真卡构建（cu-bridge nvcc→cucc→htcc）、版本命名（+mars<SDK 版本>）、算子适配（hctlass）与功能缺口处置、验证门禁（CA-1/CA-2/算子精度/框架测试/一致性对照）。触发词：pytorch mars 移植、torch hpcc 移植、PyTorch 离线构建、框架移植 mars、大型框架移植 hpcc、mars-hpcc-torch、PyTorch 移植 Mars X201、torch hpcc 构建。
---

# mars-hpcc-torch —— 框架级源码移植 Mars HTHPCC 完整方法论

把上游开源框架（以 PyTorch 为范式，方法论适用于大型 C++/Python 混合框架）移植到 Mars HTHPCC 软件栈（Mars X201 等 GPU、hpcc SDK、编译器 htcc、通信库 hccl、cu-bridge CUDA 兼容层），并完成 **构建 → 算子 → 框架 → 一致性 → 门禁** 全链验证。

## 核心结论

> **框架移植 = 系统化命名适配 + 构建链对齐 + 版本命名对齐 + 算子缺口处置 + 门禁验证，而非重写。**

两条不变式（贯穿全程）：

1. **`torch.cuda` 设备命名空间保留**——Mars 栈是 CUDA 兼容生态的命名空间换皮版本，cu-bridge 呈现 CUDA 接口（如 11.6）；`.cuda()`/`torch.cuda` 是标准框架 API 语义，**不改名**。底层栈名替换只发生在框架自身命名空间（maca/MetaX/mc/mx → hpcc/Mars/hc/ht）与 SDK 符号层。
2. **官方参照包（wheel-only 发布包）= 一致性基线**——框架官方对同版本 Mars 栈的 wheel 发布包是移植的对标物：版本命名（CA-1）、torch.ops schema（CA-2.1）、符号面（nm 对照）、行为差异（docstring 不符项归因）均以它为基准；自编译产物与参照的行为一致性是发布判据，不是可选项。

## 何时用 / 不用

**用**：拿到上游框架某版本 tag 源码 + 官方 Mars 参照包，需要移植到 Mars HTHPCC 并走完整验证/发布门禁；已有上一版适配（如 2.10→2.13 这类版本升级移植）需要三方合并复用适配层。

**不用（转其它技能）**：
- 单包/小型项目离线真卡编译运行 → `mars-hpcc-offline-build`
- 纯 maca→hpcc 符号批量替换（无框架级流程）→ `maca2hpcc` / `mars-hpcc-convert`
- vLLM 移植 → `mars-hpcc-vllm` / `mars-metax-vllm` / `metax`
- 移植完成后的运行时使用/调优 → `mars-hpcc-dev-frameworks` 等 dev 技能

## 与其它技能分工

| 技能 | 角色 | 与本技能关系 |
|---|---|---|
| `maca2hpcc` / `mars-hpcc-convert` | 通用 maca→hpcc 符号盲替换 CLI（scan/apply/verify） | S2 命名适配的**执行工具**，直接引用不重复 |
| `mars-hpcc-offline-build` | 离线真卡机编译运行通用流程（依赖准备/传输/venv/真卡测试） | S3 的通用底座；本技能补 PyTorch 特有构建入口与口径 |
| `mars-hpcc-vllm` / `mars-metax-vllm` / `metax` | vLLM 专属移植管线 | 同方法论不同框架；规则集口径有差异（见 references/mapping-rules.md 警示），不可互搬 |
| `mars-hpcc-dev-frameworks` 等 dev 技能 | hcPyTorch 等运行时使用/调优 | 移植完成后的下游 |

## 核心流程（六段 SOP + S7 注记）

### S1 基线与参照

1. **上游基线**：官方框架目标版本 tag 源码独立成提交（可追溯、可与适配 diff 分离）。
2. **参照包解析**：官方 Mars wheel-only 包解包分析——wheel 清单与命名规范、Python 面/头文件与源码树的对照基线（逐字节对齐是强证据）、版本戳口径（git_version 等元数据差异白名单）。
3. **历史适配层三方合并**（版本升级移植）：`base=上一版上游`、`ours=新版上游`、`theirs=上一版适配成品`，逐文件三方合并、冲突逐处解决；上一版工具链适配（编译器开关/命名修复）移植到新版。 版本生成脚本（本地版本段注入）若在新基线侧无对应文件，会保留 theirs 的旧标识格式——合并提交后核对其输出符合当前命名规范（见 references/pitfalls.md C11）。**合并后核验三件**：冲突文件括号配平扫描（hunk 边界丢括号，C12）+ 版本脚本输出核对（C11）+ 适配层带入的较新版本 API 引用扫描（B18）。
4. **参照 wheel overlay 对齐**（可选强证据路径）：把参照 wheel 内 Python 面/头文件 overlay 回源码树，保证与官方发布逐字节一致（含新版新特性）。

### S2 命名适配

1. **映射规则**（完整表见 `references/mapping-rules.md`）：`maca→hpcc`、`MCCL/mccl→HCCL/hccl`、`mx*→ht*`、`mc*→hc*`、`MetaX→Mars`、`mxcc→htcc`、`mxsml→htsml`、`/opt/maca→/opt/hpcc`、`/dev/mxcd→/dev/htcd`、`mx-smi→ht-smi` 等；先长后短精确替换 + 词首前缀正则。
2. **保护项与 DNR**：官方测试变量（如 `macademia`）、非厂商 token（`MX_SCALE`/`mxfp4` 类浮点格式术语、`mxn` 类矩阵术语）**不替换**；CUDA 兼容语义 token（`cuda`/`cucc`/`cu-bridge`/`sm_80`/`threadIdx` 等两栈共用）**保留**。
3. **跳过项**：二进制文件、内嵌 base64 的大文件、`.git/` 内容。
4. **USE_HPCC 设备守卫**：设备侧能力差异用 `#ifdef USE_HPCC` / CMake 选项门控（构建入口统一触发），门控改动复核必附**预处理器配平计数**（#if*/#endif 逐文件核对——单 TU 编译通过不能替代）。
5. **语言标准**：设备侧 C++17（cu-bridge 呈现的 CUDA 版本方言上限）、宿主侧 C++20（经 `-Xcompiler` 透传）——上游若升级 C++ 标准需按此拆分。
6. **launcher/分派语义核对**：GPU kernel launcher 替换（opaque/nocast vs dynamic-cast 等）必须核对分派语义——**案例（where P0）**：迁移时把 `gpu_kernel_opaque`（位级选择）误换 dynamic-cast launcher，fp32→uint32 值转换产生 `max(0,trunc(x))` 型系统性损坏；此类静态审查易漏、靠算子精度矩阵抓住。修复=回归基线 launcher；教训=分派语义核对入评审清单。

### S3 离线构建

1. **编译链**：cu-bridge 提供 CUDA 兼容链——`nvcc` 接口 → cu-bridge `cucc` 包装器 → `htcc` 设备编译器；`CUCC_PATH=$HPCC_PATH/tools/cu-bridge`。注意 **htcc 位于 `$HPCC_PATH/htgpu_llvm/bin/`**（不在 `bin/`，后者是运行时工具），PATH 未配时 `which htcc` 失败≠SDK 缺件。
2. **构建入口**（PyTorch 范式）：`hpcc_tools/build_and_run.sh --hpcc_path <sdk> --py_setup_cmd bdist_wheel --max_jobs <N>`；内部口径 `CUCC_CMAKE_ENTRY=2`、`CUCC_TARGETS=htcore1000`（目标架构，可按机型覆盖）。包装脚本模式（离线依赖注入+日志+硬门槛核验）可复用。
3. **离线依赖**：Python 3.12（cp312）venv + `pip install --no-index --find-links <deps>`（构建依赖与运行依赖分别凑齐；缺包清单先跑一遍 dry-run 收齐）。
4. **硬门槛**：构建脚本必须防「骨架 wheel」——make 失败仍 exit 0 并打包空壳是真实发生过的坑；门槛 = wheel 存在 + 体积下限（如 >100MB）+ verify 脚本非零退出即失败。 同族变体：configure 失败后残留半配置 build/ 目录（CMakeCache），重跑跳过 configure 直接产出骨架 wheel——重跑前必须 `rm -rf build dist`（见 references/pitfalls.md B15）。
5. **防假 PASS 三步核验**（产物可信）：① make/构建 RC=0；② 关键 `.so` mtime 新鲜度（确系本轮重编）；③ nm 对照新符号/修复符号在位。
6. **include 路径**：宿主 g++ 编译的 TU 需要 SDK include 全子目录（头文件可能位于 `include/<子目录>/`，如运行时头在 `include/hcr/`）；htcc 有内置路径兜底、g++ 没有——报「缺头」先查子目录而非判 SDK 缺件。
7. **上游子模块完整性检查**：上游新版本线可能在 cmake 前置步骤新增「子模块目录必须含 CMakeLists.txt/LICENSE 等，否则 FATAL_ERROR」检查（遍历 .gitmodules 全部 path）；移植构建树常有意不物化无关子模块（Android 专用/CPU 专属库等）→ configure 即失败。处置：按 .gitmodules 对应 gitlink pin 物化命中目录（离线机经传输注入上游 tarball），仅物化检查命中目录、不必全量；若该子模块自身构建仍缺嵌套子模块，按嵌套 pin 逐个物化或评估关闭对应特性开关（见 references/pitfalls.md B14）。

### S4 版本命名

1. **机制**：`PYTORCH_HPCC_VERSION`（或等价环境变量，默认=SDK 版本）经版本生成脚本注入 PEP 440 本地版本段 `+mars<版本>`；基础版本来自仓库版本文件。
2. **产物**：`torch-<上游版本>+mars<SDK版本>-cp312-cp312-linux_x86_64.whl`——与官方参照包命名**精确一致**（CA-1 判据）。
3. **接口口径对齐**：cu-bridge 呈现的 CUDA 接口版本、cudnn 版本等随参照包核对（不一致会导致行为/符号差异）。
4. **元数据预期差异白名单**：git_version 戳（源码 commit 必然不同）、构建路径/时间戳、RECORD 哈希等天然差异项预先登记为 expected，避免一致性核验误报。
5. **本地版本段归一化口径**：wheel 本地版本段中的 `-` 分隔符会被 setuptools 在**文件名与 METADATA** 中归一化为 `.`（如本地段 `torch<X>-hpcc<SDK>` → 文件名/METADATA `torch<X>.hpcc<SDK>`），而安装后 `torch.__version__`（来自构建期生成的 version.py）保留原始连字符标识——「文件名/METADATA 匹配」类门禁的预期名按归一化形态书写（或模式匹配），「安装后版本」类验证用原始标识（见 references/version-and-gates.md §2.1、pitfalls C10）。

### S5 算子适配与功能缺口处置

1. **hctlass 实做路径**（净新增益机会）：Mars hctlass 库（如 `hctlassGemmScale` WQUANT4 groupwise）可实做上游依赖 NVIDIA PTX 的算子。**案例（int4mm）**：参照 wheel 的 int4mm 本身即缺口（运行时报错），自行为 hctlass 实做 + 真卡验证（24/24）= 超参照基线的净新增益；ground truth 用 **CPU 参考实现**（语义与上游路径逐行一致的 C++ 参考），不是参照 wheel。
2. **功能缺口三分类**（逐缺口定性，决定处置）：
   - **硬件限制**：如 fp8×fp8（RowwiseScaledMM/ScaledGroupMM）——Mars 硬件不支持、上游为 sm90 专用 → 文档化缺口；
   - **架构限制**：如 AsyncMM 深绑 sm90 TMA warp-specialized cooperative gemm + sm90 kernel scheduler，sm80 设备不可 port；通信侧还缺 NCCL 风格细粒度 chunk-signal/wait 原语 → 文档化、待栈成熟；
   - **SDK 能力缺口**：如 GroupMM bf16 fast path（hctlassContiguousGroupedGemm 不支持 bf16×bf16）→ fallback 路径保可用（数值正确、性能降级）+ 向 SDK 方提需求。
3. **处置规范**：stub/fallback 必须**干净降级**（TORCH_CHECK/ValueError 明确报错、消息注明过渡态与根因口径——勿写「待某源即可解」类失准口径误导维护者）；**schema/注册保持**（CA-2.1 不受影响）；逐缺口文档化（根因/决策/影响）入交付报告。
4. **hctlass 实做已知坑**（详表见 references/pitfalls.md）：hctlass 头须先于 ATen/cuda_bf16 包含（cu-bridge shim 宏会禁掉 bf16 转换算子）；输出经 `ptr_C` 传递（非 ptr_D）；K%128==0 与 N%64 需 host padding；WQUANT4 groupwise 有 qGroupSize 上限（≤128 实证）。

### S6 验证门禁

1. **CA-1 版本命名**：产物名/METADATA/`torch.__version__`/SDK 版本字段与参照包精确一致；元数据预期差异走白名单；注意本地版本段归一化口径——文件名/METADATA 与安装后 `__version__` 可能形态不同（S4.5）。
2. **CA-2 函数/符号覆盖**：torch.ops schema 与参照全等（实证案例 4362=4362）；dir 公共面全等；内部下划线属性差异按基线树差异定性。
3. **算子精度（G2 范式）**：算子矩阵 × dtype（fp32/fp16/bf16）× shape（S/M），**GPU vs CPU 参考**、容差分级（TF32 关闭保公平）；偏差项逐一定性（脚本缺陷/容差标定/真缺陷）；稳定性套件（大 matmul/长循环 nan/显存泄漏/多卡/分布式冒烟）。
4. **框架测试（G3 范式）**：API P0/P1 分级 + 应用场景（训练/推理/checkpoint 往返）+ 覆盖率（行覆盖/算子矩阵）；失败逐条定性闭环。
5. **一致性对照（vs 参照 wheel）**：nm 符号对照（frontend 类排除面=0、缺口符号族全分类零未归因、条目差全归因）；**cu-bridge 映射 API 的 nm 探针必须探 hccl\* 目标符号**（nccl\* 名可能是 static inline wrapper、从不是动态符号）。
6. **docstring/行为不符项归因法（R22 模式）**：参照环境**独立复现** → 源码级归因（native C++ / Python wrapper / 迁移 diff 触碰面）→ 定性（上游原生/参照固有/迁移引入）→ 运行时抽查留痕；G3 用例**禁止**以上游 docstring 期望为断言（会双伪失败）。
7. **质量门禁与审批**：证据逐项核验 + 独立抽检（P0 复核+抽样复跑）+ 安全合规（密钥扫描/许可证/依赖登记/校验和）+ 多角色签署；**审批不 bypass**。

### S7 发布（注记——下游 org-specific，简短）

移植方法论止于 S6 门禁；发布为下游组织特定步骤，引用 release runbook 模式：push 审批锁定的分支/tag（**tag 命名与用户/组织约定对齐**，如有的用户要求不带 v 前缀）→ GitHub/GitLab release + 产物附件 → 产物归档 + SHA256SUMS 校验和链 → 发布记录（含审批副本与回滚预案）。发布前复验产物 sha256、大文件传输后接收端必须重算（0 字节损坏件真实发生过）。

## 已知坑 top-21（详表见 `references/pitfalls.md`）

1. **hctlass 头包含顺序**：cu-bridge `cuda_bf16.h` 无条件 `#define __HPCC_NO_BFLOAT16_CONVERSIONS__` → hctlass 头必须先于 ATen/cuda_bf16 链包含，否则 SDK 自家 kernel 的 `static_cast<float>` 编译失败（SDK 级宏冲突，include 顺序规避）。
2. **TORCH_FN/yaml 注册 = 加载期地址物化**：yaml dispatch 注册的 kernel 符号缺席 → dlopen 失败 → `import torch` 必败（构建「成功」也不代表可用）；符号扫描必须含 yaml + 显式注册 + 全树 C++ 引用三面；stub 保注册是标准处置。
3. **make 假 PASS**：make 失败仍打包骨架 wheel——硬门槛（体积下限+verify）+ 防假 PASS 三步（RC/mtime/nm）。
4. **静默失败编译开关**：如 `-htgpu-hoist-else-arrive=true` 使 htcc 静默退出 0 且不产 .o，到链接期才暴露——可疑开关逐 TU 隔离验证。
5. **include 子目录缺头误诊**：SDK 头在 `include/<子目录>/`（运行时头在 `hcr/`）；「全系统找不到头」先查子目录与符号链接（`find` 不跟随 symlink 会误报 0 文件）。
6. **盲替换误伤**：子串替换伤自然词/术语（`mxn` 矩阵术语、tokenizer 词表类）——保护清单 + 长串优先 + verify 残留扫描 + 自然词专项抽查。
7. **launcher 分派语义**：opaque/nocast vs dynamic-cast 分派差异产生值转换损坏（where P0 案例）——分派语义核对入评审清单、算子矩阵全量兜底。
8. **vendor 世代漂移**：树内 vendor 子模块（kineto 类）世代旧于参照（2.10 vs 2.13）→ 枚举/接口对齐修复；调用点签名以参照 wheel 对齐版为准。
9. **venv 污染**：构建 venv 与测试 venv 分离（构建污染禁用测试）；HPCC_PATH 是部署契约（未设则运行时崩溃类问题）。
10. **NCCL 表面缺口门控**：cu-bridge 对 NCCL 新特性表面处置不一致（有的真缺、有的是 inline wrapper 转调实有符号）——逐符号 nm 探 hccl\* 目标定论，真缺才门控降级。
11. **构建 wrapper 吞退出码 → 门禁假 PASS**：cu-bridge `cmake_hpcc` 使 make 失败仍 BUILD_RC=0、wheel 打包旧库（mtime 陈旧）——门禁三件：RC + **日志级 `\] Error [0-9]+` 检测** + 关键 .so mtime/内容抽检（2.15 r22 实证）。
12. **新版构建系统迁移暗坑（2.15+ scikit-build-core）**：`_C` 等扩展模块的 install 规则仅 `if(SKBUILD)` 生效——setuptools 路径构建的 wheel 缺 `torch/_C*.so`（import 必败）；须补非 SKBUILD install 规则，wheel 硬门槛加关键扩展模块存在性检查（2.15 r19→r20 实证）。另：切 cmake 开关（USE_DISTRIBUTED 等）后 CMakeCache 残留旧值不自动 reconfigure——sed 缓存 + touch CMakeLists 强制重配置。
13. **wheel 本地版本段 PEP 427 归一化**：本地版本段中的 `-` 分隔符在 wheel 文件名与 METADATA Version 字段被归一化为 `.`，安装后 `__version__` 保留原始连字符——「文件名/METADATA 匹配」门禁按归一化形态写预期名（或模式匹配），「安装后版本」验证用原始标识（C10）。
14. **上游子模块完整性检查阻断 configure**：新版本线遍历 .gitmodules 全部 path 检查「目录须含 CMakeLists.txt/LICENSE 等」，未物化子模块（Android 专用/CPU 专属库等）即 FATAL_ERROR——按 gitlink pin 物化命中目录，仅物化检查命中的（B14）。
15. **失败 configure 残留 build 目录 → 骨架 wheel**：半配置 CMakeCache 使重跑跳过 configure、make 报「No rule to make target install」、setup.py 仍 exit 0 打出十几 MB 空壳 wheel——重跑前必须 `rm -rf build dist`（B15；与 #11 同族但触发路径不同：configure 残留 vs make 失败被吞）。
16. **三方合并后版本标识脚本滞后**：版本生成脚本在新基线侧无对应文件 → 保留 theirs 旧标识格式——合并提交后核对版本脚本输出符合当前命名规范，不符则单独 fix 提交（C11）。
17. **profiling 子模块世代对齐（kineto 类）**：上游把 profiling 子模块改回 gitlink pin 后，pin 版元数据字段目录/CUPTI 世代（12.x）新于 SDK hcpti（~11.6 世代）→ 字段级降级（同步事件 id 宏占位/哨兵值/barrier 门控）+ 编译定义传播到该子模块 CMake（否则树内 #ifdef 门控全失效）+ shim 移除新版 pin 已不存在的活动类型引用；**嵌套依赖（fmt/googletest/json/dynolog 类）不随 tarball 物化，需按 pin 逐个带入**（B16）。
18. **通信新后端版本缺口（nccl2 类）**：上游分布式重构出的新后端引用更高版本通信库 API/config 字段，而目标栈版本码虚高（满足阈值门控）但实际缺这些 API/字段 → 逐 API/字段 `!USE_HPCC` 门控或映射目标栈对应物；**API 面以 nm 探 libhccl.so 实符号定论（勿信版本头）**；传统后端路径仍可用时缺口只是子集限制（分布式冒烟兜底）（T9/T7/C2）。
19. **新驱动类型门控（CUtensorMap/TMA 类）**：CUDA 12+/新架构驱动类型（TMA 描述符路径）在 cu-bridge 呈现的兼容运行时无 → `!USE_HPCC` 门控定义块 + 调用点干净报错（保 schema；架构限制类，与 AsyncMM 同族决策）（B17）。
20. **跨版本 API 缺口**：适配层（自较新版本线引入）引用目标版本没有的工具类型/函数（如更新版的容器工具） → 以目标版本可用构造等价替换；**合并时扫描适配层带入的较新版本 API 引用**（B18）。
21. **三方合并括号/宏伪影**：合并 hunk 边界丢闭合括号（编译期 expected ';' 才暴露）；上游把共享 case 宏由限定改非限定 → hpcc 路径复用该宏的列表失配 → 目标路径专用限定宏 + **合并后对冲突文件做括号配平扫描**（粗计 {}/()，基线对照过滤 #if 双分支伪报）（C12）。

## 文件导览

- `references/mapping-rules.md` —— 命名映射规则完整表 + 保护项/DNR/前缀规则 + 跨项目口径警示
- `references/pitfalls.md` —— 坑点详表（构建链/算子/命名替换/一致性/工具链五类，每条=现象/根因/处置/实证来源）
- `references/version-and-gates.md` —— 版本命名口径 + 验证门禁判据（CA-1~CA-4/G2/G3/一致性/防假 PASS/R22 归因法）

## 凭据与安全（铁律）

- 本技能供**本地使用**（`~/.dsh/skills/`，不随任何仓库推送）。
- **严禁**把离线机 IP/密码/内网路径/凭据写进任何会被 git 提交/推送的文件（README/AGENTS.md/仓库文档/日志）——运维知识只留在本技能（本地）。
- 凭据经环境变量或本地凭据文件（600 权限）注入；产物与传输一律 sha256 校验留档。

## 交付检查清单

- [ ] 上游基线独立成提交；参照包结构/命名规范解析归档
- [ ] 命名适配完成：verify 无残留 + 保护项/DNR 核查 + 自然词专项抽查
- [ ] USE_HPCC 门控配平计数核对；launcher 分派语义核对
- [ ] 离线构建硬门槛过 + 防假 PASS 三步（RC/mtime/nm）
- [ ] CA-1 版本命名与参照包精确一致（含接口版本口径）
- [ ] 算子精度矩阵 0 FAIL（或偏差逐条定性闭环）+ 稳定性套件过
- [ ] 框架测试 P0 100% + 覆盖率达标 + 缺陷闭环
- [ ] 一致性对照 verdict=pass（差异全定性：expected/白名单留痕）
- [ ] 功能缺口逐条文档化（三分类定性 + 干净降级 + schema 保持）
- [ ] docstring 不符项按 R22 模式归因（独立复现 + 源码归因 + 抽查留痕）
- [ ] 门禁审批签署（不 bypass）；发布按组织约定执行（S7）

## 常见问题

**Q：`torch.cuda` 命名空间能改成 `torch.hpcc` 吗？**
A：不能（不建议）。CUDA 兼容语义是两栈共用的设计——cu-bridge 呈现 CUDA 接口、框架保留 `torch.cuda` API；改名会破坏生态兼容且违背参照包一致性（CA-1/CA-2 对照物即如此）。只改框架自身命名空间与 SDK 符号层。

**Q：算子行为与上游 docstring 不符怎么定性？**
A：R22 模式——参照环境独立复现 → 源码级归因（native/Python wrapper/迁移 diff 触碰面）→ 定性（上游原生/参照固有/迁移引入）→ 运行时抽查留痕。测试断言不得以上游 docstring 期望为准。

**Q：自编译产物与参照 wheel 有差异怎么判？**
A：先过预期差异白名单（git_version/构建路径/RECORD 哈希等天然差异）；其余差异逐条定性（expected/reasonable/defect），符号面差异用 nm 全分类（零未归因才过）。

**Q：参照 wheel 里有的功能我们缺，怎么办？**
A：先查参照是否真实现（有的参照符号本身是 stub/缺口——甚至可净新增益反超）；再按缺口三分类处置（硬件/架构/SDK），干净降级 + schema 保持 + 文档化。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
