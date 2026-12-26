/**
 * 主控群命令：list（活跃会话清单 + #会话码）与 #码 内容（直投会话）。
 * 会话码 = sha1(sessionId) 前 6 位 hex，确定性、可逆查（遍历活跃会话比对）。
 */
import { createHash } from 'node:crypto'
import { newId } from './util.js'

export function sessionCode(sessionId) {
  return createHash('sha1').update(String(sessionId)).digest('hex').slice(0, 6)
}

const LIST_WORDS = new Set(['list', 'ls', 'sessions', '会话', '会话列表', '列表', '清单'])

export function isListCommand(text) {
  return LIST_WORDS.has(String(text ?? '').trim().toLowerCase())
}

/** 解析「#<6位码> [内容]」；非该形态返回 null。 */
export function parseCodeCommand(text) {
  const s = String(text ?? '').trim()
  const withContent = s.match(/^#([0-9a-fA-F]{6})(?:\s+|\s|$)([\s\S]+)$/)
  if (withContent) return { code: withContent[1].toLowerCase(), content: withContent[2].trim() }
  const bare = s.match(/^#([0-9a-fA-F]{6})$/)
  if (bare) return { code: bare[1].toLowerCase(), content: '' }
  return null
}

/**
 * 枚举活跃根会话（agents.list，排除子代理），带标题（sessionTitle 同步投影）与工作区。
 * title 可能为空串（标题尚未生成），由调用方回退。
 */
export function listLiveSessions(ctx) {
  const agents = ctx.get?.('agents') ?? ctx.agents
  const titleSvc = ctx.get?.('sessionTitle')
  const rows = []
  let list = []
  try { list = typeof agents?.list === 'function' ? agents.list() : [] } catch { list = [] }
  for (const agent of list) {
    try {
      const id = String(agent?.id ?? '')
      if (!id) continue
      const session = agent.session ?? null
      const header = session?.header ?? {}
      if (header.origin === 'subagent') continue
      let svcTitle = ''
      try { svcTitle = session ? (titleSvc?.get?.(session)?.title ?? '') : '' } catch { svcTitle = '' }
      const cwd = header.cwd ? String(header.cwd) : ''
      rows.push({
        sessionId: id,
        code: sessionCode(id),
        title: String(svcTitle || ''),
        cwd,
        workspace: cwd ? (cwd.split('/').filter(Boolean).pop() || cwd) : '?',
      })
    } catch { continue }
  }
  rows.sort((a, b) => (a.workspace + a.sessionId).localeCompare(b.workspace + b.sessionId))
  return rows
}

export function findByCode(rows, code) {
  const c = String(code ?? '').toLowerCase()
  return rows.find((r) => r.code === c)
}

export function renderSessionList(rows, assistantSessionId) {
  if (!rows || rows.length === 0) return '当前没有活跃的 DSH 会话。'
  const lines = [`当前活跃会话（${rows.length}）：`]
  rows.forEach((r, i) => {
    const mark = assistantSessionId && r.sessionId === assistantSessionId ? ' 🤖助手' : ''
    lines.push(`${i + 1}. ${r.title} (#${r.code}) · ${r.workspace}${mark}`)
  })
  lines.push('发「#会话码」进入该会话的回复模式（之后直接发消息即是发给它）；发「#会话码 内容」一次性同步。')
  return lines.join('\n')
}

/** 向任意活跃会话投递一条用户消息（排队模式，立即返回）。 */
export async function promptSession(ctx, sessionId, text, timeoutMs = 15000) {
  const sc = ctx.get?.('sessionController') ?? ctx.sessionController
  if (!sc || typeof sc.prompt !== 'function') throw new Error('sessionController unavailable')
  await sc.prompt(
    { requestId: newId(), sessionId, mode: 'queue', content: [{ type: 'text', text: String(text) }] },
    AbortSignal.timeout(timeoutMs),
  )
}
