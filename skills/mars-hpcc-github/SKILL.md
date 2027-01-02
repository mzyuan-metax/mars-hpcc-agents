---
name: mars-hpcc-github
description: Mars HTHPCC 移植仓库的全生命周期与 mars/ 目录规范、GitHub 侧发布规范（总维护技能）：移植会话启动门禁与平台技能底座（先加载 mars-hpcc-github/offline-build/convert + 平台技能 + 项目专属技能，经验反哺技能）、适配→功能测试→性能测试→平台特性性能优化→demo→项目规范→回归门禁→发布闭环、分支拓扑（main=最新移植版本线、tag 分支不自动移植）、README 十节规范（概述/特性/功能/提示词/编译/验证/运行Demo/Requirements/Release情况/免责声明，禁 SDK 版本号但允许 HTHPCC SDK ≥ X.Y.Z 最低约束）、测试报告四态与「初判不支持→转支持」机制、mars/ 目录（README/QUICK_START/ENV/PERF/benchmarks/docs/PROMPT/reports/models/ops/samples/tests/plugins/scripts）、AGENTS.md 与版本命名/发布红线、Gitee 镜像、Projects 回写。触发词：生命周期、mars 目录、会话门禁、平台技能、适配、功能测试、性能测试、转支持、回归门禁、README 规范、AGENTS.md、commit 规范、release notes、mars 版本、版本命名、孤儿单提交、禁串审计、推送保护、Projects 维护、Gitee 镜像。
---

# mars-hpcc-github —— 移植仓库的 GitHub 发布与文档规范

Mars HTHPCC 移植仓库（`mzyuan-metax/*-mars` 等）推送到 GitHub 时**一切文本内容**
（commit message、release notes、README、AGENTS.md、源码注释）的统一规范。
迁移/转换/构建本身见上游技能（见分工表）；本技能只管「推到 GitHub 长什么样」。

与其他技能的分工：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-convert` / `mars-hpcc-vllm` / `mars-hpcc-torch` / `mars-hpcc-offline-build` | 迁移、转换、构建、真卡验证（本技能的上游） |
| `mars-hpcc-llamacpp` / `mars-hpcc-vllm` | 各含单项目专属发布约定（本技能是其通用化超集；冲突时项目约定优先） |
| `mars-metax-*` | 厂商侧（MetaX/MACA）适配，与对外发布无关 |
| **本技能** | GitHub 侧：仓库命名/描述 / commit / README / AGENTS.md / Release notes / mars 版本命名 + 发布 SOP + 红线审计 |

## 0. 总铁律（先于一切细则）

1. **禁串红线**：推送到 git 的一切内容（源码、README、AGENTS、注释、release notes、
   commit message、分支名以外的元数据）**不得出现**厂商与源栈标识：
   `metax` / `maca` / `MetaX` / `MXMACA` / `沐曦` / `metax-tech` / `MetaX-MACA` / `mxgpu` 等。
   - **子串级、大小写不敏感**审计（词边界审计会漏：`EMACallback` 含 "MACa" 真实案例；
     `gpuDirectRDMACapable` 同族——均已更名）。已知自然词误报清单见 `scripts/audit.sh`。
   - 对外只呈现**目标栈口径**：`hpcc` / `mars` / `ht` / `htcc` / `hc_runtime` / `htcore`；
     GPU 一律泛称 `Mars GPU`（型号标识见 §0.6）。
2. **版本号规则（2026-12-19 确立）**：**commit message 与 release notes 正文不出现任何版本号**
   ——含上游项目版本（2.6.3 / 0.35.0）、SDK 版本（3.10.2.6）、栈后缀（`+hpcc3.x` / `+mars3.x` /
   `+maca3.x`）、torch 版本（2.13）、内部代号分支名（`0.25.0_release3.8.0`）等。
   - 版本信息只由 **tag 名、Release 标题、分支名（`<version>` / `v0.X.Y-dev`）、
     mars 版本标识（§3）、wheel 文件名**承载。
   - **专有名词含数字不算版本号**：项目/模型/架构名（`FlashAttention-2`、`Qwen3.5`、`htcore1000`）
     是名词不是版本标识，允许出现。
   - AGENTS.md 正文**可以**记录版本线信息（含 mars 版本标识）；**README 不得出现 SDK 版本
     号与 mars 版本标识**——SDK 版本是公共变量（环境级信息，随构建环境变化，不属项目私有），
     由 AGENTS.md §1 / wheel 版本段 / Release 附件承载（§3、§5.2，2026-12-23 新增）；
     本条只约束 commit 与 release notes。
3. **零 CI**：推送前移除 `.github/`（workflows / actions / dependabot / ISSUE 模板 / CODEOWNERS）、
   `.gitlab-ci.yml`、`azure-pipelines.yml`、`.travis.yml`、`.ci/` 等；
   `git push origin --delete dependabot/*` 清已有分支（防 dependabot 噪音 + 上游 CI 必失败白耗额度）。
4. **零运维信息**：离线机 IP/密码、内网路径、迁移规则明细、凭据——只放 `~/.dsh/skills/`（本地、
   不推送），严禁进任何会被 git 提交的文件。凭据经环境变量或 git credential store 注入。
5. **历史即红线**：已推送内容若违反 1/3/4 → 重写为干净单提交 + force push（forks 会扩散，
   先确认 forks=0；GitHub 短期按 SHA 保留不可达提交，彻底 404 需等 GC 或联系 Support）。
6. **GPU 型号标识（2026-12-19 确立，2026-12-21 修订）**：**X 系 GPU 型号（`X201` / `X203` /
   `X204` 等）在项目仓库及其元数据的一切位置不得出现**——commit message、release notes、
   README、AGENTS.md、源码注释、构建脚本、仓库描述（About）、Projects 条目；一律泛称
   `Mars GPU` / `Mars HTHPCC`（仓库描述模板只保留 AI 框架口径，如
   `llama.cpp on Mars HTHPCC Platform`，见 §4.2）。
   - **架构编号**（`htcore1000` / `1500` / `1600` 等）属编译器/目标技术口径：AGENTS.md、
     源码、构建资料/脚本可保留（编译所需）；commit / release notes / README / 仓库描述
     不得出现。
   - `scripts/audit.sh` 专项：X 系型号全树检查；X 系+架构编号检查覆盖 commit/notes/README。
7. **默认 org（2026-12-21 确立）**：无特殊要求时，一切仓库一律建在并维护于 **`mzyuan-metax`**
   org——含新建仓库、推送、Release、GitHub Projects 看板、镜像/二进制发布记录。
8. **Projects 回写（2026-12-21 确立）**：mzyuan-metax 仓库的**任何写入动作**——迭代、维护、
   issue 处理、版本发布记录、打包、tag、更新镜像、二进制包等——必须同步在 org GitHub
   Projects 看板维护更新（§11）；Projects 承载**项目进展和待做清单**，agents 读取清单
   干活、完成后回写。**写入走项目写权限；读不受影响，均可读。**
9. **移植会话启动门禁（2026-12-24 确立）**：**凡涉及 Mars HTHPCC 项目移植/维护的会话，
   开始动手前必须先加载相关技能与规范，再开始做。** 未加载对应技能前，不得开始改文件、
   编译、跑真卡验证或发布。加载顺序：
   - **必载（通用底座）**：`mars-hpcc-github`（本技能：仓库/README/AGENTS/发布/测试报告/
     目录结构规范）+ `mars-hpcc-offline-build`（离线真卡编译与验证）+
     `mars-hpcc-convert`（maca→hpcc 迁移 CLI 与规则，涉及符号转换时）+
     `mars-hpcc-audit`（审计规范与门禁：策略/判定/误报/ledger，调用 `audit.sh` 引擎）；
   - **必载（Mars 平台技能统一底座，2026-12-24 确立）**：适配与性能优化统一依托平台技能，
     按任务涉及面加载——`mars-hpcc-gpu-specs`（硬件规格/warp64/MMA/内存层次/调优指南）、
     `mars-hpcc-dev-overview`（驱动/SDK/工具链/打包）、`mars-hpcc-dev-cpp`（设备端语言扩展）、
     `mars-hpcc-dev-runtime`（hc_runtime API）、`mars-hpcc-dev-hccl`（HCCL 集合通信）、
     `mars-hpcc-dev-libraries`（计算库）、`mars-hpcc-dev-frameworks`（框架适配）、
     `mars-hpcc-dev-profiling`（性能剖析）、`mars-hpcc-dev-apps`（应用部署）、
     `mars-hpcc-gpu-specs` 的配套镜像/容器场景另载 `mars-hpcc-docker`（镜像打包分发）。
     **不得跳过平台技能凭经验直接改平台相关代码**；
   - **按项目加载（项目专属技能）**：目标项目若有专属技能（如 `mars-hpcc-llamacpp` /
     `mars-hpcc-vllm` / `mars-hpcc-flash-attention` / `mars-hpcc-torch` / `mars-hpcc-sglang` …，
     共 54 个 L2 技能），**必须加载**——项目约定优先于通用规范（见分工表）；
   - **范围边界**：`mars-metax-*` 为厂商侧（MetaX/MACA）适配，与对外发布/RSI 提升无关，
     不纳入本规范反哺范围。
   - 加载动作本身在会话开头完成（`skill` 工具调用），**先加载、后动手**；纯讨论/诊断
     也先加载再给结论。同一会话内规范更新后需重载（§9.17）。
10. **反哺技能规范（2026-12-24 确立，重要）**：使用技能完成适配、性能优化、项目迭代后，
    **必须按经验性质反哺对应层级的技能**，让项目产出沉淀为可复用资产，而非只留在单项目
    AGENTS.md / docs 里。三类流向：

    | 类 | 经验性质 | 反哺目标 | 典型内容 |
    |---|---|---|---|
    | **① 项目技能** | 项目本身迭代（适配、转支持、测试、版本升级） | `mars-hpcc-<project>`（项目专属技能） | 该项目新版本基线、新增支持/转支持、已知坑、构建与验证口径、项目特有优化 |
    | **② Mars 平台技能** | 属 Mars 平台性质的适配/性能优化（跨项目可复用） | `mars-hpcc-gpu-specs` / `mars-hpcc-dev-*` / `mars-hpcc-offline-build` / `mars-hpcc-dev-overview` / `mars-hpcc-convert` / `mars-hpcc-docker` | htcore MMA、warp64 语义、HCCL 编排、VMM 行为、编译器/工具链坑、性能收益与回退条件、真卡实测推翻旧结论 |
    | **③ 项目规范技能** | 项目上的好设计、好规范、可通用化的流程 | **`mars-hpcc-github`**（本技能，总规范） | 新的目录/文档约定、测试报告与门禁机制、分支/发布实践、可复用的项目组织范式 |

    **技能「待验证 / 已知缺口」节（2026-12-24 确立，全 68 个 `mars-hpcc-*` 技能统一）**：
    每个技能正文固定维护一个小节（建议置底），供 §0.11 触发点① 读取、形成自主提升队列：
    ```markdown
    ## 待验证 / 已知缺口
    - [ ] <条目>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
    ```
    项目会话启动时读目标技能（及所载平台技能）的此节，把可验证条目纳入本次工作计划；
    真卡验证后按三类反哺回写结论并勾选，未解决条目保留到下一轮。

    **反哺门禁（质量与红线）**：
    - **仅反哺经真卡/实测验证有效的经验**；未验证的猜想不得写入技能；
    - 技能写**通用结论 + 适用条件 + 回退条件**，项目文档写**具体数据与本项落地**；双轨一致；
    - **不得把单项目私有细节/具体版本号/运维凭据/GPU 型号/厂商标识写进技能**（§0.1/§0.4/§0.6
      红线同样适用于本地技能内容；平台技能涉及型号仅按 §0.6 允许的技术口径，对外发布文本禁）；
    - 反哺后**重读该技能确认上下文连贯**，必要时同步其 frontmatter 描述与触发词。

    **跨工作区技能反哺顺序（2026-12-24 确立）**：在 `~/.dsh/profiles/web/cordis.patch.yml`
    给 `sandbox-policy` 配 `additionalWritableRoots`（含 `mars-hpcc-agents` 与
    `~/.dsh/skills`，重启 DSH Web 生效，全局所有工作区共享；原理与验证见
    `mars-hpcc-agents/dsh/dsh-skills-experience.md` §6）。无需插件/安装脚本。
    项目会话更新技能时**必须按顺序双写**：
    ① 先更新 `mars-hpcc-agents/skills/<技能>/`（权威源）；
    ② 再同步更新 `~/.dsh/skills/<技能>/`（环境生效，新开会话加载）；
    ③ 过 `sync-sanitize.sh --check` 门禁、记 CHANGELOG、提交推送资产库。
    只写一处不算完成（§8 清单必检）。

    **反哺时机与追溯**：
    - 时机：项目迭代完成、性能调优有结论、「初判不支持→转支持」（§5A）、踩坑并规避、
      发布收尾（§8 清单项）；
    - 追溯：在 `mars/docs/PORT-HISTORY.md` 或 `KNOWN-ISSUES.md` 记一笔「反哺去向」
      （类别 ①②③ / 目标技能 / 经验摘要 / 日期），证明沉淀而非重复调研；
    -  conflict 裁决：项目技能与平台技能结论矛盾时**以真卡实测为准**并同时更新两者；
      与 `mars-hpcc-github` 规范冲突时先走规范迭代（类③），不各自为政。

    **闭环**：§0.9 加载技能 → 项目实践 → 本条反哺技能 → 下一个项目 §0.9 直接受益，
    形成「技能驱动项目、项目反哺技能」的正循环。

11. **受控 RSI 式技能自演进（2026-12-24 确立）**：反哺不等用户提示，而是由 agent 在
    标准节点**主动触发**；以「实证闸 + 红线闸 + 审批闸」保证自演进可控、不劣化：
    - **四个自动触发点**（无需用户逐次吩咐）：
      ① 会话启动（§0.9）：读目标技能「待验证/已知缺口」，带着验证/补强目的开工；
      ② 踩坑且规避成功：当场按 §0.10 判断三类归属并评估回写；
      ③「初判不支持→转支持」（§5A）：强制反哺 + 记追踪流水；
      ④ 发布收尾（§8）：「三类反哺技能」为必检项，未完成不算收尾。
    - **三道闸门**：
      - 实证闸：只沉淀真卡/实测验证有效的结论，带适用条件与回退条件；
      - 红线闸：技能内容同样过脱敏/禁串门禁（`mars-hpcc-agents/scripts/sync-sanitize.sh --check`），
        禁凭据、厂商标识、GPU 型号、私有版本号；
      - 审批闸：改动**总规范技能（`mars-hpcc-github`）**或**推翻既有平台结论**须先向用户
        确认；项目技能与平台技能的常规增量可自主沉淀。
    - **递归层**：除「项目 → 技能」外，每轮迭代末审视 §0.9/§0.10/§8 门禁本身有无缺口，
      必要时微调元规范（走审批闸）——即「技能 → 项目 → 技能 → 元规范 → 再驱动项目」，
      不依赖用户逐条提出改进要求。
    - **跨项目模式晋升（全技能覆盖的关键，2026-12-24 确立）**：同一经验/坑点在 **≥2 个
      项目**重复出现即自动晋升为平台级候选，写入对应 `mars-hpcc-dev-*` / `gpu-specs` /
      `offline-build` 的「待验证 / 已知缺口」或正文，并回写各项目技能指针——避免只在单项目
      内打补丁、别的项目重复踩坑；由 `mars-hpcc-agents` 的 `skills/CHANGELOG.md` 追踪计数。
    - **自主待办队列（资产库侧）**：`mars-hpcc-agents/skills/CHANGELOG.md` 同时维护
      「待验证 / 已知缺口」汇总（按技能索引），每轮项目会话启动读队列、收尾写队列，
      使多项目迭代持续驱动**全部 68 个 `mars-hpcc-*` 技能**能力提升，而非仅用户点名的技能。
    - **追踪落点**：所有技能更新在 `mars-hpcc-agents` 资产库登记（见该库 AGENTS.md
      「技能更新追踪迭代」），与项目 `PORT-HISTORY.md`「反哺去向」互链。
    - **SDK 补丁触发条款（2026-12-25 确立）**：移植或测试中遇到 **SDK/驱动缺少平台级
      功能实现**时，不得只留「已知限制」——转入补丁开发流程：缺口三分类（头文件级可修 /
      自研源码线可修 / 死路诚实门控）→ 探针定界 → 补丁入 `mars-hpcc-sdk-patches` 仓
      （安装到 `/opt/hpcc-patches`，`.run` 发布 + 卸载脚本纯净回退，约定见
      `mars-hpcc-dev-overview` binary-package-install）→ 真机验证后随版本分支发布。
      维护技能：`mars-hpcc-sdk-patches`；缺口台账登记 `GAPS.md` 并回链平台技能缺口队列。
      **特别说明（归属标注）**：凡由平台补丁仓提供的适配能力，项目侧必须在
      `PORT-DIFF.md` / `KNOWN-ISSUES.md` / `PORT-HISTORY.md` 与 AGENTS.md 中**显式注明
      「此部分在平台补丁 `mars-hpcc-sdk-patches` 中维护」**（含补丁族名、版本分支/tag、
      安装路径 `/opt/hpcc-patches`），不得把平台补丁实现写成项目源码自己的适配成果；
      项目 README/功能清单涉及该能力时同样标注依赖平台补丁包（不写 SDK 版本号）。
      未标注视为归属不清，回归门禁（§8）不予通过。

## 0B. 生命周期与 mars/ 目录总览（2026-12-24 确立）

**本技能（mars-hpcc-github）是移植项目全生命周期与 mars/ 目录规范的总维护技能**；
具体平台知识由 §0.9 指定的平台技能底座维护，经 §0.10 反哺。

| 阶段 | 目标产出 | 落点 / 规范 |
|---|---|---|
| 1. 会话门禁 | 加载通用底座（含 `mars-hpcc-audit`）+ 平台技能 + 项目专属技能；**三类反哺技能**（§0.10） | §0.9 / §0.10 / §0.11 |
| 2. 适配 | 源码移植 + 构建打通 + 上游差异清单 | §1A 分支拓扑；`mars/docs/PORT-DIFF.md`、`mars/QUICK_START.md`、`mars/ENV.md` |
| 3. 功能测试 | 五类覆盖 + 逐项支持/不支持清单（四态 + 转支持） | §5A；`mars/reports/`、`mars/docs/`、`mars/tests/` |
| 4. 性能测试 | SDK 自带算子库同口径基线 + 真实绝对值 + 原始基准数据 | §6A.15；`mars/PERF.md`、`mars/benchmarks/` |
| 5. 平台特性性能优化 | 基线不是上限：评估优化空间，依托 warp64/htcore MMA/HCCL/VMM 等优化 + 经验反哺技能 | §0.10 / §6A.15；`mars/PERF.md`、平台技能 |
| 6. Demo 案例 | 一案例一文件夹（入口/数据/结果/README） | §6A.10；`mars/samples/` |
| 7. 项目规范 | 根目录 README 十节（编译/验证/运行只留代码块）+ AGENTS.md + mars/ 总说明 | §5 / §6 / §6A.11–14,17；`mars/README.md`、`mars/QUICK_START.md` |
| 8. 回归门禁 | `mars/tests/` 全量 + 「支持/转支持」项专项回归 | §6A.16；`mars/reports/` |
| 9. 发布 | tag/Release/wheel/`.run` + 审计门禁（`mars-hpcc-audit`）+ Gitee 镜像 + Projects 回写 | §2 / §3 / §7 / §8 / §12；`mars-hpcc-audit`；`mars/docs/UPSTREAM-TRACK.md` |

**支撑机制**：① 上游追踪（`mars/docs/UPSTREAM-TRACK.md`）；② 初判不支持 → 转支持（§5A）；
③ **Mars 平台级不适配 → `mars-hpcc-sdk-patches` 补丁仓**（§0.11，项目文档显式标注「此部分在平台补丁中维护」）。

**mars/ 目录速查**：`README.md`（目录说明+维护技能）· `QUICK_START.md`（详细编译/验证/运行）·
`ENV.md`（真机环境快照）· `PERF.md` + `benchmarks/`（性能与优化台账）· `PROMPT.md`（完整提示词）·
`docs/`（逐项清单、PORT-HISTORY、KNOWN-ISSUES、PORT-DIFF、UPSTREAM-TRACK、docs/README.md）·
`reports/`（覆盖率摘要）· `models/`（框架模型明细）· `ops/`（算子明细）· `samples/`（demo）·
`tests/`（可复现测试代码）· `plugins/`（扩展实现）· `scripts/`（依赖/打包/构建脚本）·
`requirements.txt` / `DEPS.md`（依赖单一事实源）。

## 0A. 一句话速记

> 移植会话先加载技能规范再动手（§0.9：通用底座 + Mars 平台技能 + 项目专属技能）；
> 项目迭代按三类反哺技能（§0.10：项目技能 / Mars 平台技能 / 项目规范技能），形成正循环；
> 分支拓扑：main=最新移植版本线+适配优化（英文默认 README + 中文 README_CN.md 链接置概述上方 + 全版本矩阵），上游 tag 版本分支各自承载该版本适配/优化（§1A）；
> 默认 org `mzyuan-metax`；描述/README/commit/notes 无 GPU 型号；README 十节且禁 SDK 版本号
> （HTHPCC SDK ≥ X.Y.Z 最低约束除外）；
> 移植测试五类覆盖（有什么测什么；README 只写涉及类别、必附覆盖率/支持率结论禁空话，
> 清单入 mars/reports/、测试代码入 mars/tests/ 可复现）；
> 移植文件统一 mars/ 目录；一切写入回写 Projects（版本状态 / 已知问题 / 待执行计划）；
> 双仓库提交：GitHub 全量规范 + Gitee 镜像（只代码/tag/Release，项目管理不镜像，§12）。

## 1. git commit 规则（最严——单行、极简）

### 1.1 提交形态

| 项 | 约定 |
|---|---|
| 形态 | 迁移产物 = **孤儿单提交**（`git checkout --orphan`，无父提交、干净历史） |
| 分支 | 拓扑与迭代见 §1A：`main`（最新移植版本线）+ 上游 tag 版本分支（适配/优化迭代线）；vLLM-mars 线例外：`v0.X.Y-dev` |
| 作者 | `<repo-name> <dev@<repo-name>.org>`（仓库级身份，如 `triton-mars <dev@triton-mars.org>`）；`vLLM-mars` / `llama.cpp-mars` 沿用 `pytorch-mars <dev@pytorch-mars.org>` |
| 条数 | 一个移植版本 = 一个提交。多提交工作流最后 squash 进孤儿提交 |

### 1.2 提交信息模板

**移植/导入提交（孤儿单提交）**——祈使句、≤50 字符、无版本号、无厂商标识、无 body：

```
Port <Project> to Mars HTHPCC
```

例：`Port FlashAttention to Mars HTHPCC`、`Port flash-linear-attention to Mars HTHPCC`。

**增量提交**（发布后的文档/修复）——Conventional Commits：

```
<type>(<scope>): <description>
```

- type：`docs` / `fix` / `chore` / `refactor` / `test` / `build` / `perf` / `style` / `revert` / `ci`。
- description：祈使句、小写开头、≤50 字符、结尾无句号。例：`docs: standardize README`。
- 需要 body 时空一行再写，72 字符换行，只讲 what/why 不讲 how（Chris Beams 七规则：
  主题与 body 空行分隔、主题≤50 字符（硬限 72）、首字母大写、句号结尾、祈使语气、
  body 72 字符换行、body 讲 what/why）。

### 1.3 禁止事项（commit message）

- ✗ 任何版本号/版本标识（见 §0.2）；✗ 厂商标识（见 §0.1）；✗ 内网 IP/路径/凭据；
- ✗ GPU 型号/架构编号（见 §0.6）；✗ 徽章/CI 工作流引用（树内不得含 CI 配置，§0.3）；
- ✗ 超长 message（GitHub UI 72 字符截断、50 字符警告）；✗ 句号结尾；✗ 过去式/进行式。

### 1.4 事后修正

修已推送的源码：`git commit --amend` + force-push **双分支与 tag**（Release 按 tag 引用自动跟随）。
修前确认 forks=0；重写式发布后必查 release 列表（删 tag 重建后旧 release 可能不自动消失）。

### 1.5 好/坏对照

| 判定 | 示例 | 原因 |
|---|---|---|
| ✅ | `Port SageAttention to Mars HTHPCC` | 祈使、短、无版本无厂商 |
| ✅ | `docs: standardize README` | Conventional、短 |
| ❌ | `Mamba-SSM 2.2.4 port for Mars X201 / HTHPCC (hpcc/mars) stack` | 含版本号、超长（旧口径，已被 §0.2 取代） |
| ❌ | `vllm 0.35.0 maca→hpcc 迁移` | 含版本号 + 厂商标识 |
| ❌ | `Fixed bug` / `update` | 非祈使、无信息量 |

## 1A. 分支拓扑与迭代模型（2026-12-24 确立，2026-12-28 修订）

**目标（2026-12-28 修订）**：以上游固定版本进行适配，不再追上游 main；main=最新移植版本线；
Mars 适配与性能优化在版本分支与 main 迭代；便于按版本维护。

| 分支 | 对应上游 | 内容与迭代 | README |
|---|---|---|---|
| `main`（默认） | 最新上游版本 tag | 最新版本的移植基线 + **Mars 平台适配优化、性能优化在此分支迭代**（增量提交） | **中英双版**：`README.md`（英文默认，概述上方放中文版链接）+ `README_CN.md`（中文）+ **全版本支持矩阵** |
| `<上游tag>` 版本分支 | 官方仓库对应 tag | 该上游版本的移植基线 + **Mars 平台适配优化、性能优化均在此分支迭代**（增量提交） | 十节结构、**内容限于该版本**（该版本支持/限制/验证） |

- **版本分支命名**：默认与上游 tag 字面一致（上游带 `v` 则带 `v`，如 `v1.2.0`）；**同仓存量分支
  已有命名风格时一致性优先**（存量不带 `v` 则新线也不带 `v`，避免同仓混 style——如
  cuda-samples-mars 全仓用 `12.9` 而非 `v12.9`，用户决定 2026-12-25）；存量分支不重命名、
  不回填；项目显式决定优先于本默认。
- **分支/tag 改名 SOP（2026-12-25 确立，cuda-samples-mars `v12.9`→`12.9` 实证）**：改名涉及
  分支 + tag + Release + 全树引用，按序执行——
  ① **树**：同步全部引用（README 版本表 / AGENTS 本分支与审计 ledger / QUICK_START /
  docs 四件套 / 汇总脚本）；**上游版本语义保留**（只改分支/tag 引用，上游 `v` 不动）；
  该版本线重建孤儿单提交（§1.1）或增量提交——**commit message 禁版本号**（用语义化描述，
  如 `docs: normalize version-line branch naming`）；
  ② **GitHub**：先推新分支 + 新 tag → PATCH Release 改挂 `tag_name`/`name`（id 不变，§9.10）
  → 再删旧分支/tag；
  ③ **Gitee**（§9.19/20）：先推新 refs → PATCH Release 改挂（**必须带 `body` 字段**，否则
  400「body is missing」）→ 再删旧分支/tag（**删 tag 连带删关联 Release**，必须先改挂）；
  保留名 tag（如 `main`）删建后须重建关联 Release；
  ④ **核验**：双端 ls-remote 全量比对 + Release 逐条对齐 + AUDIT PASS；Projects 回写 + 技能反哺。
- **tag 分支不自动移植（2026-12-24 确立）**：官方 tag 分支**不自动移植、不猜测目标**。需要新建
  版本分支而用户未指明目标 tag 时，**必须提醒并询问移植哪个 tag 分支**（可列出上游 tag 候选供
  参考），待用户明确指定后再开始；不得自行挑选或批量移植全部 tag。
- **迭代流向（2026-12-28 修订）**：以上游固定版本进行适配，不再追上游 main；新版本到来 →
  建该版本分支（§1.1 孤儿单提交导入）+ main 更新为该版本线（main=最新移植版本线）；
  不再做上游 main 同步或优化提交向新基线重放。面向最新版本的适配/性能优化落 main 分支；
  面向特定上游版本的落对应版本分支。同一优化需跨线复用时在分支间 cherry-pick/重放。
- **提交形态不变**：各分支初始导入为孤儿单提交（§1.1）；版本分支上的适配/优化为增量
  提交（Conventional Commits，§1.2）。
- **README 语言（2026-12-24 修订）**：
  - **main 分支中英双版**：`README.md` 为英文默认显示（国际公开口径），
    `README_CN.md` 为中文版；**在 `README.md`「## 1. 概述」标题上方**增加中文版超链接，
    固定写法：`[中文版](README_CN.md)`（中文版顶部对应加 `[English](README.md)`）；
    两版均为**十节结构、同口径内容**（版本矩阵、覆盖率结论、代码块、免责声明保持一致），
    同步迭代、不出现单版滞后；README 红线（禁 SDK 版本号/型号/厂商标识）两版同等适用。
  - **版本分支**保持单版英文、内容按版本裁剪（不强制中文版）。
  - **免责声明固定双语文案不变**（§5.1.10 红线）——"英文默认"指正文/章节标题，法务固定文案除外。
- **main 全版本说明**：main README「概述·版本」小节为全版本矩阵（上游版本 | 分支 | 状态 | 要点），
  一行一个已移植上游版本；版本分支 README 的版本小节只列本分支版本。

## 2. GitHub Release notes 规则（从简）

| 项 | 约定 |
|---|---|
| tag | `v<上游版本>`（与上游 tag 同名，如 `v2.6.3` / `v0.5.0`）；**携带栈标识时一律 `v<上游版本>-hpcc<SDK版本>`**（如 `v1.2.0.1-hpcc3.10.2.6`；**禁 `+`**，§3 分隔符约定）；孤儿单提交上强制重打（`git tag -f`） |
| 标题 | tag 名，或 `v<X.Y.Z> — Mars HTHPCC port`（**标题是版本允许出现处**） |
| 正文 | **≤3 句，禁版本号、厂商标识、CI/徽章引用、GPU 型号编号（§0.6）**：是什么 + 目标栈 + 验证一句话。环境口径不进 notes |
| 附件 | 预编译 wheel；本地版本段用 **mars 版本标识**（§3，PEP 440 技术例外保留 `+`，如 `+torch2.15-hpcc3.10.2.6`）；大文件空响应=瞬态→幂等重试 |
| 预发布 | 无可用 wheel/需特定环境时标 prerelease |
| 数量 | 一个 tag 一个 release；重写式发布后核对 release 数、清理重复项 |

正文模板与好/坏例见 `references/templates.md` §3。

## 3. mars 版本命名规则（发布版本标识，2026-12-19 确立）

**每个发布的 mars 版本，其版本标识一律为：**

```
<框架名称><框架版本>-hpcc<SDK版本>
```

**示例**：`torch2.15-hpcc3.10.2.6`、`vllm0.35.0-hpcc3.10.2.6`、`flash-attention2.6.3-hpcc3.10.2.6`。

| 组成 | 取值 | 说明 |
|---|---|---|
| 框架名称 | 上游项目/包名，照写（`torch`、`vllm`、`flash-attention`、`sglang`…） | 与仓库/上游口径一致 |
| 框架版本 | 上游版本号照写（`2.15`、`0.35.0`、`2.6.3`…） | 不带 `+`/前缀 |
| `-hpcc` | 固定字面量 | 目标栈标识（对外口径） |
| SDK 版本 | hpcc SDK 版本号（现 `3.10.2.6`） | 随构建所用 SDK |

**分隔符约定（2026-12-24 确立）**：release 产物命名（tag / `.run` / tar.gz /
镜像 tag）中，凡涉及 SDK 版本或栈标识（`hpcc` / `mars` 等）**一律用 `-`，禁用 `+`**。
**技术例外：wheel 版本号本地段按 PEP 440 保留 `+`**（如 `+mars<SDK>torch<torch_ver>`、
`+<框架名称><框架版本>-hpcc<SDK版本>`）——PEP 440 规定本地版本段用 `+`，改 `-` 须换 build tag
（不保留进安装后版本元数据），故 wheel 豁免。旧 `+` 式标识（tag `v1.3.0+hpcc3.10.2.6` 等）
**只存量保留、不回填**；新 tag/包一律 `-` 式。

**产物命名卫生（2026-12-24 确立）**：tag、Release 标题、wheel、二进制、`.so`、
tar/tar.gz、`.run`、镜像名称等发布产物**不得出现 `none` / `empty` / `null` / `undefined` /
`unknown` / `placeholder` / `tbd` 等不明确占位标识**（含大小写变体、以 `-`/`_`/`.` 分隔的
整段）。构建/打包脚本在版本/SDK/平台变量缺失或未注入时**必须 fail-fast**——不得把
`:-none` / `:-empty` 之类缺省值写进产物名。**豁免：wheel 标准兼容性标签**
（`py3-none-any`、`cp312-none-linux_x86_64` 等——ABI 位 `none` 是 PEP 425 合法值）。
门禁：`bash scripts/audit.sh --names <产物名>...`（或从 stdin 逐行读名）。

**应用位置**（2026-12-23 修订：**README 不再是应用位置**——标识含 SDK 版本号，
README 禁 SDK 版本号（§5.2，SDK 版本属公共变量））：

1. **AGENTS.md** §1 仓库概述「目标栈/版本」条目（**仓内唯一载体**，模板见 `references/templates.md` §2）。
2. **wheel 本地版本段**（PEP 440 local segment——**技术例外，保留 `+`**，见 §3 分隔符约定）：
   `<pkg>-<框架版本>+<框架名称><框架版本>-hpcc<SDK版本>`，
   如 `torch-2.15.0+torch2.15-hpcc3.10.2.6-...whl`。PEP 440 规定本地版本段用 `+`
   （改 `-` 须换 build tag、不保留进安装后版本元数据），故 wheel 豁免 `-` 约定。
   **新产物一律新标识**；旧标识（`+mars<SDK>`、`+hpcc<SDK>.torch<torch_ver>`、
   `+<SDK>.torch<ver>` 等散式）只存量保留、不回填。
3. **Release 附件说明/台账**：以同一标识指代该次发布（Release 标题仍按 §2 用 tag）。

**边界**：mars 版本标识属「版本承载层」（与 tag/标题/分支/wheel 同级），**不违反**
commit/release notes 零版本号红线（§0.2）——commit 与 notes 正文依旧不得出现它。

## 4. 仓库命名与描述（2026-12-19 确立）

### 4.1 仓库名称

- **默认 org = `mzyuan-metax`**（§0.7）：无特殊要求时一律建在该 org 下；org 同时是
  GitHub Projects 看板的宿主（§11）。
- **`<开源仓库名称>-mars`**（全小写、连字符；org = `mzyuan-metax`）。
  例：`flash-attention-mars`、`pytorch-mars`、`triton-mars`。
- **仓库名跟随上游仓库名，而非 wheel 包名**：即使迁移中 wheel 包名有改动
  （如 `cupy` 改名 `hcpy`），仓库名仍为 `cupy-mars`；whl 包名以实际依赖/包名
  为准（hcpy 情形产出 `hcpy` 包）。
- 例外：自研库（如 `hcoplib`）保持自身名称、不加 `-mars` 后缀。

### 4.2 仓库描述（About 字段，固定模板；2026-12-21 修订）

```
<开源仓库名称> on Mars HTHPCC Platform
```

例：`llama.cpp on Mars HTHPCC Platform`、`PyTorch on Mars HTHPCC Platform`。

- `<开源仓库名称>` 用上游项目通行名（与 commit message 的 `Port <Project>` 同口径），
  如 `FlashAttention`、`SGLang`、`vLLM`。
- **仓库描述不得含 GPU 型号**（2026-12-21 修订：旧模板尾部
  `, supports X201 and X203 GPUs` 废除，存量仓库已统一移除——§0.6 全仓禁型号）。
- 描述同样禁厂商标识（§0.1）与运维信息（§0.4）。设置用
  `PATCH /repos/{org}/{repo} {"description": ...}`，设置后回读核验。

## 5. README 规则（十节规范，2026-12-19 确立，2026-12-23 修订）

**原则**：README 是仓库主入口文档，**尽量丰富、放重要内容**；能引用其他文件的就引用
（如算子相关可新建 `OPS.md`，README 引用之）；**约束、条件、过程描述放 AGENTS.md**（§6）；
**测试细节（覆盖率清单、逐项数据）放 AGENTS.md / `mars/reports/`**（§5A）。

### 5.1 结构（十节，顺序固定）

> 顶层节标题加序号（`## 1. 概述` … `## 9. Release 情况`）；**免责声明不编号**（2026-12-23 确立）。

1. **概述**：描述参考是做什么的——可取材对应开源仓库（上游 README 定位段），
   上游没有的根据项目作用生成。带上游源链接 + 许可证 + **版本小节**
   （分支 | 版本 | 特性要点 表——自原「特性」节移入并更名；版本列只记上游版本，
   **不含 SDK 版本号**，§5.2）。main 分支 README 英文默认 + `README_CN.md` 中文版
   （英文版「## 1. 概述」上方放 `[中文版](README_CN.md)`，两版十节同口径），
   版本小节为**全版本支持矩阵**（§1A）；版本分支 README 版本小节只列本分支版本、内容按版本裁剪。
2. **特性**：列举**支持项与不支持项**（逐条；支持项与上游能力对齐的写明版本范围；
   细节清单见 AGENTS.md 与 `mars/reports/` 覆盖率清单）。
3. **功能**：功能能力（核心功能/使用场景，逐条）+ **测试覆盖情况**——**只写项目
   涉及的覆盖类别**（§5A）：不涉及的类别整行不写（不留「不涉及/N/A」占位）；
   涉及的类别**必须给出结论——覆盖率或支持率**（每类一句或小表，如「算子：
   120/120 用例通过，覆盖率 100%」「函数 API：30/40，支持率 75%」），**禁空话**
   （不写「已充分测试/全面验证」类模糊表述）；支持/不支持清单引用
   `mars/reports/` 清单文件；逐项数据与方法在 AGENTS.md。
4. **提示词**：**精简、规范、可复制的提示词**（置于可复制代码块；覆盖环境检测/下载源码/
   编译/安装/运行 Demo）+ 指向 `mars/PROMPT.md` 的链接（完整版与约束）。内联提示词须精简
   （非全文、可被用户直接复制）；完整版在 `mars/PROMPT.md`（结构化文档，**不命名"技能"**）。
5. **编译**：**只保留可直接复制的代码块**（前置一句可省；详细编译步骤、环境、注意事项
   统一见 `mars/QUICK_START.md`；依赖见第 8 节 Requirements）。
6. **验证**：**只保留可直接复制的测试命令代码块**（详细测试条件、逐项数据见 AGENTS.md，
   详细验证用法见 `mars/QUICK_START.md`）。
7. **运行（Demo）**：**只保留可直接复制的部署/运行代码块**（Demo 案例清单指向
   `mars/samples/README.md`；详细运行说明、具体包名由来与注意事项见 `mars/QUICK_START.md`；
   安装说明用具体包名，含 SDK 版本照留——§5.2 例外②）。
8. **Requirements**（置于 Release 之上，2026-12-23 确立）——硬件/软件/依赖要求统一在此：
   - **硬件**：Mars GPU（泛称，§0.6）等；
   - **软件门槛**：HTHPCC SDK 最低版本约束，写作 `HTHPCC SDK ≥ X.Y.Z`（§5.2 例外形式）；
     驱动等前置；
   - **关键依赖紧凑表**（框架/主要库 + 版本；Python/SDK 等样板行不默认列出）；
     **依赖项为 mars-hpcc 生态项目（`mzyuan-metax/*-mars` 兄弟仓库）时：依赖名写仓库名并加
     超链接（指向该仓库 GitHub，如 `[ggml-mars](https://github.com/mzyuan-metax/ggml-mars)`），
     版本只记上游版本、不带 SDK 标识**（不出现 `-hpcc<SDK>` / `+hpcc<SDK>` 后缀——§5.2 红线
     在兄弟仓库依赖上的直接体现）；
   - 指向依赖文件（`mars/requirements.txt` 或 `mars/DEPS.md`，§6A.6）与安装脚本
     `mars/scripts/install_deps.sh`；完整精确版本锁定在依赖文件。
9. **Release 情况**：tag + 预编译 wheel 附件说明、Releases 页链接；许可与引用（LICENSE + 上游 bibtex 可留）在此带一句。
10. **免责声明**（置底、固定文案逐字见 `references/templates.md` §1，
    **不含联系邮箱**（2027-01-02 老板清理令，模板源头同步）；措辞不得增删改）。

### 5.2 禁止事项（README）

- ✗ 厂商标识（红线）；✗ 内网 IP/路径/凭据/运维细节；✗ CI 徽章/工作流引用；
- ✗ GPU 型号/架构编号（`X201` / `htcore1000` 等 → 泛称 "Mars GPU"，§0.6）；
- ✗ **SDK 版本号与 mars 版本标识**（2026-12-23 新增红线：SDK 版本是公共变量、环境级
  信息，随构建环境变化 → **描述性版本声明**由 AGENTS.md §1 / wheel 版本段 / Release 附件
  承载，§0.2/§3；`audit.sh` 检查 #6）。**例外（2026-12-23 修订，允许出现）**：
  ① 最低版本约束 `HTHPCC SDK ≥ X.Y.Z`（项目兼容性门槛）；
  ② **具体软件包 / `.run` 包文件名**——安装说明需具体、可复制的包名，包名中 SDK 版本保留
  （如 `llamacpp-mars-v1.2.0-hpcc3.10.2.6-x86_64.run`，§5.1.7）；
  ③ **依赖模块版本号**——依赖文件 `mars/DEPS.md` / `requirements.txt` 中依赖模块版本保留
  SDK 版本（§6A.6；mars/ 允许 SDK，§6A.5）。
  `audit.sh` 检查 #6 对 ① 约束形式与 ② 包文件名（hpcc 版本 + 包扩展名连续 token）豁免。
  **分工**：README 依赖表的 mars 兄弟仓库引用用「仓库名 + 超链接 + 上游版本」（无 SDK，便于
  阅读）；精确 SDK 版本由 DEPS.md 与安装包名承载（②③）。
- ✗ 环境变量全量 export 块、编译踩坑说明、逐项测试数据、wheel 大小表（→ AGENTS.md / 专项文档）；
- ✗ 版本号堆砌（仅「版本」小节表中的上游版本可出现，其余指向 tag/AGENTS.md）；
- ✗ **大段文字描述**（2026-12-31 老板规范细化：README 通篇**分序号/分点总结**——
  描述性内容一律序号化/条目化，不写大段散文；适用所有仓库的 README，
  §5.1 十节与版本 README[§7.1/docker §9.1]同等适用）。

模板见 `references/templates.md` §1。

## 5A. 移植测试报告规范（五类覆盖，2026-12-23 确立）

**原则：项目有什么测什么**——移植项目只测其涉及的覆盖类别（如只涉及算子与函数
API，就只测这两类）；**README「功能」节随之只写涉及类别：不涉及的整行不写
（不留占位），涉及的必须写覆盖率/支持率结论（禁空话；2026-12-23 用户规范）**；
每类产出测试报告：**覆盖率总结入 README「功能」节，支持/不支持清单单独存储**
（`mars/reports/`），逐项数据与方法入 AGENTS.md。

| # | 覆盖类别 | 适用场景 | 清单文件 |
|---|---|---|---|
| 1 | 算子 | 项目实现 GPU/CPU 算子 | `mars/reports/ops-coverage.md` |
| 2 | 函数 API | 项目对外暴露函数/接口 API | `mars/reports/api-coverage.md` |
| 3 | 命令行参数 | 项目有 CLI 可执行/入口 | `mars/reports/cli-coverage.md` |
| 4 | 服务 API 接口 | 项目为服务（HTTP/RPC 等） | `mars/reports/service-api-coverage.md` |
| 5 | Web 界面 | 项目有 Web UI | `mars/reports/web-coverage.md` |

**清单文件要求**（每类）：

- **状态四态（2026-12-24 确立）**：每项状态必须明确为以下之一，不得含糊：
  - `支持`（✅）：真卡/实测验证通过；
  - `不支持`（❌）：已确认能力缺口，**原因必须具体**（硬件门控/编译器缺口/上游未实现/
    有意裁剪等，不得写"未知"）；
  - `初判不支持`（⏳/待深挖）：初次评估或工具初测判为不支持，**但尚未经深度调研与适配验证**；
  - `转支持`（⬆️）：**原初判不支持，经深度调研/适配后转为支持**（见下方"转支持机制"）。
- 支持清单：逐条（名称 + 一句话说明 + 验证方式/结果）；
- 不支持清单：逐条（名称 + **不支持原因**）；**「初判不支持」与「转支持」单列小节**，
  并与 `mars/docs/KNOWN-ISSUES.md`、`mars/docs/PORT-HISTORY.md` 互相引用；
- 覆盖率 =（支持 + 转支持）/（支持 + 转支持 + 不支持）总数，文件头部标注；
  **「初判不支持」不计入分母**（未定论，不计缺口），但须列出并标注待深挖；
  README「功能」节总结须与清单一致。

**「初判不支持 → 转支持」机制（2026-12-24 确立，重要）**：

> 实践中常出现：初次测试/评估判定某项不支持，但经深度调研或平台适配后其实可以支持。
> 规范必须让这种进展**可见、可追踪、计入版本成果**，而不是让一个过时的"不支持"结论
> 永久留在清单里、埋没适配成果。

1. **初判登记**：初判不支持时，在对应清单「初判不支持（待深挖）」小节 + 
   `mars/docs/KNOWN-ISSUES.md` 登记：项名、初判依据、疑似原因、后续调研方向、责任人/版本。
2. **深度适配**：调研出可行路径后，在对应版本分支落地适配 + 测试脚本入 `mars/tests/` +
   真卡验证结果入 `mars/docs/`；**同步更新 `mars/docs/PORT-HISTORY.md`「转支持记录」表**
   （项名 | 初判日期/版本 | 转支持日期/版本 | 根因 | 适配方案 | 验证结果 | 提交）。
3. **状态流转**：该项从「初判不支持」移入「支持清单」，标注 `转支持（⬆️）` 及来源版本；
   **覆盖率与 README「功能」节结论同步刷新**；`KNOWN-ISSUES.md` 对应条目改为「已解决
   （转支持）」并指向适配记录，不直接删除（保留追溯链）。
4. **版本归属**：转支持只在其**落地的版本分支/版本**生效；main 或其他旧版本分支若未
   同步该适配，仍按各自版本清单口径记录——**尤其服务"某版本移植更全面"的目标**：
   同一项目的新版本可因逐项深挖转支持而覆盖率高于旧版，差异由 PORT-HISTORY 说明。
5. **禁止**：不得把「初判不支持」直接当「不支持」写进 README 或对外结论；不得在
   转支持后悄悄删掉旧"不支持"记录而不留追溯。

**测试代码**：入项目 `mars/tests/`，**可复现**（一键运行；依赖与运行条件注明在
文件头或 AGENTS.md）；真卡实测数据同步到 AGENTS.md §6 验证状态。
**Runner 可复现门禁（2026-12-24 确立）**：AGENTS §6 宣称的测试结论**必须可被入库的
`mars/tests/` runner 复现**——runner 写完/改动后须实跑一遍验证；runner 相对路径
（`$HERE/..`）须对实际仓库结构自检（教训：多写一层 `..` 指向仓库根的父目录，宣称
全过实际 rc=4 不可复现）。「宣称了但 runner 复现不了」视为不合规。

**与既有技能的关系**：真卡验证流程/工具链见 `mars-hpcc-offline-build`；
算子级对拍验证（test-backend-ops 等）见对应项目技能。

## 6. AGENTS.md 规则（重要事项的标准载体）

**定位（2026-12-19 强化）**：**约束、条件、过程描述一律放 AGENTS.md**——README 放重要内容与
入口命令，凡是「可能 clutter README 或对人类贡献者无关」的细节（构建步骤、约定、踩坑、
环境要求、验证过程、已知限制）都放这里；专项细节可拆专项文档（如 `OPS.md`）并由本文件引用。
遵循 [agents.md](https://agents.md/) 开放标准。无必填字段，但本工作区固化以下节骨架（22 仓实践合并）：

| 节 | 内容 |
|---|---|
| 1. 仓库概述 | 项目是什么、内部版本线、**mars 版本标识（§3）**、目标栈（htcore 架构）、分支布局 |
| 2. 迁移规则与工具 | 指向本地技能（convert CLI / rules.json / 本包案例），**不赘列规则明细** |
| 3. 目录结构 | 关键目录一句话一个 |
| 4. 构建指南 | 完整环境变量、编译器包装目录、构建步骤、内存/资源提示 |
| 5. 已知问题与规避 | 实机踩坑，每条=现象→规避 |
| 6. 验证状态 | 真卡实测数据（通过数/精度），✅ 列表 |
| 7. 已知限制/边界 | 如实记录（硬件门控/功能缺口/回退路径），调用方须知 |
| 8. 相关技能 | 本地技能名（技能不随仓推送，仅名字无妨） |

**内容红线**：不含厂商源码细节与厂商标识；不含运维凭据/IP/密码；取证结论（厂商 wheel 缺陷等）
一律入台账 + 本文件。模板见 `references/templates.md` §2。

**2026-12-23 补充**：移植测试项目细节（五类覆盖率清单、逐项测试数据、测试方法与
复现步骤）一律存本文件或本文件引用的文档（`mars/reports/` 清单、`mars/tests/` 测试代码）；
本文件是仓内 **mars 版本标识 / SDK 版本号（§3/§5.2）的唯一载体**——README 禁 SDK 版本号。
§6 验证状态下增设「测试覆盖明细」小节，引用 `mars/reports/` 清单与 `mars/tests/` 复现入口。

**2026-12-24 补充（审计记录归属）**：**README（`README.md` / `README_CN.md`）不出现
审计日志、门禁输出、AUDIT PASS/FAIL 记录、误报定性与审计过程描述**；此类过程性记录
一律入 `AGENTS.md`（建议在 §6 验证状态或 §5 已知问题与规避下增设「审计记录」小节：
日期 | 场景 | 结论 | 误报定性 | 处理），或入 `mars-hpcc-audit` 技能 §4 指定的 ledger
（`mars-hpcc-agents/skills/CHANGELOG.md`「审计记录」、项目 `mars/docs/PORT-HISTORY.md`）。
README 只呈现面向用户的能力、验证结论与入口命令，保持门面简洁。

## 6A. 项目目录结构规范（2026-12-23 确立）

1. **源码原始结构**：移植仓库目录遵循上游源码原始结构，只增加下列文件，不重组源码树。
2. **README.md**：仓库主入口（十节，§5）；**上游若有 README.md 则备份保留**
   （建议 `mars/README.orig.md`），不得直接覆盖丢失。
3. **AGENTS.md**：功能不变（§6，重要事项标准载体）；**移植测试等项目细节均存这里**
   （README.md 不含细节）。
4. **`mars/` 统一目录**：移植新增的全部项目文件存放于此——

   ```
   mars/
   ├── README.md        # mars 目录总说明（目录用途、维护技能、与根目录 README 分工，第 12 条）
   ├── QUICK_START.md   # 快速上手：详细编译/验证/运行步骤（根目录 README 只留代码块，第 13 条）
   ├── ENV.md           # 离线真机环境快照（SDK/驱动/toolchain/环境变量/wheelhouse，第 14 条）
   ├── PERF.md          # 性能基准与优化台账（对照口径、实测绝对值、优化前后、平台特性，第 15 条）
   ├── benchmarks/      # 性能基准脚本与原始结果数据（第 15 条）
   ├── PROMPT.md        # 完整提示词（README「提示词」节入口；类似技能的结构化文档，不命名"技能"）
   ├── docs/            # 项目文档：逐项清单+用法+PORT-HISTORY/KNOWN-ISSUES/PORT-DIFF/UPSTREAM-TRACK（第 11、17 条）
   ├── requirements.txt # Python 项目依赖文件（精确版本，单一事实源；C++/混合项目改用 DEPS.md）
   ├── DEPS.md          # C++/混合项目依赖清单（依赖+版本+说明表；与 requirements.txt 按项目类型二选一）
   ├── reports/         # 测试报告与五类覆盖率清单（§5A；覆盖率摘要，逐项清单在 docs/）
   ├── models/          # 【推理/训练框架】按模型子目录 models/<模型名>/（模型测试脚本+测试报告，第 8 条）
   ├── ops/             # 【算子等库】算子测试脚本 + 算子测试报告（第 9 条）
   ├── samples/         # 【有 demo 案例的项目】一案例一文件夹：可运行入口+数据+结果+案例 README；samples/README.md 总述（第 10 条）
   ├── tests/           # 测试代码（入仓、可复现，§5A）
   ├── plugins/         # 插件代码（不直接改项目源码的扩展实现）
   └── scripts/         # 脚本：install_deps.sh（依赖安装，离线感知）、pack.sh 等 .run 打包/发布脚本（第 6、7 条）、构建/测试/验证/工具链包装
   ```

5. **红线不变**：以上文件均不含厂商标识 / GPU 型号 / 运维信息；
   **README 禁 SDK 版本号**（§5.2），AGENTS.md 与 `mars/` 可含。
6. **依赖文件与安装脚本（2026-12-23 确立）**：依赖及精确版本以 `mars/requirements.txt`
   （Python）或 `mars/DEPS.md`（C++/混合）为**单一事实源**，**依赖模块版本号保留 SDK 版本**
   （§5.2 例外③；mars/ 允许 SDK，§6A.5）；**上游已有的依赖清单
   （requirements.txt / setup.py / CMakeLists / package.json）保留在原位**（源码原始结构），
   `mars/` 内只放本项目新增的。依赖安装脚本 `mars/scripts/install_deps.sh`（离线感知：
   真卡机 `pip install --no-index --find-links <wheelhouse>`）。README「Requirements」节放关键依赖
   紧凑表 + 指向依赖文件与安装脚本（§5.1.8）。
7. **.run 打包/发布脚本归入 `mars/scripts/`（2026-12-23 确立）**：涉及发 `.run` 二进制包的
   `pack.sh`（打包）、构建脚本等一律放 `mars/scripts/`；`.run` 包结构、前置依赖检查
   （驱动 `/opt/htdriver` + SDK `/opt/hpcc`）、纯净安装/卸载约定见 `mars-hpcc-dev-overview`
   技能 `references/binary-package-install.md`。
8. **推理/训练框架新增 `mars/models/<模型名>/`（2026-12-23 确立）**：模型测试脚本与
   测试报告（每个验证过的模型一个子目录，如 `mars/models/qwen4-35b-a3b/`）；模型级验证
   （生成对拍、性能、精度）产物均入此；README「功能」节模型验证结论可指向此处。
9. **算子等库新增 `mars/ops/`（2026-12-23 确立）**：算子测试脚本与算子测试报告；算子级
   验证产物入此。**按项目类型取舍**：框架用 `models/`、算子库用 `ops/`（两者皆涉及则都建）；
   `mars/reports/`（§5A）仍是五类覆盖**总结清单**，`models/` 与 `ops/` 存放对应项目类型的
   **明细**脚本与报告。
10. **Demo 案例入 `mars/samples/`（2026-12-24 确立）**：若项目有 demo 案例，**一个案例一个
    文件夹** `mars/samples/<案例名>/`，每文件夹含**可运行入口（脚本/命令）、输入数据、运行
    结果**（结果文件记录一次真机运行的真实输出）；每个案例文件夹**自带 README.md**（运行
    说明：怎么跑、预期输出）；`mars/samples/README.md` 给**全部案例总述**（案例清单 + 一句话
    说明 + 运行方式）。案例须真实可运行、可复现；README「运行（Demo）」节引用 samples 路径。
    无 demo 的项目不必建此目录。
11. **项目文档入 `mars/docs/`（2026-12-24 确立）**：与移植项目相关的详细文档统一存此——
    - **逐项支持/不支持清单**：覆盖的算子、函数 API、服务 API 接口、命令行参数、Web 界面
      等，**一条条列清楚支持项与不支持项**（四态与转支持机制见 §5A）；与 `mars/reports/`
      分工：reports 放覆盖率摘要与总结，docs 放逐项明细清单。
    - **测试脚本用法与项目用法**：`mars/tests/` 测试脚本怎么跑、参数含义、结果判读；
      项目详细用法（超出根目录 README 代码块与 QUICK_START 的专题用法）。
    - **版本移植记录** `mars/docs/PORT-HISTORY.md`：**表格化**逐版本记录——
      `日期 | 上游版本/基线 | SDK 版本 | 适配改动 | 性能优化项 | 真卡验证结论 | 对应分支/tag`；
      另设「转支持记录」表（§5A 机制：项名 | 初判日期/版本 | 转支持日期/版本 | 根因 |
      适配方案 | 验证结果 | 提交），便于迭代追溯与说明某版本更全面。
    - **已知问题与规避** `mars/docs/KNOWN-ISSUES.md`：集中记录「现象 → 根因 → 规避 →
      影响版本 → 是否上游缺陷 → 状态（待深挖/已规避/已转支持）」；与"不支持项"（能力缺口）
      分开，避免混淆。
    - **相对上游差异** `mars/docs/PORT-DIFF.md`：人可读的移植差异清单（vendor shim 补丁
      位置、构建系统改动、平台守护宏、删除/裁剪的上游文件），便于复盘与向上游回馈。
    - `mars/docs/README.md` 给文档索引。
12. **`mars/README.md`（2026-12-24 确立）**：mars 目录总说明——目录用途、各子目录职责、
    维护本目录所依赖的技能说明（如 `mars-hpcc-github` / `mars-hpcc-offline-build` /
    项目专属技能，仅列技能名，不随仓推送）、与仓库根目录 README / AGENTS.md 的分工。
13. **`mars/QUICK_START.md`（2026-12-24 确立）**：快速上手——把根目录 README 中较复杂的
    **编译、验证、运行**步骤完整收录于此（详细命令、多卡/环境参数、注意事项、排错）。
    **仓库根目录 README 的「编译」「验证」「运行（Demo）」三节随之简化为只保留可直接
    复制的代码块**（不含过多解释、标记、注意事项）；需要细节时指向 `mars/QUICK_START.md`。
    示例结构：QUICK_START 分「编译」「验证」「运行」三大节，代码块 + 必要说明齐备。
14. **离线真机环境快照 `mars/ENV.md`（2026-12-24 确立）**：集中记录真卡机环境口径——
    SDK/驱动/toolchain 版本、wheelhouse 路径口径、完整环境变量集合、编译器包装目录、
    依赖安装来源。编译复现时不必翻 AGENTS.md 长篇构建节，多项目可对照同一环境口径。
    **不含内网 IP / 凭据 / SSH 密码**（§0.4 红线）；与 AGENTS.md 的关系：ENV.md 记环境
    事实，AGENTS.md 记约束、踩坑与过程。
15. **性能基准与优化台账 `mars/PERF.md` + `mars/benchmarks/`（2026-12-24 确立）**：
    - **Mars 基线定义（2026-12-24 确立）**：性能基线的**第一参照 = Mars SDK 自带算子库
      （如 hcBLAS / hcDNN / HCFLASH / hcTriton 等）在同等 shape / dtype / 精度 / 卡数 /
      输入规模下实测的性能**；这才是 Mars 平台上的"同口径基线"，而非 CPU / 上游官方
      硬件的跨口径数字。基线值必须来自真卡实测、写清 SDK 版本与测试命令，存入
      `mars/benchmarks/` 原始数据。
    - **基线不是上限（重要）**：SDK 自带算子库往往**仍有优化空间**（例如 host dispatch
      配置、per-shape 表、grid layout、warp64 语义、htcore MMA 分块、HCCL 编排、融合
      减少访存等）。达到或接近 SDK 基线**不代表优化结束**，须评估是否存在可提升空间：
      有空间则在阶段 5 继续优化并在台账登记；确无空间时写明判断依据与回退条件。
      **禁止把"对齐 SDK 基线"当作性能终点而跳过优化分析**。
    - **不强制相对基线**（部分项目无 SDK 同口径可对照项，如纯 Python 编排层）；但
      **必须记录对照口径与真实测得的绝对值**（吞吐/延迟/加速比、模型/输入规模/并发/
      卡数/精度、SDK 版本、命令），有基线则对比、无基线则记绝对值 + 测试条件——
      **不造假、不因缺基线卡流程**。
    - **平台特性性能优化台账**：逐项记录「优化项 | 依托的 Mars 平台特性（warp64 /
      htcore MMA / HCCL / VMM / hcTriton / 编译器选项等）| 优化前 | 优化后 | 收益 |
      回退条件 | 对应技能/提交」，与 `docs/PORT-HISTORY.md` 的「性能优化项」互相引用；
      通用可复用经验按 §0.10 反哺平台技能。
    - `mars/benchmarks/` 存性能脚本与**原始结果数据**（非只写结论），保证可复现、可复核。
16. **版本发布回归门禁（2026-12-24 确立）**：每个版本分支发布前必须跑一遍
    `mars/tests/` 全量 + **所有「支持 / 转支持」项专项回归**（尤其已转支持的项，防止
    迭代改坏）；结果入 `mars/reports/`，作为 §8 推送前检查项之一。回归失败不得发布。
17. **上游同步追踪 `mars/docs/UPSTREAM-TRACK.md`（2026-12-24 确立，2026-12-28 修订）**：记录官方上游
    版本（tag）的新版本追踪——`日期 | 上游 commit/tag | 本次取舍 | 对拍结论 |
    对应分支`；服务 §1A 新版本到来→建版本分支+main 更新为该版本线的迭代，以及版本分支的 tag 移植决策。
18. **基准冷启动伪影与 max-of-N 取数规范（2026-12-29 确立，平台级，适用所有 bench）**：
    - **冷启动伪影**：venv 重建后 / 新 shape 首测，run1 的 TTFT 异常高（实测 4.0-4.9s
      vs 稳态 0.38-0.51s）——根因 = 请求内 triton JIT 编译（kernel 特化 + autotuner +
      dynamo 编译），**不是稳态实力、是冷启动伪影**；bench_serving `--output-file` 每 run
      accumulates 一行，归档 JSONL 存所有 run。
    - **取数规矩（老板确立）**：每个性能测试条件跑 3 次（run1/run2/run3）→ 以最高值（max）
      作为该条件最终值 → 所有 run 数据都记录（冷启动模式/方差可追溯；throughput 越高越好，
      max = 稳态实力，避开 run1 冷启动拖慢）。
    - **报告纪律**：区分冷启动（run1）与稳态（run2/run3，热 triton 磁盘缓存）；基准差距用
      稳态数（不用 run1）；厂商 AOT 基准无此 JIT 开销 = **结构性不对称**（部署对比注明）。
    - **数据更正纪律**：汇报/审计结论/台账引用任何基准数字前，先核对数据仓有无更正 commit /
      最新稳态盘点——数据仓项目 README 的 Correction 节是权威更正源；有更正用更正值，冷启动
      伪影数（run1）不作稳态结论（审计侧同步 `mars-hpcc-audit` §2 判定流程）。
    - **实证案例**：某版本线 3K1K 格 run1 为冷启动伪影（吞吐较稳态低四成以上），按稳态口径
      更正后与老板基准的差距从 ~2x 收窄至 ~1.17-1.43x；本就热的 run（ Earlier 批次 kernel
      预热过同批 triton kernel）无双峰——具体数值与更正记录见 `mars-hpcc-sglang` 技能
      item 64 锚点节。
19. **Benchmark 三级规范（2026-12-29 确立，老板定，生态级）**：按测试目的分三级；
    **条件框架无关——适用于所有推理框架**（vllm、sglang、llama.cpp、ollama 等每个框架
    都按此条件测），统一口径 = 并发档/输入输出尺寸/次数/max 取数/数据保存/报告格式；
    benchmark 数据**均存入 `mars-hpcc-data` 仓库**。
    - **一级 · 算子级**：算子/kernel 优化基准——若优化，也**分版本 A1/A2 向上加**
      （每个优化版本为独立加测档）。
    - **二级 · 推理框架推理验证/开发级**：只跑 **C1/C8** 并发，输入输出
      **256x256、1024x1024、3072x1024**；**每条件跑 3 次取最大值**（§6A.18 max-of-N
      的应用），**每组数据都保存**；形成**框架-日期报告**。
    - **三级 · 推理框架镜像推理/发布级**：跑**全部 C1/2/3/4/8/16/32/40/64/128**，输入输出
      **256x256、1024x1024、3072x1024**，看卡数 **1卡/2卡/4卡/8卡**；**保存日志**，
      **按卡数整理数据报告和 csv**，按参考脚本生成内容。
    - **参考脚本（level-3 harness 参考实现，仅 vllm/sglang 示例）**：
      `scripts/bench-level3-vllm.py`（vllm bench serve；GPU_COUNTS 配 1/2/4/8；解析
      Output/Peak/Total throughput + TTFT/TPOT/ITL；per-case detail log + summary csv
      （并发数,Output Token,Peak Output Token,Total Token,TTFT,TPOT,ITL）；单轮
      MAX_WAIT 600s 超时杀进程组 + 健康等待）与 `scripts/bench-level3-sglang.py`
      （sglang.bench_serving --backend sglang --random-range-ratio 1.0 --request-rate
      inf；同并发/尺寸结构）。**其他框架按各自 benchmark 工具适配同样条件**
      （llama.cpp→llama-bench/llama-server 打流、ollama→ollama bench/打流方式等）——
      参考实现是示例，不是范围限定。两脚本模型名动态取自服务 /v1/models、地址为本地
      回环，无运维信息。
    - **活文档条款**：benchmark 规范若还缺，后续**根据经验总结补充**（RSI 相互优化——
      规范持续补，非一次性）。
20. **端侧 Jetson 对比 benchmark（2026-12-29 确立，老板定，mars-edge 线）**：
    「mars-edge 对比 Jetson」的专门边侧 benchmark 类别——**和 Jetson 一样地测**（按
    Jetson AI Lab 的 benchmark 方法/条件跑 Mars，Mars vs Jetson 对比才成立/同构可比）；
    与 §6A.19 三级规范维度不同、互补（三级 = 框架内部开发/发布基准；本条 = 边侧对标
    Jetson 专用）。
    - **Workload（同 Jetson AI Lab 口径）**：
      ① Throughput bench——~2K-in/128-out、加速档 off、c1/c8、output tok/s；
      ② SPEED-Bench——写作+摘要真实任务、≤256-out、c1/c8、加速档
      off/MTP/DFlash/DFlash2/DSpark。
    - **Runtime 范围（老板定 2026-12-29）**：**主对比 runtime = vLLM**——Jetson AI Lab
      性能数据基于 vLLM，故主口径 = Mars vLLM vs Jetson vLLM（同 runtime 才对齐/可比）；
      一并纳入 **llama.cpp + ollama**（Mars 侧 runtime，同入对比）；**sglang 待后续
      补充**——等 sglang 定下来再加进对比（现在不等它）。
    - **可比性边界**：硬件不等价 → 看**量级+趋势**，不比绝对值等价。
    - **方法学来源（引用、不重写）**：`mars-ai-edge/benchmarks/JETSON-ALIGNMENT.md`
      （mars-hpcc-data 仓 @7a4314a）——Jetson 两方法在 Mars 的测法+条件表+可比性边界+
      加速方法映射（off/MTP/DFlash2 实跑；DFlash-v1/DSpark 缺口行级证据）全记录在案；
      本条只定义「和 Jetson 一样测」，测法细节以 JETSON-ALIGNMENT.md 为准。
    - **数据与报告（老板规矩）**：3 次×max 取数（§6A.18，适用处）；数据落
      `mars-hpcc-data`（`mars-ai-edge/`）；报告简洁。
21. **首调税与 warmup 消解（2026-12-29 确立，平台级，适用所有推理框架）**：与
    §6A.18 互补的两条腿——§6A.18 管「冷启动 JIT 伪影定界 + max-of-N 基准取数」，
    本条管「**消解**（warmup 消首调税）+ **部署**（首请求不冷）」；基准取数用
    max-of-N（§6A.18）、部署首请求用 warmup。
    - **per-process 首调税（首请求税，与冷启动 JIT 编译是两回事）**：每个
      (进程, shape) 的**首请求**交税——fi GDN 大额且随长度缩放（~0.5s@256² /
      ~1.3s@1K² / ~2.6s@3K1K、**磁盘缓存不消除**）；triton 小额（~0.03-0.16s、
      缓存温时）。**教训**：曾被误读成「fi GDN 稳态慢 6.8×」——3 次×max 取数
      当场揭穿（item 71）：真稳态 A1≈A2（差 0.7-3.1%），**首调税 ≠ 稳态慢**。
    - **warmup 消解方法学**：启动 warmup 覆盖服务长度——health 后、计量/服务前，
      按 serve shapes（256/1K/3K）各发预热请求 → 首请求不冷。**实证**：TTFT
      481.6→180.4ms 吸收。
    - **落地三条（2026-12-29 mars-sglang item 76 实证更正）**：
      - **(a) 基准 harness 预热段**（管基准公平）：shape 覆盖 = 服务输入长度全集
        （基准矩阵三档 256/1024/3072；部署侧按实际 serving 长度 profile 覆盖至最长档）；
        每 shape **1 发**预热请求（首请求即吸收 per-process 首调税 + per-shape JIT；
        方差大可加第二发）；**与计量请求同通道**（同 harness 发请求，命中相同
        kernel specialization）；预热 run 写独立文件（warmup-*.jsonl）、计量集 =
        预热后每 shape 3 正式 run（3 次×max 规矩不变，全记录含预热 run 并标注）。
      - **(b) 生产/镜像配方（零代码）**：sglang 四条版本线（0.5.21/0.5.23/1.0.0/
        1.0.1）均内置 `prefill_shapes` warmup 函数（warmup.py:130/137，装饰器带
        rust_server=True 参数——1.0.x rust server 路径元数据，python http_server
        execute_warmups 不阻挡）；覆盖 = 64→32K 全 prefill 形状（2 的幂 + 1.5x
        中间点，page_size 对齐——**含 256/1024/3072 服务长度**）；实现 = 按形状发
        真实生成请求（max_new_tokens=1）经 tokenizer_manager。用户启用方式 =
        命令行 **`--warmups=prefill_shapes`**（execute_warmups 钩子原生支持，零代码）。
        无 lengths 定制 flag，但内置 prefill_shapes 的固定形状集（64-32K 幂+中点）
        已覆盖服务长度域。
      - **(c) 可选 follow-up**：默认自动启用（无 flag 开箱即用，~10-20 行/线小改，
        需上游 diverge 权衡——老板若要再立项）。
      - **(d) A3 实证（item 76 已收口，2026-12-31 入册）**：A3AUTO（正式配置：
        自动启用 warmup、无 harness 段）fresh-server 首请求（run1）TTFT——
        0.5.23 线 256²/1K²/3K1K = **190/171/328 ms**（itl_med 6.66-6.76、run1 tp
        即温级）、1.0.0 线 = **154/163/313 ms**；冷启动对照 3K1K 冷 = 4023-4933 ms
        （item 71 run1 记录）→ **首请求 13-16x 改善**；稳态（3×max）0523 =
        117.04/144.72/143.47、1.0.0 = 114.35/135.52/143.64 tok/s；A3F（flag 版
        预热）run1 = 0523 204/204/328、1.0.0 156/159/310 ms（机制等价佐证）；
        镜像级同证（A3 镜像内 auto-warmup、RC291935/RC292102）：首请求温级 +
        ③ 门 ratio 1.00-1.01/0.99。数据源：mars-hpcc-data
        `projects/sglang-mars/data/item76-warmup-rerun/`（commits
        3581ec7/be84e3d/c216777，run1 TTFT 逐 run 明细在 a3auto-*.jsonl 每文件首行）
        + `item85-image-release/`（78bc1df/d22ad5e，镜像级数据）。
      - **首调税三类结构（warmup 三类全消）**：per-process 首调（上条）+ per-shape
        triton JIT（冷缓存首遇 ~4-5s）+ fi GDN 模块级 JIT（一次性、shape 无关、
        磁盘缓存跨会话）——三类均被预热吸收。
    - **平台级适用**：首调税 + warmup 消解适用**所有推理框架**（vLLM/sglang/
      llama.cpp/ollama——任何 serving 的首请求/新 shape 都交税），非只 sglang。
22. **报告排版规范（2026-12-30 确立，生态级——所有报告适用）**：所有报告按
    `html-report-craft` 技能排版（vendored 自 GoogleChrome/modern-web-guidance，
    Apache-2.0，离线可用），**字体大小规范化**：
    - **Type scale 一套一致**：正文/标题/强调/引用/统计图共用一套字阶，CSS 变量
      统管——**别散落 inline style**；
    - **无障碍不丢**：200% 文字缩放不丢内容（WCAG 1.4.12）、标题层级不跳级、
      表格语义（th/caption/scope）、SVG 图表可达性（role/aria/desc）；
    - **末尾声明行**：报告末尾带一行「排版遵循 Modern Web Guidance（GoogleChrome）
      最佳实践」；
    - **细则引用不重写**：`html-report-craft` 技能三指南——
      `guides/visual-design/typography.md` /
      `guides/visual-design/improve-text-layout-and-legibility.md` /
      `guides/css/fluid-scaling.md`；
    - **范例参照**：mars-hpcc-data `mars-ai-edge/reports/TEMPLATE-TYPOGRAPHY.md`
      （edge 系已落地的 type scale 约定 + 自检清单；参考实现
      `scripts/gen_item81_report.py`）。
23. **数据报告规范（2026-12-30 确立，生态级——所有数据/测试/基准/性能报告适用）**：
    §6A.22（排版）的延伸，管报告**结构与数据呈现**；与报告体系（报告跟任务/门户/
    Orca 可点链接+飞书副本）互链。
    - **报告结构模板**：
      - **头部注记四要素**（报告开头引注块）：数据来源（仓内路径/项目/波次）、
        数据版本（仓 commit+收数日期，`gen_reports.py` 生成自动注入）、口径
        （测量条件/判定口径/对照基准）、日期（测量日期+生成日期）；
      - **五节框架**：概述 / 方法学 / 条件 / 结果 / 结论（MD 与 HTML 报告同构；
        结论只陈述数据事实，达标判定留决策方）。
    - **数据呈现规范**：吞吐单位 `tok/s`、数值**两位小数**；3×max 取数标注格式
      「3 runs, max=final, all runs recorded」（§6A.18 的标注面）；**缺数据如实
      标注**（「数据未存」+ 参照指针，不得留空或臆造）；对照基准注明「固定参照、
      非本轮重跑」类口径。
    - **命名约定**：新数据一律 `projects/<项目>/data/itemNN-<topic>/`（item 编号+
      主题），报告文件 `<topic>-YYYY-MM-DD.<ext>`；日期 `YYYY-MM-DD`；**存量不回填
      改名**（防门户/报告指针断链——既有目录名保留，新约定只约束新数据）。
    - **门户组织**：门户报告放 `reports/<类别>/`（类别=coverage/edge-pilot/framework/
      llm-serving/operator-lib/performance-comparison 等），**`reports/index.html`
      登记为发布闭环步**（报告产出后登记指针行，类比 §7.1 run 包清单）。
    - **合规范例参照**：mars-hpcc-data `mars-ai-edge/reports/item81-batch1/`
      （HTML：§6A.22 排版+头部注记+结构节齐全）+ `TEMPLATE-TYPOGRAPHY.md`
      （type scale 约定+自检清单）；MD 头部注记范例 = `reports/llm-serving/
      qwen4-35b-a3b-cross-framework-status.md`（四要素式）。
    - **存量整改**（分阶段，Boss 拆单）：不合规 HTML 照 item81-batch1 模板补齐
      （声明行+type scale+结构节）→ MD 头部注记统一化 → 命名仅新数据适用。
## 7. 发布 SOP（概览；全文见 references/publish-sop.md）

```bash
S=~/.dsh/skills/mars-hpcc-github
# 0) 会话门禁（§0.9）：动手前已加载 mars-hpcc-github + offline-build + convert + 项目专属技能；
#    再跑审计门禁：bash $S/scripts/audit.sh <repo>  （全树：禁串/CI/运维信息/README GPU 型号）
#    commit/notes 文本审计：bash $S/scripts/audit.sh --text <信息文件>（禁串+GPU 型号+版本号模式）
# 1) 孤儿单提交：git checkout --orphan publish-orphan && git add -A
#    git commit -m "Port <Project> to Mars HTHPCC" --author="<repo> <dev@<repo>.org>"
#    git branch -M main
# 2) 建仓库（org endpoint）+ 推 main + <version> 双分支 + tag -f v<X.Y.Z>
#    + 设仓库描述（§4.2 新模板，无 GPU 型号）+ 回读核验
# 3) Release（POST releases，标题=tag、正文≤3句无版本）+ wheel 附件（幂等重试；
#    wheel 本地版本段=mars 版本标识 §3——PEP 440 例外保留 `+`）
# 4) 验证：release 数核对、禁串复审计、secret-scan 误报清洗（Mistral 类名拆行等）
# 5) Projects 回写（§11，强制）：看板与三个跟踪 Draft item 在位（新仓按 §11.5；不重建跟踪 issue）；
#    更新「版本状态」（tag/Release/wheel/镜像）、「待执行计划」勾选并附证据
```

API 辅助脚本：`scripts/gh_api.sh`（REST 调用）、`scripts/gh_upload.sh`（附件上传）、
`scripts/audit.sh`（推送前审计）。token 经 `git credential fill` 读取，不落命令行。

### 7.1 run 包发布双 README 规范（2026-12-30 老板常设规矩）

**每次发布 run 包（二进制 .run 安装包）必须同步两个 README**——与 docker 镜像
§9.1（`mars-hpcc-docker` 技能）同一条「发布产物必同步文档仓」原则的两态（docker
镜像 / run 包）：

1. **版本 README**：放对应产品/框架目录下，命名类比「产品-版本-README」，
   **六节结构按 run 包适配**：
   1. 版本特性（该版本要点/基线/关键修复）
   2. 获取包（下载位置·Release 引用）
   3. 安装说明（.run 纯净安装·`/opt/` 路径·前置驱动与 SDK·profile.d env——
      见 `mars-hpcc-dev-overview` binary-package-install 约定）
   4. 使用·配置——**全部支持的启动方式**（2026-12-31 老板规范细化）：按产品
      **实际支持**哪几种全列上（分序号、每方式=启动命令+简述；普通启动 /
      MTP 投机解码 / DFlash 等——支持哪几种列哪几种、**不支持的别列**；
      运行说明文档要全、不是单个示例运行命令）
   5. 验证·性能测试（命令 + 真实输出）
   6. 注意事项（卸载·已知限制·门控）
2. **run 包清单节**：类比 ACR 清单——在主 README（或仓内既有发布台账）加
   「已发布 run 包清单」表（产品 | 版本 | run 包引用/位置 | digest | 日期 | 状态）。
3. **发布闭环挂接点**：发布 SOP（本节上方步骤）在 Release/附件之后**追加
   「run 包 → 同步版本 README + 清单」步**——类比 `mars-hpcc-docker` §9.1
   「三步未毕不算闭环」；README 红线口径同仓内既有约定（§5）。

## 8. 推送前检查清单

- [ ] **移植会话门禁**（§0.9）：本会话动手前已加载 `mars-hpcc-github` + `mars-hpcc-offline-build`
      + `mars-hpcc-convert` + `mars-hpcc-audit` + **平台技能底座**（gpu-specs/dev-*/offline-build 按涉及面）
      + 目标项目专属技能（项目约定优先）；纯诊断也先加载再结论
- [ ] **审计门禁通过**（`mars-hpcc-audit`）：全树红线 + `--text` + `--names` + `--desc` +
      资产库 `sync-sanitize --check` 按场景执行，结论与误报定性已留 `AGENTS.md`「审计记录」
      或 ledger，**未写入 README / README_CN.md**
- [ ] **三类反哺技能**（§0.10）：① 项目迭代经验 → 项目技能；② Mars 平台适配/性能优化经验 →
      平台技能；③ 可通用化的设计/规范 → `mars-hpcc-github`；仅反哺真卡验证有效的通用结论，
      在 PORT-HISTORY / KNOWN-ISSUES 记「反哺去向」
- [ ] **分支拓扑与 README 口径**（§1A）：main=最新移植版本线+适配优化，README 英文默认 +
      `README_CN.md` 中文版（英文概述上方有 `[中文版](README_CN.md)`，两版十节同口径）+ 全版本矩阵；
      上游 tag 版本分支承载该版本适配/优化、单版英文按版本裁剪；免责声明双语固定文案不变
- [ ] **tag 分支不自动移植**（§1A）：未指明目标 tag 时已停下提醒并询问，未自行挑选/批量移植
- [ ] 禁串审计零真命中（子串级、大小写不敏感；误报逐条人工确认）
- [ ] commit message 与 release notes 正文**零版本号**、零厂商标识、零 GPU 型号编号
- [ ] README 零 GPU 型号编号（X201/htcore1000 等 → "Mars GPU"；audit.sh 有专项检查）
- [ ] **X 系 GPU 型号全树零出现**（X201/X203/X204 等，含 AGENTS.md/源码注释/构建脚本；audit.sh 专项检查）
- [ ] 提交信息 `Port <Project> to Mars HTHPCC`，作者=仓库级身份，孤儿单提交无父提交
- [ ] **mars 版本标识就位**：AGENTS.md §1 + 新 wheel 本地版本段 + Release 附件（§3；**README 不含**——README 禁 SDK 版本号，§5.2）
- [ ] **发布产物命名分隔符**（§3，2026-12-24）：tag / `.run` / tar.gz / 镜像 tag 中
      SDK 版本/栈标识一律 `-`（`v<X.Y.Z>-hpcc<SDK>`），**禁 `+`**；**wheel 版本号本地段为
      PEP 440 技术例外保留 `+`**；旧 `+` 式存量不回填
- [ ] **发布产物名无不明占位标识**（§3 产物命名卫生，2026-12-24）：tag / Release / wheel /
      二进制 / `.so` / tar / `.run` / 镜像名不得含 `none`/`empty`/`null`/`undefined`/`unknown`/
      `placeholder`/`tbd`（wheel `py3-none-any` 兼容标签豁免）；构建脚本版本变量缺失须
      fail-fast——`bash scripts/audit.sh --names <产物名>` 门禁
- [ ] 仓库名称=`<开源仓库名称>-mars`、org=`mzyuan-metax`（§4.1）；仓库描述=固定模板（§4.2，**无 GPU 型号**）
- [ ] **发布后描述回读门禁**：`bash $S/scripts/audit.sh --desc <repo>` 通过（§9.17）
- [ ] README 十节齐（概述含版本小节/特性/功能/提示词/编译/验证/运行(Demo)/Requirements/Release情况/免责声明；
      免责声明含联系邮箱、固定文案置底），约束/条件/过程描述在 AGENTS.md（专项内容如 OPS.md 已建并引用）
- [ ] **README 零 SDK 版本号**（公共变量、环境级信息 → AGENTS.md §1 / wheel 版本段 / Release；
      audit.sh 专项检查，§5.2）
- [ ] **测试报告就位**（§5A）：项目涉及类别才测；README「功能」节只写涉及类别
      （不涉及的整行不写、不留占位），涉及类别必须给覆盖率/支持率结论（禁空话）；
      支持/不支持清单（含原因）入 `mars/reports/`，**「初判不支持」与「转支持」四态追踪**
      与 PORT-HISTORY「转支持记录」一致，测试代码入 `mars/tests/` 且可复现
- [ ] **Runner 可复现**（§5A runner 可复现门禁，2026-12-24 确立）：AGENTS §6 宣称的测试
      结论可被入库 `mars/tests/` runner 复现（runner 改动后实跑一遍；相对路径对仓库结构自检）
- [ ] **目录结构就位**（§6A）：源码原始结构 + README.md（上游 README 已备份）+ AGENTS.md +
      `mars/` 目录（README.md / QUICK_START.md / ENV.md / PROMPT.md / docs /
      requirements.txt·DEPS.md / reports / models·ops·samples / tests / plugins / scripts）
- [ ] **项目类型专属目录就位**（§6A.8/.9/.10）：推理/训练框架 → `mars/models/<模型名>/`；
      算子等库 → `mars/ops/`；有 demo 案例的项目 → `mars/samples/<案例名>/`（一案例一文件夹 +
      案例 README + `samples/README.md` 总述）；按项目类型取舍
- [ ] **`mars/docs/` 项目文档就位**（§6A.11）：逐项支持/不支持清单（算子/函数/接口/命令参数等，
      四态含原因）+ 测试脚本用法 + `PORT-HISTORY.md`（表格化+转支持记录）+ `KNOWN-ISSUES.md`
      + `PORT-DIFF.md` + `docs/README.md` 索引
- [ ] **`mars/README.md` + `mars/QUICK_START.md` + `mars/ENV.md` 就位**（§6A.12/.13/.14）：
      mars 目录说明与维护技能；详细编译/验证/运行入 QUICK_START，根目录 README 这三节只留代码块；
      ENV.md 记真机环境快照（无 IP/凭据）
- [ ] **性能基准与优化台账就位**（§6A.15）：`mars/PERF.md`（以 SDK 自带算子库同口径实测为
      第一基线 + 真实绝对值；**基线不是上限**，须评估优化空间并写明结论；平台特性优化台账：
      优化前/后/收益/回退条件）+ `mars/benchmarks/` 脚本与原始结果
- [ ] **基准取数规范就位**（§6A.18）：每条件 3 run 取 max + 全 run 数据记录；冷启动（run1）
      与稳态（run2/run3）区分、基准差距用稳态数；引用基准数字前已核对数据仓更正源
      （Correction 节）；厂商 AOT 对比已注明结构性不对称
- [ ] **基准档位口径就位**（§6A.19）：三级规范档位已确认（算子级 A1/A2 向上加 / 开发级
      C1·C8×3 尺寸×3 次取 max / 发布级全并发×3 尺寸×1·2·4·8 卡）；条件框架无关（所有推理
      框架同口径）；数据存 mars-hpcc-data；发布级按参考脚本产出报告与 csv
- [ ] **边侧对标口径就位**（§6A.20，mars-edge 线）：Jetson 对比按 Jetson AI Lab 同条件测
      （Throughput bench + SPEED-Bench、加速档 off/MTP/DFlash/DFlash2/DSpark 口径）；
      runtime 范围 = vLLM（主，对齐 Jetson 数据口径）+ llama.cpp + ollama（sglang 待后续）；
      数据存 mars-hpcc-data（mars-ai-edge/）；报告简洁
- [ ] **首调税/warmup 口径就位**（§6A.21）：部署首请求有 warmup 覆盖服务长度（首请求
      不冷，实现以 mars-sglang item 76 收口为准）；基准取数仍按 §6A.18 max-of-N——
      首调税 ≠ 稳态慢，不得混同
- [ ] **报告排版规范就位**（§6A.22）：报告按 html-report-craft 排版（type scale 一套
      一致/CSS 变量统管/无障碍不丢/末尾声明行）；细则引三指南不重写
- [ ] **数据报告规范就位**（§6A.23）：头部注记四要素 + 五节框架；tok/s 两位小数、
      3×max 标注、缺数据如实标注；新数据 itemNN-topic 命名；门户 index.html 登记
- [ ] **run 包双 README 就位**（§7.1）：run 包发布同步版本 README（六节适配）+
      run 包清单节加行；闭环三步未毕不算完成
- [ ] **发布前全量回归通过**（§6A.16）：`mars/tests/` 全量 + 所有「支持/转支持」项专项回归，
      结果入 `mars/reports/`，失败不得发布
- [ ] **平台级不适配走补丁仓并标注归属**（§0.11）：SDK/驱动平台级缺口已转入
      `mars-hpcc-sdk-patches` 开发（`/opt/hpcc-patches` + `GAPS.md` 台账），
      且项目 `PORT-DIFF.md` / `KNOWN-ISSUES.md` / `PORT-HISTORY.md` / AGENTS.md
      已显式注明「此部分在平台补丁 `mars-hpcc-sdk-patches` 中维护」（含补丁族与版本）
- [ ] **上游同步追踪就位**（§6A.17）：`mars/docs/UPSTREAM-TRACK.md` 记录官方新版本同步/取舍
- [ ] **依赖文件 + 安装脚本就位**（§6A.6）：Python `mars/requirements.txt` / C++·混合 `mars/DEPS.md`
      （精确版本，单一事实源；上游清单保留原位）+ `mars/scripts/install_deps.sh`（离线感知）；
      README「Requirements」节关键依赖紧凑表 + 指向依赖文件
- [ ] **.run 打包/发布脚本在 `mars/scripts/`**（§6A.7：pack.sh 等；binary-package-install 规范）
- [ ] AGENTS.md 八节齐（重要事项/踩坑/验证数据/已知限制在位；测试覆盖明细引用 mars/reports/）
- [ ] CI/治理文件已清（`.github/` 等），dependabot 分支已删
- [ ] 无运维信息（IP/密码/内网路径/凭据）
- [ ] tag 与上游同名、force 重打；Release 正文从简；附件上传成功且大小核对
- [ ] force-push 场景：forks=0 已确认、双分支+tag 同步、release 重复项已清
- [ ] **Projects 看板三个跟踪 Draft item 在位**（版本状态 / 已知问题 / 待执行计划，
      §11；issue 回归 bug/特性专用）
- [ ] **本次写入动作已回写 Projects**（版本状态已更新 / 待执行计划已勾选并附证据 commit/tag/wheel/镜像；§0.8）

## 9. 已知坑（GitHub 工具链，全部实测）

1. **bash 传输层 redact 凭据关联模式**（`TOKEN=$(...)` → `***`）→ API 操作一律走脚本文件
   （`scripts/gh_api.sh` 模式），不在命令行内联 token 提取。
2. **大文件上传空响应=瞬态** → 幂等重试 + 响应落盘诊断；上传后核对 size。
3. **删 tag 重建后旧 release 可能不自动消失**（双 v2.6.3 教训）→ 重写式发布后必查 release 数并清理。
4. **推送 secret-scanning 误报**：32 字符类名（`Mistral3ForConditionalGeneration`）触发 Mistral API Key
   误报 → EntryClass 拆多行 / 导入改模块别名；测试用 sk-key/证书头拆串；`gpuDirectRDMACapable`
   是已知误报（含 "MACa" 子串）。
5. **本机 ssh 系统配置损坏** → ssh/scp/rsync 一律 `-F /dev/null`；GitHub 推送用 HTTPS
   （credential store），SSH key 对 github 时好时坏。
6. **GitHub API 删仓库 403**（OAuth app 限制，perms.admin=true 也没用）→ 删仓库只能网页端；
   建 org 仓库/Release 用 token 正常。
7. **沙箱 /tmp 不跨调用共享** → 跨步骤状态文件放 workspace。
8. **org endpoint 建仓库偶发空响应** → 重试 3 次、间隔 5s（见 publish-sop）。
9. **PEP 440 本地版本段**：`+<框架名称><框架版本>-hpcc<SDK版本>` 合法（字母数字段以 `.`/`-`/`_`
   分隔）；按 2026-12-24 命名约定，**wheel 版本号本地段为技术例外保留 `+`**（PEP 440 规定；
   tag/`.run`/镜像等其他产物用 `-`，§3 分隔符约定）；setuptools 生成时注意 `-`/`_` 规范化差异，
   发布前以 `pip install` 实测可解析为准。
10. **tag 与分支同名时 force-push 会断 release 的 tag 关联**（hcoplib `0.4.17` 教训）：
    refspec 歧义 + tag 移动瞬间会使 release 变 `untagged-<旧SHA>`。重写后必逐个核对
    release 的 `tag_name`；若变 untagged，`PATCH releases/{id} {"tag_name": ...}` 恢复
    （附件不受影响）。推送 `src:dst` 时用完整 ref（`refs/heads/<branch>`）避免歧义。
11. **平台兼容性**：`scripts/` 工具主支持 **Linux + GNU**（当前工作区环境）；
    macOS / Git-Bash 基本可用（grep 区间量词、find -maxdepth、UTF-8 locale 有细节差异）；
    BusyBox 与 Windows 原生不受支持。**切换平台时先跑 `bash scripts/platform-selftest.sh`**，
    按其 FAIL/WARN 提示适配后再用（脚本非 POSIX sh，须以 bash 执行）。
12. **重试/重写必须显式引用目标分支 tip，不得依赖当前 HEAD**：tag 推送失败后重试时若 HEAD
    停在别的分支，`git tag -f <tag>`（不带目标）会把 tag 打到错误提交（vLLM `v0.32.0` 教训：
    重试时 HEAD 在旧 v0.35.0-dev，tag 被打到 17de166）。正确：`git tag -f <tag> <目标分支或SHA>`。
13. **force-push 前核对并发修改**：远端分支 SHA 若与本地预期不符（如被其他会话/进程推送过），
    先比对再决定——发现并发开发内容（新补丁/新提交）时**不得盲目覆盖**，停下与用户确认
    （vllm-omni-mars 实例：main 与 v0.34.0-dev 在规范化推送后被外部推入新 KV-cache 补丁内容）。
14. **ProjectsV2 挂载瞬态错误**（2026-12-21 实测）：`addProjectV2ItemById` 偶发
    UNPROCESSABLE「created a temporarily...」→ 间隔数秒重试即成功；若目标仓库
    **issues 被禁用**（REST 410）→ 先 `PATCH repos/{org}/{repo} {"has_issues":true}`
    再建 issue（仅 bug/特性；跟踪内容走看板 Draft item、不依赖仓库 issues——tvm-ffi-mars 实例）。
15. **org 级残留扫描**：`GET /search/code?q=<串>+org:mzyuan-metax` 可用于全组织代码残留扫描
    （2026-12-21 实测 X201/X203 命中 0）。
16. **ProjectsV2 单选字段 mutation 名**（2026-12-21 实测）：schema 中**不存在**
    `updateProjectV2ItemFieldSingleSelectValue`——正确为 `updateProjectV2ItemFieldValue` +
    `value: {singleSelectOptionId: ...}`（写前可 introspection 核实：
    `__type(name:"Mutation"){fields{name}}`）。
17. **发布前必须重载技能**（2026-12-21 教训）：onnxruntime-mars / triton-inference-server-mars
    发布时仍用旧描述模板（含 GPU 型号）——发布**会话早于技能更新**或引用了缓存约定。
    对策：发布流程开始处重新加载 `mars-hpcc-github`；发布后必跑
    `bash $S/scripts/audit.sh --desc <repo>`（远端描述回读门禁，X 系型号/厂商标识/模板核验）。
18. **Gitee SSH 推送受本机 ssh 系统配置损坏影响**（2026-12-24 实测）：本机 `/etc/ssh/ssh_config.d/` 存在损坏配置时，git 对 Gitee 的 SSH 操作报「Bad owner or permissions on /etc/ssh/ssh_config.d/...」→ 用 `GIT_SSH_COMMAND="ssh -F /dev/null"` 前缀执行 git push/ls-remote（与 §9.5 ssh/scp/rsync `-F /dev/null` 同口径，补 git 场景；§12.2 gitee remote 即 SSH）。另 **Gitee API token 与 git 凭据可能不同源**：credential store 里的 gitee 条目可能是 git 口令而非 API 个人令牌——API 401 时勿反复重试，标记待用户补充令牌。
19. **Gitee 删 tag 连带删除关联 Release**（2026-12-25 实测）：`git push gitee :refs/tags/<tag>` 删 tag 后，Gitee 自动删除该 tag 关联的 Release（列表静默少一条）→ 超配额仓 tag 强推被拒时的「删+重推」处置必须**随后按 GitHub 同标题/正文重建 Release**（target_commitish=新 tag SHA），并核对 release 总数。
20. **Gitee 仓超免费配额时 tag 强推被拒、delete+新建可过**（2026-12-25 实测）：仓体积超免费配额（如 1024MB）时，tag 的 force update（`+ old...new`）被拒「Repo size exceeds quota」，但删除后重推（`* [new tag]`）与分支强推可通过——配额膨胀主因是多次重写式发布的不可达对象累积，治本须网页端仓库 GC 释放（**入口：仓库 → 管理 → Git GC**，即 `https://gitee.com/<org>/<repo>/settings#git-gc`；push 拒绝信息附 HelpLink）；GC 需网页端手动触发（API 无对应端点），处置后仍随时可能再拒，重写式发布前先看仓体积余量。
21. **只读 HOME 下 git push 凭据存储锁致命错误**（2026-12-25 实测，DSH 沙箱 home 只读场景）：`credential.helper=store` 默认写 `~/.git-credentials.lock`，home 只读时报 `fatal: unable to get credential storage lock ... Read-only file system` 并中断 push（GitHub 侧有时因凭据已缓存而幸免，Gitee 侧易触发）。规避：`git -c credential.helper= -c credential.helper='store --file=<可写路径>/.cs-creds' push ...`——**先空值清空全局 helper 列表，再指向凭据库的可写副本**（单纯 `-c` 追加不覆盖全局项，仍会先撞只读 store）；推送完成删除临时凭据副本。

## 10. 存量仓库整改（可选，高风险操作）

现存 22+ 仓的旧提交含版本号/旧风格信息（如 `Mamba-SSM 2.2.4 port for ...`）、旧六节 README、
旧版式 wheel（`+mars<SDK>` 等）、README 含 GPU 型号编号（`X201` / `htcore1000` 等）。
如需按本规范整改：

1. 逐仓评估收益（公开可见性高、含敏感串者优先）；
2. 重写=amend/新孤儿提交 + force-push 双分支 + `tag -f` + release 重建 + 重复 release 清理；
3. 前置：确认 forks=0；告知 GitHub SHA 短期保留行为；整改后跑 `scripts/audit.sh` 复核。

不整改的仓库保持现状即可——本规范自下次发布起强制执行（旧 wheel 不回填新标识）。

> 2026-12-21 已完成：模板描述仓统一移除 GPU 型号（§4.2 新模板，回读核验、org 代码搜索
> X201/X203 零命中；含当日新发布的 onnxruntime-mars / triton-inference-server-mars 二次修正，
> §9.17）；45 个看板按 §11 就位（44 描述仓 + mars-hpcc-docker，每板三个跟踪 Draft item
> ——2027-01-02 迁移）；tvm-ffi-mars 已启用 issues。新增仓照 §11.5 即可。

## 11. GitHub Projects 维护规范（2026-12-21 确立，所有 agents 必须遵守）

**定位**：org Projects（ProjectsV2）是 `mzyuan-metax` 下全部技能维护仓库的**写台账与
工作分派板**：一仓一看板（标题=仓库名），承载**项目进展和待做清单**。任何写入动作
必须回写（§0.8）；读对所有人开放（§11.3）。**跟踪机制（2027-01-02 老板令迁移）**：
版本状态/已知问题/待执行计划跟踪内容 = 各仓 Project **Draft item**（原 222 条跟踪
issue 已关闭、内容并入 Draft item）；**issue 回归 bug/特性专用**。

### 11.1 看板固定结构（每板三个跟踪 Draft item；2027-01-02 迁移）

| Draft item | 内容 | 更新时机 |
|---|---|---|
| 版本状态 | 当前版本基线：已支持版本、SDK、最新 tag/Release/wheel/镜像 | **任何发布/tag/wheel/镜像发布后必须更新** |
| 已知问题 | bug/限制/待修复（逐条：现象→位置→状态） | 修复后更新状态；新 bug 可仓库建 issue（bug）或追加本 Draft item |
| 待执行计划 | 待做清单：功能/优化/待决策（checkbox 列表） | **多工作区 agent 提交**；项目维护 agent 读取后迭代，完成勾选并附证据 |

- Draft item 为看板独立内容（不挂仓库 issue）；看板条目 `Status` 字段
  （Todo / In Progress / Done）管条目状态；
- 原 `version-status` / `known-issue` / `plan` 标签与跟踪 issue 已废止——**不再重建**。

### 11.2 agent 协作流程（读→提交→执行→回写）

1. **读取（读开放，无需权限）**：干活前先读目标仓库看板的三个跟踪 Draft item + 仓内
   新增 bug/特性 issue，获取工作项；多个工作区的 agent 都可读、都可提交。
2. **提交**：bug/特性 → 仓库新建 issue（issue 仅 bug/特性）；跟踪内容（版本/已知问题/
   计划）→ 更新对应看板 Draft item。
3. **执行**：项目维护 agent 从待做清单领取条目 → 仓库迭代（commit / tag / Release /
   镜像均按本技能对应章节执行）。
4. **回写（强制，无回写即不合规）**：每次写入动作完成后更新对应 Draft item——待办勾选
   + 附证据（commit SHA / tag / wheel 文件名 / 镜像 tag）；版本类写入必更新「版本状态」；
   bug 修复同步更新「已知问题」Draft item。

### 11.3 权限

- **写**：Projects 写入一律经**项目写权限**执行——token 需 `project` + `repo` scopes
  （当前凭据满足）；回写由负责该仓库维护的 agent 执行。
- **读**：看板内容对所有人可读；任何工作区的 agent 均可读取清单后干活，读操作不设限。

### 11.4 工具与 API 要点

- `scripts/gh_graphql.sh <query文件> [vars文件]`：GraphQL 调用（token 脚本内部读取）。
- `scripts/projects.sh <子命令>`：`list` / `show <repo>` / `ensure <repo>` / `items <repo>` /
  `status <repo> <item-id> <Todo|In Progress|Done>` 有效；**`seed` / `link-issue` 已废止**
  （跟踪内容已迁 Draft item、不再创建跟踪 issue；`link-issue` 仅 bug/特性 issue 挂看板时用）。
- ProjectsV2 **仅 GraphQL**（REST 无写入端点）；issue 的 `node_id` 经 REST
  `GET repos/{org}/{repo}/issues/{n}` 获取；新建看板 `createProjectV2` 需 org node_id。
- 单选字段更新：`updateProjectV2ItemFieldValue`（input 含 projectId/itemId/fieldId +
  `value: {singleSelectOptionId}`；`projects.sh status` 已封装）。

### 11.5 新仓看板初始化（并入发布 SOP）

新建仓库（publish-sop §2）时同步执行：

```bash
S=~/.dsh/skills/mars-hpcc-github
bash $S/scripts/projects.sh ensure <repo>     # 缺看板则建（标题=仓库名）
```

随后在看板建三个跟踪 Draft item（版本状态 / 已知问题 / 待执行计划）——与 2027-01-02
迁移同流程（`scripts/bootstrap-tracking-issues.py` 已 DEPRECATED、**不再创建跟踪
issue**）。存量仓库首次纳入时同样执行 `ensure`（已有看板会跳过，幂等）。

## 12. Gitee 镜像发布（双仓库，2026-12-23 确立）

mars-hpcc 生态仓库一律**双仓库提交**：GitHub（本技能全文规范）+ Gitee 镜像
（`gitee.com/mzyuan-metax/<repo>`，与 GitHub 同名同源）。

### 12.1 范围（用户约定红线）

| 同步 | 不同步 |
|---|---|
| 代码分支（全部 refs/heads）、tag、Release（标题/正文） | **项目管理相关**：GitHub Projects 看板（含跟踪 Draft item）、issues——一律不镜像到 Gitee |

- §0.8 / §11 的 Projects 回写约定**仅 GitHub 侧生效**；Gitee 侧无对应动作，也不得在
  Gitee 建跟踪 Draft item / 看板类内容。
- 内容规范与 GitHub 完全一致：同一份树、同一套 commit / notes / README 红线
  （§0–§6 同等适用，audit.sh 门禁同等先跑）。

### 12.2 操作要点

- **remote**：`gitee` = `git@gitee.com:mzyuan-metax/<repo>.git`（SSH；新机器先
  `ssh-keyscan -t rsa,ed25519 gitee.com >> ~/.ssh/known_hosts`）；remote 缺失时由脚本补加。
- **工具**：`scripts/sync-gitee.sh [仓库目录] [--no-releases | --force | --skip-audit | --no-create]`
  ——补 remote →（仓库不存在且有 token 时自动创建：名称同名、描述取 GitHub About、公开）→
  推全部分支 + tag → 按 tag_name 对齐、补建 Gitee 缺失 Release（标题/正文与 GitHub 同）。
- **凭据**：Gitee token 经环境变量 `GITEE_TOKEN` 或 git credential store
  （`protocol=https host=gitee.com`）；GitHub token 经 credential store
  （host=github.com）。token 不落命令行、不入库（§0.4）。 注意：credential store 的 gitee 条目可能是 git 口令而非 API 个人令牌（两者可能不同源）——API 401 时勿反复重试，标记待用户补充令牌（§9.18）。
- **Release 附件**：Gitee 官方 API **完整支持**上传/列表/下载/删除（2026-12-23 实测，
  端点与约束详见 `references/gitee-release-api.md`）；单文件上限 **100MB**——超限附件
  无法上传，默认处置为 Release 正文挂 GitHub 附件链接（Pages 等替代方案见参考文档 §4）；
  脚本本地预检、超限跳过并列出待处置。GitHub 侧附件仍按 §2 上传。
- **建仓 API**：命名空间自动探测——`GET /orgs/{owner}` 有 `login` 即组织 →
  `POST /orgs/{org}/repos`，否则个人 → `POST /user/repos`（JSON body：name / description /
  private=false；token 走 query `access_token`），需 token 含 user_info 权限；org 建仓需
  该 token 账号为 org 成员（mzyuan-metax 为 Gitee 组织，id 17605498，2026-12-23 实测）。
- **Release API**：完整 CRUD + 附件（列表/创建/更新/删除 + 附件上传/列表/下载/删除，
  实测见 `references/gitee-release-api.md`）；创建 form 必填 `target_commitish`
  （tag 对应 commit SHA）；附件上传为 multipart（`file` 字段），下载 302 重定向须跟随。
- **强制推送**：`--force` 仅用于重写式发布，前置检查同 §9.13（forks=0、并发修改核对）。
  仓超免费配额时 Gitee tag 强推会被拒（delete+重推可过，但**删 tag 连带删 Release，须重建**——§9.19/§9.20）。
- **审计门禁**：`*-mars` 移植仓推送前必过 audit.sh；`mars-hpcc-agents` 资产库例外
  （含 gpu-specs / mars-metax-* 有意内容，入库门禁为 sync-sanitize.sh）。

### 12.3 发布 SOP 增补（并入 §7）

GitHub 推送 + Release 完成后追加一步：

```bash
S=~/.dsh/skills/mars-hpcc-github
bash $S/scripts/sync-gitee.sh <repo目录>        # 分支+tag+Release+附件(≤100MB)一键镜像
# 超 100MB 附件：脚本列出待处置清单——按 references/gitee-release-api.md §4 处置
#（默认策略：Release 正文挂 GitHub 附件链接）
```

Gitee 侧**不**执行 Projects 回写（§11 仅 GitHub）。

## 待验证 / 已知缺口

- [ ] 本规范在「多项目并行迭代」场景下的跨项目模式晋升计数口径（≥2 项目）待实际跑 2 个以上项目后校准
- [ ] 全 68 个技能「待验证 / 已知缺口」节补齐进度（§0.10）待随各项目会话推进
