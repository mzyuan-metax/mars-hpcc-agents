# Orca 迁移计划状态快照（migration.md）

> 快照日期 2026-12-27。三态：✅ 已完成 / 🔄 进行中 / ⏳ 待办。
> **源文件**（只读素材，路径标注于各节）：
> `~/dsh-space-mars/orca-migration-plan.md`（P0–P5 三阶段分离总计划）、
> `~/dsh-space-mars/orca-pilot.md`（试点交接）、
> `~/dsh-space-mars/orca-setup-kit.md` §4（bot 草稿）；
> 实况核验：`orca bot list` / `orca automations list` / `orca project list` /
> `~/.dsh/storages/schedule.json` / `~/.orca/bots/*/SOUL.md`。

## 阶段状态（P0–P5）

| 阶段 | 状态 | 说明 |
|---|---|---|
| P0 基础环境 | ✅ | Orca server 在 WSL + dsh 升级 + acp profile（qwen4-4 路由）+ Windows 安装包（源：orca-pilot.md「已完成」表；migration-plan §4 P0） |
| P1 试点 | 🔄 | 「Orca→DSH→qwen4→技能→真机→PR」链路已实际使用（本资产库 orca/ 目录即经 worker 派单建立）；项目按需接入中（当前 4 个：mars-hpcc-agents 中枢 / cuda-samples-mars / sglang / mars-hpcc-sdk-patches）；**orca.yaml 尚未提交任何仓**（模板在 setup-kit §3，缺口 #2） |
| P2 依赖链 | ⏳ | dependency-map 草稿已起草（`~/dsh-space-mars/dependency-map.draft.yaml`），待审入资产库（缺口 #1）；依赖链手动首跑与 qwen4 并发压测未启动（缺口 #5） |
| P3 bot 化 | ✅（形态调整） | 7 个 bot 建成（Boss/mars-dev/mars-maint/mars-perf/mars-release/mars-rsi/mars-agents，SOUL.md 在位，超出 setup-kit §4 的 5  bot 草稿）；三个每日 automation 迁移并 enabled（DSH 侧已暂停）；RSI 改为 item 关闭触发（2026-12-27 Boss 定）；**dep-watch（每周依赖观察）未建** |
| P4 规模化 + 交付 | ⏳ | 仓项目按需加入（不批量）；发布编排由 mars-release bot 承载（SOUL 在位）；docker 管线未启动 |
| P5 收尾 | 🔄 | 资产库文档化进行中（本 `orca/` 目录为其一部分）；旧 DSH web 会话去留待 Boss 决定 |

## 缺口清单状态（源：migration-plan §3）

| # | 缺口 | 状态 |
|---|---|---|
| 1 | dependency-map.yaml 入资产库 | 🔄 草稿已起草，待审入仓 |
| 2 | 每仓 orca.yaml | ⏳ 模板就绪（setup-kit §3），未提交 |
| 3 | ACP 会话技能加载实证 | ✅ 已验证（dsh-base 技能栈原生加载 ~/.dsh/skills，migration-plan 前提行） |
| 4 | bot 清单 + SOUL.md | ✅ 7 bot 建成、SOUL 在位（实况核验） |
| 5 | qwen4 端点并发容量 | ⏳ 未压测；并行先限 2–3 |
| 6 | 项目批量导入 | 🔄 按需接入（当前 4 项目）；批量待 P4 |
| 7 | 迁移期双轨纪律 | ✅ 生效中——DSH 侧定时任务已暂停；技能写只走资产库 PR（单写者，RULES.md §4） |
| 8 | 真机探针任务模板 | ⏳ 待首个真机任务落地验证 |

## 后续待办（提炼）

- dependency-map 审定 → 入资产库（走 sync-sanitize 门禁 + PR 人闸）；
- orca.yaml 模板落地（中枢仓先行，走门禁流程）；
- dep-watch（每周依赖观察）bot/automation 建立；
- qwen4 端点并发压测（为并行 worktree 扩容定容量）；
- P4：release 编排实跑验收（升级→测→合→发布→镜像全链）、docker 管线；
- P5：旧 DSH web 会话去留决定；本快照随里程碑变更刷新（过期快照须标注，资产库 AGENTS.md §7）。
