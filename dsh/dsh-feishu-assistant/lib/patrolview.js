/** 把 patrol.js 的 JSON 报告渲染成飞书 markdown 摘要（「盘点会话」快捷按钮用）。 */
import { truncate, basename } from './util.js'

export function renderPatrolSummary(report, opts = {}) {
  if (!report || !Array.isArray(report.workspaces)) return '⚠️ 巡检报告解析失败。'
  const byWs = new Map()
  for (const w of report.workspaces) {
    for (const s of w.sessions || []) {
      const ws = basename(s.workspace || '') || String(w.workspace || '?')
      if (!byWs.has(ws)) byWs.set(ws, { counts: {}, stalled: [] })
      const e = byWs.get(ws)
      e.counts[s.state] = (e.counts[s.state] || 0) + 1
      if (s.state === 'stalled') e.stalled.push(s)
    }
  }
  let time = ''
  try {
    time = new Date(report.generatedAt).toLocaleString('zh-CN', { hour12: false, timeZone: 'Asia/Shanghai' })
  } catch { /* ignore */ }
  const lines = opts.noHeader ? [] : [`📋 **会话盘点** ${time}`]
  if (byWs.size === 0) {
    lines.push('', '没有活跃会话（近 14 天无活动或已归档）。')
    return lines.join('\n')
  }
  for (const [ws, e] of [...byWs.entries()].sort()) {
    const parts = ['running', 'stalled', 'idle', 'unknown']
      .filter((k) => e.counts[k])
      .map((k) => `${k} ${e.counts[k]}`)
    lines.push(`● **${ws}**：${parts.join(' / ')}`)
  }
  const stalledAll = [...byWs.values()].flatMap((e) => e.stalled)
  if (stalledAll.length) {
    lines.push('', `**⚠️ 卡住（${stalledAll.length}）——回复对应通知卡片或用 #码 跟进**`)
    for (const s of stalledAll.slice(0, 6)) {
      lines.push(`- ${truncate(s.title || '未命名', 28)} · ${basename(s.workspace || '') || '?'} · ${s.ageMin ?? '?'} 分钟无活动`)
    }
    if (stalledAll.length > 6) lines.push(`- …等共 ${stalledAll.length} 个`)
  }
  const notable = Array.isArray(report.notable) ? report.notable : []
  if (notable.length) {
    lines.push('', `**本轮变化（${notable.length}）**`)
    for (const n of notable.slice(0, 5)) {
      lines.push(`- ${truncate(n.title || n.sessionId || '?', 28)}：${(n.notable || []).join(', ')}`)
    }
    if (notable.length > 5) lines.push(`- …等 ${notable.length} 项`)
  }
  if (!opts.noFooter) lines.push('', '<font color="grey">发「#会话码」进入该会话的回复模式；回复任意通知卡片也可直接对它说话。</font>')
  return lines.join('\n')
}
