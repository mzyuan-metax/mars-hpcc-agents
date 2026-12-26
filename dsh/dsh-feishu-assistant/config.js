/**
 * Plugin Config schema (DSH 0.3.0-rc / schemastery 3.20.x).
 * 用户可在插件行配置中调整；安全相关项（白名单/入站模式）volatile，改后即时生效。
 */
import z from '@deepseek-ai/schemastery'

export const Config = z.object({
  // ---- deployment --------------------------------------------------------
  enabled: z.boolean().default(true).volatile().description('总开关：关闭后停止全部监听与事件通道（重启生效）'),
  cliPath: z.string().default('').description('lark-cli 可执行文件绝对路径；空则按 LARK_CLI_PATH 环境变量 > @larksuite/cli 包解析'),
  dataDir: z.string().default('').description('插件数据目录；空值取 $DSH_HOME/feishu-assistant'),

  // ---- assistant brain session -------------------------------------------
  assistantCwd: z.string().default('').description('助手会话工作目录；空值取用户主目录'),
  assistantProvider: z.string().default('').description('助手会话模型 provider（与 assistantModel 成对）；空 = Host 默认模型'),
  assistantModel: z.string().default('').description('助手会话模型；空 = Host 默认模型'),
  assistantPreset: z.string().default('standard').description('助手会话使用的 agent preset'),

  // ---- inbound routing -----------------------------------------------------
  masterChatId: z.string().default('').volatile().description('主控群 chat_id (oc_)；P1 只处理该群的入站消息'),
  allowedSenderIds: z.array(z.string()).default([]).volatile().description('允许对话/答复的发送者 open_id 白名单；空 = fail-closed 全部拒绝'),
  inboundMode: z.union(['mentions', 'all']).default('all').volatile().description('all = 群内消息直接处理；mentions = 需要 @机器人（需配 botOpenId）'),
  botOpenId: z.string().default('').description('机器人 open_id；mentions 模式需要'),
  consumeBotEvents: z.boolean().default(true).volatile().description('消费飞书事件长连接（消息+卡片回调）；与 dsh-lark-bridge 的 consumeBotEvents 互斥，检测到 bridge 在消费时本插件自动让行'),

  // ---- proactive notifications ---------------------------------------------
  notifyStartup: z.boolean().default(true).description('插件就绪时向主控群发一条上线通知'),
  notifyCompletion: z.boolean().default(true).volatile().description('会话回合完成时通知主控群（附最终内容总结）'),
  notifyErrors: z.boolean().default(true).volatile().description('会话出错/异常中止时通知主控群'),
  notifyApprovals: z.boolean().default(true).volatile().description('审批请求以交互卡片发到主控群（允许/拒绝按钮 + 文本兜底）'),
  notifyQuestions: z.boolean().default(true).volatile().description('DSH 提问以选项卡片发到主控群（按钮选答 + 文本兜底）'),
  completionCooldownMs: z.number().min(0).default(120000).description('同一会话完成通知冷却毫秒数，防高频会话刷屏'),
  finalAnswerMaxChars: z.number().min(0).default(1500).description('完成通知附带的最终内容截断长度'),
  feishuFirstMs: z.number().min(1000).default(60000).description('飞书优先窗口毫秒：窗口内只由飞书卡片应答（Web 不弹窗，杜绝孤儿弹窗）；过期自动转 DSH Web 并通知卡片作废'),
  answerFromFeishu: z.boolean().default(true).volatile().description('允许在主控群用文本回复审批/问题（卡片按钮的兜底通道）'),
  autoContinue: z.boolean().default(true).volatile().description('自动续跑：max-tokens 截断或「是否继续/下一轮」类收尾时自动回复继续（含敏感词护栏与频控）'),
  autoContinueMaxPerHour: z.number().min(1).max(100).default(6).volatile().description('单会话每小时最多自动续跑次数（防循环）'),
  watchExcludePaths: z.array(z.string()).default([]).volatile().description('这些 cwd 前缀下的会话不发完成/出错通知'),
  debugTestCard: z.boolean().default(false).description('事件通道就绪后发一张测试卡片到主控群（验证发送+回调链路，仅一次）'),
})

/** schemastery 已由 Loader 填默认值；这里做缺字段兜底，返回纯对象快照。 */
export function readConfig(config) {
  const c = config && typeof config === 'object' ? config : {}
  const num = (v, dflt) => (Number.isFinite(Number(v)) ? Number(v) : dflt)
  return {
    enabled: c.enabled !== false,
    cliPath: typeof c.cliPath === 'string' ? c.cliPath : '',
    dataDir: typeof c.dataDir === 'string' ? c.dataDir : '',
    assistantCwd: typeof c.assistantCwd === 'string' ? c.assistantCwd : '',
    assistantProvider: typeof c.assistantProvider === 'string' ? c.assistantProvider : '',
    assistantModel: typeof c.assistantModel === 'string' ? c.assistantModel : '',
    assistantPreset: typeof c.assistantPreset === 'string' && c.assistantPreset !== '' ? c.assistantPreset : 'standard',
    masterChatId: typeof c.masterChatId === 'string' ? c.masterChatId : '',
    allowedSenderIds: Array.isArray(c.allowedSenderIds) ? c.allowedSenderIds.map(String) : [],
    inboundMode: c.inboundMode === 'mentions' ? 'mentions' : 'all',
    botOpenId: typeof c.botOpenId === 'string' ? c.botOpenId : '',
    consumeBotEvents: c.consumeBotEvents !== false,
    notifyStartup: c.notifyStartup !== false,
    notifyCompletion: c.notifyCompletion !== false,
    notifyErrors: c.notifyErrors !== false,
    notifyApprovals: c.notifyApprovals !== false,
    notifyQuestions: c.notifyQuestions !== false,
    completionCooldownMs: num(c.completionCooldownMs, 120000),
    finalAnswerMaxChars: num(c.finalAnswerMaxChars, 1500),
    feishuFirstMs: Math.max(1000, num(c.feishuFirstMs, 60000)),
    answerFromFeishu: c.answerFromFeishu !== false,
    autoContinue: c.autoContinue !== false,
    autoContinueMaxPerHour: num(c.autoContinueMaxPerHour, 6),
    watchExcludePaths: Array.isArray(c.watchExcludePaths) ? c.watchExcludePaths.map(String) : [],
    debugTestCard: c.debugTestCard === true,
  }
}
