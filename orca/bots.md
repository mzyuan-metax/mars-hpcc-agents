# Orca Bot 名册（bots.md）

> 以 `orca bot list` 实况为准（快照 2026-12-27）。全部 bot 以 dsh agent 运行、computer =
> WSL host，原生加载 `~/.dsh/skills` 技能栈。各 bot 家目录 `~/.orca/bots/<name>/`
> （SOUL.md / MEMORY.md / AGENTS.md）为**只读参考**——SOUL.md 是行为基准，改动须谨慎并
> 在会话中说明。模型分工与端点引用式口径见 `orca/RULES.md` §2。

| Bot | 角色 | 目的（一句话） | 模型 |
|---|---|---|---|
| Boss | 协调者 | Mars HTHPCC 移植生态总协调：承接 DSH 经验体系，经 Orca 驱动各移植仓的移植、维护、真机验证与发布；人闸收敛点（仓库 PR 评审 + 资产库 PR） | qwen4-3 |
| mars-dev | 适配工程师 | 移植入口：接移植任务书，按九阶段生命周期编排 worktree、真机验证与 PR，直到可合并 | qwen4-4 |
| mars-maint | 维护工程师 | 仓库日常维护：上游同步、版本分支迭代、issue 与看板台账维护 | qwen4-4 |
| mars-perf | 性能工程师 | 性能测试与优化：SDK 同口径基线、优化空间评估、PERF 台账与经验沉淀 | qwen4-4 |
| mars-release | 发布工程师 | 发布编排：发布前回归、审计门禁、tag/Release/wheel、Gitee 镜像、.run 包与 docker 镜像 | qwen4-4 |
| mars-rsi | 经验反哺工程师 | 扫各移植仓近期工作活动，提炼可复用经验，起草资产库技能更新（只起草不合并，人闸生效） | qwen4-4 |
| mars-agents | 定时任务执行工程师 | 承接 DSH 迁移来的三个每日例行任务（上游版本盘点 / 项目盘点总结 / 总结与回写），按 SOP 执行并输出简报 | qwen4-3 |

## 备注

- Boss 另关联 Feishu 渠道（各 app 是否安装以实况为准）；mars-agents 有独立 Home chat
  承载日常简报。
- mars-rsi 触发方式（2026-12-27 Boss 定）：移植/维护/调研类 item 关闭时由 Boss 派经验
  材料（handoff），或自行扫近期活动；更新链见 `orca/RULES.md` §3。
- bot 并发受模型端点容量限制：定时任务已错峰（见 `orca/automations.md`）。

## DDD 上下文与事件契约（2026-12-28）

- 全部 9 bot 的 SOUL.md 已插入「DDD 上下文与事件契约」段（不改原有职责），事件契约权威源 = `orca/events.md`；
- Boss = 应用服务/上下文映射仲裁者；mars-dev/maint = 执行上下文领域；mars-ops/perf/data/rsi = 共享领域服务；
  mars-agents/release = 事件生产者（定时雷达 / 正式发版）；
- 四个事件：`UpstreamReleased`、`FoundationReleased`、`AggregateReady`、`ItemClosed`；
- ACL 翻译表 = `dependency-map.yaml`（`type` + `on_upstream_change`），跨上下文禁止直接互改，一律经 Boss 仲裁 + 事件分发；
- 共享内核只读（技能单写者、`RULES.md`、`KNOWN-DEAD-ENDS.md`、真机纪律）；人闸不变（仓库 PR + 资产库 PR）。
