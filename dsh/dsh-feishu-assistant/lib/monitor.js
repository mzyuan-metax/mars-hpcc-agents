/**
 * 实时监督 + 审批/问题交互卡片 + 飞书入站路由。
 *
 * Host 事件源（装上即生效，不依赖飞书通道）：
 *   - session/event        会话完成/出错 → 主控群通知（附最终内容）
 *   - approval/request     审批瀑布拦截 → 审批卡片（允许/拒绝按钮），与 Web 审批 race
 *   - user-questions/request 提问瀑布拦截 → 选项卡片，与 Web 回答 race
 * 飞书通道（与 dsh-lark-bridge 自动协调，bridge 消费时让行）：
 *   - im.message.receive_v1 入站消息 → 助手会话（自然语言盘点/对话）
 *   - card.action.trigger   卡片按钮回调 → 应答审批/问题
 */
import { join } from 'node:path'
import { homedir, loadavg, totalmem, freemem, uptime, cpus } from 'node:os'
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { now, newId, truncate, redactText, shortId, basename, sleep, diagLog } from './util.js'
import {
  normalizeInboundEvent,
  evaluateInboundAccess,
  approvalDecisionFromText,
  answerFromText,
  answerFromButton,
  stripMentionText,
} from './inbound.js'
import { resolveCliPath, sendChat, runLarkCommand, EventConsumer, parseLarkJson } from './lark.js'
import { approvalCard, questionCard, testCard, completionCard, patrolTreeCard, replyGuideCard, statusCard, demoteHeadings } from './cards.js'
import { isListCommand, parseCodeCommand, listLiveSessions, findByCode, renderSessionList, promptSession, sessionCode } from './commands.js'
import { Assistant, loadState, saveState } from './assistant.js'

const HANDLED_IDS_CAP = 500

function textOfMessage(message) {
  const content = message?.content
  if (typeof content === 'string') return content
  if (Array.isArray(content)) {
    return content
      .filter((b) => b && b.type === 'text' && typeof b.text === 'string')
      .map((b) => b.text)
      .join('\n')
  }
  return ''
}

function pickReason(req) {
  const dr = req?.displayReason
  if (dr && typeof dr === 'object') return dr.zh ?? dr.en ?? ''
  if (typeof dr === 'string') return dr
  if (typeof req?.reason === 'string') return req.reason
  return ''
}

function stateEmoji(state) {
  return state === 'running' ? '🔄' : state === 'stalled' ? '⚠️' : state === 'idle' ? '💤' : '❓'
}

export class Monitor {
  constructor({ ctx, getConfig, dataDir, logger }) {
    this.ctx = ctx
    this.baseGetConfig = getConfig
    /** bootstrap/模型切换的覆盖项：立即生效，无需等重载 */
    this.overrideCfg = null
    this.getConfig = () => ({ ...this.baseGetConfig(), ...(this.overrideCfg || {}) })
    this.dataDir = dataDir
    this.logger = logger ?? console
    this.disposed = false
    /** requestId -> pending entry（审批/问题） */
    this.pending = new Map()
    /** 入站消息去重（FIFO 上限） */
    this.handledIds = new Set()
    /** sessionId -> {title,lastText,lastUserText,cwd,origin,lastNotifiedAt,lastNotifiedKind} */
    this.sessionMeta = new Map()
    this.consumers = []
    this.timer = undefined
    this.bridgeNotice = false
    this.channelNotified = false
    this.cli = { path: '', source: 'none' }
    this.appId = ''
    /** sessionId -> 自动续跑时间戳数组（每小时频控） */
    this.autoContinues = new Map()
    /** 助手回复应发回的来源聊天（主控群=null 默认；私聊=私聊 chat_id） */
    this.assistantSourceChat = null
    this.state = loadState(dataDir)
    /** reply_to 消息id → {kind, sessionId?, requestId?, title?}：回复某条消息 = 对该会话说话 */
    this.replyMap = new Map(Object.entries(this.state.replyMap || {}))
    /** 回复模式目标（持久化；10 分钟自动过期） */
    this.replyTarget = this.state.replyTarget && this.state.replyTarget.expiresAt > now() ? this.state.replyTarget : null
    this.assistant = new Assistant({
      ctx,
      getConfig,
      state: this.state,
      saveState: (s) => saveState(dataDir, s),
      logger: this.logger,
      dataDir,
    })
    diagLog(dataDir, { ev: 'construct', assistantSessionId: this.state.assistantSessionId ?? null, seeded: this.state.seeded === true })
  }

  log(level, msg) {
    try { this.logger?.[level]?.(`[feishu-assistant] ${redactText(msg)}`) } catch { /* ignore */ }
  }

  get masterChatId() {
    return this.getConfig().masterChatId || ''
  }

  isExcluded(cwd) {
    if (!cwd) return false
    return this.getConfig().watchExcludePaths.some((p) => p && String(cwd).startsWith(p))
  }

  /** 会话标题：事件追踪 > sessionTitle 同步投影 > #码 兜底。 */
  sessionTitleOf(meta, id, session) {
    let title = meta?.title || ''
    if (!title && session) {
      // sessionTitle 是 log -backed 同步投影：插件启动前的老会话也能取到标题
      try { title = this.ctx.get?.('sessionTitle')?.get?.(session)?.title || '' } catch { title = '' }
    }
    return title ? String(title) : `会话 #${sessionCode(id)}`
  }

  sessionLabel(meta, id, session) {
    const cwd = meta?.cwd || session?.header?.cwd || ''
    const ws = basename(cwd) || '未知工作区'
    return `${ws} / ${truncate(this.sessionTitleOf(meta, id, session), 40)}`
  }

  /** 登记 消息id→路由 映射（回复路由用）；上限 200 条 FIFO，持久化到 state。 */
  rememberReply(messageId, meta) {
    const mid = String(messageId || '')
    if (!mid) return
    this.replyMap.set(mid, { ...meta, at: now() })
    while (this.replyMap.size > 200) {
      const oldest = this.replyMap.keys().next().value
      this.replyMap.delete(oldest)
    }
    this.state.replyMap = Object.fromEntries(this.replyMap)
    saveState(this.dataDir, this.state)
  }

  /** 活跃根会话行（agents.list），并合并 sessionMeta 里的标题/cwd 回退。 */
  liveSessionRows() {
    const rows = listLiveSessions(this.ctx)
    for (const r of rows) {
      const m = this.sessionMeta.get(r.sessionId)
      if (m) {
        if (!r.cwd && m.cwd) r.cwd = m.cwd
        if (!r.title && m.title) r.title = m.title
      }
      if (!r.title) r.title = r.sessionId.startsWith('session-') ? r.sessionId.slice(8, 16) : r.sessionId.slice(0, 8)
      r.workspace = basename(r.cwd) || r.workspace
    }
    return rows
  }

  /** 发消息（默认主控群）；永不抛出。replyMeta 非空时登记回复路由映射。 */
  async send(chatId, msg, replyMeta) {
    try {
      const cfg = this.getConfig()
      if (!cfg.enabled) return { ok: false, code: 'disabled' }
      const target = chatId || this.masterChatId
      if (!target) { this.log('warn', 'masterChatId 未配置，消息丢弃'); return { ok: false, code: 'no-chat' } }
      if (!this.cli.path) { this.log('warn', 'lark-cli 不可用，消息丢弃'); return { ok: false, code: 'no-cli' } }
      const kind = msg.card ? 'card' : msg.markdown !== undefined ? 'markdown' : 'text'
      diagLog(this.dataDir, { ev: 'send-attempt', kind, master: target === this.masterChatId })
      const res = await sendChat(this.ctx, { cliPath: this.cli.path, chatId: target, ...msg })
      if (res.ok && replyMeta) {
        // runLarkCommand 返回原始 stdout；lark-cli JSON 信封为 {ok, data:{message_id}}
        const parsed = parseLarkJson(res.stdout)
        const mid = parsed && parsed.data && parsed.data.message_id
        if (mid) this.rememberReply(mid, replyMeta)
      }
      diagLog(this.dataDir, { ev: 'send-result', ok: res.ok === true, code: res.code ?? null, stderr: res.stderr ? truncate(res.stderr, 200) : null, message: res.message ? truncate(res.message, 160) : null })
      if (!res.ok) this.log('warn', `send failed: ${res.code ?? ''} ${truncate(res.stderr ?? res.message ?? '', 160)}`)
      return res
    } catch (e) {
      diagLog(this.dataDir, { ev: 'send-throw', error: truncate(e?.message ?? e, 200) })
      this.log('warn', 'send error: ' + truncate(e?.message ?? e, 160))
      return { ok: false, code: 'send-error' }
    }
  }

  // ---------- 生命周期 ----------

  /** 安装全部监听与后台任务；返回清理函数。 */
  install() {
    const ctx = this.ctx
    this.cli = resolveCliPath({ config: this.getConfig() })
    if (!this.cli.path) {
      this.log('error', `lark-cli unavailable: ${this.cli.error ?? 'not found'}（飞书收发不可用，Host 监督仍工作）`)
    }
    diagLog(this.dataDir, { ev: 'cli', source: this.cli.source, code: this.cli.code ?? null, resolved: Boolean(this.cli.path), error: this.cli.error ? truncate(this.cli.error, 160) : null, attempts: (this.cli.attempts || []).join(' | ').slice(0, 400) })

    // Host 事件监听（cordis 在插件卸载时自动清理 ctx.on 注册）
    ctx.on('session/event', (session, event) => {
      try { this.onSessionEvent(session, event) } catch (e) { this.log('warn', 'session/event handler: ' + truncate(e?.message ?? e, 160)) }
    })
    ctx.on('approval/request', (req, next) => this.handleApproval(req, next), { global: true, prepend: true })
    ctx.on('user-questions/request', (req, next) => this.handleQuestion(req, next), { global: true, prepend: true })

    // 飞书事件通道（与 bridge 自动协调）
    this.refreshConsumers()
    this.timer = setInterval(() => { try { this.refreshConsumers() } catch { /* ignore */ } }, 60000)
    if (typeof this.timer.unref === 'function') this.timer.unref()

    // 助手大脑（异步预热）
    void this.ensureAssistant()
    // 首次运行自动配置（白名单主人/建主控群；配置齐全时为空操作）
    void this.bootstrap()

    return () => this.dispose()
  }

  dispose() {
    this.disposed = true
    if (this.timer !== undefined) { clearInterval(this.timer); this.timer = undefined }
    this.stopConsumers()
    for (const entry of [...this.pending.values()]) this.#settle(entry, undefined)
  }

  async ensureAssistant() {
    for (let attempt = 0; attempt < 5; attempt++) {
      if (this.disposed) return
      try {
        await this.assistant.ensure()
        this.log('info', `assistant session ready: ${shortId(this.assistant.sessionId)}`)
        diagLog(this.dataDir, { ev: 'assistant-ready', sessionId: shortId(this.assistant.sessionId) })
        if (this.getConfig().notifyStartup) void this.send(null, { markdown: this.startupText() })
        return
      } catch (e) {
        const waitS = 10 * 2 ** attempt
        this.log('warn', `assistant ensure failed (${truncate(e?.message ?? e, 140)}); retry in ${waitS}s`)
        diagLog(this.dataDir, { ev: 'assistant-ensure-failed', attempt, error: truncate(e?.message ?? e, 200) })
        await sleep(waitS * 1000)
      }
    }
    this.log('error', 'assistant warmup failed after 5 attempts; will retry on next inbound message')
  }

  startupText() {
    const channel = this.consumers.length > 0
      ? '事件通道已接管（本插件消费飞书消息与卡片回调）'
      : '事件通道：等待 dsh-lark-bridge 关闭 consumeBotEvents 后本插件自动接管'
    return [
      '🤖 **DSH 飞书助手已上线**',
      '',
      '- 实时监督：会话完成/出错自动通知，审批请求与提问以卡片直达',
      '- 对话盘点：直接在本群发消息，如「盘点会话」「torch 工作区什么进展」',
      '- ' + channel,
    ].join('\n')
  }

  // ---------- 飞书事件通道协调 ----------

  /** 读 bridge 的 consumeBotEvents；true=bridge 在消费；无法读取=null。 */
  bridgeIsConsuming() {
    try {
      const svc = this.ctx.get?.('config') ?? this.ctx.config
      const fn = svc?.resolveConfigByPackage
      if (typeof fn !== 'function') return null
      const synced = fn.call(svc, 'dsh-lark-bridge') ?? fn.call(svc, '@deepseek-ai/dsh-lark-bridge')
      if (!synced) return null
      const c = synced.current ?? synced.value ?? synced.config ?? synced
      const v = c?.consumeBotEvents
      return typeof v === 'boolean' ? v : null
    } catch { return null }
  }

  refreshConsumers() {
    if (this.disposed) return
    const cfg = this.getConfig()
    const want = cfg.enabled === true && cfg.consumeBotEvents === true && Boolean(this.cli.path)
    if (!want) { this.stopConsumers(); return }
    const bridge = this.bridgeIsConsuming()
    diagLog(this.dataDir, { ev: 'refresh', bridge, consumers: this.consumers.length })
    if (bridge === true) {
      if (this.consumers.length > 0) {
        this.stopConsumers()
        this.log('info', 'dsh-lark-bridge 正在消费 bot 事件；本插件让行事件通道')
      } else if (!this.bridgeNotice) {
        this.bridgeNotice = true
        this.log('info', '等待 dsh-lark-bridge 关闭 consumeBotEvents，随后本插件接管飞书事件通道')
      }
      return
    }
    this.bridgeNotice = false
    if (this.consumers.length > 0) return
    this.startConsumers()
  }

  startConsumers() {
    const mk = (eventKey) => new EventConsumer({
      subprocess: this.ctx.subprocess,
      cliPath: this.cli.path,
      eventKey,
      logger: this.logger,
      onEvent: (payload) => {
        if (eventKey === 'im.message.receive_v1') void this.onInbound(payload)
        else if (eventKey === 'card.action.trigger') this.onCardAction(payload)
        else this.onMenuEvent(payload)
      },
      onReady: () => {
        this.log('info', `event channel ready: ${eventKey}`)
        this.onChannelReady(eventKey)
      },
      onStatus: (state, detail) => {
        if (state === 'failed' || state === 'exited') this.log('warn', `event channel ${eventKey} ${state}: ${detail}`)
      },
    })
    this.consumers = [mk('im.message.receive_v1'), mk('card.action.trigger'), mk('application.bot.menu_v6')]
    for (const c of this.consumers) c.start()
    diagLog(this.dataDir, { ev: 'consumers-started', keys: ['im.message.receive_v1', 'card.action.trigger', 'application.bot.menu_v6'] })
    // 测试卡片兜底：不依赖事件流 ready 标记，通道启动 25 秒后发一次（仅未测过时）。
    if (this.getConfig().debugTestCard === true && this.state.tested !== true && this.testCardSent !== true) {
      this.testCardSent = true
      const t = setTimeout(() => {
        if (this.disposed || this.state.tested === true) return
        diagLog(this.dataDir, { ev: 'test-card-sent' })
        void this.send(null, { card: testCard() })
      }, 25000)
      if (typeof t.unref === 'function') t.unref()
    }
  }

  stopConsumers() {
    if (this.consumers.length > 0) diagLog(this.dataDir, { ev: 'consumers-stopped', n: this.consumers.length })
    for (const c of this.consumers) { try { c.stop() } catch { /* ignore */ } }
    this.consumers = []
  }

  onChannelReady(eventKey) {
    diagLog(this.dataDir, { ev: 'channel-ready', key: eventKey })
    if (eventKey !== 'im.message.receive_v1') return
    if (!this.channelNotified) {
      this.channelNotified = true
      void this.send(null, { markdown: '✅ **事件通道已接管**：飞书消息与卡片回调现在由 DSH 飞书助手消费，可以在本群直接对话了。' })
    }
  }

  // ---------- 会话实时监督 ----------

  onSessionEvent(session, event) {
    if (this.disposed || !session || !event) return
    const id = String(session.id ?? '')
    if (!id) return
    let meta = this.sessionMeta.get(id)
    if (!meta) {
      meta = { title: null, lastText: null, lastUserText: null, cwd: null, origin: null, lastNotifiedAt: 0, lastNotifiedKind: null }
      this.sessionMeta.set(id, meta)
    }
    const header = session.header ?? {}
    if (header.cwd) meta.cwd = String(header.cwd)
    if (header.origin) meta.origin = String(header.origin)

    const type = event.type
    const data = event.data ?? {}
    if (type === 'session/title') {
      const t = (data && (data.title || data.text)) || (typeof data === 'string' ? data : null)
      if (t) meta.title = String(t)
    } else if (type === 'assistant/message') {
      const text = textOfMessage(data.message)
      if (text && text.trim()) meta.lastText = text
    } else if (type === 'user/message') {
      // 追踪用户真实指令（助手本地记忆用）；跳过系统注入与 system-reminder
      const src = data.source || data.message?.source
      if (!(src && src.kind === 'time-context')) {
        const t = textOfMessage(data.message) || textOfMessage(data)
        if (t && t.trim() && !t.trim().startsWith('<system-reminder>')) meta.lastUserText = t.trim().slice(0, 500)
      }
    } else if (type === 'turn/end') {
      this.onTurnEnd(id, session, meta, data.reason)
    }
  }

  onTurnEnd(id, session, meta, reason) {
    const cfg = this.getConfig()
    const kind = reason?.kind ?? 'completed'

    // 助手会话：turn 结束 = 对飞书的回复；失败回合必须上报（2026-12-26 实测：静默失败不可接受）
    if (id === this.assistant.sessionId) {
      if (this.assistant.suppressNext) { this.assistant.suppressNext = false; return }
      if (kind !== 'completed') {
        const msg = reason?.error?.message ?? kind
        void this.send(null, { markdown: `🔴【助手故障】${truncate(String(msg), 400)}` })
        meta.lastText = null
        return
      }
      const text = demoteHeadings(meta.lastText)
      if (text && text.trim()) {
        void this.send(this.assistantSourceChat || null, { markdown: truncate(text, 4000) })
        this.appendMemory({ t: new Date().toISOString(), user: meta.lastUserText || null, assistant: truncate(text, 2000) })
      }
      meta.lastText = null
      return
    }

    if (meta.origin === 'subagent') return
    if (this.isExcluded(meta.cwd)) return
    // 自动续跑（截断续写/下一轮确认）：频控 + 敏感词护栏，独立于通知分支
    if (this.getConfig().autoContinue !== false) this.maybeAutoContinue(id, session, meta, kind, reason)

    const noticeTitle = this.sessionTitleOf(meta, id, session)
    const noticeWs = basename(meta.cwd || session?.header?.cwd) || '未知工作区'
    const noticeCode = sessionCode(id)
    const noticeMeta = { kind: 'notice', sessionId: id, title: noticeTitle }

    if (kind === 'completed') {
      if (cfg.notifyCompletion !== true) return
      if (meta.lastNotifiedKind === 'completed' && now() - meta.lastNotifiedAt < cfg.completionCooldownMs) return
      const body = meta.lastText && meta.lastText.trim()
        ? truncate(meta.lastText, cfg.finalAnswerMaxChars)
        : '（本轮无文本输出）'
      void this.send(null, { card: completionCard({ title: noticeTitle, workspace: noticeWs, code: noticeCode, body }) }, noticeMeta)
      meta.lastNotifiedAt = now()
      meta.lastNotifiedKind = 'completed'
    } else if (kind === 'error') {
      if (cfg.notifyErrors !== true) return
      const msg = reason?.error?.message ?? '未知错误'
      void this.send(null, { card: completionCard({ title: noticeTitle, workspace: noticeWs, code: noticeCode, body: truncate(msg, 500), isError: true }) }, noticeMeta)
      meta.lastNotifiedAt = now()
      meta.lastNotifiedKind = 'error'
    } else if (kind === 'aborted') {
      const cause = reason?.reason?.kind
      if (cause === 'user' || cause === 'parent') return // 用户/父上下文主动中止，不打扰
      if (cfg.notifyErrors !== true) return
      void this.send(null, { card: completionCard({ title: noticeTitle, workspace: noticeWs, code: noticeCode, body: `已中止（${cause ?? 'aborted'}）`, isError: true }) }, noticeMeta)
      meta.lastNotifiedAt = now()
      meta.lastNotifiedKind = 'aborted'
    } else if (kind === 'blocked' || kind === 'interrupted' || kind === 'max-tokens') {
      if (cfg.notifyErrors !== true) return
      void this.send(null, { card: completionCard({ title: noticeTitle, workspace: noticeWs, code: noticeCode, body: `已停止（${kind}）`, isError: true }) }, noticeMeta)
      meta.lastNotifiedAt = now()
      meta.lastNotifiedKind = kind
    }
  }

  // ---------- 审批 / 提问瀑布 ----------

  #createPending(kind, req, session) {
    const requestId = newId()
    let resolve
    const promise = new Promise((r) => { resolve = r })
    const entry = {
      requestId,
      kind,
      req,
      sessionId: String(session?.id ?? ''),
      label: this.sessionLabel({ cwd: session?.header?.cwd }, String(session?.id ?? ''), session),
      createdAt: now(),
      resolve,
      settled: false,
      timer: undefined,
      promise,
      questions: kind === 'question' ? (Array.isArray(req?.questions) ? req.questions : []) : undefined,
    }
    this.pending.set(requestId, entry)
    return entry
  }

  /** 等待卡片应答；超时返回 undefined（并结算 pending，卡片随之失效）。 */
  #awaitPending(entry, timeoutMs) {
    return new Promise((resolve) => {
      const timer = setTimeout(() => {
        if (!entry.settled) this.#settle(entry, undefined)
        resolve(undefined)
      }, timeoutMs)
      if (typeof timer.unref === 'function') timer.unref()
      entry.promise.then((outcome) => {
        clearTimeout(timer)
        resolve(outcome)
      })
    })
  }

  #settle(entry, outcome) {
    if (!entry || entry.settled) return
    entry.settled = true
    try { entry.timer?.() } catch { /* ignore */ }
    this.pending.delete(entry.requestId)
    entry.resolve(outcome)
  }

  async handleApproval(req, next) {
    const cfg = this.getConfig()
    if (this.disposed || cfg.enabled !== true || cfg.notifyApprovals !== true) return next()
    if (cfg.allowedSenderIds.length === 0 || this.masterChatId === '') return next()
    const session = req?.agent?.session
    if (!session || session.header?.origin === 'subagent') return next()
    const cwd = String(session.header?.cwd ?? '')
    if (this.isExcluded(cwd)) return next()

    const firstMs = Math.max(1000, Number(cfg.feishuFirstMs) || 60000)
    const entry = this.#createPending('approval', req, session)
    const reason = pickReason(req)
    const res = await this.send(null, {
      card: approvalCard({
        requestId: entry.requestId,
        title: this.sessionTitleOf(null, entry.sessionId, session),
        workspace: basename(cwd) || '未知工作区',
        toolName: String(req?.toolName ?? 'unknown'),
        reason,
        timeoutSeconds: Math.round(firstMs / 1000),
      }),
    }, { kind: 'approval', requestId: entry.requestId, sessionId: entry.sessionId })
    if (!res.ok) {
      this.#settle(entry, undefined)
      return next()
    }
    // 飞书优先窗口：期间不调 next()——Web 不弹审批框。
    // 旧 race 模式会让客户端 PendingApproval 悬挂成孤儿弹窗（2026-12-26 实测）；
    // 窗口内点按 → 直接 claim（链路止于本监听器，客户端节点根本不执行）；
    // 窗口过期 → 才委托 next()（Web 弹窗出现），卡片作废并通知。
    const outcome = await this.#awaitPending(entry, firstMs)
    if (outcome !== undefined) return outcome
    void this.send(null, { text: `⏳ 审批卡片 ${Math.round(firstMs / 1000)} 秒内未处理，已转 DSH Web 审批框处理；此卡片作废。` })
    return next()
  }

  async handleQuestion(req, next) {
    const cfg = this.getConfig()
    if (this.disposed || cfg.enabled !== true || cfg.notifyQuestions !== true) return next()
    if (cfg.allowedSenderIds.length === 0 || this.masterChatId === '') return next()
    const session = req?.agent?.session
    if (!session || session.header?.origin === 'subagent') return next()
    const cwd = String(session.header?.cwd ?? '')
    if (this.isExcluded(cwd)) return next()

    const firstMs = Math.max(1000, Number(cfg.feishuFirstMs) || 60000)
    const entry = this.#createPending('question', req, session)
    const questions = entry.questions ?? []
    const res = await this.send(null, {
      card: questionCard({
        requestId: entry.requestId,
        title: this.sessionTitleOf(null, entry.sessionId, session),
        workspace: basename(cwd) || '未知工作区',
        questions,
        timeoutSeconds: Math.round(firstMs / 1000),
      }),
    }, { kind: 'question', requestId: entry.requestId, sessionId: entry.sessionId })
    if (!res.ok) {
      this.#settle(entry, undefined)
      return next()
    }
    // 与审批同款：飞书优先窗口，过期才委托 Web（避免孤儿提问弹窗）
    const answer = await this.#awaitPending(entry, firstMs)
    if (answer !== undefined) return answer
    void this.send(null, { text: `⏳ 提问卡片 ${Math.round(firstMs / 1000)} 秒内未回答，已转 DSH Web 提问框处理；此卡片作废。` })
    return next()
  }

  // ---------- 飞书卡片回调 ----------

  onCardAction(payload) {
    try {
      if (this.disposed || !payload || typeof payload !== 'object') return
      const source = payload.event && typeof payload.event === 'object' ? payload.event : payload
      const actionTag = source.action_tag ?? source.actionTag
      if (actionTag !== undefined && actionTag !== 'button') return
      const value = parseLarkJson(source.action_value ?? '{}') ?? {}
      diagLog(this.dataDir, { ev: 'card-action', test: value.test === true, hasRid: typeof value.rid === 'string', c: typeof value.c === 'string' ? value.c : null })

      // 测试卡片
      if (value.test === true) {
        this.state.tested = true
        saveState(this.dataDir, this.state)
        void this.send(null, { text: '✅ 卡片发送 + 回调链路正常（测试卡片）。' })
        return
      }

      // 快捷操作：盘点会话 / 回复会话指引 / 会话码复制 / 通知卡「回复」按钮（历史卡片兼容）
      if (value.qa === 'patrol') { void this.runPatrol(); return }
      if (value.qa === 'reply-form') { this.sendReplyGuide(); return }
      if (value.qa === 'session-code') {
        const code = String(value.code || '')
        void this.send(String(source.chat_id || '') || null, { text: `会话码：#${code}\n「${String(value.title || '会话')}」\n\n长按/选中消息即可复制；发送 #${code} 进入该会话的回复模式。` })
        return
      }
      if (value.qa === 'reply-input') {
        this.enterReplyMode(String(value.sid || ''), String(value.title || '会话'))
        return
      }

      const rid = typeof value.rid === 'string' ? value.rid : ''
      const entry = this.pending.get(rid)
      if (!entry) {
        this.log('info', 'card action for unknown/expired request: ' + truncate(JSON.stringify(value), 80))
        return
      }
      if (entry.kind === 'approval') {
        const outcome = value.c === 'allow' ? 'allowed-once' : value.c === 'deny' ? 'rejected' : undefined
        if (outcome === undefined) return
        this.#settle(entry, outcome)
        const tool = truncate(entry.req?.toolName ?? '', 60)
        void this.send(null, {
          text: outcome === 'allowed-once' ? `✅ 已允许（本次）：${entry.label} · ${tool}` : `🚫 已拒绝：${entry.label} · ${tool}`,
        })
      } else if (entry.kind === 'question' && value.c === 'opt') {
        const answer = answerFromButton(entry.questions, Number(value.i))
        if (answer) {
          this.#settle(entry, answer)
          void this.send(null, { text: `✅ 已回答提问：${entry.label}` })
        }
      }
    } catch (e) {
      this.log('warn', 'card action: ' + truncate(e?.message ?? e, 160))
    }
  }

  // ---------- 快捷操作：盘点 / 回复模式 / 自动续跑 / 记忆 / 菜单 / 模型 / bootstrap ----------

  /** 运行巡检脚本、渲染摘要并按 dest 投递（菜单=操作者私聊；默认=主控群）。 */
  async runPatrol(dest = null) {
    try {
      const cfg = this.getConfig()
      // 解析顺序：工作区 supervisor/patrol.js 优先，插件自带 scripts/patrol.js 兜底（仓库自包含）
      const external = join(cfg.assistantCwd || homedir(), 'supervisor', 'patrol.js')
      const bundled = join(import.meta.dirname, '..', 'scripts', 'patrol.cjs')
      const patrolPath = existsSync(external) ? external : bundled
      diagLog(this.dataDir, { ev: 'patrol-run', path: patrolPath })
      const sp = this.ctx.subprocess
      if (!sp || typeof sp.spawn !== 'function') throw new Error('subprocess unavailable')
      const handle = sp.spawn({
        argv: [process.execPath, patrolPath],
        cwd: homedir(),
        stdio: { stdin: 'ignore', stdout: { maxBytes: 8 * 1024 * 1024 }, stderr: { maxBytes: 64 * 1024 } },
        graceMs: 2000,
        signal: AbortSignal.timeout(30000),
      })
      const outcome = await handle.done
      const stdout = handle.collected?.stdout?.readFrom(0)?.text ?? ''
      try { handle.terminate() } catch { /* ignore */ }
      if (outcome.exitCode !== 0) {
        const errText = handle.collected?.stderr?.readFrom(0)?.text ?? ''
        throw new Error(`patrol exit ${outcome.exitCode}: ${truncate(errText, 200)}`)
      }
      const report = JSON.parse(stdout)
      // 只保留宿主中存活的会话（agents.list）：归档/历史会话不进盘点
      try {
        const agentsSvc = this.ctx.get?.('agents') ?? this.ctx.agents
        const live = typeof agentsSvc?.list === 'function' ? agentsSvc.list() : []
        const liveIds = new Set(live.map((a) => String(a?.id ?? '')))
        for (const w of report.workspaces || []) {
          w.sessions = (w.sessions || []).filter((s) => liveIds.has(String(s.sessionId ?? '')))
        }
        report.workspaces = (report.workspaces || []).filter((w) => (w.sessions || []).length > 0)
        report.activeOnly = true
      } catch { /* 过滤失败则保留全量 */ }
      // 纯文本树：工作区分组 + 状态图标 + 标题 · #码（卡片小字号渲染，无按钮直列信息）
      const lines = []
      for (const w of report.workspaces || []) {
        const sess = w.sessions || []
        const ws = basename(sess[0]?.workspace || '') || String(w.workspace || '?')
        lines.push(`**📁 ${ws}**（${sess.length} 个会话）`)
        const show = sess.slice(0, 12)
        show.forEach((s, i) => {
          const glyph = sess.length <= 12 && i === show.length - 1 ? '└─' : '├─'
          lines.push(`  ${glyph} ${stateEmoji(s.state)} ${truncate(s.title || '未命名', 26)} · #${sessionCode(s.sessionId)}`)
        })
        if (sess.length > 12) lines.push(`  …等共 ${sess.length} 个，发送 list 查看全部`)
      }
      if (lines.length === 0) lines.push('当前没有活跃会话。')
      lines.push('')
      lines.push('发「#会话码」进入该会话的回复模式；回复任意通知卡片可直接对它说话。')
      let timeStr = ''
      try { timeStr = new Date(report.generatedAt).toLocaleString('zh-CN', { hour12: false, timeZone: 'Asia/Shanghai' }) } catch { /* ignore */ }
      void this.deliverMsg(dest, { card: patrolTreeCard({ subtitle: `活跃会话 · ${timeStr}`, body: lines.join('\n') }) })
    } catch (e) {
      this.log('warn', 'patrol failed: ' + truncate(e?.message ?? e, 200))
      void this.deliverMsg(dest, { text: '⚠️ 盘点执行失败：' + truncate(e?.message ?? e, 150) })
    }
  }

  // ---------- 状态采集（dsh_status 菜单 / 「状态」命令） ----------

  /** 采集 DSH 运行态 + 真机状态，发状态卡片。 */
  async runStatus(dest = null) {
    try {
      diagLog(this.dataDir, { ev: 'status-run' })
      const dshLines = this.collectDshStatus()
      const machineLines = await this.collectMachineStatus()
      void this.deliverMsg(dest, { card: statusCard({ body: [...dshLines, '', ...machineLines].join('\n') }) })
    } catch (e) {
      this.log('warn', 'status failed: ' + truncate(e?.message ?? e, 200))
      void this.deliverMsg(dest, { text: '⚠️ 状态获取失败：' + truncate(e?.message ?? e, 150) })
    }
  }

  collectDshStatus() {
    const lines = ['**── DSH 状态 ──**']
    try {
      const agentsSvc = this.ctx.get?.('agents') ?? this.ctx.agents
      const live = typeof agentsSvc?.list === 'function' ? agentsSvc.list() : []
      lines.push(`● 存活会话：${live.length} 个`)
    } catch { lines.push('● 存活会话：读取失败') }
    lines.push(`● 待审批/提问：${this.pending.size} 个`)
    lines.push(`● 助手会话：${this.assistant.ready ? '就绪' : '未就绪'}（${this.assistant.sessionId ? shortId(this.assistant.sessionId) : '—'}）`)
    lines.push(`● 事件通道：${this.consumers.length}/3 已启动`)
    const rt = this.activeReplyTarget()
    lines.push(`● 回复路由映射：${this.replyMap.size} 条` + (rt ? `；回复模式 →「${rt.title}」` : ''))
    try {
      const p = join(this.dataDir, 'memory.jsonl')
      const n = existsSync(p) ? readFileSync(p, 'utf8').split('\n').filter(Boolean).length : 0
      lines.push(`● 本地记忆：${n} 条`)
    } catch { /* ignore */ }
    return lines
  }

  async collectMachineStatus() {
    const lines = ['**── 真机状态 ──**']
    const la = loadavg()
    lines.push(`● CPU：${cpus().length} 核 · 负载 ${la[0].toFixed(2)} / ${la[1].toFixed(2)} / ${la[2].toFixed(2)}`)
    const tot = totalmem()
    const free = freemem()
    lines.push(`● 内存：${((tot - free) / 1048576).toFixed(1)} / ${(tot / 1048576).toFixed(1)} GB（${Math.round((1 - free / tot) * 100)}%）`)
    const up = uptime()
    const dd = Math.floor(up / 86400)
    const hh = Math.floor((up % 86400) / 3600)
    lines.push(`● 运行时间：${dd > 0 ? dd + ' 天 ' : ''}${hh} 小时`)
    const disk = await this.runCapture(['df', '-h', homedir()], 5000)
    if (disk && disk.trim()) {
      const cols = disk.trim().split('\n').pop().split(/\s+/)
      if (cols.length >= 5) lines.push(`● 磁盘：已用 ${cols[2]} / ${cols[1]}（${cols[4]}）`)
      else lines.push('● 磁盘：解析失败')
    } else {
      lines.push('● 磁盘：读取失败')
    }
    let gpuText = await this.runCapture(['ht-smi'], 6000)
    let gpuName = 'ht-smi'
    if (!gpuText) { gpuText = await this.runCapture(['nvidia-smi', '-L'], 6000); gpuName = 'nvidia-smi' }
    if (gpuText && gpuText.trim()) {
      lines.push(`● GPU（${gpuName}）：\n\`\`\`\n${truncate(gpuText.trim().split('\n').slice(0, 6).join('\n'), 500)}\n\`\`\``)
    } else {
      lines.push('● GPU：未检测到（ht-smi / nvidia-smi 不可用）')
    }
    return lines
  }

  /** 跑命令收集 stdout；失败/超时返回 null（状态采集用，静默降级）。 */
  async runCapture(argv, timeoutMs) {
    try {
      const sp = this.ctx.subprocess
      if (!sp || typeof sp.spawn !== 'function') return null
      const handle = sp.spawn({
        argv,
        cwd: homedir(),
        stdio: { stdin: 'ignore', stdout: { maxBytes: 1024 * 1024 }, stderr: { maxBytes: 64 * 1024 } },
        graceMs: 1000,
        signal: AbortSignal.timeout(timeoutMs),
      })
      const outcome = await handle.done
      try { handle.terminate() } catch { /* ignore */ }
      if (outcome.exitCode !== 0) return null
      return handle.collected?.stdout?.readFrom(0)?.text ?? ''
    } catch { return null }
  }

  // ---------- 回复模式 ----------

  /** 进入回复模式：之后聊天框里的裸消息直达目标会话（「取消」退出，10 分钟自动过期）。 */
  enterReplyMode(sessionId, title) {
    const sid = String(sessionId || '')
    if (!sid) { void this.send(null, { text: '⚠️ 无法进入回复模式：目标会话缺失。' }); return }
    this.replyTarget = { sid, title: String(title || '会话'), expiresAt: now() + 10 * 60 * 1000 }
    this.state.replyTarget = this.replyTarget
    saveState(this.dataDir, this.state)
    void this.send(null, { text: `💬 已进入回复模式：目标会话「${this.replyTarget.title}」\n直接发消息即发送到该会话；发「取消」退出（10 分钟无操作自动退出）。` })
    diagLog(this.dataDir, { ev: 'reply-mode-enter', sessionId: shortId(sid) })
  }

  exitReplyMode(notify) {
    this.replyTarget = null
    delete this.state.replyTarget
    saveState(this.dataDir, this.state)
    if (notify) void this.send(null, { text: '已退出回复模式。' })
    diagLog(this.dataDir, { ev: 'reply-mode-exit' })
  }

  activeReplyTarget() {
    if (this.replyTarget && this.replyTarget.expiresAt > now()) return this.replyTarget
    if (this.replyTarget) this.exitReplyMode(false)
    return null
  }

  /** 「回复会话」：发指引卡片（不列清单；菜单触发时投递给操作者私聊）。 */
  sendReplyGuide(dest = null) {
    void this.deliverMsg(dest, { card: replyGuideCard() })
  }

  // ---------- 自动续跑 ----------

  /** max-tokens 截断 / 「是否继续、下一轮」类收尾 → 自动回复继续；敏感词护栏 + 每小时频控。 */
  maybeAutoContinue(id, session, meta, kind, reason) {
    try {
      const text = String(meta.lastText || '')
      const isMaxTokens = kind === 'max-tokens'
      const truncationHit = /token\s*上限|被截断|接着输出|发送.{0,6}继续/.test(text)
      const nextRoundHit = /是否执行下一轮|是否继续|要继续吗|等待.{0,10}确认/.test(text)
      if (!isMaxTokens && !truncationHit && !nextRoundHit) return
      // 敏感词护栏：涉及删除/发布/花销等一律不自动确认（留给人工）
      if (/删除|rm\s|force|推送|发布|生产|花销|购买|支付|清库|drop\s|truncate\s|sudo/i.test(text)) {
        this.log('info', `auto-continue suppressed（敏感词）: ${shortId(id)}`)
        return
      }
      const cfg = this.getConfig()
      const maxPerHour = Number(cfg.autoContinueMaxPerHour) > 0 ? Number(cfg.autoContinueMaxPerHour) : 6
      const t0 = now()
      const hist = (this.autoContinues.get(id) || []).filter((t) => t0 - t < 3600000)
      const last = hist.length ? hist[hist.length - 1] : 0
      if (hist.length >= maxPerHour || t0 - last < 20000) return
      const reply = nextRoundHit && !truncationHit && !isMaxTokens ? '继续下一轮' : '继续'
      hist.push(t0)
      this.autoContinues.set(id, hist)
      const label = this.sessionLabel(meta, id, session)
      void promptSession(this.ctx, id, reply).then(() => {
        void this.send(null, { text: `🔁 已自动回复「${reply}」→ ${label}` })
        diagLog(this.dataDir, { ev: 'auto-continue', sessionId: shortId(id), reply, kind })
      }).catch((e) => {
        this.log('warn', 'auto-continue failed: ' + truncate(e?.message ?? e, 150))
      })
    } catch { /* best effort */ }
  }

  // ---------- 助手本地记忆 ----------

  /** 追加一条助手对话记忆（memory.jsonl，上限 50 条）；新会话创建时由 Assistant 注入种子提示。 */
  appendMemory(entry) {
    try {
      const p = join(this.dataDir, 'memory.jsonl')
      let lines = []
      if (existsSync(p)) lines = readFileSync(p, 'utf8').split('\n').filter(Boolean)
      lines.push(JSON.stringify(entry))
      while (lines.length > 50) lines.shift()
      writeFileSync(p, lines.join('\n') + '\n')
    } catch { /* ignore */ }
  }

  // ---------- 机器人菜单（聊天框快捷方式） ----------

  onMenuEvent(payload) {
    try {
      const source = payload && payload.event && typeof payload.event === 'object' ? payload.event : payload
      const key = String(source.event_key ?? source.eventKey ?? '')
      // 菜单事件不带群上下文、只带操作者 → 白名单内操作者私聊送达，否则回退主控群
      const op = String(source.operator_open_id ?? source.operator_id ?? '')
      const allowed = Array.isArray(this.getConfig().allowedSenderIds) ? this.getConfig().allowedSenderIds : []
      const dest = op && allowed.includes(op) ? { userId: op } : null
      diagLog(this.dataDir, { ev: 'menu-event', key, operator: op ? shortId(op) : null, dm: Boolean(dest) })
      if (key === 'dsh_patrol') { void this.runPatrol(dest); return }
      if (key === 'dsh_reply') { this.sendReplyGuide(dest); return }
      if (key === 'dsh_status') { void this.runStatus(dest); return }
    } catch (e) {
      this.log('warn', 'menu event: ' + truncate(e?.message ?? e, 160))
    }
  }

  // ---------- 模型查看 / 切换 ----------

  currentModelText() {
    const cfg = this.getConfig()
    const provider = typeof cfg.assistantProvider === 'string' ? cfg.assistantProvider.trim() : ''
    const model = typeof cfg.assistantModel === 'string' ? cfg.assistantModel.trim() : ''
    let current = provider && model ? `${provider} / ${model}（配置指定）` : ''
    if (!current) {
      try {
        const sel = this.ctx.get?.('agentDefaultModel')?.currentSelection?.()
        if (sel) current = `${sel.provider ?? '?'} / ${sel.model ?? '?'}`
      } catch { /* ignore */ }
    }
    return `当前助手模型：${current || 'Host 默认（未指定）'}\n切换方法：发送「模型切换 provider|model」，如「模型切换 qwen4-3|/models/Qwen4-35B-A3B」`
  }

  async switchModel(provider, model) {
    try {
      const p = join(this.dataDir, 'config.json')
      const cur = existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : {}
      cur.assistantProvider = provider
      cur.assistantModel = model
      writeFileSync(p, JSON.stringify(cur, null, 1))
      this.overrideCfg = { ...(this.overrideCfg || {}), assistantProvider: provider, assistantModel: model }
      const sc = this.ctx.sessionController ?? this.ctx.get?.('sessionController')
      if (this.assistant.sessionId && sc && typeof sc.selectModel === 'function') {
        try { await sc.selectModel({ sessionId: this.assistant.sessionId, provider, model }) } catch { /* ignore */ }
      }
      void this.send(null, { text: `✅ 模型已切换为 ${provider} / ${model}；当前助手会话已同步切换，新会话同样生效。` })
    } catch (e) {
      void this.send(null, { text: '⚠️ 模型切换失败：' + truncate(e?.message ?? e, 150) })
    }
  }

  // ---------- 私聊发送 ----------

  async sendToUser(userId, msg) {
    try {
      if (!this.cli.path) return { ok: false, code: 'no-cli' }
      return await sendChat(this.ctx, { cliPath: this.cli.path, userId: String(userId), ...msg })
    } catch (e) {
      return { ok: false, code: 'send-error', message: String(e?.message ?? e) }
    }
  }

  /** 带操作者上下文的事件投递：优先私聊操作者，无操作者/不在白名单回退主控群。 */
  deliverMsg(dest, msg) {
    if (dest && dest.userId) return this.sendToUser(dest.userId, msg)
    return this.send(null, msg)
  }

  // ---------- 首次运行自动配置 ----------

  /** 配置缺失时自动补齐：白名单主人（lark-cli 登录身份）+ 主控群（自动建群并拉入本应用机器人）。 */
  async bootstrap() {
    try {
      if (this.state.bootstrapped === true) return
      if (!this.cli.path) { this.state.bootstrapped = true; saveState(this.dataDir, this.state); return }
      const cfg = this.getConfig()
      const overrides = {}
      if (cfg.allowedSenderIds.length === 0) {
        const res = await runLarkCommand({ subprocess: this.ctx.subprocess, cliPath: this.cli.path, args: ['auth', 'status'], timeoutMs: 20000 })
        if (res.ok) {
          const auth = parseLarkJson(res.stdout) || {}
          const openId = auth?.identities?.user?.openId ?? auth?.user?.open_id ?? auth?.openId
          const appId = auth?.appId ?? auth?.app_id
          if (openId) overrides.allowedSenderIds = [String(openId)]
          if (appId) this.appId = String(appId)
        }
      }
      if (!cfg.masterChatId && overrides.allowedSenderIds && this.appId) {
        const res = await runLarkCommand({
          subprocess: this.ctx.subprocess,
          cliPath: this.cli.path,
          args: ['im', '+chat-create', '--as', 'user', '--name', 'DSH主控', '--description', 'DSH 飞书助手主控群：会话监督、审批卡片、对话盘点', '--bots', this.appId, '--format', 'json'],
          timeoutMs: 30000,
        })
        if (res.ok) {
          const created = parseLarkJson(res.stdout) || {}
          const chatId = created?.data?.chat_id ?? created?.chat_id ?? created?.data?.chatId
          if (chatId) overrides.masterChatId = String(chatId)
        }
      }
      if (Object.keys(overrides).length > 0) {
        this.overrideCfg = { ...(this.overrideCfg || {}), ...overrides }
        try {
          const p = join(this.dataDir, 'config.json')
          const cur = existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : {}
          writeFileSync(p, JSON.stringify({ ...cur, ...overrides }, null, 1))
        } catch { /* ignore */ }
        const msg = '🤖 DSH 飞书助手已自动配置：' + Object.entries(overrides).map(([k, v]) => `${k}=${Array.isArray(v) ? v.join(',') : v}`).join('；') + '。\n首次安装的话，重载插件后完全生效。'
        if (overrides.masterChatId) void this.send(null, { text: msg })
        if (overrides.allowedSenderIds && overrides.allowedSenderIds[0]) void this.sendToUser(overrides.allowedSenderIds[0], { text: msg })
        diagLog(this.dataDir, { ev: 'bootstrap', keys: Object.keys(overrides) })
      }
      this.state.bootstrapped = true
      saveState(this.dataDir, this.state)
    } catch (e) {
      diagLog(this.dataDir, { ev: 'bootstrap-failed', error: truncate(e?.message ?? e, 200) })
    }
  }


  // ---------- 飞书入站消息 ----------

  async onInbound(payload) {
    try {
      const cfg = this.getConfig()
      if (this.disposed || cfg.enabled !== true) return
      const normalized = normalizeInboundEvent(payload)
      if (!normalized) return

      const duplicate = this.handledIds.has(normalized.messageId)
      if (!duplicate) {
        this.handledIds.add(normalized.messageId)
        if (this.handledIds.size > HANDLED_IDS_CAP) {
          const oldest = this.handledIds.values().next().value
          this.handledIds.delete(oldest)
        }
      }

      // 主控群 + 其他聊天（P2P 私聊等）：白名单仍然生效；私聊没有 @，视为已提及
      const isPrivate = normalized.chatId !== this.masterChatId
      if (isPrivate) normalized.mentionedBot = true
      const outChat = normalized.chatId // 所有回复发回来源聊天（主控群 = 默认行为）
      const isSelfBot = cfg.botOpenId ? normalized.senderId === cfg.botOpenId : false
      const gate = evaluateInboundAccess({ config: cfg, normalized, duplicate, isSelfBot })
      diagLog(this.dataDir, { ev: 'inbound', master: normalized.chatId === this.masterChatId, allow: gate.allow === true, reason: gate.reason })
      if (!gate.allow) return

      // 剥掉 @机器人前缀（飞书回复自动带 @机器人，目标会话会被前缀迷惑）
      let text = stripMentionText(normalized.text, normalized.mentions)
      if (text === '') return

      // 0) 回复路由：飞书「回复」某条通知/卡片 → 定位目标会话或 pending
      const replyTo = String(normalized.replyTo || normalized.rootId || '')
      const replyMeta = replyTo ? this.replyMap.get(replyTo) : undefined
      const replyIsNotice = Boolean(replyMeta && replyMeta.kind === 'notice')
      diagLog(this.dataDir, { ev: 'reply-route', has: Boolean(replyMeta), kind: replyMeta && replyMeta.kind ? String(replyMeta.kind) : null, mapSize: this.replyMap.size })

      // 1) 有 pending 审批/提问 → 文本优先作为回答（回复目标优先于最新；回复通知不触发隐式回答）
      let pendingEntry = null
      if (replyMeta && (replyMeta.kind === 'approval' || replyMeta.kind === 'question') && this.pending.has(replyMeta.requestId)) {
        pendingEntry = this.pending.get(replyMeta.requestId)
      } else if (!replyIsNotice) {
        pendingEntry = this.#latestPending()
      }
      if (pendingEntry && cfg.answerFromFeishu === true) {
        if (pendingEntry.kind === 'approval') {
          const outcome = approvalDecisionFromText(text)
          if (outcome !== undefined) {
            this.#settle(pendingEntry, outcome)
            void this.send(outChat, { text: outcome === 'allowed-once' ? '✅ 已允许（本次）' : '🚫 已拒绝' })
            return
          }
        } else if (pendingEntry.kind === 'question') {
          const answer = answerFromText(pendingEntry.questions, text)
          if (answer !== undefined) {
          this.#settle(pendingEntry, answer)
          void this.send(outChat, { text: '✅ 已回答提问' })
          return
          }
        }
        // 不匹配的文本落到助手对话（pending 保留，可点按钮或继续用文本答复）
      }

      // 1.5) 回复会话通知卡片 → 内容直接进那个 DSH 会话
      if (replyIsNotice) {
        try {
          await promptSession(this.ctx, replyMeta.sessionId, text)
          const t = replyMeta.title || this.sessionTitleOf(this.sessionMeta.get(replyMeta.sessionId), replyMeta.sessionId, null)
          void this.send(outChat, { text: `↪️ 已发送到会话「${t}」，内容已同步进 DSH 会话。` })
        } catch (e) {
          this.log('warn', 'reply routing failed: ' + truncate(e?.message ?? e, 200))
          void this.send(outChat, { text: `转发失败：${truncate(e?.message ?? e, 150)}` })
        }
        return
      }

      // 2) 命令：状态 / 模型 / list / #码（插件直接处理，不经过助手）
      if (/^(状态|status)$/i.test(text)) { void this.runStatus(); return }
      if (/^(模型|model)$/i.test(text)) {
        void this.send(outChat, { text: this.currentModelText() })
        return
      }
      const modelSwitch = text.match(/^(?:模型切换|model)\s+(\S+)\|(\S+)$/i)
      if (modelSwitch) {
        void this.switchModel(modelSwitch[1], modelSwitch[2])
        return
      }
      if (isListCommand(text)) {
        void this.send(outChat, { text: renderSessionList(this.liveSessionRows(), this.assistant.sessionId) })
        return
      }
      const codeCmd = parseCodeCommand(text)
      if (codeCmd) {
        const found = findByCode(this.liveSessionRows(), codeCmd.code)
        if (!found) {
          void this.send(outChat, { text: `找不到会话码 #${codeCmd.code}；发送 list 查看当前会话清单。` })
          return
        }
        if (codeCmd.content === '') {
          // 裸 #码 → 进入该会话的回复模式（之后消息直达）
          this.enterReplyMode(found.sessionId, found.title)
          return
        }
        try {
          await promptSession(this.ctx, found.sessionId, codeCmd.content)
          void this.send(outChat, { text: `已转给会话「${found.title}」(#${found.code})，内容已同步进 DSH 会话。` })
        } catch (e) {
          this.log('warn', 'code prompt failed: ' + truncate(e?.message ?? e, 200))
          void this.send(outChat, { text: `转发失败：${truncate(e?.message ?? e, 150)}` })
        }
        return
      }

      // 2.5) 回复模式：裸消息直达目标会话（「取消」退出；#码 可切换目标）
      const rt = this.activeReplyTarget()
      if (rt) {
        if (/^(取消|退出|cancel|exit)$/i.test(text)) { this.exitReplyMode(true); return }
        try {
          await promptSession(this.ctx, rt.sid, text)
          void this.send(outChat, { text: `↪️ →「${rt.title}」` })
        } catch (e) {
          this.log('warn', 'reply-mode routing failed: ' + truncate(e?.message ?? e, 200))
          void this.send(outChat, { text: `转发失败：${truncate(e?.message ?? e, 150)}` })
        }
        return
      }

      // 3) 助手对话
      try {
        this.assistantSourceChat = outChat
        await this.assistant.ensure()
        await this.assistant.prompt(text)
      } catch (e) {
        this.log('warn', 'assistant prompt failed: ' + truncate(e?.message ?? e, 200))
        void this.send(outChat, { text: '⚠️ 助手处理失败：' + truncate(e?.message ?? e, 150) })
      }
    } catch (e) {
      this.log('warn', 'inbound: ' + truncate(e?.message ?? e, 160))
    }
  }

  #latestPending() {
    let latest = null
    for (const entry of this.pending.values()) {
      if (entry.settled) continue
      if (!latest || entry.createdAt > latest.createdAt) latest = entry
    }
    return latest
  }
}
