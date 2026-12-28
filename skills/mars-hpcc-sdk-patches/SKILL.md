---
name: mars-hpcc-sdk-patches
description: 维护 mars-hpcc-sdk-patches 仓库（Mars HTHPCC SDK 边界修复与补丁库）：GPU driver/SDK 不支持时的模块支持补丁开发——缺口三分类（头文件级可修/自研源码线可修/死路诚实门控）、main 开发线 + sdk-<版本> 分支/tag/Release 版本模型、补丁族组织规范（幂等 marker）、探针协议（缺口消失自动告警转支持）、GAPS.md 台账与平台技能缺口队列互链、厂商平台级更新后的重定界纪律。触发词：SDK 补丁仓、sdk-patches、边界修复、平台补丁维护、缺口台账、TransformReduce 手术、iota-diff、mars-compat、visibility preset、int128 规避、FP8 门控配方、探针定界。
---

# mars-hpcc-sdk-patches —— SDK 边界修复与补丁库维护

> 维护 `mzyuan-metax/mars-hpcc-sdk-patches`——SDK 无源码可迭代前提下的**边界修复资产仓**：
> 当 GPU 的 driver/SDK 不支持某能力时，以补丁（头文件覆盖 / staged 模板库补丁 / 构建侧门控）
> 开发模块支持，并以探针沉淀黑盒定界证据。

## 定位与适用面（先读）

**何时用本技能**：移植/开发中遇到 SDK 组件能力缺口（htcc 编译器 / hcThrust / hcCUB /
hcTriton / hc_runtime / 驱动行为），需要①找已有补丁/配方、②开发新补丁、③定界新缺口、
④维护缺口台账时。

**前提（用户约定）**：补丁开发以**厂商平台级更新**为基线——SDK/驱动版本是公共变量，
补丁结论绑定验证时的 SDK 版本；厂商发布平台级更新（新 SDK）后必须重跑探针套件、
重新定界，**旧结论不自动外推**。

**与 SDK 的关系**：不改 SDK 二进制、不注入 SDK 安装树——补丁统一安装到
**`/opt/hpcc-patches`**（项目使用此路径），消费项目经 include 路径 / PYTHONPATH /
CMake 门控接线（env.sh 或 /etc/profile.d 标记块注入）。

**触发条款（`mars-hpcc-github` §0.11，2026-12-25）**：项目移植或测试中缺少
**平台级功能实现**时，不得只留「已知限制」——转入本补丁开发流程（三分类 → 探针 →
补丁 → 真机验证 → 版本分支发布）。
**归属标注**：消费本补丁仓能力的项目必须在 `PORT-DIFF.md` / `KNOWN-ISSUES.md` /
`PORT-HISTORY.md` / AGENTS.md 显式注明「此部分在平台补丁 `mars-hpcc-sdk-patches`
中维护」（含补丁族名、版本分支/tag、安装路径 `/opt/hpcc-patches`），不得写成项目
自身适配成果；未标注视为归属不清，§8 回归门禁不予通过。

**dsh 共享**：项目副本在 `mars-hpcc-agents/dsh/mars-hpcc-sdk-patches/`（会话可直接
读写；与权威源双写，以 git 仓为准）。

## 仓库与版本模型

**sdk-patches 有独立版本号**（`0.x.0`，`VERSION` 文件单一递增线，跨 SDK 连续演进，
与 SDK 版本解耦）。每次发布 = 「小版本号 + SDK 版本」二元身份，`.run` 名编码两者：
`mars-hpcc-sdk-patches-0.x.0-hpcc<SDK版本>-x86_64.run`。

| 维度 | 约定 |
|---|---|
| 开发线 | `main`——补丁族平铺（`patches/<族名>/`，**目录不带 SDK 版本**）+ 探针 + 配方 |
| 独立版本号 | `VERSION` 文件 `0.x.0`（sdk-patches 自有线，单一递增，跨 SDK 连续）；消费方按此引用 |
| 版本分支 | `sdk-<SDK版本>`（如 `sdk-3.10.2.6`）= 该 SDK 的**集成线**——只收该 SDK 的补丁；发布合并入此分支；下一个 SDK 版本更新时建新 `sdk-<新版本>` 分支 + main 转向它 |
| 发布 | 增量式：真机验证通过 → bump `VERSION`（0.x.0）→ `pack.sh` 出 `.run` → 打 tag **`v0.x.0`**（纯小版本号）→ GitHub/Gitee Release（.run + sha256）→ 合并到当前 `sdk-<版本>` 分支 + main；标题 = tag 名，正文 ≤3 句零版本号（`mars-hpcc-github` §2 同等适用） |
| 消费方引用 | 直接按小版本号引用（「install hpcc-sdk-patches 0.x.0」即可运行），**无需等 `sdk-<版本>` 分支整体发布**；族 README / GAPS 记录「fixed in 0.x.0」 |
| 台账 | `GAPS.md`——四态口径（支持/不支持含原因/初判不支持/转支持），与平台技能缺口队列互链 |
| 安装 | `/opt/hpcc-patches`（用户约定）；`include/` + `standin/` 安装态布局；`.run` 发布（`scripts/pack.sh`，VERSION + SDK_VERSION 注入 fail-fast）+ `uninstall.sh` 纯净卸载（manifest + profile.d 标记块） |

**发布流程**（增量，非一次性切分支冻结）：补丁真机验证通过（记录入族 README）+ 探针套件
在目标 SDK 重跑 → bump `VERSION` → `pack.sh` 出 `.run` → 打 `v0.x.0` tag → Release →
合并到 `sdk-<版本>` 分支 + main。同一 SDK 线内可多次增量发布（0.1.0 → 0.2.0 → …）；
新 SDK 版本验证后建新 `sdk-<新版本>` 分支、main 转向它，版本号继续递增。

## 缺口三分类（决定动作）

| 类 | 性质 | 动作 | 示例 |
|---|---|---|---|
| ① | 头文件级可修（模板库以头文件发行） | 头文件补丁 + 幂等 apply 脚本入 `patches/` | TransformReduce 等价手术、CCCL iota-diff、mars-compat 覆盖头 |
| ② | 自研源码线可修（triton-mars / llvm-mars 树） | 探针定界 + 修复落源码树，本仓收指针与验证记录 | hcTriton codegen 缺口（shfl.sync/tl.trans/bf16 tl.sum） |
| ③ | 硬件/内核/发行面 | 诚实定界 + 门控配方入 `recipes/`，不产补丁 | cuFile/GDS 死路、FP8/FP4 硬件缺失 |

## 补丁组织规范

1. 一族一目录 `patches/<族名>/`，必含 `README.md`（目标缺口 / 应用方法 / 验证记录 /
   来源项目与提交）；
2. apply 脚本**幂等 + marker 防重入**（`MARS-PATCH-*` 惯例，见 `cccl-iota-diff`）；
3. 跨版本通用构建侧规避进 `recipes/`（不绑版本）；
4. 实证闸：未真机验证的猜想不得入 `patches/`，只能进 GAPS.md 待验证区。

## 探针协议（四步）

最小复现（剥离项目依赖）→ 边界定界矩阵（类型×维度×路径×编译选项逐格）→ 真卡取证
（原始输出落盘 `evidence/`）→ 回归门禁（SDK 升级/补丁应用后复跑；**缺口消失自动告警
「转支持」**——xfail 跟踪先例 `probes/probe-tltrans-store/`）。

纪律：真机 GPU 测试周期闭环（部署→占用→测试→释放，ht-smi 复核）；禁抢卡；
CPU 密集编译限核降优先级（`mars-hpcc-offline-build` 同口径）。

## 与平台技能的联动（双向互链）

- **技能 → 仓**：dev-cpp / dev-libraries / dev-frameworks / dev-overview / gpu-specs /
  offline-build 的「待验证 / 已知缺口」条目登记缺口结论，资产化条目回链本仓补丁族/配方；
- **仓 → 技能**：GAPS.md 每项标「技能台账」列指向对应技能缺口节；补丁验证/探针结论
  出来后**双写**（本仓 + 平台技能），按 `mars-hpcc-github` §0.10 反哺纪律执行；
- 新缺口入册流程：现象/根因假设/定界证据（真机）/影响面/规避 → GAPS.md + 技能缺口节。

## 红线与审计

- 推送前 `mars-hpcc-audit` 全树门禁（禁串子串级 / X 系型号全树零 / README 零 SDK 版本
  号——`≥` 约束形式豁免 / 零运维信息）；
- commit / release notes 零版本号；SDK 版本由版本分支/tag/AGENTS.md §1 承载；
- 架构编号仅限补丁/构建文件（技术口径）；README 中英双版（§1A main 约定）；
- 双仓提交：GitHub（全量规范 + Projects 回写）+ Gitee 镜像（只代码/tag/Release）。

## 已验证基建（真机闭环，2026-12-25）

- **`.run` 打包/安装/卸载闭环**：`scripts/pack.sh`（SDK_VERSION 注入 + fail-fast + 占位标识
  门禁）→ 自解压 `.run` → `preflight.sh`（驱动 + SDK 探测）→ 安装 `/opt/hpcc-patches`
  （manifest + `/etc/profile.d/hpcc-patches.sh` 标记块）→ `uninstall.sh` 纯净卸载。
  真机实证：安装 RC=0 / 卸载 RC=0 / 目录与 profile.d 文件均纯净清除 / `.installed` 含
  tree_sha256 完整性校验和。
- **preflight SDK 探测须用 `find` 自遍历，勿用 shell 变量拼接路径 + `[ -x ]`**：部分共享
  真机上「变量拼接路径的访问测试」**确定性失败**（同路径字面量/单变量成功、`"$d/$c"` 拼接
  恒失败，连 `ls`/`find` 式遍历除外——环境级异常，非瞬态、非特定变量名）；`find` 自行
  遍历路径不受影响，`-L` 跟随符号链接（`/opt/hpcc` → `/opt/hpcc-x.y.z`）。`HPCC_SDK_DIR`
  环境变量为自动探测不可靠时的可靠通道。
- **echo 内变量须 `${}` 包裹**：变量后紧跟全角标点（如 `（`）时 `$var` 会被多字节字节
  吞进变量名致展开为空（preflight 首版 `[OK] SDK 在位（$SDK_DIR）` 误判 MISS 的根因）。

## 已验证基建（探针 + 版本切割，2026-12-25）

- **5 探针全建 + 真机取证**（`probes/`，GAPS 映射）：
  - `probe-visibility-propagation`（#8）：host-only 最小复现**不触发**→定界收窄（真实触发待 CUDA 路径）；
  - `probe-int128-expr-matrix`（#7）：孤立 int128 全格**不触发**→定界收窄（需库头实例化链）；
  - `probe-asm-constraint-matrix`（#6）：**确认+扩展**（仅 `r` 识别，l/h/f/d 全拒）；
  - `probe-tuple-assignment-wall`（#9）：最小 tuple 操作**不触发**→定界收窄（需复杂实例化链）；
  - `probe-bf16-tlsum`（#2）：**缺口复现**（bf16 败于 MLIR→LLIR / fp16 正常 / fp32 累加规避有效）——可作回归门禁。
  - **元发现**：#7/#8/#9 缺口均**上下文依赖**（非原语级不支持）——最小复现不触发，回归门禁须用实际库上下文。
- **首个 SDK 版本切割完成**：`sdk-3.10.2.6` 分支 + 同名 tag + Release（GitHub+Gitee 双仓，`.run` + `.sha256` 附件）；
  5 补丁族 README 回填验证记录（切割前置满足）；`.run` 安装/卸载闭环真机实证。

## 待验证 / 已知缺口

- [ ] #7/#8/#9 缺口根因深挖（最小复现不触发→需原项目实际失败 TU 最小化：cuml W-C1 / cugraph W-GV-W-SORTZIP / cudf P86 CUDA 路径）；
- [x] ~~hcFaiss 选型口径~~（**已解决 2026-12-25**：厂商 GPU 包 `hpcc-hcfaiss-1.10.0` 真机验证
  GPU 4/6 PASS——Flat/IVFFlat/IVFPQ/IVFSQ 与 CPU 逐位一致，HNSW/独立 SQ 无 GPU clone；
  选型口径落 faiss-mars COVERAGE §3.1.1 + GAPS #13）；
- [ ] preflight「变量拼接路径访问测试恒失败」异常的确切根因（共享真机环境级：疑似监控/
  沙箱层对 stat/access 的拦截）——已用 find 自遍历规避；如需根因须 deeper 主机侧排查；
- [ ] 指令层定界（独立工作项，**稍后启动**）：htcore 目标有效内联汇编指令集 + 约束组合
  （GAPS #6 指令轴）；**处置方向已登记** = PTX→ROCm C++ 移植替代
  （`recipes/ptx-rocm-cxx-substitution.md`，用户确立 2026-12-25）。
- [ ] GAPS #25 htkw type:21（`HT_QUEUE_COMPUTE_MQL`）队列块创建争用——**定界完成**
  （2026-12-28 真机：20 行 C 探针剥离 vllm/torch 复现同签名；争用对端需完整推理
  服务器足迹，最小/准最小画像 21+3 格全 CLEAN；内核 `gpu_sched_timeout` 耗尽 →
  ETIMEDOUT → 用户态重试风暴不收敛 → 无超时等待，进程不可自行终止；高发窗口 =
  对端进程退出期）；门控配方 `recipes/htkw-queueblock-teardown-contention.md` 已入库
  （teardown 错峰/停对端判别/硬退出策略，env 旋钮门控禁默认启用）；**需厂商跟进**：
  重试预算耗尽应失败返回（进程可终止性，P0）+ 驱动侧队列块资源语义定界；跨框架同
  签名（vllm issue #4 / sglang / llama.cpp backlog）；证据 `probes/probe-htkw-queueblock-contention/`（REPORT.md 行级）；
- [ ] GAPS #26 无可见设备 `hctlassExHandleCreate` segfault——**复现确证**（最小复现
  `probes/probe-noh-device-segfault/`），③类厂商二进制无源码；消费侧设备可见性
  预检门控（配方与 #25 同文件附节）；**需厂商跟进**：构造路径失败检查（应返回
  `HCTLASS_EX_STATUS_*` 优雅失败）；已入 KNOWN-DEAD-ENDS DE-005；
