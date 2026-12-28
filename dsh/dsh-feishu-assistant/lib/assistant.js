/**
 * 助手大脑：DSH 会话（章程种子 + prompt 驱动）。
 *
 * 关键教训（2026-12-26 实测）：
 * 1. 创建必须走 sessionController.create（与 Web/定时任务同一官方路径）——
 *    只有 controller 会做 preset 组装与 pre-publication Agent setup，挂上完整工具集
 *    （39 个工具含 bash/read/edit…）。直接 ctx.agents.create 只会把 agentPreset
 *    记进会话头而不组装：那种会话只有 6 个无条件注册的 skillhub 工具，没有 bash，
 *    助手会退化成「插件搜索助手」。不要改回 agents.create。
 * 2. 创建后按定时任务的「create → activate」顺序，用 resolveAgent 确保活 Agent，
 *    再投递种子消息。
 * 3. 助手会话在插件每次激活时「新建 + 重播章程」：章程即身份，历史不依赖；
 *    同时规避 resume 是否恢复 preset 组装的不确定性。旧会话尽力归档。
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { homedir } from 'node:os'
import { newId, shortId, truncate } from './util.js'
import { ASSISTANT_CHARTER } from './charter.js'

export function loadState(dataDir) {
  try {
    const p = join(dataDir, 'state.json')
    if (existsSync(p)) {
      const s = JSON.parse(readFileSync(p, 'utf8'))
      if (s && typeof s === 'object') return s
    }
  } catch { /* ignore */ }
  return {}
}

export function saveState(dataDir, state) {
  try {
    mkdirSync(dataDir, { recursive: true })
    writeFileSync(join(dataDir, 'state.json'), JSON.stringify(state, null, 1))
  } catch { /* ignore */ }
}

export class Assistant {
  constructor({ ctx, getConfig, state, saveState, logger, dataDir }) {
    this.ctx = ctx
    this.getConfig = getConfig
    this.state = state
    this.persist = saveState
    this.logger = logger
    this.dataDir = dataDir || ''
    this.sessionId = state.assistantSessionId || null
    this.ready = false
    /** 种子回合的回复不投递飞书（避免装好后莫名冒泡）。 */
    this.suppressNext = false
  }

  log(level, msg) {
    try { this.logger?.[level]?.(`[feishu-assistant] ${msg}`) } catch { /* ignore */ }
  }

  /** 模型解析：Config.assistantProvider + assistantModel（成对）→ 创建后 selectModel；空 = Host 默认模型。 */
  resolveModelSelection(cfg) {
    const provider = typeof cfg.assistantProvider === 'string' ? cfg.assistantProvider.trim() : ''
    const model = typeof cfg.assistantModel === 'string' ? cfg.assistantModel.trim() : ''
    if (provider !== '' && model !== '') return { provider, model }
    if (provider !== '' || model !== '') this.log('warn', 'assistantProvider/assistantModel 需成对配置；当前不完整，使用 Host 默认模型')
    return null
  }

  /** 确保助手会话可用；返回 sessionId。实例内首次调用时新建会话并播种章程。 */
  async ensure() {
    if (this.ready && this.sessionId) return this.sessionId
    const cfg = this.getConfig()
    const sc = this.ctx.sessionController ?? this.ctx.get?.('sessionController')
    if (!sc || typeof sc.create !== 'function') {
      throw new Error('sessionController.create unavailable（助手必须走官方会话创建路径）')
    }

    // 助手会话用私有目录做 cwd：不挂靠任何用户工作区 →
    // DSH Web 的工作区会话列表里不会出现它（「dsh 不出现会话窗口」）；
    // 章程里的巡检/转录路径全是绝对路径，不受 cwd 影响。
    const cwd = join(this.dataDir || homedir(), 'ws')
    try { mkdirSync(cwd, { recursive: true }) } catch { /* ignore */ }
    const preset = cfg.assistantPreset || undefined
    // dsh 0.4.0-rc.1: session controller 在 named create（带 sessionId）路径上
    // observeSession 的 SessionQueryError 因双份 dsh-session-query 拷贝导致
    // instanceof 失败被 rethrow → create 报 "session not found"。改为不传
    // sessionId，由服务端 mint（session-<uuid>），与 Web UI 新会话同路径。
    const value = await sc.create({
      cwd,
      ...(preset ? { agentPreset: preset } : {}),
    })
    const sessionId = value && value.sessionId
    if (!sessionId) throw new Error('sessionController.create 未返回 sessionId')
    this.log('info', `assistant session created via sessionController: ${shortId(sessionId)} (preset ${String((value && value.agentPreset) || preset || '?')})`)

    // 可选自定义模型（create 请求不含模型字段，用 selectModel 后设）
    const selection = this.resolveModelSelection(cfg)
    if (selection && typeof sc.selectModel === 'function') {
      try {
        await sc.selectModel({ sessionId, ...selection })
      } catch (e) {
        this.log('warn', `selectModel failed: ${truncate(e?.message ?? e, 120)}; 使用 Host 默认模型`)
      }
    }

    // 旧助手会话（如有）：尽力归档，避免残留在工作区列表
    const previousId = this.state.assistantSessionId || null
    if (previousId && previousId !== sessionId) {
      try { this.ctx.get?.('workspaceRegistry')?.archiveSession?.(previousId) } catch { /* ignore */ }
    }

    this.sessionId = sessionId
    this.state.assistantSessionId = sessionId
    this.ready = true

    // 确保活 Agent（定时任务同款 create → activate 顺序）
    try {
      if (typeof sc.resolveAgent === 'function') await sc.resolveAgent(sessionId)
    } catch (e) {
      this.log('warn', `resolveAgent: ${truncate(e?.message ?? e, 120)}`)
    }

    // 播种章程 + 最近记忆（该回合回复抑制投递）
    this.suppressNext = true
    await this.prompt(ASSISTANT_CHARTER + this.memoryDigest())
    this.state.seeded = true
    this.persist(this.state)
    this.log('info', 'assistant charter seeded')
    return this.sessionId
  }

  /** 最近记忆摘要（Monitor 写入的 memory.jsonl）：新会话创建时注入种子提示，实现跨重载的本地记忆。 */
  memoryDigest() {
    try {
      const p = join(this.dataDir || '.', 'memory.jsonl')
      if (!existsSync(p)) return ''
      const lines = readFileSync(p, 'utf8').split('\n').filter(Boolean).slice(-8)
      const parts = []
      for (const l of lines) {
        try {
          const e = JSON.parse(l)
          if (e.user) parts.push(`用户：${truncate(String(e.user), 200)}`)
          if (e.assistant) parts.push(`你（上次回复）：${truncate(String(e.assistant), 300)}`)
        } catch { /* ignore */ }
      }
      if (parts.length === 0) return ''
      return `\n\n## 最近记忆（来自之前的对话，仅供上下文衔接）\n${parts.join('\n')}`
    } catch { return '' }
  }

  /** 向助手会话投递一条用户消息（排队模式，立即返回）。 */
  async prompt(text) {
    const sc = this.ctx.sessionController
    if (!sc || typeof sc.prompt !== 'function') throw new Error('sessionController unavailable')
    if (!this.sessionId) await this.ensure()
    await sc.prompt(
      {
        requestId: newId(),
        sessionId: this.sessionId,
        mode: 'queue',
        content: [{ type: 'text', text: String(text) }],
      },
      AbortSignal.timeout(30000),
    )
  }
}
