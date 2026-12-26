# DSH 飞书助手（dsh-feishu-assistant）

自研 DSH Host 插件：把飞书群变成 DSH 的指挥中心——实时会话监督、审批/提问交互卡片、对话式盘点、回复路由、自动续跑。不是机械通知器，而是能对话、能监督、能代操作的 AI 助手。

## 功能总览

### 实时监督
- 会话完成/出错/中止/停止 → **卡片通知**：头部标题=会话标题、副标题=工作区、✓/⚠ 图标；完成通知按会话 ID 哈希固定一种**身份色**（蓝/青/绿/黄/橙/紫/靛…同一会话永远同色），出错恒红。
- 长正文自动折叠：预览 120 字 + 「展开全文」折叠面板；面板内 12px（notation）小字，代码块/表格不显大。
- 完成通知冷却（`completionCooldownMs`，默认 120s）防刷屏；子代理/排除目录/用户主动中止不打扰。

### 审批与提问
- 接管 `approval/request`、`user-questions/request` 瀑布（global + prepend）。
- 审批卡片：允许（主按钮+二次确认）/ 拒绝（danger）；提问卡片：单问题选项按钮化。
- **飞书优先窗口**（`feishuFirstMs`，默认 60s）：窗口内 Web 不弹窗（杜绝孤儿弹窗）；窗口内点按/文本应答直接生效；超时自动转回 Web 并通知卡片作废。
- 文本兜底：`允许/拒绝/1/2`、选项序号/文本。

### 回复路由与回复模式
- 对任何通知卡片用飞书「**回复**」→ 内容直接进对应 DSH 会话（消息→会话映射持久化 200 条，重载后仍有效；@机器人前缀自动剥除）。
- **回复模式**：点通知卡片底部「回复」按钮、或发 `#会话码` → 进入该会话的回复模式，之后**在聊天框直接发消息即直达该会话**（回执 `↪️ →「标题」`）；发 `取消` 退出，10 分钟无操作自动退出。

### 快捷操作（机器人菜单）
- 入口 = **飞书机器人自定义菜单**（主控群内不再发快捷操作卡片，保持安静）：
  - **📋 盘点会话**（`dsh_patrol`）：当场运行巡检脚本，**只统计活跃会话**（工作区注册表 + agents.list 双重过滤）；**树状卡片**：工作区分组 → 会话标题按钮（🔄运行/⚠️卡住/💤空闲 + #会话码）；**点会话标题**→ 回一条可长按复制的会话码消息（飞书卡片无原生点击复制能力，此为协议内最优）。
  - **💬 回复会话**（`dsh_reply`）：纯指引卡片——发 `#会话码` 进入回复模式（不列清单；清单用 `list` 命令）。
  - **📊 DSH 状态**（`dsh_status`）：状态卡片（见下）。
- 菜单事件不带群上下文、只带操作者身份——**结果私聊送达点击者**（白名单内），非白名单操作者回退主控群。

### 自动续跑（autoContinue，默认开）
- 回合以 `max-tokens` 结束、或收尾文本含「token 上限/被截断/接着输出」→ 自动回复「**继续**」。
- 文本含「是否执行下一轮/是否继续/要继续吗/等待确认」→ 自动回复「**继续下一轮**」。
- **安全护栏**：文本含敏感词（删除/rm/force/推送/发布/生产/花销/购买/支付/清库/drop/sudo…）一律不自动确认，留给人工。
- **频控**：单会话每小时最多 `autoContinueMaxPerHour` 次（默认 6），间隔 ≥20s；每次自动回复都发 `🔁 已自动回复…` 通知，透明可审计。

### P2P 私聊
- 白名单用户可**直接私聊机器人**，助手正常对话（回复发回私聊，不进主控群）。
- 非白名单发送者一律拒绝（fail-closed）。

### 助手本地记忆
- 助手每次回复写入 `memory.jsonl`（上限 50 条）；插件重载后新建助手会话时，最近 8 条记忆注入种子提示——跨重载保留上下文。

### 模型管理
- 发 `模型` 查看当前助手模型；发 `模型切换 provider|model` 即时切换（写 config.json + 对存活助手会话 selectModel，新会话同样生效）。
- 默认用 Host 默认模型；`assistantProvider`/`assistantModel` 成对配置可手动指定。

### 首次运行自动配置（bootstrap）
- 白名单为空 → 从 lark-cli 登录身份读取主人 open_id 自动入白名单。
- 主控群缺失 → 自动创建「DSH主控」群并拉入本应用机器人。
- 结果写入 config.json + 运行时立即生效 + 私聊通知主人。配置齐全时为空操作。

## 安装

1. 克隆/放置本目录（任意路径，如 `~/dsh-space-mars/dsh-feishu-assistant`）。
2. DSH 插件管理器 → 安装本地 bundle（或 `plugin_manager install_bundle` 指向本目录）。
3. 启用 `include:feishu-assistant` 行。
4. 首次激活自动完成配置（bootstrap）；机器人入群即可收发。

依赖：
- `lark-cli`（随 `@larksuite/cli` 提供；也可 `LARK_CLI_PATH` 环境变量或配置 `cliPath` 指定）。
- 飞书应用需开通：消息收发、卡片回调（card.action.trigger）、事件订阅（im.message.receive_v1；可选 application.bot.menu_v6）。
- 同一飞书应用**只允许一个事件消费者**：若装有 dsh-lark-bridge，须关闭其 `consumeBotEvents`（本插件会自动让行/接管）。

## 配置

双通道：bundle 行配置 + `~/.dsh/feishu-assistant/config.json` 文件。
⚠️ 已知 DSH loader 问题：行配置的字符串/数组值会被包装成对象而失效——**实际以 config.json 文件通道为准**（详见 docs/DETAIL.md）。

| 字段 | 默认 | 说明 |
|---|---|---|
| `enabled` | true | 总开关 |
| `cliPath` | 自动 | lark-cli 路径 |
| `dataDir` | ~/.dsh/feishu-assistant | 状态/诊断/记忆目录 |
| `assistantCwd` | — | 巡检脚本解析根（supervisor/patrol.js） |
| `assistantPreset` | standard | 助手会话 preset |
| `assistantProvider` / `assistantModel` | Host 默认 | 助手模型（成对） |
| `masterChatId` | — | 主控群 chat_id（bootstrap 可自动建） |
| `allowedSenderIds` | [] | 白名单 open_id（空=fail-closed 全拒） |
| `inboundMode` | all | `mentions` 需 @机器人 / `all` 放行 |
| `botOpenId` | — | 机器人 open_id（自我消息过滤） |
| `consumeBotEvents` | true | 本插件是否消费飞书事件 |
| `notifyStartup/Completion/Errors/Approvals/Questions` | true | 各类通知开关 |
| `completionCooldownMs` | 120000 | 完成通知冷却 |
| `finalAnswerMaxChars` | 1500 | 完成卡片正文截断 |
| `feishuFirstMs` | 60000 | 飞书优先窗口（审批/提问） |
| `answerFromFeishu` | true | 文本应答审批/提问 |
| `autoContinue` | true | 自动续跑总开关 |
| `autoContinueMaxPerHour` | 6 | 单会话每小时自动续跑上限 |
| `watchExcludePaths` | [] | 排除监督的 cwd 前缀 |
| `debugTestCard` | false | 发链路测试卡片 |

## 群命令速查

| 命令 | 作用 |
|---|---|
| `list` / `会话列表` | 活跃会话清单（每项带 #会话码） |
| `#会话码` | 进入该会话回复模式（之后裸消息直达） |
| `#会话码 内容` | 一次性把内容同步进该会话 |
| `模型` | 查看当前助手模型 |
| `模型切换 provider\|model` | 切换助手模型 |
| `状态` / `status` | DSH 运行态 + 真机状态卡片（同 dsh_status 菜单） |
| `取消` / `退出` | 退出回复模式 |
| 其他文本 | 助手对话（LLM + 工具） |
| 飞书「回复」任意通知 | 直达对应会话 |

## 机器人菜单配置（聊天框附近快捷方式）

在[飞书开发者后台](https://open.feishu.cn) → 本应用 → 应用能力 → 机器人 → **自定义菜单**：
1. 新建菜单，添加菜单项：「📋 盘点会话」（事件 key：`dsh_patrol`）、「💬 回复会话」（事件 key：`dsh_reply`）、「📊 DSH 状态」（事件 key：`dsh_status`），动作类型选推送事件。
2. 「事件与回调」中订阅 `application.bot.menu_v6`。
3. 发布版本。

插件加载后自动订阅该事件。菜单事件不带群上下文、只带操作者身份——**结果私聊送达点击者**（白名单内），非白名单操作者回退主控群。点击菜单即触发盘点/回复指引/状态卡片（与群命令等效：`状态` 命令同 `dsh_status`）。状态卡片内容：DSH 运行态（存活会话/待审批/事件通道/助手会话/回复映射/本地记忆）+ 真机状态（CPU 负载/内存/磁盘/GPU：ht-smi 优先、nvidia-smi 兜底）。

## 已知限制

- 机器人头像按机器人实体固定，无法按会话更换——会话身份用「标题+专属色+图标」表达。
- `lark-cli event consume` 的 ready 标记启动时不输出（onReady 实际由首个事件触发）——插件已改为定时主动发卡片，不依赖 ready。
- DSH loader 对行配置字符串/数组的包装 bug → 以 config.json 文件通道为准。
- 审批/提问卡片超时后转回 Web 处理，飞书卡片作废（防孤儿弹窗）。

## 开发

```bash
# 冒烟测试（90 用例，纯逻辑无副作用：不连飞书、不碰真实会话）
node tests/smoke-feishu-assistant.mjs

# 重载（本地目录安装是链接，改完文件即重载）
# plugin_manager set_plugin include:feishu-assistant enabled:true
```

- 诊断日志：`~/.dsh/feishu-assistant/diag.log`（JSONL：apply/cli/inbound/reply-route/card-action/menu-event/send-*/assistant-*/patrol-run/auto-continue/bootstrap/quick-card-timer-fired…）
- 状态：`~/.dsh/feishu-assistant/state.json`（assistantSessionId/replyMap/replyTarget/bootstrapped/tested）
- 记忆：`~/.dsh/feishu-assistant/memory.jsonl`

## 目录结构

```
index.js            插件入口（apply + liveCfg 配置合并 + diag）
config.js           schemastery 配置模式
cordis.patch.yml    bundle 行配置模板
lib/cards.js        全部卡片构建器（完成/审批/提问/盘点/快捷操作/测试）
lib/monitor.js      核心：事件消费/监督/审批瀑布/回复路由/回复模式/自动续跑/菜单/bootstrap
lib/assistant.js    助手会话（sessionController 官方路径创建 + 私有 cwd + 记忆种子）
lib/inbound.js      入站规范化/门禁/文本应答解析/@前缀剥离
lib/lark.js         lark-cli 封装（命令执行/发消息/事件消费者）
lib/commands.js     list/#码/会话清单
lib/patrolview.js   巡检报告 → 飞书摘要渲染
lib/charter.js      助手章程种子
lib/util.js         工具函数 + diagLog
scripts/patrol.js   自带巡检脚本（外部工作区副本优先，自带版兜底）
docs/DETAIL.md      插件管理器详情页
```