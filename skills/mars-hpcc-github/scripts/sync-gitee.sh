#!/usr/bin/env bash
# sync-gitee.sh —— GitHub → Gitee 双仓库同步（代码分支 + tag + Release + Release 附件）
#
# 范围（用户约定 2026-12-23）：Gitee 侧只同步**普通仓库内容**——分支、tag、Release
# （标题/正文/附件）；**不同步项目管理**（GitHub Projects 看板（含跟踪 Draft item）/
# issues 一律不镜像）。内容规范与 GitHub 侧完全一致（同一份树、同一套红线，audit.sh 门禁先跑）。
#
# 用法:
#   bash sync-gitee.sh [仓库目录] [选项]        # 目录缺省为当前目录
# 选项:
#   --no-releases    只同步分支与 tag，不同步 Release
#   --no-assets      同步 Release 但不下载/上传附件（只建 Release 本体）
#   --force          强制推送（重写式发布场景；先确认 forks=0，见技能 §9.13）
#   --skip-audit     跳过推送前 audit 门禁（不推荐）
#   --no-create      Gitee 仓不存在时不自动创建（缺省：有 token 则自动创建）
# 凭据（token 不出现在命令行/日志）:
#   Gitee:  环境变量 GITEE_TOKEN，或 git credential store（protocol=https host=gitee.com）
#   GitHub: git credential store（protocol=https host=github.com）——读 Release 与仓库描述用
# 已知约束（2026-12-23 实测，详见 references/gitee-release-api.md）:
#   Gitee 发行版附件单文件上限 **100MB**（104857600 字节，恰在此值可通过，超出报
#   「文件大小已超出限制：100 MB」）；超限附件脚本跳过并列出，需另行处置（见参考文档
#   「大文件替代方案」）。附件下载端点 302 重定向到存储（须跟随重定向）。
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AUDIT="$SCRIPT_DIR/audit.sh"

REPO_DIR="."
NO_RELEASES=0; NO_ASSETS=0; FORCE=0; SKIP_AUDIT=0; NO_CREATE=0
for a in "$@"; do
  case "$a" in
    --no-releases) NO_RELEASES=1 ;;
    --no-assets)   NO_ASSETS=1 ;;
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
# 资产库（含 gpu-specs / mars-metax-* 有意内容，X 系型号/厂商标识系有意内容且已按用户
# 决定在 GitHub 公开），其入库门禁是 sync-sanitize.sh 脱敏扫描。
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
# 镜像面 = GitHub origin 的 refs（2026-12-28 修正，llama.cpp-mars 线工具观察）：
# 旧实现 'refs/heads/*:refs/heads/*' 推送全部本地分支，会把 GitHub 不存在的本地
# 工作分支误镜像到 Gitee（§12.1 Gitee 与 GitHub 同源）。现实现：先 fetch origin
# （--prune 清理远端已删分支的 remote-tracking，--tags 取全量 tag），分支只推
# refs/remotes/origin/*（排除 HEAD）；tag 只推「本地存在 ∩ origin 存在」的交集。
# 不改动本地分支/tag，也不做 Gitee 侧删除（镜像面清理另行处置）。
PUSH_FLAGS=()
if [ "$FORCE" -eq 1 ]; then
  PUSH_FLAGS+=(--force)
  echo "[push] !! 强制推送模式——请已确认 forks=0 且无并发修改（技能 §9.13）"
fi
echo "[push] 拉取 origin refs（镜像面事实源）..."
if ! git fetch origin --prune --tags '+refs/heads/*:refs/remotes/origin/*'; then
  echo "[push] origin fetch 失败——无法确定镜像面，中止推送"; exit 1
fi
BRANCH_REFSPEC=()
while IFS= read -r ref; do
  [ "$ref" = "refs/remotes/origin/HEAD" ] && continue
  BRANCH_REFSPEC+=("${ref}:refs/heads/${ref#refs/remotes/origin/}")
done < <(git for-each-ref --format='%(refname)' 'refs/remotes/origin/')
if [ "${#BRANCH_REFSPEC[@]}" -gt 0 ]; then
  echo "[push] 推送分支 → gitee（${#BRANCH_REFSPEC[@]} 个，按 origin 过滤）"
  if ! git push "${PUSH_FLAGS[@]+"${PUSH_FLAGS[@]}"}" gitee "${BRANCH_REFSPEC[@]}"; then
    echo "[push] 分支推送失败（非快进？确认是否需 --force）"; exit 1
  fi
else
  echo "[push] origin 无分支，跳过分支推送"
fi
ORIGIN_TAGS="$(git ls-remote origin 'refs/tags/*' 2>/dev/null | grep -v '\^{}' | cut -f2 || true)"
TAG_REFSPEC=()
while IFS= read -r ref; do
  if [ -n "$ORIGIN_TAGS" ] && printf '%s\n' "$ORIGIN_TAGS" | grep -qxF "$ref"; then
    TAG_REFSPEC+=("$ref:$ref")
  fi
done < <(git for-each-ref --format='%(refname)' 'refs/tags/')
if [ "${#TAG_REFSPEC[@]}" -gt 0 ]; then
  echo "[push] 推送 tag → gitee（${#TAG_REFSPEC[@]} 个，按 origin 过滤）"
  if ! git push "${PUSH_FLAGS[@]+"${PUSH_FLAGS[@]}"}" gitee "${TAG_REFSPEC[@]}"; then
    echo "[push] tag 推送失败"; exit 1
  fi
else
  echo "[push] 无与 origin 匹配的 tag，跳过 tag 推送"
fi
echo "[push] 分支与 tag 推送完成"

# ---------- 5) Release 同步（GitHub → Gitee，含附件） ----------
# 端点与约束（2026-12-23 实测全通过，详见 references/gitee-release-api.md）：
#   建: POST /repos/{o}/{r}/releases（form: tag_name/name/body/target_commitish 必填，prerelease 可选）
#   附件上传: POST /repos/{o}/{r}/releases/{rid}/attach_files（multipart: file）
#   附件列表/下载/删除、Release 更新/删除均可用；附件单文件上限 100MB。
if [ "$NO_RELEASES" -eq 1 ]; then
  echo "[release] 按选项跳过"
elif [ -z "$GTOKEN" ]; then
  echo "[release] 无 Gitee token，跳过 Release 同步（配置 GITEE_TOKEN 后重跑）"
else
  GHT="$(gh_token || true)"
  if [ -z "$GHT" ]; then
    echo "[release] 无 GitHub token，无法读取 Release 列表，跳过"
  else
    export GITEE_OWNER GH_OWNER GH_REPO GHT GTOKEN REPO_DIR SYNC_NO_ASSETS="$NO_ASSETS"
    python3 - <<'PYEOF'
import json, os, subprocess, sys, tempfile, urllib.request, urllib.parse, urllib.error

GH_OWNER = os.environ["GH_OWNER"]; GH_REPO = os.environ["GH_REPO"]
GITEE_OWNER = os.environ["GITEE_OWNER"]; GHT = os.environ["GHT"]; GTOKEN = os.environ["GTOKEN"]
REPO_DIR = os.environ["REPO_DIR"]; NO_ASSETS = os.environ.get("SYNC_NO_ASSETS") == "1"
BASE = "https://gitee.com/api/v5"
ATTACH_LIMIT = 100 * 1024 * 1024  # Gitee 发行版附件上限 100MB（实测：恰 100MiB 可过，超出拒绝）

def gitee_api(method, path, form=None, timeout=60):
    """Gitee API 调用；form 走 x-www-form-urlencoded，access_token 自动附加。"""
    sep = "&" if "?" in path else "?"
    url = BASE + path + sep + "access_token=" + urllib.parse.quote(GTOKEN)
    data = None
    headers = {}
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read()
        return r.status, (json.loads(body) if body else None)

def gh_fetch(url):
    req = urllib.request.Request(url, headers={"Authorization": f"token {GHT}",
                                               "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def download_asset(asset):
    """下载 GitHub release 附件到本地临时文件，返回路径（公开仓走 browser_download_url，
    私有用 API assets 端点 + token）。"""
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix="_" + (asset.get("name") or "asset"))
    tmp.close()
    urls = [asset.get("browser_download_url")]
    if asset.get("id"):
        urls.insert(0, f"https://api.github.com/repos/{GH_OWNER}/{GH_REPO}/releases/assets/{asset['id']}")
    last_err = None
    for u in urls:
        if not u:
            continue
        try:
            headers = {"Authorization": f"token {GHT}", "Accept": "application/octet-stream"} \
                if "api.github.com" in u else {}
            req = urllib.request.Request(u, headers=headers)
            with urllib.request.urlopen(req, timeout=300) as r, open(tmp.name, "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            return tmp.name
        except Exception as e:
            last_err = e
    raise RuntimeError(f"asset download failed: {last_err}")

def upload_attachment(rid, path, name):
    """multipart 上传附件到 Gitee release；返回响应 dict。"""
    boundary = "----MarsHpccSyncBoundary20261223"
    with open(path, "rb") as f:
        content = f.read()
    body = (f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="{name}"\r\n'
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + content \
           + f"\r\n--{boundary}--\r\n".encode()
    url = f"{BASE}/repos/{GITEE_OWNER}/{GH_REPO}/releases/{rid}/attach_files?access_token=" + urllib.parse.quote(GTOKEN)
    req = urllib.request.Request(url, data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=1800) as r:
        return json.load(r)

def resolve_commitish(tag):
    """tag 对应的 commit SHA（target_commitish 用）；失败回退默认分支 main。"""
    try:
        out = subprocess.run(["git", "-C", REPO_DIR, "rev-list", "-n", "1", tag],
                             capture_output=True, text=True, timeout=15)
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except Exception:
        pass
    return "main"

# 5.1 GitHub releases（分页）
gh = []
page = 1
while True:
    batch = gh_fetch(f"https://api.github.com/repos/{GH_OWNER}/{GH_REPO}/releases?per_page=100&page={page}")
    if not isinstance(batch, list) or not batch:
        break
    gh.extend(batch)
    if len(batch) < 100:
        break
    page += 1
print(f"[release] GitHub releases: {len(gh)} 个")

# 5.2 Gitee releases（分页，建 tag→id 映射）
ge = {}
page = 1
while True:
    try:
        st, batch = gitee_api("GET", f"/repos/{GITEE_OWNER}/{GH_REPO}/releases?per_page=100&page={page}")
    except Exception as e:
        print(f"[release] Gitee releases 读取失败: {e}", file=sys.stderr)
        break
    if not isinstance(batch, list) or not batch:
        break
    for r in batch:
        if r.get("tag_name"):
            ge[r["tag_name"]] = r
    if len(batch) < 100:
        break
    page += 1
print(f"[release] Gitee releases: {len(ge)} 个")

# 5.3 补建缺失 release + 附件同步（按 tag_name 对齐；附件按名去重，幂等）
created = skipped = 0
assets_up = assets_skip_limit = assets_fail = 0
oversize = []   # (tag, name, size) 超 Gitee 100MB 上限
failed = []     # (tag, name, error)
for r in gh:
    tag = r.get("tag_name") or ""
    if not tag:
        continue
    ge_rel = ge.get(tag)
    if ge_rel is None:
        form = {"tag_name": tag,
                "name": r.get("name") or tag,
                "body": r.get("body") or "",
                "target_commitish": resolve_commitish(tag)}
        if r.get("prerelease"):
            form["prerelease"] = "true"
        try:
            st, res = gitee_api("POST", f"/repos/{GITEE_OWNER}/{GH_REPO}/releases", form=form)
            if st in (200, 201) and res and res.get("id"):
                created += 1
                ge_rel = res
                ge[tag] = res
                print(f"[release] 已创建: {tag} — {form['name']}")
            else:
                print(f"[release] 创建失败 {tag}: {str(res)[:200]}")
                failed.append((tag, "<release>", str(res)[:120]))
                continue
        except Exception as e:
            print(f"[release] 创建异常 {tag}: {e}")
            failed.append((tag, "<release>", str(e)[:120]))
            continue
    else:
        skipped += 1
    # 附件同步
    gh_assets = r.get("assets") or []
    if not gh_assets or NO_ASSETS:
        continue
    rid = ge_rel.get("id")
    try:
        st, existing = gitee_api("GET", f"/repos/{GITEE_OWNER}/{GH_REPO}/releases/{rid}/attach_files?per_page=100")
        existing_names = {a.get("name") for a in (existing or [])}
    except Exception as e:
        print(f"[release] 附件列表读取失败 {tag}: {e}")
        existing_names = set()
    for a in gh_assets:
        name = a.get("name") or ""
        size = a.get("size") or 0
        if not name:
            continue
        if name in existing_names:
            continue
        if size > ATTACH_LIMIT:
            assets_skip_limit += 1
            oversize.append((tag, name, size))
            continue
        path = None
        try:
            path = download_asset(a)
            real = os.path.getsize(path)
            if real > ATTACH_LIMIT:
                assets_skip_limit += 1
                oversize.append((tag, name, real))
                continue
            res = upload_attachment(rid, path, name)
            if res.get("id"):
                assets_up += 1
                existing_names.add(name)
                print(f"[release] 附件已上传: {tag} — {name} ({res.get('size')} bytes)")
            else:
                assets_fail += 1
                failed.append((tag, name, str(res)[:120]))
        except Exception as e:
            assets_fail += 1
            failed.append((tag, name, str(e)[:120]))
            print(f"[release] 附件上传失败 {tag} — {name}: {str(e)[:150]}")
        finally:
            if path:
                try: os.remove(path)
                except OSError: pass

print(f"[release] 汇总: 新建 {created} / 已存在 {skipped} / 附件上传 {assets_up}")
if oversize:
    print(f"[release] !! 超 Gitee 附件上限（100MB），未镜像，需另行处置（见 references/gitee-release-api.md）:")
    for tag, name, size in oversize:
        print(f"    {tag}: {name} ({size/1024/1024:.1f} MB)")
if failed:
    print(f"[release] !! 失败 {len(failed)} 项:")
    for tag, name, err in failed:
        print(f"    {tag}: {name}: {err}")
PYEOF
  fi
fi

echo "[done] 双仓库同步完成: $REPO_NAME → $GITEE_OWNER/$GH_REPO (gitee.com)"
