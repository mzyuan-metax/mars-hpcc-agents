/**
 * lark-cli 解析、单次命令执行、消息发送、长连接事件消费。
 * 模式参考 dsh-lark-bridge/lark.js（同一 Host、同一个 lark-cli，不另装副本）。
 */
import { accessSync, constants, statSync } from 'node:fs'
import { createRequire as nodeCreateRequire } from 'node:module'
import { homedir } from 'node:os'
import { dirname, isAbsolute, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { redactText, truncate } from './util.js'

export function larkCliExecutableName(platform = process.platform) {
  return platform === 'win32' ? 'lark-cli.exe' : 'lark-cli'
}

export function checkCliPath(candidate, platform = process.platform) {
  if (typeof candidate !== 'string' || candidate.trim() === '') return { ok: false, code: 'empty', message: 'path is empty' }
  if (!isAbsolute(candidate)) return { ok: false, code: 'not-absolute', message: 'path must be absolute' }
  try {
    const info = statSync(candidate)
    if (!info.isFile()) return { ok: false, code: 'not-file', message: 'path is not a regular file' }
    if (platform !== 'win32') accessSync(candidate, constants.X_OK)
    return { ok: true }
  } catch (error) {
    return { ok: false, code: error?.code ?? 'not-accessible', message: 'file is missing or not executable' }
  }
}

/**
 * 解析 lark-cli：Config.cliPath > LARK_CLI_PATH > @larksuite/cli 包 > 失败（绝不裸 PATH 查找）。
 */
export function resolveCliPath({ config = {}, env = process.env, platform = process.platform, moduleUrl = import.meta.url } = {}) {
  const attempts = []
  const explicit = typeof config.cliPath === 'string' ? config.cliPath.trim() : ''
  if (explicit !== '') {
    const checked = checkCliPath(explicit, platform)
    attempts.push(`config:${explicit}:${checked.ok ? 'ok' : checked.code}`)
    if (!checked.ok) return { source: 'none', attempts, code: 'invalid-config-cliPath', error: `Config.cliPath is not a usable executable (${checked.code})` }
    return { path: explicit, source: 'config', attempts }
  }
  const envPath = typeof env.LARK_CLI_PATH === 'string' ? env.LARK_CLI_PATH.trim() : ''
  if (envPath !== '') {
    const checked = checkCliPath(envPath, platform)
    attempts.push(`env:${envPath}:${checked.ok ? 'ok' : checked.code}`)
    if (!checked.ok) return { source: 'none', attempts, code: 'invalid-env-cliPath', error: `LARK_CLI_PATH is not a usable executable (${checked.code})` }
    return { path: envPath, source: 'env', attempts }
  }
  try {
    const require = nodeCreateRequire(moduleUrl)
    const manifest = require.resolve('@larksuite/cli/package.json')
    const executable = join(dirname(manifest), 'bin', larkCliExecutableName(platform))
    const checked = checkCliPath(executable, platform)
    attempts.push(`package:${executable}:${checked.ok ? 'ok' : checked.code}`)
    if (checked.ok) return { path: executable, source: 'package', attempts }
  } catch (error) {
    attempts.push(`package:${error?.message ?? 'resolve-failed'}`)
  }
  return {
    source: 'none',
    attempts,
    code: 'cli-unavailable',
    error: 'lark-cli is unavailable: configure Config.cliPath / LARK_CLI_PATH, or install the official Feishu plugin/@larksuite/cli',
  }
}

function combineSignals(signal, timeoutMs) {
  const signals = []
  if (signal !== undefined) signals.push(signal)
  if (Number.isFinite(timeoutMs) && timeoutMs > 0) signals.push(AbortSignal.timeout(timeoutMs))
  if (signals.length === 0) return undefined
  if (signals.length === 1) return signals[0]
  return AbortSignal.any(signals)
}

/**
 * 执行一条有限时长的 lark-cli 命令（经 ctx.subprocess）。返回结构化输出；错误文本脱敏。
 */
export async function runLarkCommand({ subprocess, cliPath, args, cwd = homedir(), timeoutMs = 30000, signal, maxBytes = 1024 * 1024 }) {
  if (subprocess === undefined || subprocess === null || typeof subprocess.spawn !== 'function') {
    return { ok: false, code: 'subprocess-unavailable', stdout: '', stderr: '', exitCode: null }
  }
  if (typeof cliPath !== 'string' || cliPath === '') return { ok: false, code: 'cli-unavailable', stdout: '', stderr: '', exitCode: null }
  const combined = combineSignals(signal, timeoutMs)
  let handle
  try {
    handle = subprocess.spawn({
      argv: [cliPath, ...args.map(String)],
      cwd,
      stdio: {
        stdin: 'pipe',
        stdout: { maxBytes },
        stderr: { maxBytes: 64 * 1024 },
      },
      graceMs: 2000,
      signal: combined,
    })
  } catch (error) {
    return { ok: false, code: 'spawn-failed', message: truncate(error?.message ?? String(error), 200), stdout: '', stderr: '', exitCode: null }
  }
  let outcome
  try {
    outcome = await handle.done
  } catch (error) {
    try { handle.terminate() } catch { /* ignore */ }
    try { await handle.waitForExit(AbortSignal.timeout(2000)) } catch { /* ignore */ }
    return {
      ok: false,
      code: combined?.aborted ? (signal?.aborted ? 'aborted' : 'timeout') : 'spawn-failed',
      message: truncate(error?.message ?? String(error), 200),
      stdout: '',
      stderr: '',
      exitCode: null,
    }
  }
  const stdout = handle.collected?.stdout?.readFrom(0)?.text ?? ''
  const stderr = handle.collected?.stderr?.readFrom(0)?.text ?? ''
  try { handle.terminate() } catch { /* ignore */ }
  try { await handle.waitForExit(AbortSignal.timeout(2000)) } catch { /* ignore */ }
  const timedOut = combined?.aborted && signal?.aborted !== true
  const ok = outcome.exitCode === 0 && !timedOut
  return {
    ok,
    code: ok ? 'ok' : timedOut ? 'timeout' : `exit-${outcome.exitCode ?? outcome.signal ?? 'unknown'}`,
    exitCode: outcome.exitCode,
    signal: outcome.signal ?? null,
    stdout,
    stderr: redactText(truncate(stderr, 500)),
  }
}

/** 解析 lark-cli stdout JSON；只容忍首尾空白。 */
export function parseLarkJson(stdout) {
  try {
    const value = JSON.parse(String(stdout ?? ''))
    return value !== null && typeof value === 'object' ? value : undefined
  } catch {
    return undefined
  }
}

/**
 * 向一个群发消息：text | markdown | interactive 卡片。
 * 默认 bot 身份；失败且提供 fallbackAs 时改用另一身份重试一次。
 * chatId 与 userId 二选一（userId = 私聊）。
 */
export async function sendChat(ctx, { cliPath, chatId, userId, text, markdown, card, as = 'bot', fallbackAs = 'user', timeoutMs = 30000 }) {
  const targetFlag = userId ? '--user-id' : '--chat-id'
  const targetValue = String(userId || chatId || '')
  const base = ['im', '+messages-send', targetFlag, targetValue, '--format', 'json']
  const attempt = async (identity) => {
    const args = [...base, '--as', identity]
    if (card !== undefined) args.push('--msg-type', 'interactive', '--content', JSON.stringify(card))
    else if (markdown !== undefined) args.push('--markdown', String(markdown))
    else args.push('--text', String(text ?? ''))
    return runLarkCommand({ subprocess: ctx.subprocess, cliPath, args, timeoutMs })
  }
  const first = await attempt(as)
  if (first.ok) return first
  if (fallbackAs && fallbackAs !== as) {
    const second = await attempt(fallbackAs)
    if (second.ok) return second
    return { ...second, firstError: { code: first.code, message: first.message ?? '' } }
  }
  return first
}

/**
 * 长连接事件消费器：`lark-cli event consume <EventKey> --as bot`，NDJSON 流，
 * 断线指数退避重启。参考 dsh-lark-bridge/lark.js EventConsumer。
 */
export class EventConsumer {
  constructor(options) {
    this.subprocess = options.subprocess
    this.cliPath = options.cliPath
    this.eventKey = options.eventKey
    this.logger = options.logger
    this.onEvent = options.onEvent
    this.onReady = options.onReady
    this.onStatus = options.onStatus
    this.cwd = options.cwd ?? homedir()
    this.restartMinMs = options.restartMinMs ?? 1000
    this.restartMaxMs = options.restartMaxMs ?? 30000
    this.scheduler = options.scheduler ?? {
      timeout(fn, ms) { const t = setTimeout(fn, ms); if (typeof t.unref === 'function') t.unref(); return () => clearTimeout(t) },
    }
    this.state = 'stopped'
    this.handle = undefined
    this.stopped = false
    this.timer = undefined
    this.delay = this.restartMinMs
    this.buffer = ''
    this.readyFired = false
  }

  #status(state, detail = '') {
    this.state = state
    try { this.onStatus?.(state, detail) } catch { /* ignore */ }
    if (detail !== '') this.logger?.info?.(`[feishu-assistant] event ${this.eventKey} ${state}: ${truncate(redactText(detail), 200)}`)
    else this.logger?.info?.(`[feishu-assistant] event ${this.eventKey} ${state}`)
  }

  start() {
    if (this.stopped) return
    if (typeof this.subprocess?.spawn !== 'function' || typeof this.cliPath !== 'string' || this.cliPath === '') {
      this.#status('unavailable', 'lark-cli/subprocess unavailable')
      return
    }
    this.#status('starting')
    let handle
    try {
      handle = this.subprocess.spawn({
        argv: [this.cliPath, 'event', 'consume', this.eventKey, '--as', 'bot'],
        cwd: this.cwd,
        stdio: {
          stdin: 'pipe',
          stdout: 'pipe',
          stderr: { maxBytes: 8192 },
        },
        graceMs: 2000,
      })
    } catch (error) {
      this.#status('failed', error?.message ?? String(error))
      this.#scheduleRestart()
      return
    }
    this.handle = handle
    this.buffer = ''
    // 保持 stdin 打开：event consume 遇 EOF 会退出。
    try { handle.stdin?.on?.('error', () => {}); handle.stdin?.write?.('') } catch { /* ignore */ }
    let ready = false
    handle.stdout?.setEncoding?.('utf8')
    handle.stdout?.on?.('data', (chunk) => {
      this.buffer += String(chunk)
      let index
      while ((index = this.buffer.indexOf('\n')) >= 0) {
        const line = this.buffer.slice(0, index).trim()
        this.buffer = this.buffer.slice(index + 1)
        if (line === '') continue
        if (/\[event\]\s*ready/i.test(line) || /"ready"\s*:\s*true/i.test(line)) {
          if (!ready) {
            ready = true
            this.readyFired = true
            this.delay = this.restartMinMs
            this.#status('ready')
            try { this.onReady?.() } catch { /* ignore */ }
          }
          continue
        }
        try {
          const payload = JSON.parse(line)
          if (!ready) {
            ready = true
            this.readyFired = true
            this.delay = this.restartMinMs
            this.#status('ready')
            try { this.onReady?.() } catch { /* ignore */ }
          }
          try { this.onEvent?.(payload) } catch (error) {
            this.logger?.warn?.(`[feishu-assistant] event handler failed: ${truncate(redactText(error?.message ?? error), 200)}`)
          }
        } catch {
          this.logger?.warn?.(`[feishu-assistant] event consumer emitted non-JSON line: ${truncate(line, 160)}`)
        }
      }
    })
    // ready/exit 标记走 stderr（lark-cli event consume 的约定）；stderr 同时承载逐事件噪声，滚动截断。
    let stderrBuf = ''
    handle.stderr?.setEncoding?.('utf8')
    handle.stderr?.on?.('data', (chunk) => {
      stderrBuf += String(chunk)
      if (stderrBuf.length > 8192) stderrBuf = stderrBuf.slice(-4096)
      if (/\[event\]\s*ready/i.test(stderrBuf) || /"ready"\s*:\s*true/i.test(stderrBuf)) {
        if (!ready) {
          ready = true
          this.readyFired = true
          this.delay = this.restartMinMs
          this.#status('ready')
          try { this.onReady?.() } catch { /* ignore */ }
        }
      }
    })
    handle.done?.then((outcome) => {
      if (this.handle === handle) this.handle = undefined
      if (this.stopped) return
      const detail = `code=${outcome?.exitCode ?? outcome?.signal ?? 'unknown'}`
      this.#status(ready ? 'exited' : 'failed', detail)
      this.#scheduleRestart()
    }, (error) => {
      if (this.handle === handle) this.handle = undefined
      if (this.stopped) return
      this.#status('failed', error?.message ?? String(error))
      this.#scheduleRestart()
    })
  }

  #scheduleRestart() {
    if (this.stopped || this.timer !== undefined) return
    const delay = this.delay
    this.delay = Math.min(this.delay * 2, this.restartMaxMs)
    this.timer = this.scheduler.timeout(() => {
      this.timer = undefined
      if (!this.stopped) this.start()
    }, delay)
  }

  async stop() {
    this.stopped = true
    if (typeof this.timer === 'function') {
      try { this.timer() } catch { /* ignore */ }
      this.timer = undefined
    }
    const handle = this.handle
    this.handle = undefined
    if (handle !== undefined) {
      try { handle.terminate() } catch { /* ignore */ }
      try { await handle.waitForExit(AbortSignal.timeout(3000)) } catch { /* ignore */ }
    }
    this.#status('stopped')
  }
}
