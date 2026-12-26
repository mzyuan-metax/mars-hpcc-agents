/**
 * 入站消息规范化、访问门禁、审批/问题文本回复解析。
 * 模式参考 dsh-lark-bridge/bridge.js（同一事件源 im.message.receive_v1）。
 */

/** 把 lark-cli 事件负载规范化为统一结构；非 im.message.receive_v1 返回 undefined。 */
export function normalizeInboundEvent(payload) {
  if (payload === null || typeof payload !== 'object') return undefined
  let type = payload.type
  let source = payload
  if (payload.event !== undefined && typeof payload.event === 'object') {
    type = type ?? payload.header?.event_type
    const message = payload.event.message ?? {}
    source = {
      type: payload.header?.event_type ?? type ?? 'im.message.receive_v1',
      message_id: message.message_id ?? payload.message_id,
      chat_id: message.chat_id ?? payload.chat_id,
      message_type: message.message_type ?? payload.message_type,
      content: message.content ?? payload.content,
      mentions: message.mentions ?? payload.mentions,
      root_id: message.root_id ?? payload.root_id,
      reply_to: message.parent_id ?? message.reply_to ?? payload.reply_to,
      sender_type: payload.event.sender?.sender_type ?? payload.sender_type,
      sender_id:
        payload.event.sender?.sender_id?.open_id ??
        payload.event.sender?.sender_id?.user_id ??
        payload.event.sender?.sender_id?.union_id ??
        payload.sender_id,
    }
  }
  if (type !== undefined && type !== 'im.message.receive_v1') return undefined

  let text = ''
  const mentions = Array.isArray(source.mentions) ? source.mentions : []
  const content = source.content
  if (typeof content === 'string') {
    const trimmed = content.trim()
    if (trimmed.startsWith('{')) {
      try {
        const parsed = JSON.parse(trimmed)
        if (typeof parsed.text === 'string') text = parsed.text
        else if (typeof parsed.content === 'string') text = parsed.content
        else text = trimmed
      } catch {
        text = content
      }
    } else {
      text = content
    }
  } else if (content !== null && typeof content === 'object') {
    text = typeof content.text === 'string' ? content.text : ''
  }

  const messageId = source.message_id ?? ''
  const chatId = source.chat_id ?? ''
  const senderId = source.sender_id ?? ''
  const senderType = source.sender_type ?? 'user'
  if (typeof chatId !== 'string' || chatId === '' || typeof messageId !== 'string' || messageId === '') return undefined
  return {
    type: 'im.message.receive_v1',
    messageId,
    chatId,
    senderId: String(senderId),
    senderType: String(senderType),
    messageType: source.message_type ?? 'text',
    content,
    text,
    mentions,
    rootId: source.root_id,
    replyTo: source.reply_to,
    mentionedBot: typeof payload.mentionedBot === 'boolean' ? payload.mentionedBot : undefined,
  }
}

function mentionsBot(normalized, botOpenId) {
  const list = normalized.mentions ?? []
  if (typeof botOpenId === 'string' && botOpenId !== '') {
    return list.some((m) => m?.id === botOpenId || m?.open_id === botOpenId || m?.id?.open_id === botOpenId)
  }
  // botOpenId 未知时的宽松兜底：有任何 mention 视为 @机器人
  return list.length > 0
}

/**
 * 纯函数访问门禁：重复消息/非用户/自我消息 → 拒绝；mentions 模式需 @；
 * 白名单空 = fail-closed 全部拒绝。
 */
export function evaluateInboundAccess({ config, normalized, duplicate = false, isSelfBot = false }) {
  if (duplicate === true) return { allow: false, reason: 'duplicate' }
  if (normalized.senderType !== 'user') return { allow: false, reason: 'non-user' }
  if (isSelfBot === true) return { allow: false, reason: 'self-bot' }
  if (config.inboundMode === 'mentions' && normalized.mentionedBot !== true && !mentionsBot(normalized, config.botOpenId)) {
    return { allow: false, reason: 'not-mentioned' }
  }
  const allowed = Array.isArray(config.allowedSenderIds) ? config.allowedSenderIds : []
  if (allowed.length === 0 || !allowed.includes(String(normalized.senderId ?? ''))) {
    return { allow: false, reason: 'sender-not-allowed' }
  }
  return { allow: true, reason: 'ok' }
}

/** 审批文本回复 → ApprovalOutcome（与 bridge 词表一致）。 */
export function approvalDecisionFromText(rawText) {
  const text = String(rawText ?? '').trim()
  if (/^(允许|同意|批准|allow|yes|y|1)$/i.test(text)) return 'allowed-once'
  if (/^(拒绝|不同意|deny|no|n|2)$/i.test(text)) return 'rejected'
  return undefined
}

export function optionsOf(question) {
  if (!Array.isArray(question?.options)) return []
  return question.options
    .map((option) => {
      if (typeof option === 'string') return { label: option }
      return { label: typeof option?.label === 'string' ? option.label : String(option?.label ?? '') }
    })
    .filter((option) => option.label !== '')
}

/**
 * 飞书文本回复 → AskUserQuestionAnswer {answers:[{id,selected,custom?}]}。
 * 与 bridge 行为一致：仅第一个问题做选项匹配，其余问题整段作为自定义回答。
 */
export function answerFromText(questions, rawText) {
  const list = Array.isArray(questions) ? questions : []
  if (list.length === 0) return undefined
  const text = String(rawText ?? '').trim()
  if (text === '') return undefined
  const answers = list.map((question, index) => {
    const id = typeof question?.id === 'string' ? question.id : `q${index}`
    const options = optionsOf(question)
    if (index === 0 && options.length > 0) {
      const numeric = /^\d{1,2}(?:\s*[,，、]\s*\d{1,2})*$/.test(text)
      if (numeric) {
        const selected = text
          .split(/\s*[,，、]\s*/)
          .map((part) => options[Number(part) - 1]?.label)
          .filter(Boolean)
        if (selected.length > 0) return { id, selected }
      }
      const exact = options.find((option) => option.label === text)
      if (exact !== undefined) return { id, selected: [exact.label] }
    }
    return { id, selected: [], custom: text }
  })
  return { answers }
}

/** 按钮回调 → AskUserQuestionAnswer；仅支持单问题请求（多问题按钮无意义）。 */
export function answerFromButton(questions, index) {
  const list = Array.isArray(questions) ? questions : []
  if (list.length !== 1) return undefined
  const options = optionsOf(list[0])
  const label = options[Number(index)]?.label
  if (label === undefined) return undefined
  const id = typeof list[0]?.id === 'string' ? list[0].id : 'q0'
  return { answers: [{ id, selected: [label] }] }
}

/** 剥掉 @机器人占位符与 @显示名前缀（飞书回复会自动带上 @机器人，目标会话会被前缀迷惑）。保留换行。 */
export function stripMentionText(text, mentions) {
  let s = String(text ?? '')
  s = s.replace(/@_user_\d+/g, '')
  for (const m of Array.isArray(mentions) ? mentions : []) {
    const name = m && (m.name || m.id)
    if (typeof name === 'string' && name !== '') s = s.split('@' + name).join('')
  }
  return s.replace(/[ \t]+/g, ' ').trim()
}
