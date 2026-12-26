#!/usr/bin/env node
/**
 * DSH 会话巡检脚本 —— 供主管代理（supervisor）定时调用。
 *
 * 扫描 DSH_HOME/sessions 下所有工作区的会话目录，判定每个会话状态：
 *   running  处于回合中且 10 分钟内有活动
 *   idle     最后事件为 turn/end / session/end-seed（一轮完成，等待下一指令）
 *   stalled  回合中类型是最后事件，但已 2 小时无活动（疑似中断/卡死）
 *   unknown  转录不可读或类型未知
 *
 * 带 --state <file> 时与上次巡检对比：
 *   - 首次运行（state 文件不存在）只建立基线，不标记 notable；
 *   - 之后仅当状态变化或会话新增时标记 notable（供主管判断是否推送飞书）。
 *   - running→idle 视为完成事件：notable 行附 completion 字段
 *     （lastUser=用户最后指令摘要，finalContent=会话最后正文，截断600字）；
 *     主管自己的值班会话（巡检/汇总指令）标记 selfSupervisor，不触发完成通知。
 *
 * 用法:
 *   node patrol.js [--state <file>] [--max-age-days 14] [--all]
 *
 * 默认只盘点「活跃」会话：读取 storages/workspace.json（工作区注册表），
 * 已归档、未挂接任何工作区的会话不计入（--all 恢复全量盘点）。
 * 输出: JSON 到 stdout。
 */
"use strict";
const fs = require("fs");
const path = require("path");
const zlib = require("zlib");
const os = require("os");

const DSH_HOME = process.env.DSH_HOME || path.join(os.homedir(), ".dsh");
const SESSIONS_ROOT = path.join(DSH_HOME, "sessions");
const FRESH_MS = 10 * 60 * 1000;        // 10 分钟内有活动 => running
const STALL_MS = 2 * 60 * 60 * 1000;    // 回合中但 2 小时无活动 => stalled
const MAX_FILE_BYTES = 64 * 1024 * 1024;

const args = process.argv.slice(2);
function opt(name, dflt) {
  const i = args.indexOf("--" + name);
  return i >= 0 && args[i + 1] ? args[i + 1] : dflt;
}
const stateFile = opt("state", null);
const maxAgeMs = Number(opt("max-age-days", "14")) * 24 * 3600 * 1000;
const allFlag = args.includes("--all");

// 活跃过滤：storages/workspace.json 里各工作区 sessionIds 的并集，减去已归档。
// 文件缺失/为空时返回 null（退回全量，行为同旧版）。
function loadActiveIds() {
  if (allFlag) return null;
  try {
    const ws = JSON.parse(fs.readFileSync(path.join(DSH_HOME, "storages", "workspace.json"), "utf8"));
    const archived = new Set((((ws.global || {}).archivedSessionIds) || []).map(String));
    const ids = new Set();
    const tables = (ws.tables || {}).workspaces || {};
    for (const w of Object.values(tables)) for (const id of (w.sessionIds || [])) ids.add(String(id));
    for (const a of archived) ids.delete(a);
    return ids.size ? ids : null;
  } catch { return null; }
}
const activeIds = loadActiveIds();

// 回合进行中的事件类型（最后事件是它们 => 会话在干活或刚干完没落盘）
const MIDTURN = new Set([
  "turn/start", "step/start", "step/end", "tool/call", "tool/result",
  "assistant/attempt", "assistant/message", "request/header", "request/context",
  "agent/inbox/spliced", "system/message", "job/registered", "job/settled",
  "model/selection", "todo/write", "user/message",
]);
// 回合结束类型
const IDLE = new Set(["turn/end", "session/end-seed"]);

function isZstd(buf) {
  return buf.length > 4 && buf[0] === 0x28 && buf[1] === 0xb5 && buf[2] === 0x2f && buf[3] === 0xfd;
}

function decompressMaybe(file) {
  const buf = fs.readFileSync(file);
  if (buf.length > MAX_FILE_BYTES) throw new Error("file too large: " + buf.length);
  return isZstd(buf) ? zlib.zstdDecompressSync(buf) : buf;
}

function findTranscript(dir) {
  let names = [];
  try { names = fs.readdirSync(dir); } catch { return null; }
  const cands = names
    .filter((n) => n.startsWith("session.") && n.includes(".jsonl"))
    .sort();
  return cands.length ? path.join(dir, cands[cands.length - 1]) : null;
}

// assistant/message 可见正文：只取 text 块，跳过 reasoning（内部思考）
function assistantText(d) {
  const m = d && d.data && d.data.message;
  const content = m && m.content;
  if (typeof content === "string") return content;
  if (Array.isArray(content)) {
    const texts = content
      .filter((b) => b && b.type === "text" && typeof b.text === "string")
      .map((b) => b.text);
    if (texts.length) return texts.join("\n");
  }
  if (m && typeof m.text === "string") return m.text;
  return "";
}

// 用户真实指令：跳过系统注入（time-context 等）与 system-reminder 前缀消息
const INJECTED_SOURCE_KINDS = new Set(["time-context"]);
function userText(d) {
  if (d && d.source && typeof d.source.kind === "string" && INJECTED_SOURCE_KINDS.has(d.source.kind)) return "";
  const c = d && d.data && d.data.content;
  let s = "";
  if (typeof c === "string") s = c;
  else if (Array.isArray(c)) {
    s = c.map((b) => (typeof b === "string" ? b : (b && (b.text || b.content)) || "")).join(" ");
  } else if (d && d.data && typeof d.data.text === "string") s = d.data.text;
  s = String(s).trim();
  if (!s || s.startsWith("<system-reminder>")) return "";
  return s;
}

function truncate(s, n) {
  if (!s) return null;
  s = String(s).trim();
  return s.length > n ? s.slice(0, n) + "…(截断)" : s;
}

function parseSession(dir) {
  const out = { dir, sessionId: path.basename(dir) };
  const lock = path.join(dir, "session.lock");
  let lastMs = 0;
  try { lastMs = fs.statSync(lock).mtimeMs; } catch {}
  const zst = findTranscript(dir);
  out.transcript = zst ? path.basename(zst) : null;
  if (zst) {
    try { lastMs = Math.max(lastMs, fs.statSync(zst).mtimeMs); } catch {}
  }

  let cwd = null, title = null, lastType = null, lastUserPreview = null, lastAssistantText = null, lines = 0;
  if (zst) {
    try {
      const buf = decompressMaybe(zst);
      const all = buf.toString("utf8").split("\n").filter(Boolean);
      lines = all.length;
      try {
        const first = JSON.parse(all[0]);
        cwd = first.cwd || null;
        if (first.agentPreset) out.agentPreset = first.agentPreset;
      } catch {}
      // 最后一行：判定类型与时间（跳过无法解析的截断行）
      for (let i = all.length - 1; i >= 0; i--) {
        let d;
        try { d = JSON.parse(all[i]); } catch { continue; }
        if (d.type) lastType = d.type;
        if (d.time) { const ms = Date.parse(d.time); if (!isNaN(ms)) lastMs = Math.max(lastMs, ms); }
        break;
      }
      // 反向扫描：最近的标题 / 用户真实指令 / 助手正文
      let gotTitle = false, gotUser = false, gotAsst = false;
      for (let i = all.length - 1; i >= 0 && !(gotTitle && gotUser && gotAsst); i--) {
        let d;
        try { d = JSON.parse(all[i]); } catch { continue; }
        const t = d.type;
        if (!gotTitle && t === "session/title") {
          const x = d.data;
          const nt = (x && (x.title || x.text)) || (typeof x === "string" ? x : null);
          if (nt) { title = nt; gotTitle = true; }
        }
        if (!gotUser && t === "user/message") {
          const s = userText(d);
          if (s) { lastUserPreview = s.replace(/\s+/g, " ").trim().slice(0, 120); gotUser = true; }
        }
        if (!gotAsst && t === "assistant/message") {
          const s = assistantText(d);
          if (s) { lastAssistantText = s; gotAsst = true; }
        }
      }
      out.transcriptOk = true;
    } catch (e) {
      out.transcriptOk = false;
      out.readError = String((e && e.message) || e).slice(0, 120);
    }
  } else {
    out.transcriptOk = false;
    out.readError = "no transcript file";
  }

  out.lines = lines;
  out.cwd = cwd;
  out.title = title;
  out.lastType = lastType;
  out.lastActivityMs = lastMs || null;
  out.lastActivity = lastMs ? new Date(lastMs).toISOString() : null;
  out.ageMin = lastMs ? Math.round((Date.now() - lastMs) / 60000) : null;

  if (!lastType) out.state = "unknown";
  else if (IDLE.has(lastType)) out.state = "idle";
  else if (MIDTURN.has(lastType)) out.state = (Date.now() - lastMs) < FRESH_MS ? "running" : "stalled";
  else out.state = "unknown";

  if (out.state === "stalled" || out.state === "idle") out.lastUserPreview = lastUserPreview;
  out.lastAssistantText = lastAssistantText;
  return out;
}

function listDirs(root) {
  try {
    return fs.readdirSync(root)
      .filter((n) => { try { return fs.statSync(path.join(root, n)).isDirectory(); } catch { return false; } })
      .sort();
  } catch { return []; }
}

// ---- main ----
const report = {
  generatedAt: new Date().toISOString(),
  dshHome: DSH_HOME,
  activeFiltered: Boolean(activeIds),
  baseline: false,
  workspaces: [],
  summary: {},
  notable: [],
};

let hadState = false;
let prev = {};
if (stateFile) {
  hadState = fs.existsSync(stateFile);
  if (hadState) {
    try { prev = JSON.parse(fs.readFileSync(stateFile, "utf8")).sessions || {}; } catch { prev = {}; }
  }
}

const counts = { running: 0, idle: 0, stalled: 0, unknown: 0, archived: 0, historical: 0 };
const now = Date.now();

for (const ws of listDirs(SESSIONS_ROOT)) {
  const wsPath = path.join(SESSIONS_ROOT, ws);
  const wsr = { workspace: ws, sessions: [] };
  for (const sd of listDirs(wsPath)) {
    if (activeIds && !activeIds.has(sd)) { counts.historical++; continue; }
    const info = parseSession(path.join(wsPath, sd));
    if (!info.lastActivityMs || now - info.lastActivityMs > maxAgeMs) { counts.archived++; continue; }
    const key = ws + "/" + sd;
    const row = {
      key,
      sessionId: sd,
      workspace: info.cwd || ws,
      title: info.title,
      state: info.state,
      ageMin: info.ageMin,
      lastType: info.lastType,
      transcriptOk: info.transcriptOk,
      lastActivity: info.lastActivity,
    };
    if (info.lastUserPreview) row.lastUserPreview = info.lastUserPreview;
    // 主管自己的值班会话（巡检/早汇总/晚汇总指令）不触发完成通知
    const selfSupervisor = /^【DSH(定时巡检|早汇总|晚汇总)】/.test(info.lastUserPreview || "");
    if (selfSupervisor) row.selfSupervisor = true;
    const completed = !!(hadState && prev[key] && prev[key].state === "running" && info.state === "idle");
    if (hadState) {
      const notes = [];
      if (!prev[key]) notes.push("new");
      else if (prev[key].state !== info.state) notes.push("state:" + prev[key].state + "->" + info.state);
      if (notes.length && !(completed && selfSupervisor)) {
        row.notable = notes;
        if (completed) {
          row.completion = {
            lastUser: info.lastUserPreview || null,
            finalContent: truncate(info.lastAssistantText, 600),
          };
        }
        report.notable.push(row);
      }
    } else {
      report.baseline = true;
    }
    wsr.sessions.push(row);
    counts[info.state] = (counts[info.state] || 0) + 1;
  }
  if (wsr.sessions.length) report.workspaces.push(wsr);
}

report.summary = Object.assign({}, counts, { notable: report.notable.length });

if (stateFile) {
  const sessions = {};
  for (const w of report.workspaces) {
    for (const s of w.sessions) sessions[s.key] = { state: s.state, title: s.title, lastActivity: s.lastActivity };
  }
  try {
    fs.mkdirSync(path.dirname(stateFile), { recursive: true });
    fs.writeFileSync(stateFile, JSON.stringify({ updatedAt: report.generatedAt, sessions }, null, 1));
  } catch (e) {
    report.stateWriteError = String((e && e.message) || e).slice(0, 120);
  }
}

console.log(JSON.stringify(report, null, 1));
