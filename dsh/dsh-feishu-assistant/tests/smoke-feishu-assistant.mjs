/**
 * dsh-feishu-assistant 纯逻辑冒烟测试。
 * 无副作用：send 全部打桩、状态写临时目录、不连飞书、不碰真实会话。
 * 运行：node supervisor/smoke-feishu-assistant.mjs
 */
import { normalizeInboundEvent, evaluateInboundAccess, approvalDecisionFromText, answerFromText, answerFromButton, stripMentionText } from '../lib/inbound.js'
import { approvalCard, questionCard, testCard, completionCard, sessionTone, patrolCard, patrolTreeCard, replyGuideCard } from '../lib/cards.js'
import { renderPatrolSummary } from '../lib/patrolview.js'
import { resolveCliPath, parseLarkJson } from '../lib/lark.js'
import { loadState, saveState } from '../lib/assistant.js'
import { Monitor } from '../lib/monitor.js'
import { sessionCode, isListCommand, parseCodeCommand, renderSessionList, findByCode } from '../lib/commands.js'
import { mkdtempSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { zstdCompressSync } from 'node:zlib'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

let pass = 0
let fail = 0
const ok = (name, cond, extra = '') => {
  if (cond) { pass++; console.log('PASS', name) } else { fail++; console.log('FAIL', name, extra) }
}

// ---- inbound 规范化与门禁 ----
const env = {
  header: { event_type: 'im.message.receive_v1' },
  event: {
    message: { message_id: 'om_1', chat_id: 'oc_x', message_type: 'text', content: JSON.stringify({ text: '盘点会话' }), mentions: [] },
    sender: { sender_type: 'user', sender_id: { open_id: 'ou_1' } },
  },
}
const n = normalizeInboundEvent(env)
ok('normalize envelope', !!n && n.text === '盘点会话' && n.senderId === 'ou_1' && n.chatId === 'oc_x')
const flat = normalizeInboundEvent({ message_id: 'om_2', chat_id: 'oc_y', sender_id: 'ou_2', sender_type: 'user', content: 'hello', message_type: 'text' })
ok('normalize flat', !!flat && flat.text === 'hello' && flat.senderId === 'ou_2')
ok('wrong event type ignored', normalizeInboundEvent({ type: 'im.chat.updated_v1', event: {} }) === undefined)
const cfg = { inboundMode: 'all', allowedSenderIds: ['ou_1'], botOpenId: '' }
ok('gate allow', evaluateInboundAccess({ config: cfg, normalized: n }).allow === true)
const n9 = normalizeInboundEvent({ ...env, event: { ...env.event, sender: { sender_type: 'user', sender_id: { open_id: 'ou_9' } } } })
ok('gate deny unknown sender', evaluateInboundAccess({ config: cfg, normalized: n9 }).reason === 'sender-not-allowed')
ok('gate deny duplicate', evaluateInboundAccess({ config: cfg, normalized: n, duplicate: true }).reason === 'duplicate')
ok('gate mentions required', evaluateInboundAccess({ config: { ...cfg, inboundMode: 'mentions' }, normalized: n }).reason === 'not-mentioned')
ok('approval text table', approvalDecisionFromText('允许') === 'allowed-once' && approvalDecisionFromText('deny') === 'rejected' && approvalDecisionFromText('随便聊聊') === undefined)

const qs = [{ id: 'q1', question: '怎么办?', options: [{ label: 'A' }, { label: 'B' }] }]
ok('answer numeric', JSON.stringify(answerFromText(qs, '2')) === JSON.stringify({ answers: [{ id: 'q1', selected: ['B'] }] }))
ok('answer label', JSON.stringify(answerFromText(qs, 'A')) === JSON.stringify({ answers: [{ id: 'q1', selected: ['A'] }] }))
ok('answer custom', answerFromText(qs, '算了').answers[0].custom === '算了')
ok('answer button single', JSON.stringify(answerFromButton(qs, 1)) === JSON.stringify({ answers: [{ id: 'q1', selected: ['B'] }] }))
ok('answer button multi rejected', answerFromButton([qs[0], { id: 'q2', question: 'x', options: [] }], 0) === undefined)

// ---- 卡片 ----
const ac = approvalCard({ requestId: 'r1', workspace: 'dsh-space-mars', sessionShort: 'abcd1234', toolName: 'bash', reason: '测试原因', timeoutSeconds: 600 })
ok('approval card schema', ac.schema === '2.0' && ac.header.template === 'orange')
const allowBtn = ac.body.elements.find((e) => e.tag === 'button' && e.text.content === '允许')
ok('approval allow button', !!allowBtn && allowBtn.behaviors[0].value.rid === 'r1' && allowBtn.behaviors[0].value.c === 'allow' && !!allowBtn.confirm)
const denyBtn = ac.body.elements.find((e) => e.tag === 'button' && e.text.content === '拒绝')
ok('approval deny button danger', !!denyBtn && denyBtn.type === 'danger' && denyBtn.behaviors[0].value.c === 'deny')
const qc = questionCard({ requestId: 'r2', workspace: 'w', sessionShort: 's', questions: qs, timeoutSeconds: 60 })
ok('question card single-question buttons', qc.body.elements.filter((e) => e.tag === 'button').length === 2)
const qc2 = questionCard({ requestId: 'r3', workspace: 'w', sessionShort: 's', questions: [qs[0], { id: 'q2', question: 'x' }], timeoutSeconds: 60 })
ok('question card multi no buttons', qc2.body.elements.filter((e) => e.tag === 'button').length === 0)
ok('test card callback value', testCard().body.elements.some((e) => e.tag === 'button' && e.behaviors[0].value.test === true))
ok('parseLarkJson', parseLarkJson('{"a":1}').a === 1 && parseLarkJson('bad') === undefined)

// ---- lark-cli 解析（显式路径） ----
const cli = resolveCliPath({ config: { cliPath: '/home/yuanmingzhuo/.dsh/profiles/web/node_modules/@larksuite/cli/bin/lark-cli' } })
ok('cli explicit path', cli.source === 'config' && cli.path === '/home/yuanmingzhuo/.dsh/profiles/web/node_modules/@larksuite/cli/bin/lark-cli')

// ---- 状态持久化 ----
const dir = mkdtempSync(join(tmpdir(), 'fa-smoke-'))
ok('loadState empty dir', Object.keys(loadState(dir)).length === 0)
saveState(dir, { tested: true })
ok('saveState roundtrip', loadState(dir).tested === true)

// ---- Monitor 模拟 ----
const stubCfg = {
  enabled: true, masterChatId: 'oc_master', allowedSenderIds: ['ou_1'], watchExcludePaths: ['/excluded'],
  notifyCompletion: true, notifyErrors: true, notifyApprovals: true, notifyQuestions: true,
  completionCooldownMs: 0, finalAnswerMaxChars: 1500, approvalTimeoutMs: 60000, feishuFirstMs: 60000,
  inboundMode: 'all', botOpenId: '', answerFromFeishu: true,
}
const sent = []
const monitor = new Monitor({
  ctx: { get: () => undefined },
  getConfig: () => stubCfg,
  dataDir: dir,
  logger: { info: () => {}, warn: () => {}, error: () => {} },
})
monitor.send = async (chatId, msg) => { sent.push(msg); return { ok: true } }

// 会话完成通知（含最终内容、剔除 reasoning）
const s1 = { id: 'sess-1', header: { cwd: '/home/yuanmingzhuo/dsh-space-torch' } }
monitor.onSessionEvent(s1, { type: 'session/title', data: { title: 'torch 移植' } })
monitor.onSessionEvent(s1, { type: 'assistant/message', data: { message: { role: 'assistant', content: [{ type: 'reasoning', text: '内部思考不该出现' }, { type: 'text', text: '移植完成，55/55 PASS' }] } } })
monitor.onSessionEvent(s1, { type: 'turn/end', data: { turn: 1, reason: { kind: 'completed' } } })
ok('completion notify with final content', sent.length === 1 && sent[0].card && sent[0].card.header.title.content.includes('torch 移植') && sent[0].card.body.elements[0].content.includes('55/55 PASS') && !sent[0].card.body.elements[0].content.includes('内部思考'))

// 子代理/排除路径/用户主动中止 → 静默
monitor.onSessionEvent({ id: 's2', header: { cwd: '/x', origin: 'subagent' } }, { type: 'turn/end', data: { reason: { kind: 'completed' } } })
monitor.onSessionEvent({ id: 's3', header: { cwd: '/excluded/path' } }, { type: 'turn/end', data: { reason: { kind: 'completed' } } })
monitor.onSessionEvent({ id: 's4', header: { cwd: '/x' } }, { type: 'turn/end', data: { reason: { kind: 'aborted', reason: { kind: 'user' } } } })
ok('subagent/excluded/user-abort silent', sent.length === 1)

// 出错通知
monitor.onSessionEvent({ id: 's5', header: { cwd: '/home/yuanmingzhuo/dsh-space-mars' } }, { type: 'assistant/message', data: { message: { content: [{ type: 'text', text: '输出一点内容' }] } } })
monitor.onSessionEvent({ id: 's5', header: { cwd: '/home/yuanmingzhuo/dsh-space-mars' } }, { type: 'turn/end', data: { reason: { kind: 'error', error: { message: 'model timeout' } } } })
ok('error notify', sent.length === 2 && sent[1].card && sent[1].card.header.template === 'red' && sent[1].card.body.elements[0].content.includes('model timeout'))

// 助手会话：种子回合=静默；正常回合=回复投递
monitor.state.assistantSessionId = 'sess-assist'
monitor.assistant.sessionId = 'sess-assist'
monitor.assistant.suppressNext = true
monitor.onSessionEvent({ id: 'sess-assist', header: { cwd: '/home/yuanmingzhuo/dsh-space-mars' } }, { type: 'assistant/message', data: { message: { content: [{ type: 'text', text: 'DSH 飞书助手已就绪。' }] } } })
monitor.onSessionEvent({ id: 'sess-assist', header: { cwd: '/home/yuanmingzhuo/dsh-space-mars' } }, { type: 'turn/end', data: { reason: { kind: 'completed' } } })
ok('assistant seed turn suppressed', sent.length === 2 && monitor.assistant.suppressNext === false)
monitor.onSessionEvent({ id: 'sess-assist', header: {} }, { type: 'assistant/message', data: { message: { content: [{ type: 'text', text: '第二条回复' }] } } })
monitor.onSessionEvent({ id: 'sess-assist', header: {} }, { type: 'turn/end', data: { reason: { kind: 'completed' } } })
ok('assistant reply delivered raw', sent.length === 3 && sent[2].markdown === '第二条回复')

// 审批瀑布：发卡片 → 按钮回调 → allowed-once
let capturedCard = null
monitor.send = async (chatId, msg) => { if (msg.card) capturedCard = msg.card; sent.push(msg); return { ok: true } }
const hangNext = () => new Promise(() => {})
const reqA = { agent: { session: { id: 'sess-6', header: { cwd: '/home/yuanmingzhuo/dsh-space-mars' } } }, toolName: 'bash', displayReason: { zh: '需要执行敏感操作' } }
const aPromise = monitor.handleApproval(reqA, hangNext)
await new Promise((r) => setTimeout(r, 60))
ok('approval card sent', !!capturedCard && capturedCard.schema === '2.0')
const ridA = capturedCard.body.elements.find((e) => e.tag === 'button').behaviors[0].value.rid
monitor.onCardAction({ action_tag: 'button', action_value: JSON.stringify({ rid: ridA, c: 'allow' }), chat_id: 'oc_master' })
ok('approval outcome allowed-once', (await aPromise) === 'allowed-once')

// 审批拒绝路径
capturedCard = null
const a2Promise = monitor.handleApproval(reqA, hangNext)
await new Promise((r) => setTimeout(r, 60))
const ridA2 = capturedCard.body.elements.find((e) => e.tag === 'button' && e.behaviors[0].value.c === 'deny').behaviors[0].value.rid
monitor.onCardAction({ action_tag: 'button', action_value: JSON.stringify({ rid: ridA2, c: 'deny' }), chat_id: 'oc_master' })
ok('approval outcome rejected', (await a2Promise) === 'rejected')

// 提问瀑布：按钮选答
capturedCard = null
const reqQ = { agent: { session: { id: 'sess-7', header: { cwd: '/home/yuanmingzhuo/dsh-space-mars' } } }, questions: qs }
const qPromise = monitor.handleQuestion(reqQ, hangNext)
await new Promise((r) => setTimeout(r, 60))
const ridQ = capturedCard.body.elements.find((e) => e.tag === 'button').behaviors[0].value.rid
monitor.onCardAction({ action_tag: 'button', action_value: JSON.stringify({ rid: ridQ, c: 'opt', i: 0 }), chat_id: 'oc_master' })
const qAnswer = await qPromise
ok('question button answer', !!qAnswer && qAnswer.answers[0].selected[0] === 'A')

// 提问文本回复
capturedCard = null
const q2Promise = monitor.handleQuestion(reqQ, hangNext)
await new Promise((r) => setTimeout(r, 60))
const ridQ2 = capturedCard.body.elements.find((e) => e.tag === 'button').behaviors[0].value.rid
await monitor.onInbound({ header: { event_type: 'im.message.receive_v1' }, event: { message: { message_id: 'om_q2', chat_id: 'oc_master', message_type: 'text', content: JSON.stringify({ text: 'B' }) }, sender: { sender_type: 'user', sender_id: { open_id: 'ou_1' } } } })
const q2Answer = await q2Promise
ok('question text answer', !!q2Answer && q2Answer.answers[0].selected[0] === 'B')

// 入站 → 助手 prompt（mention 剥离、去重、他群忽略）
let promptCount = 0
let lastPrompt = null
monitor.assistant = { ensure: async () => 'sess-a', prompt: async (t) => { promptCount++; lastPrompt = t }, suppressNext: false, sessionId: 'sess-assist' }
await monitor.onInbound({ header: { event_type: 'im.message.receive_v1' }, event: { message: { message_id: 'om_9', chat_id: 'oc_master', message_type: 'text', content: JSON.stringify({ text: '@_user_1 盘点会话' }), mentions: [{ id: 'ou_bot' }] }, sender: { sender_type: 'user', sender_id: { open_id: 'ou_1' } } } })
ok('inbound strips mention and prompts', promptCount === 1 && lastPrompt === '盘点会话')
await monitor.onInbound({ header: { event_type: 'im.message.receive_v1' }, event: { message: { message_id: 'om_9', chat_id: 'oc_master', message_type: 'text', content: JSON.stringify({ text: '盘点会话' }) }, sender: { sender_type: 'user', sender_id: { open_id: 'ou_1' } } } })
ok('duplicate message ignored', promptCount === 1)
// 其他聊天（P2P 私聊等）现在放行（白名单仍生效），回复发回来源聊天
await monitor.onInbound({ header: { event_type: 'im.message.receive_v1' }, event: { message: { message_id: 'om_10', chat_id: 'oc_other', message_type: 'text', content: JSON.stringify({ text: 'hello' }) }, sender: { sender_type: 'user', sender_id: { open_id: 'ou_1' } } } })
ok('other chat reaches assistant (p2p)', promptCount === 2 && lastPrompt === 'hello')
const beforeStranger = promptCount
await monitor.onInbound({ header: { event_type: 'im.message.receive_v1' }, event: { message: { message_id: 'om_11', chat_id: 'oc_master', message_type: 'text', content: JSON.stringify({ text: 'hi' }) }, sender: { sender_type: 'user', sender_id: { open_id: 'ou_9' } } } })
ok('non-whitelisted ignored', promptCount === beforeStranger)

// ---- 主控群命令（list / #码） ----
ok('sessionCode deterministic 6hex', /^[0-9a-f]{6}$/.test(sessionCode('sess-abc')) && sessionCode('sess-abc') === sessionCode('sess-abc'))
ok('list command words', isListCommand('list') && isListCommand('会话列表') && isListCommand('  LS ') && !isListCommand('盘点会话'))
ok('parse #code+content', JSON.stringify(parseCodeCommand('#a1b2c3 继续跑')) === JSON.stringify({ code: 'a1b2c3', content: '继续跑' }))
ok('parse #code alone case-insensitive', parseCodeCommand('#A1B2C3').content === '')
ok('not a code cmd', parseCodeCommand('盘点会话') === null && parseCodeCommand('#xyz789 ok') === null)
const cmdRows = [
  { sessionId: 's1', code: sessionCode('s1'), title: 'T1', cwd: '/home/u/dsh-space-mars', workspace: 'dsh-space-mars' },
  { sessionId: 's2', code: sessionCode('s2'), title: 'T2', cwd: '/home/u/dsh-space-torch', workspace: 'dsh-space-torch' },
]
ok('findByCode case-insensitive', findByCode(cmdRows, sessionCode('s2').toUpperCase())?.sessionId === 's2')
const rendered = renderSessionList(cmdRows, 's1')
ok('render list marks assistant', rendered.includes('#' + sessionCode('s1')) && rendered.includes('T1') && rendered.includes('🤖助手') && rendered.includes('dsh-space-torch'))

// monitor 命令路由（stub ctx：agents/sessionTitle/sessionController）
const fakePrompts = []
const fakeCtx = {
  get: (k) => {
    if (k === 'agents') return { list: () => ([
      { id: 's1', session: { header: { cwd: '/home/u/dsh-space-mars' } } },
      { id: 's2', session: { header: { cwd: '/home/u/dsh-space-torch', origin: 'subagent' } } },
    ]) }
    if (k === 'sessionTitle') return { get: (s) => (s.header.cwd.includes('mars') ? { title: '火星移植' } : undefined) }
    if (k === 'sessionController') return { prompt: async (req) => { fakePrompts.push(req); return { ok: true } } }
    return undefined
  },
}
const sentCmd = []
let lastCmdCard = null
const monitorCmd = new Monitor({ ctx: fakeCtx, getConfig: () => stubCfg, dataDir: dir, logger: { info: () => {}, warn: () => {}, error: () => {} } })
monitorCmd.send = async (chatId, msg) => { sentCmd.push(msg); if (msg.card) lastCmdCard = msg.card; return { ok: true } }
monitorCmd.assistant.sessionId = 's1'
const inbound = (messageId, text) => monitorCmd.onInbound({ header: { event_type: 'im.message.receive_v1' }, event: { message: { message_id: messageId, chat_id: 'oc_master', message_type: 'text', content: JSON.stringify({ text }) }, sender: { sender_type: 'user', sender_id: { open_id: 'ou_1' } } } })
await inbound('cmd-list', 'list')
ok('list cmd renders live sessions w/ title', sentCmd.length === 1 && sentCmd[0].text.includes('火星移植') && sentCmd[0].text.includes('#' + sessionCode('s1')) && !sentCmd[0].text.includes(sessionCode('s2')))
await inbound('cmd-code', '#' + sessionCode('s1') + ' 继续跑测试')
ok('#code routes to session', fakePrompts.length === 1 && fakePrompts[0].sessionId === 's1' && fakePrompts[0].content[0].text === '继续跑测试' && fakePrompts[0].mode === 'queue')
ok('#code confirmation sent', sentCmd.length === 2 && sentCmd[1].text.includes('已转给会话'))
await inbound('cmd-bad', '#deadbe 在吗')
ok('unknown code replies hint', sentCmd.length === 3 && sentCmd[2].text.includes('找不到会话码'))
await inbound('cmd-bare', '#' + sessionCode('s2'))
ok('subagent excluded from list', sentCmd.length === 4 && sentCmd[3].text.includes('找不到会话码'))

// ---- 会话通知卡片 + 回复路由 ----
const cc = completionCard({ title: 'torch 移植', workspace: 'dsh-space-torch', code: 'a1b2c3', body: '全部完成' })
ok('completion card header title/workspace/icon', cc.header.title.content.includes('torch 移植') && cc.header.subtitle.content === 'dsh-space-torch' && cc.header.icon.token === 'done_outlined')
ok('completion card tone deterministic', sessionTone('sess-x') === sessionTone('sess-x') && /^[a-z]+$/.test(sessionTone('sess-x')))
const ec = completionCard({ title: 't', workspace: 'w', code: 'a1b2c3', body: 'boom', isError: true })
ok('error card red + warning icon', ec.header.template === 'red' && ec.header.icon.token === 'warning_outlined')
ok('completion card footer reply hint', cc.body.elements[1].content.includes('#a1b2c3') && cc.body.elements[1].content.includes('回复本条消息'))

const inboundReply = (messageId, text, replyTo) => monitorCmd.onInbound({ header: { event_type: 'im.message.receive_v1' }, event: { message: { message_id: messageId, chat_id: 'oc_master', message_type: 'text', content: JSON.stringify({ text }), reply_to: replyTo }, sender: { sender_type: 'user', sender_id: { open_id: 'ou_1' } } } })
monitorCmd.replyMap.set('om_notice_1', { kind: 'notice', sessionId: 's1', title: '火星移植' })
const promptsBefore = fakePrompts.length
await inboundReply('cmd-reply-1', '继续跑第 23 轮', 'om_notice_1')
ok('reply routes to replied session', fakePrompts.length === promptsBefore + 1 && fakePrompts[fakePrompts.length - 1].sessionId === 's1' && fakePrompts[fakePrompts.length - 1].content[0].text === '继续跑第 23 轮')
ok('reply confirmation sent', sentCmd[sentCmd.length - 1].text.includes('已发送到会话'))

const aP2 = monitorCmd.handleApproval({ agent: { session: { id: 's1', header: { cwd: '/home/u/dsh-space-mars' } } }, toolName: 'bash' }, () => new Promise(() => {}))
await new Promise((r) => setTimeout(r, 30))
const rid2 = lastCmdCard.body.elements.find((e) => e.tag === 'button').behaviors[0].value.rid
monitorCmd.replyMap.set('om_appr_1', { kind: 'approval', requestId: rid2, sessionId: 's1' })
await inboundReply('cmd-reply-2', '允许', 'om_appr_1')
ok('reply to approval card answers it', (await aP2) === 'allowed-once')

// ---- 审批/提问卡片超时 → 委托 Web + 卡片作废通知 ----
// #awaitPending 的超时定时器是 unref 的（生产环境正确行为）；裸脚本需 keep-alive 撑住事件循环
const keepAlive = setInterval(() => {}, 50)
const sentT = []
const monitorT = new Monitor({ ctx: { get: () => undefined }, getConfig: () => ({ ...stubCfg, feishuFirstMs: 1 }), dataDir: dir, logger: { info: () => {}, warn: () => {}, error: () => {} } })
monitorT.send = async (c, m) => { sentT.push(m); return { ok: true } }
const tOutcome = await monitorT.handleApproval({ agent: { session: { id: 'sT', header: { cwd: '/x/y' } } }, toolName: 'bash' }, async () => 'web-result')
ok('approval timeout delegates to web', tOutcome === 'web-result')
ok('approval timeout voids card with notice', sentT.some((m) => m.text && m.text.includes('作废')))
const qOutcome = await monitorT.handleQuestion({ agent: { session: { id: 'sQ', header: { cwd: '/x/y' } } }, questions: qs }, async () => 'web-answer')
ok('question timeout delegates', qOutcome === 'web-answer')
clearInterval(keepAlive)

// ---- @前缀剥离 / 巡检摘要 / 快捷操作与回复表单 ----
ok('strip @bot name prefix', stripMentionText('@NingYao（DSH） 处理遗留', [{ name: 'NingYao（DSH）' }]) === '处理遗留')
ok('strip @_user placeholder', stripMentionText('@_user_1 盘点会话', []) === '盘点会话')
ok('strip keeps newlines', stripMentionText('第一行\n第二行', []) === '第一行\n第二行')
const patrolReport = {
  generatedAt: '2026-12-26T05:00:00.000Z',
  workspaces: [{ workspace: '--ws-a--', sessions: [
    { sessionId: 'x1', workspace: '/home/u/dsh-space-a', title: '任务A', state: 'stalled', ageMin: 200 },
    { sessionId: 'x2', workspace: '/home/u/dsh-space-a', title: '任务B', state: 'running', ageMin: 1 },
  ]}],
  notable: [{ sessionId: 'x2', title: '任务B', notable: ['state:idle->running'] }],
}
const ps = renderPatrolSummary(patrolReport)
ok('patrol summary renders', ps.includes('dsh-space-a') && ps.includes('任务A') && ps.includes('running 1') && ps.includes('stalled 1'))
const tcard = patrolTreeCard({ subtitle: 's', body: '**📁 ws-a**（2 个会话）\n  └─ 🔄 A · #abc123' })
ok('patrol tree card text+notation', tcard.header.template === 'green' && tcard.body.elements[0].text_size === 'notation' && tcard.body.elements[0].content.includes('ws-a') && !tcard.body.elements.some((e) => e.tag === 'button'))
const rgc = replyGuideCard()
ok('reply guide card no list', rgc.body.elements.every((e) => e.tag === 'markdown') && rgc.body.elements[0].content.includes('#会话码'))
const longCc = completionCard({ title: 'T', workspace: 'w', code: 'a1b2c3', body: 'x'.repeat(400) })
const panel = longCc.body.elements.find((e) => e.tag === 'collapsible_panel')
ok('long body collapsible notation', !!panel && panel.expanded === false && panel.elements[0].text_size === 'notation')
const shortCc = completionCard({ title: 'T', workspace: 'w', code: 'a1b2c3', body: '短内容' })
ok('short body no panel', !shortCc.body.elements.some((e) => e.tag === 'collapsible_panel'))
const hdCard = completionCard({ title: 'T', workspace: 'w', code: 'a1b2c3', body: '# 大标题\n正文一行\n```bash\n# 注释保留\n```' })
ok('headings demoted, code fences kept', hdCard.body.elements[0].content.includes('**大标题**') && hdCard.body.elements[0].content.includes('# 注释保留') && !hdCard.body.elements[0].content.includes('\n# 大标题'))

// ---- 快捷操作与回复模式 ----
const sentQ = sentCmd.length
await monitorCmd.onCardAction({ action_tag: 'button', action_value: JSON.stringify({ qa: 'reply-form' }) })
ok('reply-form button sends guide card', sentCmd.length === sentQ + 1 && sentCmd[sentCmd.length - 1].card && sentCmd[sentCmd.length - 1].card.header.title.content.includes('回复会话'))
const sentSC = sentCmd.length
await monitorCmd.onCardAction({ action_tag: 'button', action_value: JSON.stringify({ qa: 'session-code', code: 'abc123', title: '任务A' }), chat_id: 'oc_master' })
ok('session-code button replies copyable code', sentCmd.length === sentSC + 1 && sentCmd[sentCmd.length - 1].text.includes('#abc123') && sentCmd[sentCmd.length - 1].text.includes('复制'))
await monitorCmd.onCardAction({ action_tag: 'button', action_value: JSON.stringify({ qa: 'reply-input', sid: 's1', title: '火星移植' }) })
ok('reply-input enters reply mode', sentCmd[sentCmd.length - 1].text.includes('已进入回复模式') && monitorCmd.replyTarget && monitorCmd.replyTarget.sid === 's1')
const inboundPlain = (messageId, text) => monitorCmd.onInbound({ header: { event_type: 'im.message.receive_v1' }, event: { message: { message_id: messageId, chat_id: 'oc_master', message_type: 'text', content: JSON.stringify({ text }) }, sender: { sender_type: 'user', sender_id: { open_id: 'ou_1' } } } })
const promptsRM = fakePrompts.length
await inboundPlain('rm-1', '跑一下第 3 轮')
ok('reply mode routes bare text', fakePrompts.length === promptsRM + 1 && fakePrompts[fakePrompts.length - 1].sessionId === 's1' && fakePrompts[fakePrompts.length - 1].content[0].text === '跑一下第 3 轮')
ok('reply mode confirm sent', sentCmd[sentCmd.length - 1].text.includes('↪️'))
await inboundPlain('rm-2', '取消')
ok('reply mode cancel exits', monitorCmd.replyTarget === null && sentCmd[sentCmd.length - 1].text.includes('已退出'))
monitorCmd.enterReplyMode('s2', 'Torch移植')
monitorCmd.replyTarget.expiresAt = Date.now() - 1
ok('expired reply target cleared', monitorCmd.activeReplyTarget() === null && monitorCmd.replyTarget === null)

// ---- 自动续跑 ----
const acSession = { id: 's9', header: { cwd: '/home/u/dsh-space-x' } }
const pBefore = fakePrompts.length
monitorCmd.onSessionEvent(acSession, { type: 'turn/end', data: { reason: { kind: 'max-tokens' } } })
await new Promise((r) => setTimeout(r, 40))
ok('max-tokens auto-continues', fakePrompts.length === pBefore + 1 && fakePrompts[fakePrompts.length - 1].sessionId === 's9' && fakePrompts[fakePrompts.length - 1].content[0].text === '继续')
monitorCmd.onSessionEvent(acSession, { type: 'assistant/message', data: { message: { role: 'assistant', content: [{ type: 'text', text: '是否继续执行删除操作？' }] } } })
monitorCmd.onSessionEvent(acSession, { type: 'turn/end', data: { reason: { kind: 'completed' } } })
await new Promise((r) => setTimeout(r, 40))
ok('danger text suppressed', fakePrompts.length === pBefore + 1)
monitorCmd.onSessionEvent(acSession, { type: 'turn/end', data: { reason: { kind: 'max-tokens' } } })
await new Promise((r) => setTimeout(r, 10))
ok('auto-continue rate limited', fakePrompts.length === pBefore + 1)

// ---- 模型命令 ----
const sentM = sentCmd.length
await inboundPlain('model-1', '模型')
ok('model command shows current', sentCmd.length === sentM + 1 && sentCmd[sentCmd.length - 1].text.includes('当前助手模型'))
await inboundPlain('model-2', '模型切换 qwen4-9|/models/Test-9')
await new Promise((r) => setTimeout(r, 30))
ok('model switch persists and confirms', sentCmd[sentCmd.length - 1].text.includes('模型已切换') && JSON.parse(readFileSync(join(dir, 'config.json'), 'utf8')).assistantModel === '/models/Test-9')

// ---- P2P 私聊 ----
const realAssistant = monitorCmd.assistant
const p2pPrompts = []
monitorCmd.assistant = { sessionId: 'as1', ensure: async () => 'as1', prompt: async (t) => { p2pPrompts.push(t) } }
await monitorCmd.onInbound({ header: { event_type: 'im.message.receive_v1' }, event: { message: { message_id: 'p2p-1', chat_id: 'oc_p2p', message_type: 'text', content: JSON.stringify({ text: '你在吗' }) }, sender: { sender_type: 'user', sender_id: { open_id: 'ou_1' } } } })
await new Promise((r) => setTimeout(r, 20))
ok('p2p whitelisted dm reaches assistant', p2pPrompts.length === 1 && p2pPrompts[0] === '你在吗' && monitorCmd.assistantSourceChat === 'oc_p2p')
await monitorCmd.onInbound({ header: { event_type: 'im.message.receive_v1' }, event: { message: { message_id: 'p2p-2', chat_id: 'oc_p2p2', message_type: 'text', content: JSON.stringify({ text: '在干嘛' }) }, sender: { sender_type: 'user', sender_id: { open_id: 'ou_stranger' } } } })
ok('p2p non-whitelisted rejected', p2pPrompts.length === 1)
monitorCmd.assistant = realAssistant

// ---- patrol.js 活跃过滤（真实脚本 + fixture）----
{
  const fx = mkdtempSync(join(tmpdir(), 'fa-patrol-'))
  const mkSession = (id) => {
    const d = join(fx, 'sessions', '--fx--', id)
    mkdirSync(d, { recursive: true })
    const lines = [
      JSON.stringify({ type: 'session', cwd: '/fx/ws' }),
      JSON.stringify({ type: 'session/title', data: { title: '任务' + id } }),
      JSON.stringify({ type: 'turn/end', time: new Date().toISOString(), data: {} }),
    ]
    writeFileSync(join(d, 'session.v4.jsonl.zstd'), zstdCompressSync(Buffer.from(lines.join('\n') + '\n')))
    writeFileSync(join(d, 'session.lock'), '')
  }
  mkSession('s-live')
  mkSession('s-dead')
  mkdirSync(join(fx, 'storages'), { recursive: true })
  writeFileSync(join(fx, 'storages', 'workspace.json'), JSON.stringify({ global: { archivedSessionIds: [] }, tables: { workspaces: { w1: { sessionIds: ['s-live'] } } } }))
  const res = spawnSync(process.execPath, [join(import.meta.dirname, '..', 'scripts', 'patrol.cjs')], { env: { ...process.env, DSH_HOME: fx }, encoding: 'utf8' })
  let rep = null
  try { rep = res.status === 0 ? JSON.parse(res.stdout) : null } catch { rep = null }
  ok('patrol active filter', !!rep && rep.activeFiltered === true && rep.workspaces.length === 1 && rep.workspaces[0].sessions.length === 1 && rep.workspaces[0].sessions[0].sessionId === 's-live' && rep.summary.historical === 1, res.status === 0 ? '' : String(res.stderr || '').slice(0, 120))
}

// ---- 助手本地记忆（独立临时目录：前面 monitor 实例的助手回复也会写记忆）----
{
  const dir2 = mkdtempSync(join(tmpdir(), 'fa-mem-'))
  const m2 = new Monitor({ ctx: fakeCtx, getConfig: () => stubCfg, dataDir: dir2, logger: { info() {}, warn() {}, error() {} } })
  m2.appendMemory({ t: 'x', user: 'u1', assistant: 'a1' })
  m2.appendMemory({ t: 'x', user: 'u2', assistant: 'a2' })
  ok('memory append', readFileSync(join(dir2, 'memory.jsonl'), 'utf8').trim().split('\n').length === 2)
}

const pc = patrolCard({ subtitle: '活跃会话 · 2026', body: '● dsh-space-mars：running 1 / stalled 2' })
ok('patrol card shape', pc.header.template === 'green' && pc.body.elements[0].content.includes('running 1'))

// ---- 状态采集（dsh_status 菜单 / 「状态」命令）----
const sentS = sentCmd.length
await monitorCmd.runStatus()
const statusMsg = sentCmd[sentCmd.length - 1]
ok('status card sent', sentCmd.length === sentS + 1 && statusMsg.card && statusMsg.card.header.title.content.includes('真机状态'))
ok('status card body sections', statusMsg.card.body.elements[0].content.includes('DSH 状态') && statusMsg.card.body.elements[0].content.includes('存活会话') && statusMsg.card.body.elements[0].content.includes('真机状态'))
await inboundPlain('status-cmd', '状态')
ok('status command works', sentCmd[sentCmd.length - 1].card && sentCmd[sentCmd.length - 1].card.header.title.content.includes('真机状态'))

// ---- 菜单事件：操作者私聊送达 ----
const sentTo = []
monitorCmd.sendToUser = async (uid, msg) => { sentTo.push([String(uid), msg]); return { ok: true } }
await monitorCmd.onMenuEvent({ event: { event_key: 'dsh_status', operator_open_id: 'ou_1' } })
await new Promise((r) => setTimeout(r, 80))
ok('menu status DMs operator', sentTo.length === 1 && sentTo[0][0] === 'ou_1' && sentTo[0][1].card && sentTo[0][1].card.header.title.content.includes('真机状态'))
await monitorCmd.onMenuEvent({ event: { event_key: 'dsh_patrol', operator_open_id: 'ou_1' } })
await new Promise((r) => setTimeout(r, 80))
ok('menu patrol DMs operator', sentTo.length === 2 && sentTo[1][0] === 'ou_1' && sentTo[1][1].text.includes('盘点'))
await monitorCmd.onMenuEvent({ event: { event_key: 'dsh_status', operator_open_id: 'ou_stranger' } })
await new Promise((r) => setTimeout(r, 30))
ok('menu non-whitelisted falls back to master', sentTo.length === 2 && sentCmd[sentCmd.length - 1].card.header.title.content.includes('真机状态'))

// ---- 助手回复标题降级（markdown 消息与卡片同规范）----
monitorCmd.assistant.sessionId = 's-asst'
monitorCmd.onSessionEvent({ id: 's-asst', header: { cwd: '/home/u/ws' } }, { type: 'assistant/message', data: { message: { role: 'assistant', content: [{ type: 'text', text: '# 大标题\n## 小标题\n正文' }] } } })
monitorCmd.onSessionEvent({ id: 's-asst', header: { cwd: '/home/u/ws' } }, { type: 'turn/end', data: { reason: { kind: 'completed' } } })
const asstSent = sentCmd[sentCmd.length - 1]
ok('assistant reply headings demoted', asstSent.markdown.includes('**大标题**') && asstSent.markdown.includes('**小标题**') && !asstSent.markdown.includes('# 大标题'))

console.log(`\n${pass} passed, ${fail} failed`)
process.exit(fail === 0 ? 0 : 1)
