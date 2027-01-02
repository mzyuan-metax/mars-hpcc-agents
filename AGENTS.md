# AGENTS.md —— 仓库约定与规则

本仓库（mars-hpcc-agents）是 mars-hpcc 生态的**技能与经验资产库**，供 DSH / workbuddy 等
Agent 平台消费。AI Agent 在本仓库工作 when 遵守以下约定。

## 1. 目录职责

| 目录 | 职责 | 更新时机 |
|---|---|---|
| `workbuddy/` | workbuddy 专家包 | workbuddy 侧技能/专家包变更 |
| `dsh/` | DSH 插件包 + DSH 平台经验文档 | DSH 技能机制、插件变更 |
| `orca/` | Orca 生态规则与文档（RULES / bots / automations / orchestration / migration） | Orca 生态约定、bot/automation/迁移状态变更时 |
| `skills/` | DSH 技能包权威存档（`~/.dsh/skills/` 的 git 镜像） | 技能新增/迭代后同步 |
| `hpcc-dev/` | mars-hpcc 平台开发经验（坑/决策/复盘） | 踩坑、复盘、决策产生时 |
| `hpcc-ai/` | AI 框架迭代历史（vllm-mars、pytorch-mars…） | 每次框架版本迭代后 |
| `AGENTS.md` | 本文件：约定与规则 | 约定变更时 |
| `KNOWN-DEAD-ENDS.md` | mars-hpcc 跨项目已知死路台账（死路结论唯一权威源，DE 编号制；条目字段/证据等级/状态流转见文内维护规则） | item 关闭的死路结论经 Boss 通知入册时；平台级更新后重定界时 |
| `README.md` | 介绍、安装提示词、已支持框架清单（更新记录归本文件 §10） | 结构/安装方式变更时 |
| `org-profile/` | 组织门面唯一权威源（README + 二维码），同步至 GitHub `.github` / Gitee（§12） | profile 内容变更时 |
| `scripts/update-org-profile.py` | 组织 profile §3 清单自动生成与双端同步脚本（§12） | 资产库迭代时 |

## 2. 技能包规范（skills/）

1. **结构**：`<技能名>/SKILL.md`（必需，YAML frontmatter：`name` + `description` 含触发词）
   + 可选 `references/`、`scripts/`、`config.example.json`。
2. **description 三要素**：做什么 + 适用场景 + 触发词（覆盖口语说法）。
3. **命名**：`mars-hpcc-*`（Mars/HTHPCC 侧）、`mars-metax-*`（MetaX/MACA 侧）、
   `mars-hpcc-dev-*`（平台知识）。
4. **技能间分工**：正文须有「技能 | 角色」分工表；技能更名后旧版目录直接删除（git 历史即存档，
   不留工作区副本），避免新旧触发词冲突。
5. **规则表驱动**：映射/命名规则放 `references/*.json`，脚本只做引擎；规则迭代须可 diff。
6. **真机校准标注**：结论注明验证版本（如 3.10.2.6）；未验证标「待真机确认」。

## 3. 安全规则（铁律，入库前必查）

1. 真实 `config.json`/凭据**永不入库**，只留 `config.example.json`；
2. 服务器 IP/内网 IP 用 `<占位符>`；
3. 脚本禁止硬编码密码默认值，凭据走环境变量；
4. 提交前扫描：
   ```bash
   grep -rInE "([0-9]{1,3}\.){3}[0-9]{1,3}" . | grep -vE "版本号样式"
   grep -rInE "(password|passwd|token|secret)\s*=\s*['\"][^'\"]{4,}" . | grep -v example
   ```

## 4. 安装说明

### DSH 技能安装（用户侧）

```bash
git clone git@github.com:mzyuan-metax/mars-hpcc-agents.git
cd mars-hpcc-agents/skills
# 只装现行技能（清单见 skills/README.md），拷入 DSH 技能目录：
cp -a <技能名> ~/.dsh/skills/
# 新开会话生效
```

### workbuddy 技能安装

见 `workbuddy/README.md` 各包说明（当前为空位规范）。

### DSH 插件安装

插件 bundle 用 DSH 的 `plugin_manager` 安装（install_bundle），或按 dsh-doc
技能 plugin-development 文档手动安装；本仓库 `dsh/` 下插件包须注明 `engines.dsh` 兼容版本。

## 5. 提交约定

- 单行信息：`<type>: <简短描述>`，type ∈ {init, feat, fix, docs, chore}；
- 信息不写长细节（细节放正文或相关文档）；
- 一次提交只做一类事；
- 发版用附注标签：`vX.Y.Z` + 一句话说明。

## 6. 经验记录格式（hpcc-dev/、hpcc-ai/）

- 坑点条目：现象 / 根因 / 处置 / 实证来源（四要素齐全才可入库）；
- 迭代记录：版本号 + 状态（✅/🔄/⏸）+ 关键产物 + 遗留问题；
- 可固化为规则/脚本的经验 → 升级为技能，文档留指针。

## 7. 发布核实方法（约定）

- **GitHub Release 核实**：`GET /repos/<org>/<repo>/releases` 查 Release 对象与 assets（wheel 附件）；
  `GET .../tags` 查 tag。仓库名以 git remote 为准（曾有 flash-attn-mars vs flash-attention-mars 类拼写陷阱）；
- **镜像发布核实**：`docker manifest inspect <image>`——crane/push 日志止于 blob 上传不代表成功，
  registry 无 manifest 即推送未完成；
- **状态文档时效**：快照类文档（PLAN/STATUS/README 快速状态）在里程碑变更时同步刷新，过期快照须标注。

## 8. 发布跟踪自动化（2026-12-21 建立；2027-01-02 跟踪机制迁移）

每个已发布仓库在 GitHub 侧有固定跟踪结构：

- **3 个跟踪 Draft item**（GitHub Projects，以仓库名命名）：`版本状态` / `已知问题` /
  `待执行计划`——**跟踪内容由各仓 Project Draft item 承载**（2027-01-02 老板令迁移：
  原 222 条跟踪 issue 已关闭、内容并入同名 Draft item〔标题+正文+历史评论合并〕；
  **issue 回归 bug/特性专用**，全 org open issue 仅存真 issue）；
- **1 个组织 Project**（以仓库名命名，Projects v2 仅组织级）：看板条目 `Status` 字段
  （Todo / In Progress / Done）管条目状态；Draft item 不挂仓库 issue（看板独立内容）；
- 脚本：`scripts/bootstrap-projects.py`（项目创建，幂等；项目创建必须走 GraphQL
  `createProjectV2`——REST 端点已废弃返回 404；原「挂跟踪 issue」步骤已被 Draft item
  取代）；`scripts/bootstrap-tracking-issues.py` **DEPRECATED**（不再创建跟踪 issue）；
- token 经 `git credential fill` 读取（classic PAT，需 repo + project scope）；
  维护约定：新版本发布 → 更新该仓库「版本状态」Draft item；发现 bug → 仓库建 issue
  （bug）或「已知问题」Draft item 追加；计划变更 → 「待执行计划」Draft item 勾选/追加。

## 9. 双仓库发布（GitHub + Gitee 镜像，2026-12-23 建立）

mars-hpcc 生态仓库一律**双仓库提交**：GitHub（`github.com/mzyuan-metax`，全量规范见
`skills/mars-hpcc-github`）+ Gitee 镜像（`gitee.com/mzyuan-metax`，同名同源）。

1. **Gitee 同步范围**：只同步普通仓库内容——代码分支、tag、Release（标题/正文）；
   **项目管理相关不同步**：GitHub Projects 看板（含跟踪 Draft item，§8 结构）一律不镜像到
   Gitee，§8 的 Projects 回写约定仅 GitHub 侧生效。
2. **工具**：`skills/mars-hpcc-github/scripts/sync-gitee.sh [仓库目录]`——自动补
   `gitee` remote（SSH）、仓库不存在时自动创建（描述取 GitHub About）、推全部分支+tag、
   按 tag_name 补建缺失 Release、同步附件（≤100MB、按名去重幂等）。Gitee 附件单文件
   上限 100MB（官方 API 实测），超限跳过并列出待处置（处置策略见 mars-hpcc-github
   `references/gitee-release-api.md` §4，默认 Release 正文挂 GitHub 链接）。
3. **凭据**：Gitee token 经环境变量 `GITEE_TOKEN` 或 git credential store
   （host=gitee.com）；不落命令行、不入库（§3）。
4. **内容规范**：与 GitHub 侧完全一致（同一份树、同一套红线）；`*-mars` 移植仓推送前
   必过 audit.sh 门禁，本资产库例外（入库门禁为 sync-sanitize.sh）。

## 10. 更新记录
- **2027-01-01（五）**：每日盘点批次——GitHub org 94 仓全量扫描（在 scope 72 仓）：
  描述合规零违规；-mars 系 65 仓 tag↔Release 一一对应（唯一额外 tag = vLLM-mars
  archive 标记）；看板 72/72 在位（gh OAuth 读路径；PAT project scope 仍缺，item 87）；
  近 3 日 12 个新 Release 登记（sglang 0.5.23.1/1.0.0.1、deep-gemm 0.5.2、deepinfer
  0.1.0[发布缺口解除]、flash-kda 0.0.2、sdk-patches 0.4.0、pynvml 13.620.70.1、
  spconv 2.1.1、tilelang 0.1.13.1、triton 3.6.1/3.9.1、tvm 0.27.1）；README Release
  表版本列缺口修正 8 处；frameworks-status §14；org-profile 自动同步（§3 67 仓，
  GitHub 73f2dab / Gitee ec4f655，门禁过，CHANGELOG 登记 PR#39）；待处理项登记：
  mars-hctlass-dsl 无专属技能且未入 §3（扩围待老板决定）→ **当日收口（item 117，
  老板决定「新建技能+入册」）**：`mars-hctlass-dsl` 维护技能新建（资产库 +
  ~/.dsh/skills 双写，脱敏门禁过）；update-org-profile.py EXTRA_REPOS/REPO_CATEGORY/
  INTRO 登记（Compilers, Runtimes & Memory）→ §3 = 68 仓；README Release 表编译器与
  Kernel DSL 层新增行（技能计数 82）；frameworks-status §14 附记。
- **2026-12-31（四）**：每日盘点批次（12-30 21:00 定时任务）——双端 org 盘点：
  GitHub 95 仓 / Gitee 75 仓，无缺失镜像（GitHub 独有 21 仓中 20 个为休眠豁免：
  17 个 *-metax fork + cuda-samples-hpcc + mars-samples + FlagPerf；mars-hpcc-data
  为 Gitee 私有仓已镜像、匿名 API 不显）；本库 main Gitee 镜像补齐
  （521cee6→a0d805a，含 10 个 docs/fix 分支）；sglang-mars Gitee Release 补建
  （v0.5.23.1 / v1.0.0.1，附件 wheel 均 <100MB 已镜像，双端 6/6 对齐）；
  重点仓双端抽查：sglang-mars / flash-attn-4-mars / llama.cpp-mars /
  flash-attention-mars / vLLM-mars main SHA 与 tag 集一致；本地 *-mars 工作区
  扫描无未推送提交（旧快照均已被重写式发布取代）；Projects 回写 4 仓
  （agents/data/docker/sglang，version-status issue 评论路径；GraphQL project
  scope 仍缺，看板 ensure/seed 挂起待补，见 Orca item 87）。
- **2026-12-29（二）**：每日盘点批次（12-28 定时盘点未执行，本批补登记）——
  66 仓 tags/releases 全量扫描（65/66 有 tag 且 tag↔Release 一一对应，唯一缺口
  = deepinfer-mars 待发）；README Release 表缺口修正 4 处（vLLM +0.34.0/0.36.0、
  pytorch +2.13.1/2.14.0、flash-attention +2.8.3、cuda-samples +12.1）；
  frameworks-status §13 盘点批次（llama.cpp-mars v1.2.0 归一后发布登记）；
  org-profile 自动同步（§3 67 仓，GitHub 8b852f5 / Gitee 3c81f2a，门禁过）；
  阻塞登记：Projects GraphQL token 缺 project scope，看板回写挂起待补。
- **2026-12-28（一）**：Orca DDD 事件契约落地——`orca/events.md` 建立（4 领域事件 UpstreamReleased / FoundationReleased / AggregateReady / ItemClosed + ACL 翻译 + 共享内核）；9 个 bot SOUL.md 全部插入 DDD 上下文段（Boss=仲裁、mars-dev/maint=执行领域、mars-ops/perf/data/rsi=共享领域服务、mars-agents/release=事件生产者），`orca/bots.md` 登记。
- **2026-12-27（六）**：死路台账 DE-004 入册——NV PTX 文本/CUBIN 输入消费死路
  （实证 D + 静态 E：真 NV PTX 文本内容嗅探拒绝显式失败、NV CUBIN ISA 级死路；
  复评条件 = 平台级更新引入 PTX 前端或可信 PTX→IR 第三方前端过实证闸；可行面 =
  源码/bitcode 容器路径不入册）。交叉链接 sdk-patches DO-NOT-EXECUTE 同族 +
  GAPS #24；DE-P1「已转可行」态不动。
- **2026-12-27（六）**：死路台账 DE-P1 状态翻转——nvJitLink PTX/cubin shim 线探针 B
  真机确证可行（e2e PASS×2、数值对拍 mismatches=0、18 符号全导出、cuSolverDn 回归
  PASS），「待复评」→「已转可行」；关键语义发现：平台 JIT 链接接受面 = 平台 bitcode
  容器（非 PTX 文本/裸 ELF），消费方持真 NV PTX 须先经平台 rtc/AOT 转容器形态。
  DE-001/DE-002 死路结论不变。后续指向 GAPS #24 ②段终判 + shim 补丁族提案。
- **2026-12-27（六，晚）**：每日盘点批次——**deepinfer-mars 新仓入册**：维护技能
  `mars-hpcc-deepinfer` 新建（TileLang kernel 集 + DeepSelect TopK，Phase 1 kernel
  提取；资产库权威源 + ~/.dsh/skills 双写，sync-sanitize 门禁过）；
  update-org-profile.py REPO_CATEGORY/INTRO 登记（Operator & Kernel Libraries）→
  §3 清单 67 仓；README Release 表算子与内核库层新增行（计数 67）；skills/README
  计数 81；frameworks-status.md §12 盘点批次（含 LoopForge 卸载失效登记修正、
  sglang 1.0.1 无 tag 实况澄清）。
- **2026-12-27（六）**：`KNOWN-DEAD-ENDS.md` 已知死路台账建立（Boss item 24 指示）——
  跨项目死路结论唯一台账；首批入册两条：DE-001 nvJitLink LTOIR 输入路径（静态可证
  死路）、DE-002 libNVVM 全族（探针 C1 判负死路）；DE-P1 nvJitLink PTX/cubin shim 线
  留待复评占位（探针 B 在途，非死路）。AGENTS.md §1 目录表登记；门禁：sync-sanitize
  --check 通过、全树审计零命中（新增文件）。
- **2026-12-27（六）**：`orca/` 目录建立（Boss item 19）——Orca 生态规则与文档化：
  RULES.md（Gitee 推送策略 / 模型分工 / RSI 触发与技能更新链 / 单写者纪律 / 发布红线 /
  评审汇报 / 时间口径 / 真机纪律汇总）、bots.md（bot 名册，以 `orca bot list` 实况为准）、
  automations.md（三个每日 automation 迁自 DSH 定时任务，DSH 侧已暂停）、orchestration.md
  （worker 派单生命周期与 item 流转通用模式）、migration.md（P0–P5 迁移状态快照）。
  端点地址一律引用式；新增文件零门禁命中；skills/ 未动（CHANGELOG 落点待 Boss 定夺）。
- **2026-12-27（六）**：LoopForge 整体卸载（用户定调）——平台（Docker Compose 容器/卷/
  网络/镜像）、wsl-mars Runner（systemd 服务/二进制/配置/工作区）、真机产物
  （~/loopforge-build 等，~/gpu-run.sh 为通用资产保留）全部清理；本库 `loopforge/`
  目录随卸（README + build-loops.py 存档于 git 历史，LoopForge 平台机制坑见该历史）。
- **2026-12-26（五，晚）**：LoopForge LOOP 套件 v3 迁移——单工坊项目改「1 中枢
  （mars-loopforge）+ 66 仓库项目」全镜像拓扑（权威清单=update-org-profile.py
  `REPO_CATEGORY`）；v2.1 标记文件机制（`.build-cmd`/`.test-cmd`/`.bench-cmd`/
  `.verify-cmd`，脚本节点优先执行标记命令、约定探测降级回退）根治构建口径失配类
  失败；迁移实证两项平台行为并内置进 build-loops.py：管理员建项目无主（须显式
  ownerId）、角色共享级联技能共享（删除须先取消共享）。
- **2026-12-26（五，晚）**：每日盘点批次——faiss-mars GPU 源码自建路线登记（v1.16.1-gpu /
  v1.10.0 双 Release，README/skills-README 双路线表述）；hcoplib 0.4.18 与 sdk-patches
  v0.3.0 新版本线登记；README 目录结构补 loopforge/ 行；frameworks-status 追加 §11。
  核查：93 仓 / 64 -mars 零新增，tags/releases 零缺口，描述合规零违规，看板 72 全覆盖，
  Gitee 64/64 全覆盖。
- **2026-12-26（五）**：LoopForge LOOP 流程套件 v2 入册（`loopforge/`）——GitHub 规范流
  重构（特性分支→PR→评审→合并收尾），真机 GPU 测试一律经 gpu-run.sh 排队（flock+卡
  令牌，编译任务直跑不占令牌），14 个核心技能装入 LoopForge 并绑定 6 角色；真机地址按
  §3 参数化（MARS_REAL_HOST 环境变量 + 文档占位符）；设计文档与幂等重建脚本随库入库。
- **2026-12-26（五）**：sdk-patches 入册（用户定调）——mars-hpcc-sdk-patches 纳入
  profile §3（EXTRA_REPOS + Scientific 外分类 Compilers, Runtimes & Memory）与 README
  Release 表（编译器与 Kernel DSL 层）；§3 清单 66 仓；skills/README 计数修正 80 并补
  sdk-patches 行；org-profile 脚本 cudf-mars 重复键清理。
- **2026-12-25（四）**：每日盘点批次——新增 cudf-mars 维护技能（RAPIDS cuDF GPU
  DataFrame 库，pandas 对拍 22/0/0，技能总数 81）；README Release 表登记 cudf-mars
  并更新 cuda-samples-mars 12.9 版本线（10 分支）；update-org-profile.py 登记 cudf-mars
  （Scientific Computing）；frameworks-status 追加 §10 批次记录。并行会话 12-25 批次
  （多技能功能测试闭环 + sdk-patches 新技能/仓库）已先行入库。
- **2026-12-24（三）**：README 按 mars-hpcc-github §5 十节规范重构（用户约定：适用章节
  对齐、不适用章节不补充）——章节编号化（1. 概述 / 2. 特性 / 4. 提示词 / 9. Release 情况；
  功能/编译/验证/运行/Requirements 不适用跳过）；补固定双语文案免责声明（置底、逐字
  一致核验）；llvm-mars 行移除 SDK 版本号（§5.2 README 禁 SDK 版本红线）；「Mars X 系列
  GPU」泛称化「Mars GPU」（§0.6）；许可并入概述一行（移除独立开源协议节）。
- **2026-12-24（三）**：README 规范化（用户约定：**没有内容的章节不出现**）——移除空
  Features 占位节（有更新中/计划中项时再按约定恢复）；修正过时计数（技能 17→80、
  框架 20+→64、安装 61→80）；pynvml-mars 去重（保留 GPU 管理与监控层）；目录结构
  补 org-profile/ 与 scripts/。
- **2026-12-24（三）**：组织 profile §3 Repositories 修复为全量清单——时间窗过滤导致
  主力框架（vLLM/sglang/llama.cpp 等 6 仓）从远端消失；REPO_CATEGORY/INTRO 补全至
  64 仓（十类分组，含 hcoplib）；中文清单确认在 README Release
  表全覆盖（§12.4 同步修订）。
- **2026-12-24（三）**：每日盘点批次——新增 9 个维护技能（ctranslate2/whisperx/
  cugraph/cuml/raft/pyg/gasal2/ngia/autodock-gpu，技能总数 80）；README Release 表
  登记 9 新仓并新增「科学计算与生信」层；CHANGELOG 流水登记；frameworks-status
  追加 §9 批次记录。
- **2026-12-24（三）**：组织 profile 内容纳入本库 `org-profile/` 作为唯一权威源（§12），GitHub `.github` + Gitee 双端同步；Gitee 组织 description 已同步，正文为网页端字段。
- **2026-12-24（三）**：组织 Overview 修正为 `.github/profile/README.md`（GitHub 官方规则）——同名仓库 `mzyuan-metax/mzyuan-metax` 不显示于组织主页，已改由 `mzyuan-metax/.github` 承载并验证渲染；§12 与 `update-org-profile.py` 同步。
- **2026-12-24（三）**：组织 profile 仓库 `mzyuan-metax/mzyuan-metax` 建立并纳入本库维护（§12）——全英文门面 README + 二维码 + 近期适配清单生成脚本 `scripts/update-org-profile.py`。
- **2026-12-24（三）**：技能更新追踪迭代与受控 RSI 机制建立（§11）——三类反哺（项目技能/Mars 平台技能/项目规范技能）、`skills/CHANGELOG.md` 流水、四自动触发点 + 三道闸门；`mars-hpcc-github` §0.10/§0.11 同步升级。

- **2026-12-23（三）**：每日盘点批次——新增 5 个维护技能（diffsynth/cupy/faiss/
  flash-attn-4/rmm，技能总数 70）；README Release 表收录 5 新仓（DiffSynth 从 Features
  升级，Features 表清空）+ flash-attn-3 HCFLASH 新代际登记（v3.0.0-hcflash/v3.1.0，
  技能版本线条目同步）；Gitee 镜像核查 54 个 -mars 仓零缺失；frameworks-status 追加 §8
  批次记录。
- **2026-12-23（三）**：README「功能」节测试覆盖表述规范（用户规范）——不涉及的覆盖
  类别整行不写（不留占位）；涉及类别必须附覆盖率/支持率结论（禁空话）；
  §5.1/§5A/§0A/检查清单/README 模板同步修订。
- **2026-12-23（三）**：Gitee 发行版附件 API 调研落地——官方 API 完整支持 Release+附件
  （100MB 上传/下载 MD5 一致、删除 204 实测），单文件上限 100MB（300MB 被拒实证）；
  sync-gitee.sh 增附件同步（预检/去重/超限列出、--no-assets），调研结论入
  mars-hpcc-github `references/gitee-release-api.md`。
- **2026-12-23（三）**：技能镜像登记 12-23 迭代批次——README SDK 版本号红线（§5.2 修订）、
  五类移植测试覆盖（§5A）、mars/ 目录结构规范（§6A）、audit 检查 #6 等
  （本地技能库先行迭代，本仓补登记）。
- **2026-12-23（三）**：双仓库发布建立（§9）——GitHub + Gitee 镜像同步范围与工具
  （sync-gitee.sh 并入 mars-hpcc-github 技能 §12）；Gitee 侧只同步代码/tag/Release，
  项目管理不镜像；本仓 Gitee 镜像已建成（mzyuan-metax 组织、公开、描述同 GitHub About）
  并完成首推（main + v0.1.0，SHA 与 GitHub 一致）。
- **2026-12-22（二）**：每日盘点批次——新增 4 个维护技能（cv-cuda/deepjit/
  transformer-engine/cuda-samples，技能总数 65）；README Release 表收录 3 新仓
  （cv-cuda-mars/deepjit-mars/transformer-engine-mars）并新增「样例与验证」层
  （cuda-samples-mars 从 Features 升级，8 tag / 8 Release 就位）；deep-ep 1.1.0 /
  deep-gemm 0.5.1 新版本线登记；skills/README 清单同步 65 个（补 12-21 批次漏登 8 个）；
  frameworks-status 追加 §7 批次记录。
- **2026-12-21（二）**：技能迭代批次——新增 8 个维护技能（bitsandbytes/ollama/onnxruntime/
  triton-server/tvm-ffi/llvm/sageattention/spargeattention，技能总数 61）；README Release 表
  按层收录 8 新仓、Features 清理已发布项；frameworks-status 追加 §6 批次记录；
  bitsandbytes-mars 描述违规修正（GPU 型号移除）；8 新仓 Projects ensure+seed。
- **2026-12-21**：发布跟踪自动化（§8）——38 仓库 ×（3 跟踪 issue + 组织 Project），引导脚本入库。
- **2026-12-20**：sync-sanitize.sh 同步脱敏管线；技能扩至 53（新增框架维护技能批次）。
- **2026-12-19**：gpu-specs 迭代（INT4/htcore 约定/优化指南/去 NDA）；github 技能 README 七节规范。
- **2026-12-18（三）**：README 结构调整（AI 框架→目录结构→开源协议），新增 MIT LICENSE；
  框架章节改名「AI 框架」，子节「Release（日期，新增时更新）」与「Feature（更新中/计划中）」。
- **2026-12-18（二）**：删除 skills/ 中 5 个旧版技能存档副本（更名后的孤儿目录；git 历史可恢复），
  工作区只保留 14 个现行技能；§2.4 约定同步改为「更名后旧版直接删除」。
- **2026-12-18**：README 增加已支持 AI 框架清单；README 的「核心结论/更新记录/安全」三节移除
  （核心结论归 skills/mars-hpcc-convert 等技能正文，安全归本文件 §3，更新记录归本节）。
- **v0.1.0（2026-12-18）**：初始版本。14 个现行技能 + 5 个存档；DSH 技能经验总结；
  hpcc-dev 关键经验；hpcc-ai 迭代历史。全部入库前已脱敏。

## 11. 技能更新追踪迭代（2026-12-24 确立）

本资产库是全部 `mars-hpcc-*` 技能的权威存档与**更新追踪台账**；技能迭代不靠用户逐条提醒，
由受控 RSI 机制（见 `skills/mars-hpcc-github` §0.10/§0.11）在标准节点主动触发。

### 11.1 三类反哺与追踪流水

项目迭代后按 `mars-hpcc-github` §0.10 三类反哺（①项目技能 / ②Mars 平台技能 / ③项目规范技能），
每条更新登记到 `skills/CHANGELOG.md`：

`日期 | 类别①②③ | 目标技能 | 经验摘要 | 验证来源（项目 + 真卡/实测证据） | 同步状态`

- 与项目 `mars/docs/PORT-HISTORY.md`「反哺去向」互链（项目侧记去向，本库记落地）；
- 每次迭代只登记**真卡/实测验证有效**的通用结论（技能写通用结论+适用条件+回退条件，
  项目文档写具体数据）；
- 反哺后同步 `skills/<技能>/SKILL.md` 的 frontmatter 描述与触发词，确保可被加载命中。

### 11.2 技能更新与生效顺序

本库 `skills/` 与 `~/.dsh/skills/` 均通过 profile
`sandbox-policy.additionalWritableRoots` 对所有工作区开放读写（无安装脚本）。
项目会话反哺更新技能后，**必须按顺序双写，缺一不算完成**：

1. 先更新本库 `skills/<技能>/`（权威源，遵循 §0.10 三类反哺与三道闸门）；
2. 再同步更新 `~/.dsh/skills/<技能>/`（环境生效，新开会话加载）；
3. 在 `skills/CHANGELOG.md` 记「反哺去向」，过 `sync-sanitize.sh --check` 门禁；
4. 提交（§5 单行约定）并推送 GitHub + Gitee，回写相关 Projects 看板（§8 适用）。

### 11.3 受控自演进（RSI）

- **自动触发点**：会话启动读技能缺口、踩坑规避成功、「初判不支持→转支持」、发布收尾；
- **三道闸门**：实证闸（仅实测有效）、红线闸（sync-sanitize --check）、
  审批闸（改动总规范 `mars-hpcc-github` 或推翻既有平台结论须先向用户确认）；
- **递归审视**：每轮迭代末审视 §0.9/§0.10/§0.11 门禁本身有无缺口，
  必要时微调元规范（走审批闸），形成「技能 → 项目 → 技能 → 元规范」正循环。
- **跨项目模式晋升**：同一经验/坑点在 ≥2 个项目重复出现即晋升为平台级候选，
  写入对应 `mars-hpcc-dev-*` / `gpu-specs` / `offline-build` 并登记 CHANGELOG，
  避免单项目打补丁、别项目重复踩坑。
- **全技能覆盖与自主队列**：全部 68 个 `mars-hpcc-*` 技能统一维护「待验证 / 已知缺口」
  节；`skills/CHANGELOG.md` 汇总队列（按技能索引），项目会话启动读、收尾写，
  使多项目适配/性能优化持续驱动全部技能提升，而非仅用户点名的技能。
- **组织门面自动同步**：本库迭代收尾执行
  `python3 scripts/update-org-profile.py --auto`（§12），随技能/规则/清单变化
  自动刷新 `mzyuan-metax/.github` 的 `profile/README.md` §3（全量清单），无需人工复核；


## 12. 组织 profile 自动维护（2026-12-24 确立）

组织门面内容以本库 `org-profile/` 为**唯一权威源**（标题 `# Mars HTHPCC Adaptation <sub><em>by mzyuan</em></sub>`，上下空行；Gitee 版额外插 `---` 模拟标题下划线，GitHub 版不加以免双线）（`README.md` + `images/`），
随本资产库迭代**自动同步**到 GitHub / Gitee 组织主页，无特别要求时不做人工复核；
**驱动源是本资产库的清单规则与迭代，而非默认时间窗**。

1. **权威源与结构**：`org-profile/README.md`（全英文：Overview / Agents / Repositories /
   Maintenance / Support / Disclaimer，§5 Support 一行三列靠左：Donate | 空 | WeChat，
   140px + 下方标签）+ `org-profile/images/{donate,wechat}.png`（纯二维码）。
   二维码与 §1/§2/§4/§5/Disclaimer 为静态内容，只有 §3 Repositories 自动刷新。
2. **平台落点**：
   - **GitHub**：公开仓库 `mzyuan-metax/.github` 的 `profile/README.md` 与
     `profile/images/`（GitHub 官方组织 profile README 规则；同名仓库
     `mzyuan-metax/mzyuan-metax` 不显示于组织 Overview，已废弃待网页端删除）；
   - **Gitee**：组织 `mzyuan-metax` 的组织介绍读 `.github/README.md` + 根目录 `images/`
     （相对路径 `images/xxx.png` 解析到仓库根；GitHub 侧是 `profile/`，故双端图片路径不同）；
     组织 description 同步为同一门面简述。
   - **审计豁免**：两端 `.github` profile 仓库在 `mars-hpcc-github/scripts/audit.sh`
     全树模式下**永久豁免**（非 `*-mars` 移植仓；内容由 `org-profile/` 权威源 +
     `sync-sanitize.sh` 门禁保证），详见 `mars-hpcc-audit` §3 判例库。
3. **§3 规则源（以 mars-hpcc-agents 为主）**：`scripts/update-org-profile.py` 的
   `CATEGORIES` / `REPO_CATEGORY` / `INTRO` 为权威规则源；分类顺序与说明、表格列
   `Framework | Version | Introduction`、Version 最新适配版本清洗、Supported versions
   单独换行、空分类占位行均由脚本统一生成。
4. **全量清单（2026-12-24 用户定调，12-26 扩充）**：§3 = 全部清单仓（64 个 `-mars` 系 +
   `hcoplib` + `mars-hpcc-sdk-patches`，按 CATEGORIES 十类分组），**不再按推送时间窗过滤**，
   且已移除 `--days` 参数。中英文分工：英文清单在 `org-profile/`（同步至 `.github` 双端），
   中文清单在 `README.md` Release 表（同一事实源的两语言呈现）。
5. **自动触发（随本库迭代）**：本库任何迭代完成后执行：
   ```bash
   python3 scripts/update-org-profile.py --auto
   ```
   脚本自动完成：文件锁 → 同步 `org-profile/` → 生成 §3 → `mars-hpcc-audit` 门禁
   （`audit.sh`，不通过则不推送、不改远端）→ 同步静态内容与图片并推送 GitHub `.github/profile/` 与 Gitee `.github/` 根
   → 回读远端校验 → 退出。无变化直接退出 0。
6. **人工介入条件（仅特例）**：调整静态内容或二维码、审计门禁失败、
   或 Gitee 组织介绍需网页端编辑时，才人工处理；常规版本更新一律自动。
7. **登记**：自动更新结果记入 `skills/CHANGELOG.md`
   （日期 | profile 自动更新 | commit SHA | 仓库数），随本库迭代一并提交。

## 13. DSH 配置热生效规范（2026-12-26 确立）

**规范：DSH 支持配置热重启（热生效）——修改 `cordis.patch.yml` 后无需重启进程，
保存即生效；不得再按「改配置必须重启」的旧假设操作。**

1. **机制**：`@deepseek-ai/dsh-hmr` 用 chokidar 监听 profile 的 `cordis.patch.yml`
   （含 home 级 patch、overlay、profile `package.json`）；文件变更自动触发
   `reconcileProfile()` → `recomposeProfile()`，把新配置实时注入运行中的 loader，
   受影响插件按新配置重挂载，**执行中的会话/任务不中断**。
2. **适用边界**：
   - **配置类变更**（插件 config、启停、模型 provider/`contextWindow`、
     `additionalWritableRoots` 等）：保存即热生效；
   - **模块代码类变更**（插件 `lib/`、`src/` 构建产物）：HMR 让旧代码继续运行
     直到下次重启（日志 warning），或经 `plugin_manager` 对插件行做
     禁用→启用触发重挂载；只有少数场景报 `restartReason` 才真需要重启进程。
3. **验证方法**（热生效后必做）：
   - `cordis_inspect` Host `Service.listService`：目标服务存在 = 插件挂载成功；
   - `cordis_inspect` Host `Config.listConfigs`（按 `name`/`entry`）：确认投影 schema；
   - 配置非法会 fail-fast（插件加载失败、服务消失），服务在 = 配置被接受。
4. **实证**：compaction-basic 调优（thresholdRatio 0.7 / retainRatio 0.1 /
   summarizationProvider qwen4-3 / qwen4-3+qwen4-4 双 modelPolicies）保存即热生效，
   `ctx.compaction` 服务存活。详见 `dsh/dsh-skills-experience.md` §7.7。
