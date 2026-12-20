#!/bin/bash
# 平台兼容性自检（切换平台时先跑本脚本；SKILL.md §9.11）
# 覆盖 audit.sh / gh_api.sh / gh_upload.sh 的工具与行为依赖。
# 用法: bash platform-selftest.sh
# 主支持环境: Linux + GNU coreutils/grep/find（当前工作区环境）。
# macOS/Git-Bash 基本可用（注意 regex/locale 细节）；BusyBox 与 Windows 原生不支持。
rc=0
echo "== 平台兼容性自检 =="

# 1) bash（脚本用进程替换/local，非 POSIX sh）
if [ -n "${BASH_VERSION:-}" ]; then
  echo "PASS bash $BASH_VERSION"
else
  echo "FAIL 非 bash 环境（脚本要求 bash，不能用 sh/dash 执行）"; rc=1
fi

# 2) grep ERE 区间量词 {n,}（audit.sh 的 base64 行过滤依赖）
if printf 'aaaaaaaaaa\n' | grep -qE 'a{3,}' 2>/dev/null; then
  echo "PASS grep 区间量词 {n,}"
else
  echo "FAIL grep 不支持区间量词 {n,} —— 适配：B64_LINE 改用 awk 或定长等价式"; rc=1
fi

# 3) grep --exclude-dir（audit.sh 排除 .git 依赖）
if grep --help 2>/dev/null | grep -q -- "--exclude-dir"; then
  echo "PASS grep --exclude-dir"
else
  echo "WARN grep 无 --exclude-dir —— 适配：改用 --exclude 或 find -prune 方案"; rc=$((rc+0))
fi

# 4) find -maxdepth（audit.sh CI/README 扫描依赖）
if find . -maxdepth 1 -name "__nonexistent__" >/dev/null 2>&1; then
  echo "PASS find -maxdepth"
else
  echo "FAIL find 无 -maxdepth —— 适配：改 find + awk 按路径深度过滤"; rc=1
fi

# 5) UTF-8 中文禁串匹配（沐曦）
cm=$(locale charmap 2>/dev/null)
if printf '沐曦\n' | grep -q 沐曦 2>/dev/null; then
  echo "PASS 中文匹配（locale charmap=${cm:-?}）"
else
  echo "WARN 中文匹配异常（locale charmap=${cm:-?}）—— 适配：export LC_ALL=C.UTF-8 后重跑"; rc=$((rc+0))
fi

# 6) 配套工具（gh_api.sh / gh_upload.sh 依赖）
for t in curl python3 git; do
  if command -v "$t" >/dev/null 2>&1; then
    echo "PASS $t"
  else
    echo "FAIL 缺少 $t（gh_api/gh_upload 依赖）"; rc=1
  fi
done

# 7) git credential store（token 读取路径，gh_api/gh_upload 依赖）
if git config --get credential.helper >/dev/null 2>&1 || [ -f "$HOME/.git-credentials" ]; then
  echo "PASS git credential 可用"
else
  echo "WARN git credential 未配置 —— gh_api/gh_upload 需先配置 credential store"
fi

echo
if [ "$rc" -eq 0 ]; then
  echo "SELFTEST PASS —— 当前平台可用（Linux+GNU 为主支持；macOS/Git-Bash 基本可用）"
else
  echo "SELFTEST 存在 FAIL 项 —— 按上方提示适配后再使用；BusyBox/Windows 原生不受支持"
fi
exit "$rc"