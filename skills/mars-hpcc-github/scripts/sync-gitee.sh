#!/usr/bin/env bash
# sync-gitee.sh —— GitHub → Gitee 双仓库同步（代码分支 + tag + Release）
#
# 范围（用户约定 2026-12-23）：Gitee 侧只同步**普通仓库内容**——分支、tag、Release；
# **不同步项目管理**（GitHub Projects 看板 / issues / 跟踪 issue 一律不镜像）。
# 内容规范与 GitHub 侧完全一致（同一份树、同一套 commit/notes 红线，audit.sh 门禁先跑）。
#
# 用法:
#   bash sync-gitee.sh [仓库目录] [选项]        # 目录缺省为当前目录
# 选项:
#   --no-releases    只同步分支与 tag，不同步 Release
#   --force          强制推送（重写式发布场景；先确认 forks=0，见技能 §9.13）
#   --skip-audit     跳过推送前 audit 门禁（不推荐）
#   --no-create      Gitee 仓不存在时不自动创建（缺省：有 token 则自动创建）
# 凭据（token 不出现在命令行/日志）:
#   Gitee:  环境变量 GITEE_TOKEN，或 git credential store（protocol=https host=gitee.com）
#   GitHub: git credential store（protocol=https host=github.com）——读 Release 与仓库描述用
# 说明:
#   Gitee 仓库名/描述与 GitHub 同名同源；Gitee API 不支持 Release 附件上传，
#   附件需网页端手动补传（脚本列出待补清单）。
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AUDIT="$SCRIPT_DIR/audit.sh"

REPO_DIR="."
NO_RELEASES=0; FORCE=0; SKIP_AUDIT=0; NO_CREATE=0
for a in "$@"; do
  case "$a" in
    --no-releases) NO_RELEASES=1 ;;
    --force)       FORCE=1 ;;
    --skip-audit)  SKIP_AUDIT=1 ;;
    --no-create)   NO_CREATE=1 ;;
    -*) echo "未知选项: $a" >&2; exit 2 ;;
    *)  REPO_DIR="$a" ;;
  esac
done

cd "$REPO_DIR"
REPO_DIR="$(pwd)"
[ -d .git ] || { echo "ERROR: $REPO_DIR 不是 git 仓库"; exit 1; }
REPO_NAME="$(basename "$REPO_DIR")"

# ---------- 0) token 读取（脚本内部，不外泄） ----------
gh_token() {
  printf "protocol=https\nhost=github.com\n\n" | git credential fill 2>/dev/null | sed -n 's/^password=//p'
}
gitee_token() {
  if [ -n "${GITEE_TOKEN:-}" ]; then printf '%s' "$GITEE_TOKEN"; return 0; fi
  printf "protocol=https\nhost=gitee.com\n\n" | git credential fill 2>/dev/null | sed -n 's/^password=//p'
}

# ---------- 1) remote 解析 ----------
ORIGIN_URL="$(git remote get-url origin 2>/dev/null || true)"
[ -n "$ORIGIN_URL" ] || { echo "ERROR: 缺少 origin remote（GitHub）"; exit 1; }
# 解析 github owner/repo（ssh 或 https 形式）
GH_PATH="$(printf '%s' "$ORIGIN_URL" | sed -E 's#^(git@github\.com:|https://github\.com/)##; s#\.git$##')"
GH_OWNER="${GH_PATH%%/*}"; GH_REPO="${GH_PATH##*/}"

GITEE_OWNER="${GITEE_OWNER:-$GH_OWNER}"
if git remote get-url gitee >/dev/null 2>&1; then
  GITEE_URL="$(git remote get-url gitee)"
else
  GITEE_URL="git@gitee.com:$GITEE_OWNER/$GH_REPO.git"
  git remote add gitee "$GITEE_URL"
  echo "[remote] 已添加 gitee remote: $GITEE_URL"
fi
echo "[info] 仓库: $REPO_NAME  GitHub: $GH_OWNER/$GH_REPO  Gitee: $GITEE_OWNER/$GH_REPO"

GTOKEN="$(gitee_token || true)"  # 凭据经 credential store / GITEE_TOKEN env 读取
if [ -n "$GTOKEN" ]; then echo "[info] Gitee token: 已就绪"; else echo "[info] Gitee token: 未配置（建仓/Release 同步将跳过）"; fi

# ---------- 2) 推送前审计门禁 ----------
# audit.sh 全文红线（§0）适用对象 = *-mars 移植仓库；mars-hpcc-agents 为技能/经验
# 资产库（含 gpu-specs 平台知识、mars-metax-* 厂商侧技能，X 系型号/厂商标识系有意
# 内容且已按用户决定在 GitHub 公开），其入库门禁是 sync-sanitize.sh 脱敏扫描。
if [ "$SKIP_AUDIT" -eq 1 ]; then
  echo "[audit] 按选项跳过门禁"
elif [ "$REPO_NAME" = "mars-hpcc-agents" ]; then
  echo "[audit] mars-hpcc-agents 为资产库（非移植仓），跳过 audit.sh 全文红线；"
  echo "        入库门禁以 sync-sanitize.sh 脱敏扫描为准（提交前已跑）"
elif [ -x "$AUDIT" ]; then
  echo "[audit] 运行推送前门禁 audit.sh ..."
  if ! bash "$AUDIT" "$REPO_DIR"; then
    echo "[audit] 门禁未通过——禁止推送 Gitee。修复后重跑（确属误报可 --skip-audit 并人工确认）。"
    exit 1
  fi
else
  echo "[audit] 警告: 未找到 audit.sh（$AUDIT），跳过门禁"
fi

# ---------- 3) Gitee 仓库存在性 / 自动创建 ----------
REMOTE_EXISTS=0
if git ls-remote --exit-code gitee >/dev/null 2>&1; then
  REMOTE_EXISTS=1
  echo "[gitee] 远端仓库存在"
else
  echo "[gitee] 远端仓库不可达（可能尚未创建）"
fi
if [ "$REMOTE_EXISTS" -eq 0 ]; then
  if [ "$NO_CREATE" -eq 1 ] || [ -z "$GTOKEN" ]; then
    echo "[gitee] ERROR: 仓库不存在且无法自动创建（--no-create 或无 token）——请先在 Gitee 建仓后重跑"
    exit 1
  fi
  GHT="$(gh_token || true)"
  DESC=""
  if [ -n "$GHT" ]; then
    DESC="$(curl -s --connect-timeout 15 -H "Authorization: token $GHT" \
      "https://api.github.com/repos/$GH_OWNER/$GH_REPO" \
      | python3 -c 'import json,sys
try: print((json.load(sys.stdin).get("description") or "")[:200])
except Exception: print("")' || true)"
  fi
  [ -n "$DESC" ] || DESC="$GH_REPO on Mars HTHPCC Platform"
  echo "[gitee] 自动创建仓库: $GITEE_OWNER/$GH_REPO（描述: $DESC）"
  # 命名空间类型探测：org → POST /orgs/{org}/repos；个人 → POST /user/repos
  IS_ORG=0
  if curl -s --connect-timeout 15 "https://gitee.com/api/v5/orgs/$GITEE_OWNER" \
     | python3 -c 'import json,sys
try: d=json.load(sys.stdin); sys.exit(0 if d.get("login") else 1)
except Exception: sys.exit(1)' 2>/dev/null; then
    IS_ORG=1
    echo "[gitee] 命名空间 $GITEE_OWNER 为组织（org endpoint）"
  fi
  export GTOKEN GITEE_REPO_NAME="$GH_REPO" GITEE_REPO_DESC="$DESC" GITEE_IS_ORG="$IS_ORG" GITEE_OWNER_NS="$GITEE_OWNER"
  RESP="$(python3 - <<'PYEOF'
import json, os, sys, urllib.request, urllib.parse
token = os.environ["GTOKEN"]
payload = {"name": os.environ["GITEE_REPO_NAME"],
           "description": os.environ["GITEE_REPO_DESC"],
           "private": False}
if os.environ.get("GITEE_IS_ORG") == "1":
    base = f"https://gitee.com/api/v5/orgs/{os.environ['GITEE_OWNER_NS']}/repos"
else:
    base = "https://gitee.com/api/v5/user/repos"
url = base + "?" + urllib.parse.urlencode({"access_token": token})
req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                             headers={"Content-Type": "application/json"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(json.dumps(json.load(r)))
except urllib.error.HTTPError as e:
    print(json.dumps({"error": e.code, "body": e.read().decode()[:300]}))
except Exception as e:
    print(json.dumps({"error": str(e)}))
PYEOF
)"
  FULL_NAME="$(printf '%s' "$RESP" | python3 -c 'import json,sys
d=json.load(sys.stdin); print(d.get("full_name") or "")' 2>/dev/null || true)"
  if [ -n "$FULL_NAME" ]; then
    echo "[gitee] 仓库创建成功: $FULL_NAME"
    REMOTE_EXISTS=1
  else
    echo "[gitee] 创建失败: $(printf '%s' "$RESP" | head -c 300)"
    echo "        检查 token（需 user_info 权限）或手动网页建仓后重跑"
    exit 1
  fi
fi

# ---------- 4) 推送分支与 tag ----------
PUSH_FLAGS=()
if [ "$FORCE" -eq 1 ]; then
  PUSH_FLAGS+=(--force)
  echo "[push] !! 强制推送模式——请已确认 forks=0 且无并发修改（技能 §9.13）"
fi
echo "[push] 推送分支 → gitee"
if ! git push "${PUSH_FLAGS[@]+"${PUSH_FLAGS[@]}"}" gitee 'refs/heads/*:refs/heads/*'; then
  echo "[push] 分支推送失败（非快进？确认是否需 --force）"; exit 1
fi
echo "[push] 推送 tag → gitee"
if ! git push "${PUSH_FLAGS[@]+"${PUSH_FLAGS[@]}"}" gitee 'refs/tags/*:refs/tags/*'; then
  echo "[push] tag 推送失败"; exit 1
fi
echo "[push] 分支与 tag 推送完成"

# ---------- 5) Release 同步（GitHub → Gitee） ----------
if [ "$NO_RELEASES" -eq 1 ]; then
  echo "[release] 按选项跳过"
elif [ -z "$GTOKEN" ]; then
  echo "[release] 无 Gitee token，跳过 Release 同步（配置 GITEE_TOKEN 后重跑）"
else
  GH_RELEASES="$(mktemp)"; GE_RELEASES="$(mktemp)"
  trap 'rm -f "$GH_RELEASES" "$GE_RELEASES"' EXIT
  GHT="$(gh_token || true)"
  if [ -z "$GHT" ]; then
    echo "[release] 无 GitHub token，无法读取 Release 列表，跳过"
  else
    export GITEE_OWNER GH_OWNER GH_REPO GHT GTOKEN GH_RELEASES GE_RELEASES
    python3 - <<'PYEOF'
import json, os, sys, urllib.request, urllib.parse

gh_owner = os.environ["GH_OWNER"]; gh_repo = os.environ["GH_REPO"]
gitee_owner = os.environ["GITEE_OWNER"]; ght = os.environ["GHT"]; gtoken = os.environ["GTOKEN"]
gh_file = os.environ["GH_RELEASES"]; ge_file = os.environ["GE_RELEASES"]

def fetch(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

# 5.1 GitHub releases（分页）
gh = []
page = 1
while True:
    batch = fetch(f"https://api.github.com/repos/{gh_owner}/{gh_repo}/releases?per_page=100&page={page}",
                  headers={"Authorization": f"token {ght}", "Accept": "application/vnd.github+json"})
    if not isinstance(batch, list) or not batch:
        break
    gh.extend(batch)
    if len(batch) < 100:
        break
    page += 1
print(f"[release] GitHub releases: {len(gh)} 个")

# 5.2 Gitee releases（分页）
ge = []
page = 1
while True:
    try:
        batch = fetch(f"https://gitee.com/api/v5/repos/{gitee_owner}/{gh_repo}/releases"
                      f"?access_token={urllib.parse.quote(gtoken)}&per_page=100&page={page}")
    except Exception as e:
        print(f"[release] Gitee releases 读取失败: {e}", file=sys.stderr)
        batch = []
    if not isinstance(batch, list) or not batch:
        break
    ge.extend(batch)
    if len(batch) < 100:
        break
    page += 1
print(f"[release] Gitee releases: {len(ge)} 个")

# 5.3 补建缺失 release（按 tag_name 对齐）
ge_tags = {r.get("tag_name") for r in ge}
created = skipped = 0
need_assets = []
for r in gh:
    tag = r.get("tag_name") or ""
    if not tag:
        continue
    if tag in ge_tags:
        skipped += 1
        continue
    title = r.get("name") or tag
    body = r.get("body") or ""
    data = urllib.parse.urlencode({"access_token": gtoken, "tag_name": tag,
                                   "name": title, "body": body}).encode()
    req = urllib.request.Request(
        f"https://gitee.com/api/v5/repos/{gitee_owner}/{gh_repo}/releases", data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            res = json.load(resp)
        if res.get("tag_name"):
            created += 1
            print(f"[release] 已创建: {tag} — {title}")
        else:
            print(f"[release] 创建失败 {tag}: {str(res)[:200]}")
    except Exception as e:
        print(f"[release] 创建异常 {tag}: {e}")
    assets = r.get("assets") or []
    if assets:
        need_assets.append((tag, [a.get("name") for a in assets]))

print(f"[release] 汇总: 新建 {created} / 已存在 {skipped}")
if need_assets:
    print("[release] !! Gitee API 不支持 Release 附件上传，以下 tag 的附件需网页端手动补传:")
    for tag, names in need_assets:
        print(f"    {tag}: {', '.join(str(n) for n in names)}")
PYEOF
  fi
fi

echo "[done] 双仓库同步完成: $REPO_NAME → $GITEE_OWNER/$GH_REPO (gitee.com)"