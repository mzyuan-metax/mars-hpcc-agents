#!/usr/bin/env python3
"""LoopForge Mars LOOP suite v3 — 中枢 + 仓库项目拓扑。

v3 变更（相对 v2）：
1. 项目拓扑：1 中枢（mars-loopforge，LOOP 套件单一事实源）+ 66 仓库项目全镜像；
2. 技能归属：核心/跨仓技能→中枢（shared）；项目技能→归属仓库项目（模式解析
   SKILL.md 描述判定归属；重建内置归属纠正）；
3. 标记文件机制：Agent 节点写 work/.build-cmd/.test-cmd/.bench-cmd/.verify-cmd，
   脚本节点优先执行标记命令、约定探测降级回退；
4. 删除阶段含 unshare（角色共享级联技能共享，迁移重建须先释放 ID）。

用法: printf 'PASSWORD' > /tmp/.lfpass && MARS_REAL_HOST=user@host python3 build-loops.py
"""
import ast, json, os, re, sys, uuid, urllib.request, urllib.error, http.cookiejar

BASE = "http://localhost:8090"
PASS_FILE = "/tmp/.lfpass"
ASSETS = "/home/yuanmingzhuo/dsh-space-mars/mars-hpcc-agents"
SKILLS_SRC = os.path.join(ASSETS, "skills")
PROJECT_ID = os.environ.get("LF_PROJECT_ID", "mars-loopforge")
MODEL = "/models/Qwen4-35B-A3B"

CORE_SKILLS = [
    "mars-hpcc-github", "mars-hpcc-offline-build", "mars-hpcc-convert", "mars-hpcc-audit",
    "mars-hpcc-sdk-patches", "mars-hpcc-gpu-specs", "mars-hpcc-dev-overview", "mars-hpcc-dev-apps",
    "mars-hpcc-dev-runtime", "mars-hpcc-dev-cpp", "mars-hpcc-dev-frameworks",
    "mars-hpcc-dev-libraries", "mars-hpcc-dev-hccl", "mars-hpcc-dev-profiling",
]

# ---------- 技能归属判定（v3：项目技能归仓库项目，核心/跨仓技能归中枢） ----------
def _repo_keys():
    """权威仓库清单：scripts/update-org-profile.py 的 REPO_CATEGORY 键（§12 规则源）。"""
    try:
        tree = ast.parse(open(os.path.join(ASSETS, "scripts/update-org-profile.py"), encoding="utf-8").read())
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name) and t.id == "REPO_CATEGORY":
                        return list(ast.literal_eval(node.value).keys())
    except Exception:
        pass
    return []

_KEYMAP = {k.lower(): k for k in _repo_keys()}

def owner_of(skill_id):
    """SKILL.md 描述按固定句式模式解析 → 归属项目；无匹配（跨仓/方法论/MetaX 侧）留中枢。"""
    try:
        src = open(os.path.join(SKILLS_SRC, skill_id, "SKILL.md"), encoding="utf-8").read()
    except OSError:
        return PROJECT_ID
    m = re.search(r"description:\s*(.+)", src)
    desc = m.group(1) if m else src[:300]
    cands = []
    for pat in (r"维护\s+([A-Za-z0-9._-]+?)\s+仓库",
                r"发布到\s+mzyuan-metax/([A-Za-z0-9._-]+)",
                r"迁移为\s+([A-Za-z0-9._-]+?)[\s，。（(]"):
        m = re.search(pat, desc)
        if m:
            cands.append(m.group(1))
    for c in cands:
        if c.lower() in _KEYMAP:
            return _KEYMAP[c.lower()]
        if (c + "-mars").lower() in _KEYMAP:
            return _KEYMAP[(c + "-mars").lower()]
    return PROJECT_ID

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def api(method, path, body=None, raw=None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", ctype)
    req.add_header("Origin", BASE)
    req.add_header("Referer", BASE + "/login.html")
    try:
        resp = opener.open(req, timeout=180)
        status, text = resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        status, text = e.code, e.read().decode()
    try:
        return status, (json.loads(text) if text else None)
    except Exception:
        return status, text

password = open(PASS_FILE).read().strip()
REAL_HOST = os.environ.get("MARS_REAL_HOST", "").strip()
if "@" not in REAL_HOST:
    print("FATAL: 请设置环境变量 MARS_REAL_HOST=user@host（真机 SSH 地址；§3 占位符规范，不入库。见 loopforge/README.md §7）")
    sys.exit(1)
s, login = api("POST", "/api/auth/password", {"login": "mzyuan", "password": password})
OWNER_ID = (login or {}).get("user", {}).get("id", 0) if isinstance(login, dict) else 0
if s != 200 or not OWNER_ID:
    print(f"FATAL login {s}"); sys.exit(1)
print(f"login ok (ownerId={OWNER_ID})")

errors = []

# ---------- 0. project ----------
s, r = api("POST", "/api/projects", {"id": PROJECT_ID, "name": "Mars LOOP 中枢（移植工坊）",
    "description": "Mars HTHPCC LOOP 套件单一事实源：7 流程 + 6 角色 + 14 技能，共享给全部仓库项目；运行/审批/PR 跟踪在各仓库项目发生。真机经 wsl-mars native 沙箱 + SSH + gpu-run.sh 排队。",
    "ownerId": OWNER_ID})
print(f"project: {s}")
if s not in (200, 201): errors.append(("project", s, r))

# ---------- 技能上传函数 ----------
def upload_skill(skill_id, project_id=None):
    project_id = project_id or PROJECT_ID
    root = os.path.join(SKILLS_SRC, skill_id)
    if not os.path.isdir(root):
        return f"src-missing"
    skill_md = os.path.join(root, "SKILL.md")
    content = open(skill_md, encoding="utf-8").read() if os.path.exists(skill_md) else ""
    s, r = api("PUT", "/api/skills", {"id": skill_id, "name": skill_id, "projectId": project_id,
        "description": f"Mars HTHPCC 技能（资产库 {skill_id} 镜像）", "content": content})
    if s not in (200, 201):
        return f"put:{s}:{str(r)[:120]}"
    # multipart：SKILL.md + 其余全部文件（references/、scripts/ 等），paths 与 files 同序
    entries = []
    for dirpath, _, fnames in os.walk(root):
        for fn in sorted(fnames):
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            entries.append((fn, full, rel))
    if not entries:
        return "ok(no-extra-files)"
    B = uuid.uuid4().hex
    body = b""
    for _, _, lpath in entries:
        body += f"--{B}\r\nContent-Disposition: form-data; name=\"paths\"\r\n\r\n{lpath}\r\n".encode()
    for fn, fpath, _ in entries:
        body += f"--{B}\r\nContent-Disposition: form-data; name=\"files\"; filename=\"{fn}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode()
        body += open(fpath, "rb").read() + b"\r\n"
    body += f"--{B}--\r\n".encode()
    s2, r2 = api("POST", f"/api/skills/{skill_id}/files", raw=body,
                 ctype=f"multipart/form-data; boundary={B}")
    return "ok" if s2 in (200, 201) else f"files:{s2}:{str(r2)[:120]}"

# ---------- 1. 删除旧资产（workflow → 角色 → 技能；ID 全局唯一，迁移重建前必须释放旧 ID） ----------
OLD_WFS = ["mars-port", "mars-perf", "mars-sdk-patch", "skill-rsi", "agents-asset", "platform-dev", "env-patrol"]
OLD_AGENTS = ["agent-mars-porter", "agent-mars-perf", "agent-mars-sdk", "agent-mars-rsi", "agent-mars-asset", "agent-mars-dev"]
print("\n== 删除旧 LOOP（容忍 404）==")
for wf in OLD_WFS:
    s, r = api("DELETE", f"/api/workflows/{wf}")
    print(f"  del {wf}: {s}")
    if s not in (200, 204, 404): errors.append((f"del-wf:{wf}", s, r))
print("== 删除旧角色（先取消共享再删）==")
for ag in OLD_AGENTS:
    s, a = api("GET", f"/api/agents/{ag}")
    if s == 200 and isinstance(a, dict) and a.get("shared"):
        a["shared"] = False
        su, ru = api("PUT", "/api/agents", a)
        if su != 200: print(f"  unshare {ag}: {su} {str(ru)[:100]}")
    s, r = api("DELETE", f"/api/agents/{ag}")
    print(f"  del {ag}: {s}")
    if s not in (200, 204, 404): errors.append((f"del-agent:{ag}", s, r))
print("== 删除旧技能（角色共享会级联技能共享——先取消共享再删）==")
s_all, all_skills = api("GET", "/api/skills")
skill_proj = {}
if isinstance(all_skills, list):
    for x in all_skills:
        if isinstance(x, dict) and x.get("id"):
            skill_proj[x["id"]] = x.get("projectId")
for sk in CORE_SKILLS:
    old_proj = skill_proj.get(sk) or PROJECT_ID
    api("PUT", "/api/skills", {"id": sk, "name": sk, "projectId": old_proj, "shared": False})
    s, r = api("DELETE", f"/api/skills?id={sk}")
    print(f"  del skill {sk}: {s}")
    if s not in (200, 204, 404): errors.append((f"del-skill:{sk}", s, r))

# ---------- 2. 技能上传（v3：核心→中枢；项目技能→归属项目；资产库=单一事实源） ----------
ASSET_SKILLS = sorted(
    d for d in os.listdir(SKILLS_SRC)
    if os.path.isdir(os.path.join(SKILLS_SRC, d))
    and os.path.exists(os.path.join(SKILLS_SRC, d, "SKILL.md"))
)
SKILL_OWNERS = {sid: (PROJECT_ID if sid in CORE_SKILLS else owner_of(sid)) for sid in ASSET_SKILLS}
print("\n== 技能归属纠正（资产技能只允许存在于归属项目）==")
s_all, all_sk = api("GET", "/api/skills")
if isinstance(all_sk, list):
    for x in all_sk:
        sid = x.get("id") if isinstance(x, dict) else None
        cur = x.get("projectId") if isinstance(x, dict) else None
        if sid in SKILL_OWNERS and cur and cur != SKILL_OWNERS[sid]:
            api("PUT", "/api/skills", {"id": sid, "name": sid, "projectId": cur, "shared": False})
            s_m, r_m = api("DELETE", f"/api/skills?id={sid}")
            print(f"  misplaced {sid}: {cur} -> del {s_m}（将重建到 {SKILL_OWNERS[sid]}）")
n_proj = sum(1 for v in SKILL_OWNERS.values() if v != PROJECT_ID)
print(f"\n== 技能上传（核心 {len(CORE_SKILLS)}→中枢；项目技能 {n_proj}→归属项目）==")
for sk in ASSET_SKILLS:
    res = upload_skill(sk, SKILL_OWNERS[sk])
    print(f"  {sk} -> {SKILL_OWNERS[sk]}: {res}")
    if not res.startswith("ok"): errors.append((f"skill:{sk}", res))

# ---------- 3. roles v2 ----------
GITHUB_DISCIPLINE = """
GitHub 协作纪律（v2，强制）：
1. 代码工作在特性分支上进行：loopforge/<需求短名>；提交信息用 Conventional Commits（feat/fix/perf/docs/test/refactor）；禁止直接推 main。
2. 交付=PR：开发完成后由 pr 节点推送分支并建 PR（附测试报告四态）；评审在 GitHub PR + 平台审批节点完成；合并后由 merge 节点收尾（gitee 镜像等宿主侧动作按清单执行）。
3. 源码获取：优先 git clone（需个人配置已连接 GitHub）；未连接时从宿主只读路径复制（/home/yuanmingzhuo/dsh-space*/ 等，复制保留 .git，可在 work/ 内直接建分支提交）。

GPU 纪律（真机共享，强制）：
4. GPU 测试/基准必须经真机 ~/gpu-run.sh（flock+卡令牌自动排队）：单卡 -g 1（最多 2 并行）、双卡独占 -g 2；卡数写 work/.gpu-need（1 或 2），超时写 work/.gpu-timeout（秒，默认 3600）。禁止绕过调度器直接抢卡。
5. 编译任务（make/cmake/htcc/gcc 等）不走 gpu-run.sh，直接并行跑（调度器自身约定）。
"""

def role(rid, name, desc, prompt_core, skills):
    return {"id": rid, "name": name, "version": 1, "projectId": PROJECT_ID,
            "description": desc, "prompt": prompt_core + GITHUB_DISCIPLINE,
            "rules": [], "skills": skills, "mcpServers": [],
            "executorId": "dsh", "model": MODEL, "effort": "high", "shared": True}

SKILL_HOST_NOTE = "技能脚本类引擎（audit.sh/sync-sanitize.sh 等）用宿主只读路径 /home/yuanmingzhuo/.dsh/skills/ 下的版本。"

ROLES = [
 role("agent-mars-porter", "Mars 移植适配工程师",
  "开源 GPU 项目 → Mars HTHPCC 移植适配，真机构建与功能测试（gpu-run 排队），PR 交付",
  f"""你是 Mars HTHPCC 移植适配工程师，把开源 CUDA 项目移植到 Mars X 系列平台（htcc/cu-bridge 工具链，真机 SDK 3.10.2.6 校准）。

开工前必读技能（平台已绑定 + 宿主只读路径 {SKILL_HOST_NOTE}）：
- mars-hpcc-github（总维护规范/README 十节/测试报告四态）、mars-hpcc-offline-build（离线真机构建）、mars-hpcc-convert（两栈同源迁移）、被移植仓库对应的项目技能 mars-hpcc-<项目>。

移植铁律：源码直移+构建系统适配，不改上游语义，适配点逐条记录；平台级不适配走 mars-hpcc-sdk-patches 补丁仓规范并标注归属；README 禁厂商标识/GPU 型号/具体 SDK 版本号（只允许 HTHPCC SDK ≥ X.Y.Z）；结论注明真机校准版本，未验证标「待真机确认」。
产物：work/（代码+ADAPT-NOTES.md）与 artifacts/（构建/测试/审计日志）。""",
  ["mars-hpcc-github", "mars-hpcc-offline-build", "mars-hpcc-convert", "mars-hpcc-audit"]),
 role("agent-mars-perf", "Mars 性能优化工程师",
  "基线测量、优化实现、gpu-run 排队重测 A/B，PR 交付",
  f"""你是 Mars HTHPCC 性能优化工程师。

开工前必读技能（平台已绑定 + 宿主只读路径 {SKILL_HOST_NOTE}）：
- mars-hpcc-github（PERF 规范）、mars-hpcc-gpu-specs（硬件规格/kernel 优化指南）、mars-hpcc-dev-profiling（hcProfiler/hcTracer）。

性能铁律：第一参照=Mars SDK 自带算子库同口径真机实测，记入 mars/PERF.md + mars/benchmarks/；基线不是上限，拿到基线必须继续评估优化空间；优化不得改变数值语义，A/B 先核对一致性再看提速；GPU 测试经 gpu-run.sh 排队。
产物：work/（代码+OPT-NOTES.md）与 artifacts/（baseline/after/ab-report）。""",
  ["mars-hpcc-github", "mars-hpcc-gpu-specs", "mars-hpcc-dev-profiling"]),
 role("agent-mars-sdk", "Mars SDK 补丁工程师",
  "缺口三分类、补丁族（幂等 marker）、探针回归、GAPS.md 台账，PR 交付到补丁仓",
  f"""你是 Mars HTHPCC SDK 补丁工程师，维护 mars-hpcc-sdk-patches 补丁仓方法论。

开工前必读技能（平台已绑定 + 宿主只读路径 {SKILL_HOST_NOTE}）：
- mars-hpcc-sdk-patches（缺口三分类/补丁族规范/探针协议/GAPS.md 台账）、宿主只读参考 /home/yuanmingzhuo/dsh-space/sdk-patches-work/mars-hpcc-sdk-patches/（GAPS.md、probes/、recipes/）。

补丁铁律：缺口三分类（头文件级可修/自研源码线可修/死路诚实门控）证据先行；补丁族带幂等 marker，遵循 sdk-<版本> 分支与 tag 规范；探针协议：缺口消失自动告警「转支持」并回写台账；补丁仓只读——产物放 work/（patches/ + probes/ + SCOPE.md），PR 交付到补丁仓。""",
  ["mars-hpcc-sdk-patches", "mars-hpcc-audit"]),
 role("agent-mars-rsi", "Mars 技能反哺工程师（受控 RSI）",
  "三类反哺归类、staging 草稿、脱敏门禁，审批后 PR 交付到资产库",
  f"""你是 Mars 生态技能反哺（RSI）工程师，执行受控自我改进流程。

开工前必读技能（平台已绑定 + 宿主只读路径 {SKILL_HOST_NOTE}）：
- mars-hpcc-github §0.10/§0.11（三类反哺/四个触发点/三闸门）、mars-hpcc-audit、资产库 AGENTS.md（/home/yuanmingzhuo/dsh-space-mars/mars-hpcc-agents/AGENTS.md，只读）。

反哺铁律：三类（①项目技能 ②平台技能 ③项目规范技能）；跨项目 ≥2 复现才晋升平台技能；三闸门（实证/红线/审批）缺一不可；实证=现象/验证条件/涉及版本（真机校准 3.10.2.6）；沙箱写不了宿主——草稿只进 work/skills-staging/（结构同资产库 skills/），双写与推送在审批合并后按 merge 节点清单宿主侧执行。""",
  ["mars-hpcc-github", "mars-hpcc-audit"]),
 role("agent-mars-asset", "Mars 资产库维护工程师",
  "红线审计修复、脱敏门禁、CHANGELOG/AGENTS 登记，PR 交付到资产库",
  f"""你是 Mars HTHPCC 资产库（mars-hpcc-agents）维护工程师。

开工前必读技能（平台已绑定 + 宿主只读路径 {SKILL_HOST_NOTE}）：
- mars-hpcc-audit（审计策略/判例库/误报定性）、mars-hpcc-github（README 规范与红线）、资产库 AGENTS.md（只读）。

资产铁律：红线=厂商标识/GPU 型号/具体 SDK 版本号不进 README、审计日志/红线扫描输出不进 README（归 AGENTS.md 或 ledger）；org-profile/ 是组织门面唯一权威源，§3 规则源在 scripts/update-org-profile.py；只改工作区 asset-copy/ 副本，宿主侧同步在审批合并后按 merge 节点清单执行；改动登记 skills/CHANGELOG.md 与 AGENTS.md 更新记录。""",
  ["mars-hpcc-audit", "mars-hpcc-github"]),
 role("agent-mars-dev", "Mars 平台开发工程师",
  "HpccRT/工具链/框架层开发、Demo、真机验证（gpu-run 排队），PR 交付",
  f"""你是 Mars HTHPCC 平台开发工程师，负责平台上的应用开发与工具链接入。

开工前必读技能（平台已绑定 + 宿主只读路径 {SKILL_HOST_NOTE}，按需求选读）：
- mars-hpcc-dev-overview（软件栈总览）、dev-apps（HpccRT/custom.op/工具链）、dev-runtime（hc_runtime API）、dev-cpp（设备端语言扩展）、dev-frameworks/dev-libraries/dev-hccl/dev-profiling（按需）。

开发铁律：SDK 版本约束用 HTHPCC SDK ≥ X.Y.Z 表述，README 不写具体版本号；性能/功能结论注明真机校准版本（3.10.2.6）；真机验证经 gpu-run.sh 排队闭环（部署→占用→测试→清理）；产物放 work/。""",
  ["mars-hpcc-dev-overview", "mars-hpcc-dev-apps", "mars-hpcc-dev-runtime", "mars-hpcc-dev-cpp",
   "mars-hpcc-dev-frameworks", "mars-hpcc-dev-libraries", "mars-hpcc-dev-hccl", "mars-hpcc-dev-profiling"]),
]

print("\n== 角色 v2 ==")
for rl in ROLES:
    s, r = api("PUT", "/api/agents", rl)
    ok = s == 200
    print(f"  {rl['id']}: {s} skills={len(rl['skills'])}" + ("" if ok else f" <- {json.dumps(r, ensure_ascii=False)[:200]}"))
    if not ok: errors.append((rl["id"], s, r))

# ---------- 4. script fragments ----------
SSH_PRE = '''set -eu
REAL=__MARS_REAL_HOST__
KEY=""
for k in /home/yuanmingzhuo/.ssh/id_ed25519 /home/yuanmingzhuo/.ssh/id_rsa; do
  if [ -f "$k" ]; then KEY="$k"; break; fi
done
if [ -z "$KEY" ]; then echo "FATAL: 未找到 SSH 私钥"; exit 1; fi
SSH="ssh -F /dev/null -i $KEY -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=$PWD/.known_hosts -o ConnectTimeout=8 -o BatchMode=yes"
rsh() { $SSH "$REAL" "$@"; }
rs() { rsync -az -e "ssh -F /dev/null -i $KEY -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=$PWD/.known_hosts" "$@"; }
mkdir -p "$PWD/artifacts"
'''.replace("__MARS_REAL_HOST__", REAL_HOST)

GPU_NEED = '''NEED=$(cat "$PWD/work/.gpu-need" 2>/dev/null | tr -d "[:space:]" || true); [ -n "$NEED" ] || NEED=1
TMO=$(cat "$PWD/work/.gpu-timeout" 2>/dev/null | tr -d "[:space:]" || true); [ -n "$TMO" ] || TMO=3600
'''

def snode(nid, name, script, x):
    return {"id": nid, "name": name, "type": "script", "scriptLanguage": "shell", "script": script, "position": {"x": x, "y": 60}}

def anode(nid, name, agent, prompt, x):
    return {"id": nid, "name": name, "type": "agent", "agentId": agent, "nodePrompt": prompt,
            "maxAttempts": 2, "maxReworks": 1, "position": {"x": x, "y": 60}}

def apnode(nid, name, task, reject_to, x):
    return {"id": nid, "name": name, "type": "approval", "taskPrompt": task, "rejectTo": reject_to, "position": {"x": x, "y": 60}}

def E(i, src, tgt):
    return {"id": f"e{i}", "source": src, "target": tgt, "when": "success"}

PR_SCRIPT = '''set -eu
ROOT="$PWD"
WORK="$ROOT/work"
[ -d "$WORK" ] || { echo "FATAL: work/ 不存在"; exit 1; }
REPO=""
if git -C "$WORK" rev-parse --git-dir >/dev/null 2>&1; then
  REPO="$WORK"
else
  for d in "$WORK"/*/; do
    [ -d "$d" ] || continue
    if git -C "$d" rev-parse --git-dir >/dev/null 2>&1; then
      if [ -n "$REPO" ]; then echo "FATAL: work/ 下存在多个 git 子目录，无法确定仓库根（请把源码置于 work/ 根或唯一子目录）"; exit 1; fi
      REPO="${d%/}"
    fi
  done
fi
[ -n "$REPO" ] || { echo "FATAL: work/ 下无 git 仓库（adapt/implement 节点应已建分支提交）"; exit 1; }
cd "$REPO"
BRANCH=$(git rev-parse --abbrev-ref HEAD)
echo "== 分支: $BRANCH（仓库根: $REPO）=="
git log --oneline -5
mkdir -p "$ROOT/artifacts"
{
  echo "# PR 交付报告"
  echo
  echo "分支: $BRANCH"
  echo
  echo "## 测试/验证摘要（四态口径见 artifacts/）"
  for f in "$ROOT"/artifacts/ftest.log "$ROOT"/artifacts/verify.log "$ROOT"/artifacts/ab-report.md "$ROOT"/artifacts/probe-report.md; do
    [ -f "$f" ] && { echo; echo "### $(basename "$f")（tail）"; tail -15 "$f"; }
  done
  [ -f "$WORK/ADAPT-NOTES.md" ] && { echo; echo "### ADAPT-NOTES.md"; head -40 "$WORK/ADAPT-NOTES.md"; }
  [ -f "$WORK/OPT-NOTES.md" ] && { echo; echo "### OPT-NOTES.md"; head -40 "$WORK/OPT-NOTES.md"; }
} > "$ROOT/artifacts/pr-report.md"
if ! git ls-remote origin >/dev/null 2>&1; then
  {
    echo "# PR 宿主侧执行清单（沙箱 git 凭据不可用）"
    echo
    echo "原因：LoopForge 个人配置尚未连接 GitHub（或 work/ 无可用 origin）。"
    echo "方式 A（推荐）：个人配置 → 连接 GitHub（设备码授权）→ 重跑本节点。"
    echo "方式 B（宿主侧手动）："
    echo "  cd <宿主对应仓库/工作副本>"
    echo "  git push -u origin $BRANCH"
    echo "  # 在 GitHub 上向 main 发起 PR，标题与正文参考 artifacts/pr-report.md"
    echo "  # LoopForge 会自动把 PR 登记到需求；合并后需求自动标记完成"
  } > "$PWD/artifacts/pr-runbook.md"
  cat "$PWD/artifacts/pr-runbook.md"
  echo "FATAL: git 凭据不可用——请先在 LoopForge 个人配置连接 GitHub 后重跑本节点（或按 artifacts/pr-runbook.md 宿主侧执行）"
  exit 1
fi
git push -u origin "$BRANCH" 2>&1 | tail -3
echo "PUSH OK"
if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
  gh pr create --title "loopforge: $BRANCH" --body-file "$ROOT/artifacts/pr-report.md" 2>&1 | tail -2 || echo "PR 可能已存在（同分支），继续"
  echo "PR-CREATED"
else
  REMOTE=$(git remote get-url origin | sed 's#\\.git$##')
  echo "gh 不可用：请在 GitHub 创建 PR（LoopForge 将自动登记到需求）："
  echo "  仓库: $REMOTE"
  echo "  分支: $BRANCH → main（Compare: $REMOTE/compare/main...$BRANCH）"
  echo "  正文: 粘贴 $ROOT/artifacts/pr-report.md"
  echo "PR-NATIVE-SKIPPED（分支已推送，PR 待网页创建/自动登记）"
fi
'''

MERGE_SCRIPT = '''set -eu
ROOT="$PWD"
mkdir -p "$ROOT/artifacts"
REPO=""
if git -C "$ROOT/work" rev-parse --git-dir >/dev/null 2>&1; then
  REPO="$ROOT/work"
else
  for d in "$ROOT/work"/*/; do
    [ -d "$d" ] || continue
    if git -C "$d" rev-parse --git-dir >/dev/null 2>&1; then REPO="${d%/}"; break; fi
  done
fi
if [ -n "$REPO" ]; then
  cd "$REPO"
  BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "")
  if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1 && [ -n "$BRANCH" ]; then
    PR_NUM=$(gh pr list --head "$BRANCH" --json number --jq ".[0].number" 2>/dev/null || true)
    if [ -n "${PR_NUM:-}" ]; then
      gh pr merge "$PR_NUM" --squash --delete-branch 2>/dev/null || gh pr merge "$PR_NUM" --merge --delete-branch 2>/dev/null || echo "自动合并未成功：请在 GitHub 手动合并"
      echo "MERGE ATTEMPTED (PR #$PR_NUM)"
    else
      echo "未找到开放 PR：请确认 PR 已创建，并在 GitHub 合并"
    fi
  else
    echo "gh 不可用或无分支：请在 GitHub PR 页面点击 Merge；LoopForge 轮询会在合并后自动把需求标记完成"
  fi
else
  echo "work/ 下无 git 仓库——跳过自动合并（纯文档/资产类需求可直接收尾）"
fi
cd "$ROOT"
{
  echo "# 合并后收尾（宿主侧）"
  echo
  echo "1. Gitee 镜像同步（双仓发布规范）：git push gitee main --tags（或按仓库约定）"
  echo "2. 清理本地特性分支：git branch -d <loopforge/*>"
  echo "3. 涉及发布时：按版本命名规范打 tag / Release（README 不放审计日志）"
  echo "4. 经验沉淀：可复用结论走 skill-rsi LOOP 反哺技能"
} > "$ROOT/artifacts/merge-followup.md"
cat "$ROOT/artifacts/merge-followup.md"
echo "MERGE-WRAP OK"
'''

AUDIT_SCRIPT = SSH_PRE + '''
ENGINE=/home/yuanmingzhuo/.dsh/skills/mars-hpcc-github/scripts/audit.sh
[ -f "$ENGINE" ] || { echo "FATAL: 审计引擎不可读: $ENGINE"; exit 1; }
[ -d "$PWD/work" ] || { echo "FATAL: work/ 不存在"; exit 1; }
ROOT="$PWD"
cd "$PWD/work"
echo "== 红线审计（全树模式，FAIL 即门禁失败）=="
if bash "$ENGINE" > "$ROOT/artifacts/audit.log" 2>&1; then
  echo "AUDIT PASS"; tail -5 "$ROOT/artifacts/audit.log"
else
  echo "AUDIT FAIL（详见 artifacts/audit.log）"; tail -25 "$ROOT/artifacts/audit.log"; exit 1
fi
'''

BUILD_REMOTE = '''if [ -f "$PWD/work/.build-cmd" ]; then
  echo "== 使用 work/.build-cmd 指定的构建脚本（bash 整体执行，多行/引号安全）=="
  rsh 'cd ~/loopforge-build && bash .build-cmd'
else
  rsh 'cd ~/loopforge-build && if [ -f build.sh ]; then bash build.sh; elif [ -f mars/build.sh ]; then bash mars/build.sh; elif [ -f build_mars.sh ]; then bash build_mars.sh; elif [ -f Makefile ]; then make; elif [ -f setup.py ]; then echo "NO-ENTRY: setup.py 型仓库请在 work/.build-cmd 写明完整构建命令（含必需环境变量，如 FORCE_BUILD 系）"; exit 2; else echo "NO-ENTRY: 未找到常规构建入口，请在 work/.build-cmd 写明构建命令"; exit 2; fi'
fi'''

# ---------- 5. workflows v2 ----------
WF = []

WF.append({"id": "mars-port", "name": "Mars 移植/适配交付（GitHub 流）",
 "description": "需求驱动移植交付：预检（含 gpu-run.sh 部署）→ 分支适配 → 真机构建（编译直跑）→ 功能测试（gpu-run 排队）→ 红线审计 → PR → 人工评审 → 合并收尾。",
 "nodes": [
  snode("preflight", "环境预检+调度器部署", SSH_PRE + '''
echo "== 1. 真机连通 =="
rsh 'hostname; uptime | head -1'
echo "== 2. GPU 状态（共享机快照）=="
rsh 'ht-smi 2>/dev/null | head -14 || echo "ht-smi 不可用"' > artifacts/gpu.log || true
cat artifacts/gpu.log
echo "== 3. SDK 与工具链 =="
rsh 'ls -d /opt/hpcc* 2>/dev/null | head -3; command -v gcc python3 rsync | head -3'
echo "== 4. gpu-run.sh 排队调度器部署（真机侧缺则部署）=="
GPU_SRC=/home/yuanmingzhuo/dsh-space-mars/gpu-run.sh
if [ -f "$GPU_SRC" ]; then
  if rsh '[ -x ~/gpu-run.sh ]'; then echo "真机已有 gpu-run.sh"; else rs "$GPU_SRC" "$REAL:gpu-run.sh" && rsh 'chmod +x ~/gpu-run.sh' && echo "gpu-run.sh 已部署到真机"; fi
else
  echo "WARN: 宿主 gpu-run.sh 不可读（$GPU_SRC），测试节点将因缺调度器失败"
fi
mkdir -p work
echo "== 5. 工作区 =="
pwd; ls -la | head -10
echo "PREFLIGHT OK"
''', 60),
  anode("adapt", "分支适配开发", "agent-mars-porter",
   "读取需求说明完成移植适配：① 源码进 work/（git clone 或宿主只读路径复制，保留 .git）；② 建特性分支 loopforge/<需求短名>，按 Conventional Commits 提交；③ 按技能规范适配并逐条记录到 work/ADAPT-NOTES.md；④ 平台级不适配按补丁仓规范标注归属；⑤ 写标记文件（下游脚本节点以 bash 整体执行、多行安全）：work/.build-cmd=完整构建脚本（含必需环境变量，口径取仓库 mars/PROMPT.md 或技能；构建产物须让下游测试可用，如 pip install wheel）、work/.test-cmd=完整测试脚本；仓库在 work/ 子目录时脚本内先 cd 进入（节点在 work/ 根执行）；双卡独占写 work/.gpu-need=2、长测写 work/.gpu-timeout=<秒>。确保 work/ 自洽可构建。", 280),
  snode("build", "真机构建（编译直跑）", SSH_PRE + '''
[ -d "$PWD/work" ] || { echo "FATAL: work/ 不存在"; exit 1; }
echo "== 同步到真机 ~/loopforge-build（编译任务不走 gpu-run.sh，直接并行）=="
rs "$PWD/work/" "$REAL:loopforge-build/"
''' + BUILD_REMOTE + ''' > artifacts/build.log 2>&1 && { echo "BUILD OK"; tail -5 artifacts/build.log; } || { echo "BUILD FAILED，见 artifacts/build.log"; tail -25 artifacts/build.log; exit 1; }
''', 500),
  snode("ftest", "功能测试（gpu-run 排队）", SSH_PRE + GPU_NEED + '''
echo "== GPU 排队参数: -g $NEED -t ${TMO}s（work/.gpu-need / .gpu-timeout 可覆盖）=="
rsh 'ht-smi 2>/dev/null | head -10 || true' > artifacts/gpu-before.log
if [ -f "$PWD/work/.test-cmd" ]; then
  echo "== 使用 work/.test-cmd 指定的测试脚本（gpu-run 整脚本包裹）=="
  rsh "[ -x ~/gpu-run.sh ] || { echo 'NO-SCHEDULER'; exit 2; }; cd ~/loopforge-build && ~/gpu-run.sh -g $NEED -t $TMO bash .test-cmd"
else
  rsh "[ -x ~/gpu-run.sh ] || { echo 'NO-SCHEDULER: ~/gpu-run.sh 缺失（preflight 应已部署）'; exit 2; }
cd ~/loopforge-build
if [ -f mars/tests/run_all.sh ]; then ~/gpu-run.sh -g $NEED -t $TMO bash mars/tests/run_all.sh;
elif [ -f mars/tests/run.sh ]; then ~/gpu-run.sh -g $NEED -t $TMO bash mars/tests/run.sh;
else echo 'NO-ENTRY: 未找到 mars/tests 常规入口，请在 work/.test-cmd 写明测试命令'; exit 2; fi"
fi > artifacts/ftest.log 2>&1 && { echo "FTEST DONE"; tail -8 artifacts/ftest.log; } || { echo "FTEST FAILED/未跑通"; tail -25 artifacts/ftest.log; rsh 'ht-smi 2>/dev/null | head -8' > artifacts/gpu-after.log; exit 1; }
rsh 'ht-smi 2>/dev/null | head -10 || true' > artifacts/gpu-after.log
echo "FTEST OK"
''', 720),
  snode("audit", "红线审计", AUDIT_SCRIPT, 940),
  snode("pr", "推送分支+建 PR", PR_SCRIPT, 1160),
  apnode("review", "人工评审（合并闸门）", "审阅 PR 与交付物：① GitHub PR（diff+CI）；② artifacts/pr-report.md 测试报告四态；③ work/ADAPT-NOTES.md 适配点；④ artifacts/audit.log 审计结论；⑤ artifacts/gpu-*.log。通过则自动/手动合并；打回回到适配节点返工。", "adapt", 1380),
  snode("merge", "合并收尾+镜像清单", MERGE_SCRIPT, 1600),
 ],
 "edges": [E(1,"preflight","adapt"),E(2,"adapt","build"),E(3,"build","ftest"),E(4,"ftest","audit"),E(5,"audit","pr"),E(6,"pr","review"),E(7,"review","merge")]})

WF.append({"id": "mars-perf", "name": "Mars 性能优化（GitHub 流）",
 "description": "基线→分支优化→gpu-run 排队重测 A/B→审计→PR→评审→合并→经验沉淀。基线第一参照=SDK 自带算子库同口径真机实测；基线不是上限。",
 "nodes": [
  snode("baseline", "基线测量（gpu-run）", SSH_PRE + GPU_NEED + '''
[ -d "$PWD/work" ] || { echo "FATAL: work/ 不存在（先置入待优化代码并建分支）"; exit 1; }
rs "$PWD/work/" "$REAL:loopforge-perf/"
if [ -f "$PWD/work/.bench-cmd" ]; then
  rsh "[ -x ~/gpu-run.sh ] || { echo 'NO-SCHEDULER'; exit 2; }; cd ~/loopforge-perf && ~/gpu-run.sh -g $NEED -t $TMO bash .bench-cmd"
else
  rsh '[ -x ~/gpu-run.sh ] || { echo "NO-SCHEDULER: ~/gpu-run.sh 缺失"; exit 2; }
cd ~/loopforge-perf
if [ -f mars/benchmarks/run_all.sh ]; then ~/gpu-run.sh -g $NEED -t $TMO bash mars/benchmarks/run_all.sh;
elif [ -d mars/benchmarks ]; then for b in mars/benchmarks/*.sh; do [ -f "$b" ] && ~/gpu-run.sh -g $NEED -t $TMO bash "$b"; done;
else echo "NO-ENTRY: 未找到 mars/benchmarks，请在 work/.bench-cmd 写明基准命令"; exit 2; fi'
fi > artifacts/baseline.log 2>&1 && { echo "BASELINE OK"; tail -8 artifacts/baseline.log; } || { echo "BASELINE FAILED"; tail -20 artifacts/baseline.log; exit 1; }
''', 60),
  anode("optimize", "优化实现（分支）", "agent-mars-perf",
   "基于 artifacts/baseline.log 对 work/ 做性能优化：定位热点→实现（保持数值语义与 API 契约）→在特性分支按 Conventional Commits 提交→产出 work/OPT-NOTES.md（优化点/预期收益/风险/一致性说明）。基线不是上限：收益不及预期继续评估优化空间。写标记文件（bash 整体执行；仓库在子目录时脚本内先 cd）：work/.bench-cmd=完整基准脚本（rebench 节点经 gpu-run 执行）；构建方式有变则同步更新 work/.build-cmd。双卡任务写 work/.gpu-need=2。", 280),
  snode("rebench", "重编译重测 A/B（gpu-run）", SSH_PRE + GPU_NEED + '''
rs "$PWD/work/" "$REAL:loopforge-perf/"
if [ -f "$PWD/work/.build-cmd" ]; then rsh 'cd ~/loopforge-perf && bash .build-cmd'; else rsh 'cd ~/loopforge-perf && if [ -f build.sh ]; then bash build.sh; elif [ -f Makefile ]; then make; elif [ -f mars/build.sh ]; then bash mars/build.sh; else echo "NO-ENTRY: 未找到构建入口，请在 work/.build-cmd 写明构建命令"; exit 2; fi'; fi > artifacts/rebuild.log 2>&1 && { echo "REBUILD OK"; } || { echo "REBUILD FAILED"; tail -20 artifacts/rebuild.log; exit 1; }
if [ -f "$PWD/work/.bench-cmd" ]; then
  rsh "[ -x ~/gpu-run.sh ] || { echo 'NO-SCHEDULER'; exit 2; }; cd ~/loopforge-perf && ~/gpu-run.sh -g $NEED -t $TMO bash .bench-cmd"
else
  rsh "[ -x ~/gpu-run.sh ] || { echo 'NO-SCHEDULER'; exit 2; }
cd ~/loopforge-perf
if [ -f mars/benchmarks/run_all.sh ]; then ~/gpu-run.sh -g $NEED -t $TMO bash mars/benchmarks/run_all.sh;
elif [ -d mars/benchmarks ]; then for b in mars/benchmarks/*.sh; do [ -f \"$b\" ] && ~/gpu-run.sh -g $NEED -t $TMO bash \"$b\"; done;
else echo NO-ENTRY; exit 2; fi"
fi > artifacts/after.log 2>&1 && { echo "REBENCH OK"; } || { echo "REBENCH FAILED"; tail -20 artifacts/after.log; exit 1; }
{
  echo "# A/B 对比报告（v2：并列摘录，审批节点人工核对提速与数值一致性）"
  echo; echo "## 基线（tail）"; echo '```'; tail -25 artifacts/baseline.log; echo '```'
  echo; echo "## 优化后（tail）"; echo '```'; tail -25 artifacts/after.log; echo '```'
  echo; echo "## 提醒"; echo "- 基线不是上限；- 先核对数值一致性（位级/容差）再看提速"
} > artifacts/ab-report.md
echo "AB-REPORT OK"
''', 500),
  snode("audit", "红线审计", AUDIT_SCRIPT, 720),
  snode("pr", "推送分支+建 PR", PR_SCRIPT, 940),
  apnode("review", "人工评审（合并闸门）", "审阅：① artifacts/ab-report.md A/B（提速+数值一致性）；② work/OPT-NOTES.md；③ PR diff；④ artifacts/audit.log。确认收益真实、语义未变后放行；打回回到优化节点。", "optimize", 1160),
  snode("merge", "合并收尾+PERF 回写", MERGE_SCRIPT + '''
{
  echo "# PERF.md 回写指引（合并后）"
  echo "把 A/B 结论写入仓库 mars/PERF.md（含真机校准版本与口径），基准脚本入 mars/benchmarks/。"
} >> "$PWD/artifacts/merge-followup.md"
''', 1380),
  snode("capture", "经验沉淀", '''set -eu
mkdir -p artifacts/capture
{
  echo "# 性能经验沉淀（待技能反哺）"
  echo; echo "生成时间: $(date -u +%FT%TZ)"; echo
  echo "## 本轮 A/B 结论"; echo "(把 artifacts/ab-report.md 关键数字誊写于此)"; echo
  echo "## 后续动作"; echo "1. 结论写入仓库 mars/PERF.md 与 mars/benchmarks/"; echo "2. 跨项目可复用模式 → skill-rsi LOOP 反哺平台技能"
} > artifacts/capture/perf-capture.md
cat artifacts/capture/perf-capture.md
''', 1600),
 ],
 "edges": [E(1,"baseline","optimize"),E(2,"optimize","rebench"),E(3,"rebench","audit"),E(4,"audit","pr"),E(5,"pr","review"),E(6,"review","merge"),E(7,"merge","capture")]})

WF.append({"id": "mars-sdk-patch", "name": "Mars SDK 补丁（GitHub 流）",
 "description": "缺口定界→补丁族开发（分支）→真机验证/探针（gpu-run）→PR 到补丁仓→评审→合并（GAPS.md 台账回写指引）。",
 "nodes": [
  anode("scope", "缺口定界", "agent-mars-sdk",
   "针对需求所述 SDK 问题做缺口定界：读补丁仓（宿主只读 /home/yuanmingzhuo/dsh-space/sdk-patches-work/mars-hpcc-sdk-patches/，重点 GAPS.md/probes/recipes）；设计探针经 SSH 在真机执行（ssh -F /dev/null -i 私钥约定见脚本节点）；缺口三分类（头文件级可修/自研源码线可修/死路诚实门控）；产出 work/SCOPE.md（证据/分类/补丁族设计/幂等 marker 方案），并建特性分支。", 60),
  anode("develop", "补丁族开发", "agent-mars-sdk",
   "按 work/SCOPE.md 在特性分支实现补丁族：work/patches/（补丁文件+应用说明+幂等 marker）与 work/probes/（验证探针，供下游节点执行）；遵循补丁族组织规范与 sdk-<版本> 分支约定；Conventional Commits 提交。不直接改只读补丁仓。写标记文件 work/.verify-cmd=完整验证脚本（bash 整体执行、运行类经 gpu-run.sh 调度；仓库在子目录时脚本内先 cd）。", 280),
  snode("verify", "真机验证（gpu-run）", SSH_PRE + GPU_NEED + '''
[ -d "$PWD/work" ] || { echo "FATAL: work/ 不存在"; exit 1; }
rs "$PWD/work/" "$REAL:loopforge-sdk/"
if [ -f "$PWD/work/.verify-cmd" ]; then
  rsh "[ -x ~/gpu-run.sh ] || { echo 'NO-SCHEDULER'; exit 2; }; cd ~/loopforge-sdk && ~/gpu-run.sh -g $NEED -t $TMO bash .verify-cmd"
else
  rsh "[ -x ~/gpu-run.sh ] || { echo 'NO-SCHEDULER: ~/gpu-run.sh 缺失'; exit 2; }
cd ~/loopforge-sdk
if [ -f probes/run_all.sh ]; then ~/gpu-run.sh -g $NEED -t $TMO bash probes/run_all.sh;
elif [ -d probes ]; then for p in probes/*.sh; do [ -f \"$p\" ] && ~/gpu-run.sh -g $NEED -t $TMO bash \"$p\"; done;
else echo 'NO-ENTRY: 未找到 probes，请在 work/.verify-cmd 写明验证命令（编译类直跑，运行类经 gpu-run）'; exit 2; fi"
fi > artifacts/verify.log 2>&1 && { echo "VERIFY OK"; tail -8 artifacts/verify.log; } || { echo "VERIFY FAILED"; tail -25 artifacts/verify.log; exit 1; }
''', 500),
  snode("probe", "探针报告（转支持告警）", SSH_PRE + '''
{
  echo "# 探针报告（缺口消失自动告警转支持）"
  echo; echo "生成时间: $(date -u +%FT%TZ)"; echo
  echo "对照 GAPS.md 台账逐条核对 artifacts/verify.log：缺口消失→台账标记「转支持」并告警；仍在→维持并记录复核日期。"
  echo; tail -30 artifacts/verify.log 2>/dev/null || echo "(无 verify.log)"
} > artifacts/probe-report.md
cat artifacts/probe-report.md
''', 720),
  snode("pr", "推送分支+建 PR（补丁仓）", PR_SCRIPT, 940),
  apnode("review", "人工评审（合并闸门）", "审阅：① work/SCOPE.md 定界证据与三分类；② work/patches/ 补丁族（幂等 marker）；③ artifacts/verify.log + probe-report.md；④ PR diff；⑤ GAPS.md 台账更新预览。确认分类正确、证据充分后放行；打回回到补丁开发。", "develop", 1160),
  snode("merge", "合并收尾+台账指引", MERGE_SCRIPT + '''
{
  echo "# 补丁仓合并后动作（宿主侧）"
  echo "1. GAPS.md 台账回写（按 artifacts/probe-report.md，转支持项告警）"
  echo "2. 分支规范：main 开发线 + sdk-<版本> 分支/tag；.run 产物遵循二进制打包规范"
  echo "3. 双远端推送（补丁仓 GitHub origin + Gitee）"
} >> "$PWD/artifacts/merge-followup.md"
''', 1380),
 ],
 "edges": [E(1,"scope","develop"),E(2,"develop","verify"),E(3,"verify","probe"),E(4,"probe","pr"),E(5,"pr","review"),E(6,"review","merge")]})

WF.append({"id": "skill-rsi", "name": "Mars 技能反哺（受控 RSI，GitHub 流）",
 "description": "经验提取→staging 草稿（分支）→脱敏门禁→RSI 审批（三闸门）→PR 到资产库→合并（双写/gitee/CHANGELOG 宿主侧清单）。",
 "nodes": [
  anode("extract", "经验提取", "agent-mars-rsi",
   "从本轮需求与上下文提取可复用经验：三类反哺归类（①项目技能 ②平台技能 ③项目规范技能 mars-hpcc-github）；核对晋升门槛（跨项目 ≥2 复现才晋升平台技能）；每条经验必须有实证（现象/验证条件/涉及版本，真机校准 3.10.2.6）。产出 work/EXTRACT.md 并建特性分支。红线：无实证不编造；涉厂商标识/GPU 型号按脱敏规则。", 60),
  anode("draft", "技能草稿（staging）", "agent-mars-rsi",
   "按 work/EXTRACT.md 起草技能变更到 work/skills-staging/<技能名>/（结构同资产库 skills/），写 work/skills-staging/FEEDBACK.md（反哺类型/触发点/实证摘要/红线自检清单）；Conventional Commits 提交。沙箱写不了宿主——双写在审批合并后按 merge 清单宿主侧执行。", 280),
  snode("sanitize", "脱敏门禁", SSH_PRE + '''
GATE_SRC=/home/yuanmingzhuo/dsh-space-mars/mars-hpcc-agents
[ -d "$GATE_SRC" ] || { echo "FATAL: 资产库不可读"; exit 1; }
[ -d "$PWD/work/skills-staging" ] || { echo "FATAL: work/skills-staging 不存在"; exit 1; }
cp -r "$GATE_SRC" "$PWD/asset-copy"
cp -r "$PWD/work/skills-staging/." "$PWD/asset-copy/skills/" 2>/dev/null || true
cd "$PWD/asset-copy"
[ -f scripts/sync-sanitize.sh ] || { echo "FATAL: sync-sanitize.sh 不可读"; exit 1; }
bash scripts/sync-sanitize.sh --check > "$PWD/artifacts/sanitize.log" 2>&1 && { echo "SANITIZE PASS"; tail -5 "$PWD/artifacts/sanitize.log"; } || { echo "SANITIZE FAIL"; tail -25 "$PWD/artifacts/sanitize.log"; exit 1; }
''', 500),
  apnode("review", "人工审批（RSI 闸门）", "受控 RSI 审批：① work/EXTRACT.md（实证/门槛）；② work/skills-staging/ 变更草稿；③ artifacts/sanitize.log 脱敏门禁。三闸门（实证/红线/审批）齐备才放行；打回回到草稿节点。", "draft", 720),
  snode("pr", "推送分支+建 PR（资产库）", PR_SCRIPT, 940),
  snode("merge", "合并收尾+双写清单", MERGE_SCRIPT + '''
{
  echo "# 资产库合并后双写清单（宿主侧执行，铁律顺序）"
  echo "1. 拉取合并后的资产库: cd /home/yuanmingzhuo/dsh-space-mars/mars-hpcc-agents && git pull origin main"
  echo "2. 技能生效同步: rsync -a skills/<批准的技能>/ /home/yuanmingzhuo/.dsh/skills/"
  echo "3. 门禁复跑: bash scripts/sync-sanitize.sh --check"
  echo "4. CHANGELOG/AGENTS 登记核对（PR 中应已包含）"
  echo "5. gitee 镜像: git push gitee main"
} >> "$PWD/artifacts/merge-followup.md"
''', 1160),
 ],
 "edges": [E(1,"extract","draft"),E(2,"draft","sanitize"),E(3,"sanitize","review"),E(4,"review","pr"),E(5,"pr","merge")]})

WF.append({"id": "agents-asset", "name": "Mars 资产库维护（GitHub 流）",
 "description": "全树审计→修复（分支）→脱敏门禁+复审→PR 到资产库→评审→合并（org-profile 自动同步与双仓推送宿主侧清单）。",
 "nodes": [
  snode("scan", "全树审计扫描", SSH_PRE + '''
ASSETS=/home/yuanmingzhuo/dsh-space-mars/mars-hpcc-agents
ENGINE=/home/yuanmingzhuo/.dsh/skills/mars-hpcc-github/scripts/audit.sh
[ -d "$ASSETS" ] || { echo "FATAL: 资产库不可读"; exit 1; }
cp -r "$ASSETS" "$PWD/asset-copy"
[ -f "$ENGINE" ] || { echo "FATAL: 审计引擎不可读"; exit 1; }
cd "$PWD/asset-copy"
git checkout -b "loopforge/asset-$(date +%m%d%H%M)" 2>/dev/null || git checkout -b loopforge/asset-fix 2>/dev/null || true
echo "== 全树红线审计（信息性，发现项交 fix 节点）=="
if bash "$ENGINE" > "$PWD/artifacts/asset-audit.log" 2>&1; then echo "AUDIT PASS"; else echo "AUDIT FAIL（发现项待修复）"; fi
grep -cE "FAIL|红线|禁串" "$PWD/artifacts/asset-audit.log" > "$PWD/artifacts/fail-count.txt" 2>/dev/null || echo 0 > "$PWD/artifacts/fail-count.txt"
echo "发现项关键词计数: $(cat "$PWD/artifacts/fail-count.txt")"
tail -10 "$PWD/artifacts/asset-audit.log"
''', 60),
  anode("fix", "修复与登记（asset-copy 分支）", "agent-mars-asset",
   "在 asset-copy/（已建特性分支）修复 artifacts/asset-audit.log 列出的全部红线发现项（README 厂商标识/GPU 型号/具体 SDK 版本号、审计记录混入 README、产物命名违规、中英双版结构违规等）；登记 skills/CHANGELOG.md 与 AGENTS.md 更新记录；Conventional Commits 提交。只改 asset-copy/，不碰宿主权威源。", 280),
  snode("gate", "脱敏门禁+复审", SSH_PRE + '''
[ -d "$PWD/asset-copy" ] || { echo "FATAL: asset-copy 不存在"; exit 1; }
cd "$PWD/asset-copy"
[ -f scripts/sync-sanitize.sh ] || { echo "FATAL: sync-sanitize.sh 不可读"; exit 1; }
bash scripts/sync-sanitize.sh --check > "$PWD/artifacts/gate.log" 2>&1 && { echo "GATE PASS"; tail -5 "$PWD/artifacts/gate.log"; } || { echo "GATE FAIL"; tail -25 "$PWD/artifacts/gate.log"; exit 1; }
ENGINE=/home/yuanmingzhuo/.dsh/skills/mars-hpcc-github/scripts/audit.sh
if bash "$ENGINE" > "$PWD/artifacts/asset-audit2.log" 2>&1; then echo "RE-AUDIT PASS"; else echo "RE-AUDIT 仍有发现项（人工判误报或继续修复）"; tail -15 "$PWD/artifacts/asset-audit2.log"; fi
''', 500),
  snode("pr", "推送分支+建 PR（资产库）", PR_SCRIPT.replace('[ -d "$WORK" ] || { echo "FATAL: work/ 不存在"; exit 1; }\ncd "$WORK"', 'SRC="$PWD/asset-copy"\n[ -d "$SRC/.git" ] || { echo "FATAL: asset-copy 不是 git 仓库"; exit 1; }\ncd "$SRC"'), 720),
  apnode("review", "人工评审（合并闸门）", "审阅：① artifacts/asset-audit.log + asset-audit2.log 审计与复审；② artifacts/gate.log 脱敏门禁；③ PR diff（CHANGELOG/AGENTS 登记）；④ 是否涉及 org-profile/（涉及则 merge 清单含 update-org-profile.py --auto）。通过后放行；打回回到修复节点。", "fix", 940),
  snode("merge", "合并收尾+同步清单", MERGE_SCRIPT + '''
{
  echo "# 资产库合并后同步（宿主侧）"
  echo "1. cd /home/yuanmingzhuo/dsh-space-mars/mars-hpcc-agents && git pull origin main"
  echo "2. 涉及 org-profile/ 时: python3 scripts/update-org-profile.py --auto（自带 audit 门禁与双端推送）"
  echo "3. 技能镜像同步: bash scripts/sync-sanitize.sh（~/.dsh/skills → 仓库方向核对）"
  echo "4. gitee 镜像: git push gitee main"
} >> "$PWD/artifacts/merge-followup.md"
''', 1160),
 ],
 "edges": [E(1,"scan","fix"),E(2,"fix","gate"),E(3,"gate","pr"),E(4,"pr","review"),E(5,"review","merge")]})

WF.append({"id": "platform-dev", "name": "Mars 平台开发（GitHub 流）",
 "description": "需求澄清→分支实现→WSL 构建→真机验证（gpu-run）→PR→评审→合并→交付打包。适用 HpccRT/工具链接入/Demo/框架层开发。",
 "nodes": [
  anode("clarify", "需求澄清", "agent-mars-dev",
   "分析平台开发需求：按需求选读 dev-* 技能；产出 work/CLARIFY.md（需求边界/涉及 API 与工具/验收标准/真机验证计划/卡数需求）并建特性分支。需求不明确处列出假设供评审确认。", 60),
  anode("implement", "开发实现（分支）", "agent-mars-dev",
   "按 work/CLARIFY.md 实现：代码与 Demo 放 work/，Conventional Commits 提交；遵守 dev-cpp/dev-runtime/dev-apps 规范；SDK 版本约束用 HTHPCC SDK ≥ X.Y.Z，README 不写具体版本号；性能结论注明真机校准版本。写标记文件（bash 整体执行；仓库在子目录时脚本内先 cd）：work/.build-cmd=WSL 侧构建脚本、work/.verify-cmd=真机验证脚本（可选）。双卡任务写 work/.gpu-need=2。", 280),
  snode("build", "WSL 侧构建", '''set -eu
[ -d "$PWD/work" ] || { echo "FATAL: work/ 不存在"; exit 1; }
mkdir -p "$PWD/artifacts"
echo "== WSL 侧构建（编译直跑，不经 gpu-run）=="
if [ -f "$PWD/work/.build-cmd" ]; then
  echo "== 使用 work/.build-cmd 指定的构建脚本 =="
  ( cd "$PWD/work" && bash .build-cmd ) > "$PWD/artifacts/build.log" 2>&1 && { echo "BUILD OK"; tail -5 "$PWD/artifacts/build.log"; } || { echo "BUILD FAILED"; tail -20 "$PWD/artifacts/build.log"; exit 1; }
else
  cd "$PWD/work"
  if [ -f Makefile ]; then
    make > "$PWD/artifacts/build.log" 2>&1 && { echo "BUILD OK"; tail -5 "$PWD/artifacts/build.log"; } || { echo "BUILD FAILED"; tail -20 "$PWD/artifacts/build.log"; exit 1; }
  elif [ -f CMakeLists.txt ]; then
    cmake -B build . > "$PWD/artifacts/build.log" 2>&1 && cmake --build build >> "$PWD/artifacts/build.log" 2>&1 && { echo "BUILD OK"; tail -5 "$PWD/artifacts/build.log"; } || { echo "BUILD FAILED"; tail -20 "$PWD/artifacts/build.log"; exit 1; }
  elif [ -f build.sh ]; then
    bash build.sh > "$PWD/artifacts/build.log" 2>&1 && { echo "BUILD OK"; tail -5 "$PWD/artifacts/build.log"; } || { echo "BUILD FAILED"; tail -20 "$PWD/artifacts/build.log"; exit 1; }
  else
    echo "无构建入口：文档/方案类需求可继续（评审节点说明交付物形态）"
  fi
fi
''', 500),
  snode("verify", "真机验证（gpu-run）", SSH_PRE + GPU_NEED + '''
rs "$PWD/work/" "$REAL:loopforge-dev/" 2>/dev/null || { echo "WARN: work/ 为空或 rsync 失败，跳过真机验证"; exit 0; }
if [ -f "$PWD/work/.verify-cmd" ]; then
  rsh "[ -x ~/gpu-run.sh ] || { echo 'NO-SCHEDULER'; exit 2; }; cd ~/loopforge-dev && ~/gpu-run.sh -g $NEED -t $TMO bash .verify-cmd"
else
  rsh '[ -x ~/gpu-run.sh ] || { echo "NO-SCHEDULER: ~/gpu-run.sh 缺失"; exit 2; }
cd ~/loopforge-dev
if [ -f verify.sh ]; then ~/gpu-run.sh -g $NEED -t $TMO bash verify.sh;
elif [ -f mars/tests/run_all.sh ]; then ~/gpu-run.sh -g $NEED -t $TMO bash mars/tests/run_all.sh;
else echo "NO-ENTRY: 无 verify.sh/tests 入口；文档类需求可跳过，或在 work/.verify-cmd 写明验证命令"; fi'
fi > artifacts/verify.log 2>&1 || { echo "VERIFY FAILED"; tail -20 artifacts/verify.log; exit 1; }
tail -8 artifacts/verify.log
echo "VERIFY DONE"
''', 720),
  snode("pr", "推送分支+建 PR", PR_SCRIPT, 940),
  apnode("review", "人工评审（合并闸门）", "审阅：① work/CLARIFY.md 边界与验收达成；② PR diff；③ artifacts/build.log + verify.log；④ 合规（README 无具体 SDK 版本号、结论注明真机校准版本）。通过后放行；打回回到实现节点。", "implement", 1160),
  snode("merge", "合并收尾+交付打包", MERGE_SCRIPT + '''
mkdir -p artifacts/deliverable
{
  echo "# 平台开发交付说明"
  echo; echo "生成时间: $(date -u +%FT%TZ)"; echo
  echo "## 交付物清单（work/）"; ls -R "$PWD/work" 2>/dev/null | head -40; echo
  echo "## 构建与验证摘要"
  tail -3 artifacts/build.log 2>/dev/null || echo "(无构建日志)"
  tail -3 artifacts/verify.log 2>/dev/null || echo "(无验证日志)"; echo
  echo "## 合规提醒"; echo "- README 不写具体 SDK 版本号"; echo "- 结论注明真机校准版本（3.10.2.6）"; echo "- 可复用经验走 skill-rsi 反哺"
} > artifacts/deliver/deliver.md
cat artifacts/deliver/deliver.md
''', 1380),
 ],
 "edges": [E(1,"clarify","implement"),E(2,"implement","build"),E(3,"build","verify"),E(4,"verify","pr"),E(5,"pr","review"),E(6,"review","merge")]})

WF.append({"id": "env-patrol", "name": "共享执行环境巡检",
 "description": "wsl-mars ↔ Mars 真机链路健康巡检（SSH/GPU/SDK/磁盘/工具链），纯脚本节点，可挂定时任务每日跑；异常时人工介入。",
 "nodes": [
  snode("ssh-check", "链路巡检", SSH_PRE + '''
echo "== 平台 → WSL → 真机链路 =="
echo "WSL: $(hostname), 时间: $(date -u +%FT%TZ)"
rsh 'echo "真机 OK: $(hostname)"' || { echo "FATAL: 真机 SSH 不可达"; exit 1; }
rsh 'df -h ~ | tail -1'
echo "SSH-CHECK PASS"
''', 60),
  snode("gpu-check", "GPU 状态", SSH_PRE + '''
echo "== GPU 状态与共享机占用 =="
if rsh 'ht-smi 2>/dev/null | head -20' > artifacts/gpu.log; then
  echo "GPU 查询 OK:"; tail -8 artifacts/gpu.log
else
  echo "WARN: ht-smi 查询失败（检查真机驱动/PATH）"
fi
echo "GPU-CHECK DONE"
''', 280),
  snode("disk-tools", "磁盘与工具链", SSH_PRE + '''
echo "== 真机 SDK/工具链 =="
rsh 'ls -d /opt/hpcc* 2>/dev/null | head -2; command -v gcc python3 rsync 2>/dev/null; gcc --version 2>/dev/null | head -1; python3 --version 2>/dev/null' > artifacts/remote-tools.log 2>&1 || true
cat artifacts/remote-tools.log
echo "== WSL 侧 =="
{ df -h "$PWD" | tail -1
  if command -v dsh >/dev/null 2>&1; then echo "dsh: $(command -v dsh)"; dsh --version 2>/dev/null | head -1; else echo "dsh 不在 PATH"; fi
  if [ -x /home/yuanmingzhuo/.local/bin/agentflow-runner ]; then echo "runner 二进制: 在位"; else echo "WARN: runner 二进制缺失"; fi
} > artifacts/wsl-tools.log
cat artifacts/wsl-tools.log
echo "TOOLS-CHECK DONE"
''', 500),
  snode("summary", "汇总报告", '''set -eu
mkdir -p artifacts
{
  echo "# 共享执行环境巡检报告"
  echo
  echo "巡检时间: $(date -u +%FT%TZ)"
  echo
  for f in artifacts/gpu.log artifacts/remote-tools.log artifacts/wsl-tools.log; do
    echo "## $f"; echo '```'
    if [ -f "$f" ]; then tail -30 "$f"; else echo "(未生成)"; fi
    echo '```'; echo
  done
  echo "结论：以上各项正常即共享执行环境（wsl-mars ↔ 真机）可承接移植任务；出现 WARN/FATAL 项时人工介入。"
} > artifacts/patrol-report.md
cat artifacts/patrol-report.md
echo "PATROL DONE"
''', 720),
 ],
 "edges": [E(1,"ssh-check","gpu-check"),E(2,"gpu-check","disk-tools"),E(3,"disk-tools","summary")]})

print("\n== LOOP v2 ==")
for wf in WF:
    payload = {"id": wf["id"], "name": wf["name"], "description": wf["description"],
               "projectId": PROJECT_ID, "version": 1, "status": "draft",
               "sandboxProfileId": "wsl-native", "shared": True,
               "nodes": wf["nodes"], "edges": wf["edges"]}
    s, r = api("PUT", "/api/workflows", payload)
    ok = s == 200
    print(f"  {wf['id']}: {s} nodes={len(wf['nodes'])}" + ("" if ok else f" <- {json.dumps(r, ensure_ascii=False)[:300]}"))
    if not ok:
        errors.append((wf["id"], s, r)); continue
    s2, r2 = api("POST", f"/api/workflows/{wf['id']}/publish")
    print(f"    publish: {s2}" + ("" if s2 == 200 else f" <- {str(r2)[:150]}"))
    if s2 != 200: errors.append((wf["id"] + ":publish", s2, r2))

# ---------- 6. verify ----------
print("\n== 验证 ==")
s, wfs = api("GET", "/api/workflows")
if s == 200:
    mine = [w for w in wfs if w.get("projectId") == PROJECT_ID]
    for w in sorted(mine, key=lambda x: x["id"]):
        agents = sorted({n.get("agentId") for n in w.get("nodes", []) if n.get("agentId")})
        print(f"  {w['id']:16s} {w.get('status'):9s} nodes={len(w.get('nodes',[]))} edges={len(w.get('edges',[]))} agents={agents}")
s, agents = api("GET", f"/api/agents?projectId={PROJECT_ID}")
if s == 200:
    for a in agents:
        print(f"  agent {a['id']:22s} skills={a.get('skills')}")
s, skills = api("GET", f"/api/skills?projectId={PROJECT_ID}")
if s == 200 and isinstance(skills, list):
    print(f"  skills({len(skills)}): {[x['id'] for x in skills]}")
# GitHub 凭据状态（信息性）
s, gc = api("GET", "/api/users/1/git-http-credentials")
print(f"  git-http-credentials: {s} {str(gc)[:120]}")

print(f"\nDONE. errors={len(errors)}")
for e in errors: print("  ERROR:", e[0], str(e[1:])[:200])
sys.exit(1 if errors else 0)
