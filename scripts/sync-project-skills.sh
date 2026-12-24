#!/usr/bin/env bash
# sync-project-skills.sh —— 项目仓 mars/skills/ → mars-hpcc-agents → ~/.dsh/skills/ 汇聚与分发
#
# 架构（见 mars-hpcc-github §6A.18/§6A.19）：
#   项目会话在自身仓库有完整写权限，RSI 反哺直接写 main:mars/skills/mars-hpcc-<project>/
#   → 本脚本从各项目 main 汇聚到资产库 skills/（脱敏 + 门禁）
#   → 安装到 ~/.dsh/skills/ 生效
#   → 可选刷新该项目各版本分支的技能快照（A 方案）
#
# 用法:
#   bash scripts/sync-project-skills.sh <project-repo-dir> [--sync-branches]
#   bash scripts/sync-project-skills.sh --all [--sync-branches]   # 扫描 ~/dsh-space-mars/*-mars
#
# 约定:
#   - 项目仓技能路径: mars/skills/mars-hpcc-<project>/（与资产库同名，直接覆盖）
#   - 权威源恒为项目 main 分支；版本分支只读快照
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC_SKILLS="$REPO/skills"
DST_SKILLS="$HOME/.dsh/skills"
SECRETS="$HOME/.dsh/skills/.sanitize-secrets"
SYNC_BRANCHES=0
ALL=0
TARGET=""

while [ $# -gt 0 ]; do
  case "$1" in
    --sync-branches) SYNC_BRANCHES=1; shift ;;
    --all) ALL=1; shift ;;
    *) TARGET="$1"; shift ;;
  esac
done

if [ "$ALL" -eq 1 ]; then
  REPOS=( $(find "$HOME/dsh-space-mars" -maxdepth 1 -mindepth 1 -type d -name "*-mars" 2>/dev/null) )
else
  [ -n "$TARGET" ] || { echo "用法: $0 <project-repo-dir> [--sync-branches] | --all"; exit 2; }
  REPOS=( "$TARGET" )
fi

sync_one() {
  local proj="$1"
  [ -d "$proj/.git" ] || { echo "[skip] 非 git 仓库: $proj"; return 0; }
  local main_skills
  main_skills="$(git -C "$proj" show "origin/main:mars/skills" 2>/dev/null || git -C "$proj" show "main:mars/skills" 2>/dev/null || true)"
  [ -n "$main_skills" ] || { echo "[skip] 无 main:mars/skills/: $proj"; return 0; }

  local tmp
  tmp="$(mktemp -d)"
  git -C "$proj" archive "${main_skills}" | tar -x -C "$tmp"
  local n=0
  for d in "$tmp"/*/; do
    [ -f "$d/SKILL.md" ] || continue
    local name; name="$(basename "$d")"
    case "$name" in mars-hpcc-*) ;; *) echo "[skip] 非项目技能名: $name"; continue ;; esac
    # 汇聚到资产库 skills/
    rm -rf "$SRC_SKILLS/$name"
    cp -a "$d" "$SRC_SKILLS/$name"
    # 脱敏（按清单定长替换）
    if [ -f "$SECRETS" ]; then
      python3 - "$SECRETS" "$SRC_SKILLS/$name" <<'PYEOF'
import pathlib, sys
pairs=[]
for line in pathlib.Path(sys.argv[1]).read_text().splitlines():
    line=line.strip()
    if not line or line.startswith('#'): continue
    s,ph=(line.split('\t',1)+['<敏感信息占位符>'])[:2] if '\t' in line else (line,'<敏感信息占位符>')
    pairs.append((s.strip(),ph.strip() or '<敏感信息占位符>'))
for f in pathlib.Path(sys.argv[2]).rglob('*'):
    if not f.is_file(): continue
    try: t=f.read_text()
    except (UnicodeDecodeError, PermissionError): continue
    o=t
    for s,ph in pairs: t=t.replace(s,ph)
    if t!=o: f.write_text(t)
PYEOF
    fi
    # 安装到环境
    rm -rf "$DST_SKILLS/$name"
    cp -a "$SRC_SKILLS/$name" "$DST_SKILLS/$name"
    echo "[sync] $name ← $proj (main:mars/skills/)"
    n=$((n+1))
  done
  rm -rf "$tmp"

  # A 方案：刷新各版本分支的技能快照（仅有变化才提交）
  if [ "$SYNC_BRANCHES" -eq 1 ]; then
    local branch
    for branch in $(git -C "$proj" for-each-ref --format='%(refname:short)' refs/remotes/origin | sed 's|origin/||' | grep -vE '^main$|^HEAD$'); do
      if [ "$(git -C "$proj" rev-parse "origin/main:mars/skills" 2>/dev/null)" = "$(git -C "$proj" rev-parse "origin/$branch:mars/skills" 2>/dev/null)" ]; then
        continue
      fi
      local wt; wt="$(mktemp -d)"
      git -C "$proj" worktree add -q "$wt" "origin/$branch" 2>/dev/null || { rm -rf "$wt"; continue; }
      rm -rf "$wt/mars/skills"
      git -C "$proj" archive "origin/main:mars/skills" | tar -x -C "$wt/mars"
      if ! git -C "$wt" diff --quiet -- mars/skills; then
        git -C "$wt" add -A mars/skills
        git -C "$wt" commit -q -m "chore: sync project skills" 2>/dev/null || true
        echo "[branch] $proj:$branch ← main:mars/skills/"
      fi
      git -C "$proj" worktree remove --force "$wt" 2>/dev/null || rm -rf "$wt"
    done
  fi
  return "$n"
}

TOTAL=0
for p in "${REPOS[@]}"; do
  sync_one "$p" || true
done
echo "=== 资产库门禁 ==="
bash "$REPO/scripts/sync-sanitize.sh" --check
echo "=== 完成 ==="
