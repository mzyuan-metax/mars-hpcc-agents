/**
 * dsh-feishu-assistant — DSH 飞书助手（Host 插件）。
 * 对话式盘点 + 实时监督 + 审批/问题交互卡片。
 * 入口形态：export function apply(ctx, config)（见 references/host-plugin.md）。
 */
import { mkdirSync, readFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { join } from 'node:path'
import { Config, readConfig } from './config.js'
import { Monitor } from './lib/monitor.js'
import { diagLog } from './lib/util.js'

export { Config }
export const inject = ['subprocess', 'sessionController', 'agents']

export function apply(ctx, config) {
  // 配置优先级：插件行配置（patch/面板）> dataDir/config.json > schema 默认值。
  // 本地 bundle 的 patch config 在实测中未能到达 apply，故提供文件覆盖通道
  // （与 dsh-lark-bridge 的 workspaces.json 同思路；文件属插件私有数据，非 profile 配置）。
  const dataDir0 =
    config && typeof config === 'object' && typeof config.dataDir === 'string' && config.dataDir !== ''
      ? config.dataDir
      : join(homedir(), '.dsh', 'feishu-assistant')
  let fileCfg = {}
  try {
    const parsed = JSON.parse(readFileSync(join(dataDir0, 'config.json'), 'utf8'))
    if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) fileCfg = parsed
  } catch { /* 无文件配置 */ }

  const rawRow = () => {
    try { return config && typeof config === 'object' ? { ...config } : {} } catch { return {} }
  }
  // 行配置经 Loader 补全为全字段，且实测 patch 的字符串/数组值可能丢失或变形；
  // 因此只承认「可用的原始值」：非空字符串 / 非空数组 / 布尔 / 数字。
  // 行值不可用（''、[]、null、undefined、对象等）时由 config.json 接管；行值可用时行优先。
  const liveCfg = () => {
    const row = rawRow()
    const merged = { ...row }
    for (const [k, v] of Object.entries(fileCfg)) {
      const rv = merged[k]
      const rowUsable =
        typeof rv === 'string' ? rv !== ''
          : Array.isArray(rv) ? rv.length > 0
            : typeof rv === 'boolean' || typeof rv === 'number'
              ? !(rv === false && v === true)
              : false
      if (!rowUsable) merged[k] = v
    }
    return readConfig(merged)
  }
  const cfg0 = liveCfg()
  if (cfg0.enabled !== true) return

  const base =
    ctx.logger && typeof ctx.logger.info === 'function'
      ? ctx.logger
      : {
          info: (...a) => console.log(...a),
          warn: (...a) => console.warn(...a),
          error: (...a) => console.error(...a),
        }

  const dataDir = cfg0.dataDir || join(homedir(), '.dsh', 'feishu-assistant')
  try { mkdirSync(dataDir, { recursive: true }) } catch { /* ignore */ }

  const monitor = new Monitor({ ctx, getConfig: liveCfg, dataDir, logger: base })
  diagLog(dataDir, {
    ev: 'apply',
    v: 3,
    master: cfg0.masterChatId ? 'set' : 'EMPTY',
    allowed: cfg0.allowedSenderIds.length,
    consumeBotEvents: cfg0.consumeBotEvents,
    debugTestCard: cfg0.debugTestCard,
    fileKeys: Object.keys(fileCfg),
    rowKeys: Object.keys(rawRow()),
    rowMasterProbe: (() => {
      try {
        const rv = config && typeof config === 'object' ? config.masterChatId : undefined
        return typeof rv + ':' + String(rv).slice(0, 36)
      } catch (e) { return 'probe-err:' + String(e && e.message).slice(0, 40) }
    })(),
  })
  ctx.effect(() => monitor.install())
}
