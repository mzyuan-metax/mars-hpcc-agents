#!/usr/bin/env bash
# sync-sanitize.sh —— ~/.dsh/skills/ → 仓库 skills/ 一键同步 + 脱敏 + 门禁扫描
#
# 模型：本地技能 = 运维事实（可含真机 IP/密码/凭据）；仓库 = 脱敏镜像。
# 每次「本地更新 → 入库」必须走本脚本，禁止手工 cp 后直接提交。
#
# 用法：
#   bash scripts/sync-sanitize.sh          # 同步全部技能 + 脱敏 + 门禁扫描（失败退出码 1）
#   bash scripts/sync-sanitize.sh --check  # 仅门禁扫描（提交前必跑）
#
# 脱敏依据（三层）：
#   1) 敏感字符串清单 ~/.dsh/skills/.sanitize-secrets —— **仅本地、永不入库**，
#      一行一条（# 开头为注释）：`敏感值` 或 `敏感值<TAB>自定义占位符`。
#      新发现敏感值时追加到此文件（如新真机 IP、新密码、账户名）。
#   2) 永不入库文件：config.json / *.bak* / .cred / 私钥（id_rsa*、id_ed25519*）。
#   3) 通用凭据模式门禁：ghp_/gho_/github_pat_/sk-/AKIA/PRIVATE KEY/疑似硬编码密码
#      赋值——命中即门禁失败（人工确认上下文后修脚本或脱敏）。
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$HOME/.dsh/skills"
DST="$REPO/skills"
SECRETS="$SRC/.sanitize-secrets"
CHECK_ONLY=0
[ "${1:-}" = "--check" ] && CHECK_ONLY=1

# ---------- 1) 同步（本地 → 仓库；仅含 SKILL.md 的目录） ----------
if [ "$CHECK_ONLY" -eq 0 ]; then
  [ -d "$SRC" ] || { echo "ERROR: $SRC 不存在"; exit 1; }
  mkdir -p "$DST"
  n_sync=0
  for d in "$SRC"/*/; do
    n=$(basename "$d")
    [ -f "$d/SKILL.md" ] || continue
    mkdir -p "$DST/$n"
    rsync -a --delete "$d" "$DST/$n/"
    n_sync=$((n_sync+1))
  done
  echo "[sync] 已同步 $n_sync 个技能目录"
fi

# ---------- 2) 脱敏 ----------
if [ "$CHECK_ONLY" -eq 0 ]; then
  # 2.1 永不入库文件
  find "$DST" \( -name "config.json" -o -name "*.bak" -o -name "*.bak-*" -o -name ".cred" \
       -o -name "id_rsa*" -o -name "id_ed25519*" -o -name "*.pem" \) -delete 2>/dev/null || true
  # 2.2 按敏感字符串清单替换（python 定长串替换，避免正则误伤）
  if [ -f "$SECRETS" ]; then
    python3 - "$SECRETS" "$DST" <<'PYEOF'
import pathlib, sys
secrets_file, dst = sys.argv[1], sys.argv[2]
pairs = []  # (secret, placeholder)
for line in pathlib.Path(secrets_file).read_text().splitlines():
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    if '\t' in line:
        s, ph = line.split('\t', 1)
        pairs.append((s.strip(), ph.strip() or '<敏感信息占位符>'))
    else:
        pairs.append((line, '<敏感信息占位符>'))
n = 0
for f in pathlib.Path(dst).rglob('*'):
    if not f.is_file():
        continue
    try:
        t = f.read_text()
    except (UnicodeDecodeError, PermissionError):
        continue
    orig = t
    for s, ph in pairs:
        if s in t:
            t = t.replace(s, ph)
            n += 1
    if t != orig:
        f.write_text(t)
print(f"[sanitize] 敏感串替换 {n} 处（清单 {len(pairs)} 条）")
PYEOF
  else
    echo "[sanitize] 警告：$SECRETS 不存在——仅做通用替换与门禁；建议维护该清单文件（一行一条敏感值）"
  fi
fi

# ---------- 3) 门禁扫描（命中即失败） ----------
FAIL=0
# 3.1 清单敏感串残留
if [ -f "$SECRETS" ]; then
  while IFS= read -r secret; do
    secret="$(echo "$secret" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')"
    [ -z "$secret" ] && continue
    case "$secret" in \#*) continue ;; esac
    if grep -rqF "$secret" "$DST" 2>/dev/null; then
      echo "[GATE FAIL] 敏感串残留（前 4 字符）：${secret:0:4}****"
      FAIL=1
    fi
  done < "$SECRETS"
fi
# 3.2 通用凭据模式
HITS=$(grep -rInE "(ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)" "$DST" 2>/dev/null | head -5 || true)
if [ -n "$HITS" ]; then
  echo "[GATE FAIL] 通用凭据模式命中："; echo "$HITS"; FAIL=1
fi
# 3.3 疑似硬编码密码赋值（排除尖括号占位符/环境变量/示例上下文）
HITS=$(grep -rInE "(password|passwd|RP|TOKEN|SECRET|_KEY)[[:space:]]*[:=][[:space:]]*[\"'][^\"']{4,}[\"']" "$DST" 2>/dev/null \
  | grep -vE "[:=][[:space:]]*[\"']<" \
  | grep -viE "example|placeholder|占位|environ|getenv|input\(|ask\(|credential|grep|printf|cut|dummy|changeme" | head -5 || true)
if [ -n "$HITS" ]; then
  echo "[GATE FAIL] 疑似硬编码密码（人工确认上下文后处理）："; echo "$HITS"; FAIL=1
fi

if [ "$FAIL" -ne 0 ]; then
  echo "==== 脱敏门禁：未通过。修复上述命中后重跑；严禁带命中提交 ===="
  exit 1
fi
echo "==== 脱敏门禁：通过 ===="
