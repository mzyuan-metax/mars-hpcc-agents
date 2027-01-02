# Orca 生态规则汇总（RULES.md）

> 本文件把散落在工作区全局规则、资产库 AGENTS.md、bot SOUL 与迁移文档中的 Orca 生态约定
> 收拢为**权威源**。快照日期 2026-12-27；与上游权威源冲突时以权威源为准（各节注明出处）。
> 脱敏口径：本文件不含真机 IP、内网地址、凭据与厂商标识（资产库 AGENTS.md §3 铁律）。

## 1. Gitee 镜像推送策略（2026-12-27 Boss 定，同日细化）

- **项目代码类仓库（各 *-mars 移植仓等）**：
  - 中间代码只推 GitHub——特性分支、PR 分支、修复提交、文档回填等中间状态一律只推
    GitHub origin，**不同步 Gitee**；
  - 仅正式发布同步 Gitee——tag + Release 发布时，将最新代码（对应分支与 tag、Release
    附件）推送同步到 Gitee 镜像。
- **非代码项目（本资产库 mars-hpcc-agents、org profile、docker 镜像仓等）**：
  - 按双仓推送惯例执行（GitHub + Gitee 双端同步照旧，含每日例行同步、org profile 双端
    推送、镜像一致性盘点），不受上一条新规约束。
- 理由：Gitee 是对外镜像/发布面，项目代码中间态无需暴露；非代码项目的双仓同步是既有
  约定（本库 AGENTS.md §9 双仓库发布），保持不变。
- **出处**：工作区全局规则 `~/dsh-space/AGENTS.md`「Gitee 镜像推送策略」节（权威源）。
- **细则澄清（2026-12-27 Boss 定）**：「仅正式发布（tag/Release）同步 Gitee」只适用于
  **项目代码类仓**；mars-hpcc-agents 属非代码项目，双仓同步照旧（21:00 SOP 不变）。

## 2. 模型分工

| Bot | 模型 |
|---|---|
| Boss | qwen4-3 |
| mars-agents | qwen4-3 |
| mars-dev / mars-maint / mars-perf / mars-release / mars-rsi | qwen4-4 |

- **端点地址（IP:端口）在库内文档一律写引用式**：「端点见 Boss 会话配置 / acp profile
  （`~/.dsh/profiles/acp/cordis.patch.yml`）」。老板曾授权写死地址，但默认走引用式最稳；
  若确需写死字面地址，必须先过全树审计（audit.sh），命中即改回引用式。
- 全部 bot 以 dsh agent 运行，原生加载 `~/.dsh/skills` 技能栈（零转换）；bot 的 computer
  必选 WSL host（DSH 在 distro 内登录）。

## 3. RSI 触发机制与技能更新链（2026-12-27 Boss 定）

- **触发**：移植/维护/调研类 item 关闭时，Boss 派经验材料（handoff）给 mars-rsi；
  mars-rsi 也可自行扫各移植仓近期活动，不再等定时扫描。
- **更新链（全链都要更新，缺一不算完成）**：
  1. 资产库 `mars-hpcc-agents/skills/` 权威源起草；
  2. `scripts/sync-sanitize.sh --check` 门禁；
  3. dsh 环境副本 `~/.dsh/skills/` 双写同步（md5 一致核验，dsh agent 原生加载）；
  4. 本地/机器人技能副本如有亦同步；
  5. 资产库 PR 推送（本库属非代码项目，GitHub + Gitee 双仓照旧）；
  6. 人闸合并生效。
- 三道闸门沿用资产库 AGENTS.md §11：实证闸（只收真机/实测验证结论）、红线闸
  （sync-sanitize --check）、审批闸（人合并才生效）。

## 4. 技能/经验单写者纪律

- 技能/经验更新**只走资产库 PR**（单写者 = git）；Orca 会话与 bot 对技能**只读**。
- 目的：根治「同项目技能并发写冲突」；技能之家 = 本资产库（`~/.dsh/skills` 是其镜像）。

## 5. 发布红线

- **禁直推 main**——一切变更走分支 + PR + 人合并；
- **README 不写 SDK 版本号与内网 IP**（SDK 版本属环境级公共变量，由 AGENTS.md / wheel
  版本段 / Release 附件承载；地址一律占位符或引用式）；
- **commit message / release notes 必过 `audit.sh --text`**（禁串 + GPU 型号 + 版本号模式；
  引擎见 mars-hpcc-github 技能 scripts/audit.sh，判定口径见 mars-hpcc-audit 技能）。

## 6. 评审汇报规则

- PR 等评审产物一律**附 GitHub 直链**汇报（便于 Boss/评审人直接点开评审），不附本地
  worktree 路径作唯一指代。

## 7. 时间口径

- **对 Boss 汇报**：UTC+8，注 UTC 原值；
- **仓内文档与日志**：UTC。

## 8. 真机纪律

- **权威源** = 工作区全局规则 `~/dsh-space/AGENTS.md`（真机 GPU 测试周期闭环：部署→测试→
  释放；禁 `pkill -f`；排队不抢卡；编译与运行一律在真机、本地只做控制通道；CPU 任务
  taskset + nice 限核）。本节只索引、不复制正文。
- **不把真机 IP / 内网地址 / 凭据复制进本库**——需要真机信息的文档一律引用上述权威源
  或使用占位符（脱敏红线，老板原话「不能泄密」）。

## 9. 资产库更新执行归属与项目技能规则（2026-12-27 老板定）

- **执行归属**：mars-hpcc-agents 资产库更新执行（技能/资产提交、PR、双仓推送）归
  **mars-agents**——每次更新触发（项目关闭经验反哺 / RSI 草稿 / 新项目建技能 / 缺口
  发现）由 Boss 通知即执行；**mars-rsi 只提炼起草，执行通道在 mars-agents**。
- **Gitee 细则澄清**：「仅正式发布（tag/Release）同步 Gitee」只适用于**项目代码类仓**；
  本资产库属非代码项目，双仓同步照旧（§1、21:00 SOP 不变）。
- **项目技能规则**：涉及某项目迭代时，先加载并使用该项目的维护技能
  （mars-hpcc-<repo>）；新项目创建时同步新增其维护技能。
- 更新链与三道闸门沿用 §3（sync-sanitize --check 门禁 + 人闸合并照旧）。

## 10. PR 提交规范（2026-12-27 老板定，全生态所有仓适用；同日扩充）

- **标题英文、简短**：conventional 风格（`docs:` / `perf:` / `fix:` / `data:` 等前缀），
  一句话说清改动；禁长标题/中文标题。
- **commit message 同规（2027-01-02 老板定）**：简短、说明重要改动、**全英文**——标题与正文均不出现中文。
- **正文只写改动内容与动机**：
  - 不出现审计内容（审计日志/流水明细/门禁结论——审计记录入仓内 ledger/CHANGELOG
    文件，不进 PR 正文）；
  - 不出现 agents/bot 名称与过程性无意义内容（mars-* 等机器人名、dispatch/worker ID、
    Boss/协调者等过程角色、执行过程叙事、派单往来——PR 正文面向评审与仓库历史，
    不是过程记录）；
  - 不出现敏感信息（凭据、内网地址、真机 IP；GPU 型号与 SDK 版本号按 audit 红线口径）。
- **提交前自查**：标题长度与语言、正文无审计内容/机器人名/过程叙事/敏感串
  （audit.sh --text 只查 commit message，PR 正文需人工过一遍本规范）。
- **出处**：工作区全局规则 `~/dsh-space/AGENTS.md`「PR 提交规范」节（权威源）。

## 11. worker 资产库写入禁令与共享 checkout 竞态协议（2026-12-27/28 战役闭环确立）

- **worker 资产库写入禁令**：worker 一律不得 commit/push mars-hpcc-agents（任何分支）。
  违规序列实例（2026-12-27）：波次 worker 在共享 checkout 未核实分支意图即提交到他人
  PR 分支（台账分支）→ 裸推 origin → 又经临时 worktree cherry-pick 到 main 并推送——
  三步越界。正确路径：技能反哺 = mars-rsi 起草 → Boss 触发 → mars-agents 专用
  worktree 落库；worker 的经验材料走 item 报告。
- **共享 checkout 竞态**：多会话共用 `~/dsh-space-mars/mars-hpcc-agents` 检出时，
  git 状态（分支/暂存区）互相污染（实例：台账分支被非台账提交插入 PR 评审面）。
  规则：资产库落库一律专用 worktree（`git worktree add`）；共享检出只读；
  动共享树前知会。
- **质询-自认-补录闭环（处理范式，备查）**：发现越界写入 → 只读核查（ls-remote/
  回滚核验）→ 直接质询涉事 worker → 自认 + 补录在案 → 裁决是否升级全仓核查
  （本次实例：波次 1 补录属在案内容单列，不升级）。
- **静态定界纪律（2026-12-28 老板纠正）**：「不可行/不支持」的静态判断不得作为
  定界结论下给老板——须真机实证或仓内行级证据（文件/行/报错原文）支撑；实例：
  sglang 0.5.23 Qwen4「不支持」误判（实际 configs/qwen4_exp.py + remap 注册在案）。
  派单纪律：bring-up 撞墙报墙，不以静态判断宣布不可行。
- **出处**：2026-12-27 战役闭环裁决（Boss）+ 2026-12-28 老板静态定界纠正。

## 12. 环境变量代码块规范（2027-01-02 老板定）

- **凡是遇到环境变量的代码块，均需要增加 `export` 标识**（如 `export VAR=value`；README / 文档 / 技能中的代码块一律适用）。
