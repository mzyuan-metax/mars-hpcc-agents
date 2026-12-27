# Orca Automations 台账（automations.md）

> 以 `orca automations list` 实况为准（快照 2026-12-27）。三个每日 automation 全部
> enabled、时区 Asia/Shanghai、由 mars-agents bot 承载（runsIn=new、结果回 chat）。

| Automation | 时刻（Asia/Shanghai） | 内容摘要 |
|---|---|---|
| daily-0700-release-radar | 每日 07:00 | 上游版本盘点：release-radar 工作流盘点 5 个上游推理框架（vLLM / vLLM-omni / SGLang / SGLang-omni / llama.cpp）的版本发布，提炼新特性并对 Mars 适配做静态研判（不真机运行、无推送动作），产出当日报告与快照 |
| daily-2000-project-inventory | 每日 20:00 | 每日项目盘点总结：org 实况（tags/releases 缺口）、描述合规、技能覆盖、Projects 跟踪、仓库文档同步、org profile 自动同步（update-org-profile.py --auto） |
| daily-2100-summary-writeback | 每日 21:00 | 每日总结与回写：当日项目总结、GitHub/Gitee 双端一致性盘点、git 提交上传、Projects 回写（先读后写、只补未回写项），输出简报 |

调度参数（三条一致）：`missedRunPolicy=run_once_within_grace`（宽限 720 分钟）、
`schedulerOwner=local_host_service`、workspaceMode=existing。

## 迁移说明（2026-12-27）

- **迁自 DSH 定时任务**：权威记录在 `~/.dsh/storages/schedule.json`（schedule-c8b54d8c… /
  schedule-ede03ee0… / schedule-28c03afe…）；**DSH 侧三条任务均已暂停（paused）**，
  例行职责整体移交 Orca automations。
- **prompt 原样迁移**：按老板指示，三条 prompt 自 DSH 侧原文照搬（仅尾部追加迁移来源
  注记），SOP 步骤未改写；后续迭代改 Orca 侧 prompt，不回改 DSH 记录。
- **执行环境**：Orca mars-agents bot，dsh agent 原生加载 `~/.dsh/skills`（凭据经
  git credential fill 读取，不落盘、不打印）。

## Gitee 细化规则适用说明（2026-12-27 新规，见 orca/RULES.md §1）

- **daily-0700-release-radar**：本任务无推送动作，Gitee 新规不适用。
- **daily-2000-project-inventory / daily-2100-summary-writeback**：涉及推送的动作按新规
  口径执行——**项目代码类仓（*-mars 移植仓）中间态只推 GitHub origin，仅 tag/Release
  正式发布同步 Gitee**；本资产库（mars-hpcc-agents）属非代码项目，双仓同步照旧
  （prompt 中「mars-hpcc-agents 同步 Gitee 镜像」条款仍适用）。两条 prompt 为原样迁移，
  其中对 *-mars 仓的 Gitee 同步表述如与新规冲突，**以 orca/RULES.md §1 新规为准**。
