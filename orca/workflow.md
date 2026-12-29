# Orca 任务工作流程规范（workflow.md）

> 2026-12-29 建立（老板定，Boss 工作笔记正式化为生态规范）。定位：Orca 生态全体
> （Boss + 各 bot）的**任务工作流程官方规范**——任务发起/生命周期/关闭/汇报的权威源；
> worker 派单与 handoff 细则见 `orchestration.md`，事件契约见 `events.md`，定时任务台账
> 见 `automations.md`。脱敏口径：本文件不含真机 IP、内网地址、凭据与厂商标识。

## 1. 任务生命周期与关闭权

1. **发起**：任务一律老板告诉 Boss → Boss 汇报（结论/计划）→ Boss 可安排其他 bot
   执行（跨 bot 派单按 `orchestration.md` §4 handoff 协议）。
2. **生命周期管理**：Boss 管理任务生命周期（Planned → In progress → 关闭点）；到关闭点
   通知老板，**最终任务需老板审核确认没问题后才能关闭**。
3. **bot 不自关**：执行 bot（含 worker）不主动关闭任务/item——执行完毕汇报结果
   （收尾纪律见 `orchestration.md` §1），关闭确认由老板做；此为 item 流转
   （`orchestration.md` §2）的硬闸。

## 2. 定时任务汇报纪律

- **默认**：定时任务（其他 bot 的 automation，台账见 `automations.md`）执行后**不是
  「跑完就跑完」**——没特别说明的，需将**报告/总结汇报给老板、老板确认后 close**。
- **例外（哨兵类）**：监听模型/bot 的哨兵类任务**只在出问题时汇报**（通知老板即可、
  不用老板确认 close）；healthy = 静默（NO_REPLY）。

## 3. 渠道分工（Orca 主 + 飞书副本）

| 渠道 | 定位 |
|---|---|
| **Orca（Boss home chat）** | **任务主渠道**——发起/生命周期/跟踪/关闭确认主位，**任务状态唯一权威** |
| **飞书** | 实时告警 + 紧急触达 + 任务结论/报告副本 + close 确认入口 |

- **每个任务的结论或报告都发飞书一份**（Orca 主 + 飞书副本，两处同步）。
- **任务可飞书发消息进行 close**：老板飞书 close 消息 = 关闭确认。

## 4. 边界与交叉链接

- 本规范约束**任务层**（发起/生命周期/关闭/汇报渠道）；worker 派单细则、权限闸门与
  handoff 惯例仍以 `orchestration.md` 与 `orca/RULES.md` 为准；汇报时间口径按
  `orca/RULES.md` §7。
- `events.md` 的 `ItemClosed` 事件（Boss 关闭 item 时发出）是本规范 §1 关闭流程的
  事件化表达。
- 出处：2026-12-29 老板决定（任务工作流程）；本文件为 Boss 工作笔记的正式化。
