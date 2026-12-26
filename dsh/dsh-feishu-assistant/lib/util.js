/** 小工具：截断、脱敏、JSON、时间、id。任何日志都不得带出凭据。 */
import { randomUUID } from 'node:crypto'
import { appendFileSync } from 'node:fs'
import { join } from 'node:path'

export function now() {
  return Date.now()
}

export function newId() {
  return randomUUID()
}

export function truncate(value, max) {
  const s = String(value ?? '')
  if (!Number.isFinite(max) || max <= 0 || s.length <= max) return s
  return s.slice(0, max) + '…(截断)'
}

const SECRET_PATTERNS = [
  /((?:secret|token|password|passwd|api[_-]?key|access[_-]?key|secret[_-]?key)\s*[=:]\s*)[^\s,;]+/gi,
  /(https?:\/\/[^\s]*[?&](?:secret|token|key|sign)=[^\s&]+)/gi,
  /\b(?:sk|pk|tk)-[A-Za-z0-9_-]{16,}\b/g,
]

/** 脱敏：凭据样式片段打码；用于一切可能进日志/异常的文本。 */
export function redactText(text) {
  let s = String(text ?? '')
  for (const re of SECRET_PATTERNS) {
    s = s.replace(re, (m, g1) => (g1 ? g1 + '***' : '***'))
  }
  return s
}

export function safeJsonParse(text) {
  try {
    return JSON.parse(String(text ?? ''))
  } catch {
    return undefined
  }
}

export function shortId(id) {
  const s = String(id ?? '')
  return s.length > 12 ? s.slice(0, 8) : s
}

export function basename(p) {
  const s = String(p ?? '').replace(/[\\/]+$/, '')
  const i = Math.max(s.lastIndexOf('/'), s.lastIndexOf('\\'))
  return i >= 0 ? s.slice(i + 1) : s
}

export function sleep(ms) {
  return new Promise((resolve) => {
    const t = setTimeout(resolve, ms)
    if (typeof t.unref === 'function') t.unref()
  })
}

/**
 * 诊断日志：追加 JSONL 到 <dataDir>/diag.log。
 * Host 运行时日志对代理不可见时，这是唯一的现场观测手段。
 * 只写结构化事件，不写消息正文；一切文本先过 redactText + 截断。
 */
export function diagLog(dataDir, obj) {
  try {
    if (!dataDir) return
    appendFileSync(join(dataDir, 'diag.log'), JSON.stringify({ t: new Date().toISOString(), ...obj }) + '\n')
  } catch { /* ignore */ }
}
