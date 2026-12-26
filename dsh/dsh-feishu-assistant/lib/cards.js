/**
 * 飞书交互卡片（Card 2.0）：会话通知卡片 / 审批卡片 / 问题卡片 / 测试卡片。
 * 按钮用 behaviors:[{type:'callback', value}]，点击经 card.action.trigger 回传 action_value。
 * 骨架与字段依据 lark-im card-2.0-schema / components/header / components/button 文档。
 */
import { truncate } from './util.js'
import { sessionCode } from './commands.js'

const baseConfig = { update_multi: true, width_mode: 'default' }

// 会话身份色（按会话码哈希稳定映射）；red/carmine 留给错误/危险，不入身份色板
const TONES = ['blue', 'wathet', 'turquoise', 'green', 'yellow', 'orange', 'violet', 'purple', 'indigo']

export function toneFromCode(code) {
  const h = parseInt(String(code ?? ''), 16)
  return TONES[Number.isFinite(h) ? Math.abs(h) % TONES.length : 0]
}

export function sessionTone(sessionId) {
  return toneFromCode(sessionCode(sessionId))
}

function header(title, template, subtitle, iconToken) {
  const h = {
    title: { tag: 'plain_text', content: truncate(title || 'DSH', 60) },
    template,
  }
  if (subtitle) h.subtitle = { tag: 'plain_text', content: truncate(subtitle, 60) }
  if (iconToken) h.icon = { tag: 'standard_icon', token: iconToken }
  return h
}

function button(text, type, value, confirm, width) {
  const b = {
    tag: 'button',
    text: { tag: 'plain_text', content: truncate(text, 40) },
    type,
    behaviors: [{ type: 'callback', value }],
  }
  if (confirm) b.confirm = confirm
  if (width) b.width = width
  return b
}

/** 飞书卡片正文禁大标题（官方样式规范：大标题显丑，正文一律加粗）：
 *  #~###### 标题行降级为 **加粗**；代码围栏（```/~~~）内的 # 注释不动。
 *  卡片与 markdown 消息（助手回复）共用。 */
export function demoteHeadings(text) {
  const lines = String(text ?? '').split('\n')
  let inFence = false
  return lines.map((l) => {
    if (/^\s*(```|~~~)/.test(l)) { inFence = !inFence; return l }
    if (inFence) return l
    return l.replace(/^(\s*)#{1,6}\s+(.+?)\s*#*\s*$/, '$1**$2**')
  }).join('\n')
}

/** 会话完成/出错通知卡片：标题=会话标题，完成色=会话身份色，出错恒红。
 * 长正文 → 预览 + 折叠面板（面板内 notation 12px，小于正文 14px，代码块/表格不再显大）。
 * 回复方式 = 飞书原生「回复」本卡片（引用回复路由），卡片上不放按钮。 */
export function completionCard({ title, workspace, code, body, isError }) {
  const text = demoteHeadings(body)
  const elements = []
  if (text.length > 280) {
    const preview = text.slice(0, 120).replace(/\s*\n+\s*/g, ' ') + '…'
    elements.push({ tag: 'markdown', content: preview })
    elements.push({
      tag: 'collapsible_panel',
      expanded: false,
      header: { title: { tag: 'plain_text', content: `展开全文 · 共 ${text.length} 字` } },
      elements: [{ tag: 'markdown', content: text, text_size: 'notation' }],
    })
  } else {
    elements.push({ tag: 'markdown', content: text })
  }
  elements.push({ tag: 'markdown', content: `<font color="grey">回复本条消息 = 直接对该会话说话 · 或发送「#${code} 内容」</font>` })
  return {
    schema: '2.0',
    config: baseConfig,
    header: header(
      `${isError ? '🔴' : '✅'} ${title || '会话'}`,
      isError ? 'red' : toneFromCode(code),
      workspace,
      isError ? 'warning_outlined' : 'done_outlined',
    ),
    body: { direction: 'vertical', vertical_spacing: 'medium', elements },
  }
}

/** 盘点树状卡片（v2）：纯文本树、小字号（notation 12px）、无交互按钮——直列信息。 */
export function patrolTreeCard({ subtitle, body }) {
  return {
    schema: '2.0',
    config: baseConfig,
    header: header('📋 会话盘点', 'green', subtitle, 'time_outlined'),
    body: {
      direction: 'vertical',
      vertical_spacing: 'small',
      elements: [{ tag: 'markdown', content: String(body ?? ''), text_size: 'notation' }],
    },
  }
}

/** 回复会话指引卡片：不列清单，只说明如何进入回复模式。 */
export function replyGuideCard() {
  return {
    schema: '2.0',
    config: baseConfig,
    header: header('💬 回复会话', 'wathet', '发送 #会话码 进入沟通模式', 'chat_outlined'),
    body: {
      direction: 'vertical',
      vertical_spacing: 'medium',
      elements: [
        { tag: 'markdown', content: '发送 **#会话码** 即可进入该会话的**回复模式**：之后直接发消息就是发给它，「取消」退出。\n\n#会话码 从哪来？发送 `list` 查看活跃会话清单（每项带 #码），或看盘点卡片。' },
      ],
    },
  }
}

/** 巡检盘点卡片：头部=盘点时间，正文=摘要文本。 */
export function patrolCard({ subtitle, body }) {
  return {
    schema: '2.0',
    config: baseConfig,
    header: header('📋 会话盘点', 'green', subtitle, 'time_outlined'),
    body: {
      direction: 'vertical',
      vertical_spacing: 'medium',
      elements: [{ tag: 'markdown', content: String(body ?? '') }],
    },
  }
}

/** 状态卡片（dsh_status 菜单 / 「状态」命令）：DSH 运行态 + 真机状态。 */
export function statusCard({ body }) {
  return {
    schema: '2.0',
    config: baseConfig,
    header: header('📊 DSH · 真机状态', 'wathet', '主控群 · 实时采集', 'info_outlined'),
    body: {
      direction: 'vertical',
      vertical_spacing: 'medium',
      elements: [{ tag: 'markdown', content: String(body ?? '') }],
    },
  }
}

/** 审批卡片：标题=会话标题；允许（主按钮+二次确认）/ 拒绝（danger）。 */
export function approvalCard({ requestId, title, workspace, toolName, reason, timeoutSeconds }) {
  const lines = [`**工具**：${truncate(toolName, 80)}`]
  if (reason) lines.push(`**原因**：${truncate(reason, 200)}`)
  const hint = timeoutSeconds
    ? `允许仅本次生效；可直接回复本条消息或「1 允许 / 2 拒绝」。${timeoutSeconds} 秒内未处理将回到 DSH Web。`
    : '允许仅本次生效；可直接回复本条消息或「1 允许 / 2 拒绝」。'
  lines.push(`<font color="grey">${hint}</font>`)
  return {
    schema: '2.0',
    config: baseConfig,
    header: header(title || 'DSH 审批请求', 'orange', workspace, 'approval_outlined'),
    body: {
      direction: 'vertical',
      vertical_spacing: 'medium',
      elements: [
        { tag: 'markdown', content: lines.join('\n') },
        button('允许', 'primary_filled', { rid: requestId, c: 'allow' }, {
          title: { tag: 'plain_text', content: '确认允许？' },
          text: { tag: 'plain_text', content: '仅对本次调用生效' },
        }),
        button('拒绝', 'danger', { rid: requestId, c: 'deny' }),
      ],
    },
  }
}

/** 问题卡片：标题=会话标题；单问题选项按钮化，多问题文字作答。 */
export function questionCard({ requestId, title, workspace, questions, timeoutSeconds }) {
  const list = Array.isArray(questions) ? questions : []
  const lines = []
  list.slice(0, 4).forEach((q, i) => {
    const text = typeof q?.question === 'string' ? q.question.slice(0, 400) : ''
    if (text) lines.push(`**${i + 1}.** ${text}`)
  })
  const hints = []
  if (list.length === 1) hints.push('点按钮选择，或直接回复本条消息文字（序号/选项/自定义）')
  else hints.push('多问题请回复文字或到 DSH Web 回答')
  if (timeoutSeconds) hints.push(`${timeoutSeconds} 秒内未处理将回到 DSH Web`)
  if (lines.length === 0) lines.push('（DSH 有一个待回答的问题）')
  lines.push(`<font color="grey">${hints.join('；')}。</font>`)

  const elements = [{ tag: 'markdown', content: lines.join('\n') }]
  if (list.length === 1) {
    const options = Array.isArray(list[0]?.options) ? list[0].options : []
    options.slice(0, 6).forEach((opt, i) => {
      const label = typeof opt === 'string' ? opt : String(opt?.label ?? '')
      if (label === '') return
      elements.push(button(label, i === 0 ? 'primary_filled' : 'default', { rid: requestId, c: 'opt', i }))
    })
  }
  return {
    schema: '2.0',
    config: baseConfig,
    header: header(title || 'DSH 需要你回复', 'blue', workspace, 'info_outlined'),
    body: { direction: 'vertical', vertical_spacing: 'medium', elements },
  }
}

/** 链路测试卡片：验证「发卡片 → 按钮回调」全链路。 */
export function testCard() {
  return {
    schema: '2.0',
    config: baseConfig,
    header: header('🔧 助手链路测试', 'green', 'dsh-feishu-assistant', 'setting_outlined'),
    body: {
      direction: 'vertical',
      vertical_spacing: 'medium',
      elements: [
        { tag: 'markdown', content: '这是一张测试卡片。点按钮验证「发送 → 回调」链路是否正常。' },
        button('回调正常 ✓', 'primary_filled', { test: true }),
      ],
    },
  }
}
