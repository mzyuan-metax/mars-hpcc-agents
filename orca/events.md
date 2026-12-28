# Orca 领域事件契约（DDD · events.md）

> 2026-12-28 建立。定位：跨上下文（bot/业务线）**只传事件，不直接互改**。
> 权威源：本文件 + `dependency-map.yaml`（ACL 翻译表）+ `orchestration.md`（handoff 协议）+ `RULES.md`（共享内核）。

## 1. 四个领域事件（载荷统一 JSON）

| 事件 | 生产者 | 消费者 | 载荷 |
|---|---|---|---|
| `UpstreamReleased` | mars-agents（07:00 release-radar） | Boss | `{repo, version, source, note, radar_report}` |
| `FoundationReleased` | mars-release（底座发版后） | Boss | `{repo, tag, release_url, affected_edge_types}` |
| `AggregateReady` | 任一执行 bot（PR 合并后） | Boss | `{repo, pr_url, merged_at, verification_summary}` |
| `ItemClosed` | Boss（item 关闭时） | mars-rsi, mars-data | `{item_id, repo, handoff, artifacts}` |

## 2. ACL 翻译（Boss 执行，依据 dependency-map.yaml）

事件 → 查 `from/to/type/on_upstream_change` → 派单给对应执行 bot：
`full-upgrade` → mars-dev；`reverify` → mars-maint；`version-pin` → mars-dev + 核 host 时代；
`source-sync` → mars-dev（核 shim 同源）；`none` → 记录不派单。
**跨上下文禁止直接改对方仓**，一律经 Boss 仲裁 + 事件分发。

## 3. 传递机制

- bot 间：`orca orchestration send`（ask / handoff / escalate）——见 `orchestration.md`；
- 外部事件：GitHub issue/PR mention、Feishu、Webhook（bot connectors）；
- 定时：automations（07:00/20:00/21:00）；
- 人闸不变：仓库 PR 评审 + 资产库 PR。

## 4. 共享内核（所有上下文只读，单写者）

`~/.dsh/skills` + `skills/`（资产库 PR 单写者）、`RULES.md`、`KNOWN-DEAD-ENDS.md`、
真机纪律（`~/dsh-space/AGENTS.md`）、发布红线。
