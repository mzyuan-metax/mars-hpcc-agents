#!/usr/bin/env bash
# install-skills.sh —— 把资产库 skills/ 安装到 DSH 环境 ~/.dsh/skills/（权威源 → 环境）
#
# 使用场景（mars-hpcc-github §0.10 / §0.11）：
#   项目会话 RSI 反哺在 mars-hpcc-agents/skills/ 直接更新技能后，
#   必须执行本脚本安装到 ~/.dsh/skills/，新会话才会加载更新；
#   随后提交推送 mars-hpcc-agents（GitHub + Gitee）完成资产落盘。
#
# 用法:
#   bash scripts/install-skills.sh            # 安装全部技能并做 --check 门禁
#   bash scripts/install-skills.sh <技能名>   # 仅安装指定技能（如 mars-hpcc-llamacpp）
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$REPO/skills"
DST="$HOME/.dsh/skills"
SECRETS="$DST/.sanitize-secrets"

[ -d "$SRC" ] || { echo "ERROR: $SRC 不存在"; exit 1; }
[ -d "$DST" ] || { echo "ERROR: $DST 不存在"; exit 1; }

# 1) 先过资产库脱敏门禁（不通过则拒绝安装）
bash "$REPO/scripts/sync-sanitize.sh" --check

# 2) 安装（默认全部；可指定单个技能名）
if [ $# -gt 0 ]; then
  for name in "$@"; do
    [ -f "$SRC/$name/SKILL.md" ] || { echo "ERROR: 技能不存在: $name"; exit 1; }
    mkdir -p "$DST/$name"
    rsync -a --delete --exclude='.sanitize-secrets' "$SRC/$name/" "$DST/$name/"
    echo "[install] $name ← $SRC/$name"
  done
else
  n=0
  for d in "$SRC"/*/; do
    [ -f "$d/SKILL.md" ] || continue
    name="$(basename "$d")"
    mkdir -p "$DST/$name"
    rsync -a --delete --exclude='.sanitize-secrets' "$d" "$DST/$name/"
    n=$((n+1))
  done
  echo "[install] 已安装 $n 个技能 → $DST"
fi

# 3) 保护本地敏感清单（不因安装丢失）
[ -f "$SECRETS" ] || true
echo "=== 安装完成；新开会话生效 ==="
