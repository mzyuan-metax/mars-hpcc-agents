#!/bin/bash
# 推送前红线审计（规则见 mars-hpcc-github SKILL.md §0）。
# 用法:
#   bash audit.sh <repo目录>          # 全树审计: 禁串 + CI 文件 + 运维信息 + README GPU 型号
#   bash audit.sh --text <文件>       # commit message / release notes 正文审计:
#                                     #   禁串 + GPU 型号 + 版本号模式
# 退出码: 0=通过; 1=有命中需人工定性; 2=用法错误。
#
# 禁串（厂商与源栈标识）: metax / maca / 沐曦 / mxgpu 等。
# 已知自然词/上游标识符误报（命中时人工确认，不自动放行）:
#   自然词: macaw / macaque / macarena / macabre / macaron / obamacare / ocamare /
#           ocamare /semacam / macaulay / macademia（PyTorch 官方测试变量）
#   上游标识符: MACaddress / gpuDirectRDMA*（含 "MACa" 子串）/ TMACache*（TMA+Cache）/
#           *MmaCallback*（Mma+Call）/ mmaCall / vmaCalculate*（VMA+Calc）
#   tokenizer 词表（多语言语料，不可改动）: ocamare / macam（含 bermacam）/ macarthur
#   二进制嵌图: 超长 base64 串中的巧合子串（按 [A-Za-z0-9+/=]{60,} 行级过滤）
# GPU 型号标识（commit/notes/README 禁用，AGENTS.md/源码/构建资料豁免）:
#   X 系型号（X201/X204 等）、架构编号（htcore1000/1500/1600 等）→ 泛称 "Mars GPU"。

FP_FILTER="macaw|macaque|macarena|macabre|macaron|obamacare|ocamare|semacam|macaulay|macademia|MACaddress|gpuDirectRDMA|TMACache|MmaCallback|mmaCall|vmaCalculate|SchemaCalculate|amacare|macam|macarthur|macau|vmacache"
B64_LINE='[A-Za-z0-9+/=]{60,}'
OPS_FP='ssl_keyfile_password|ssl_key_password|APPLE_PASSWORD|CLICKHOUSE_PASSWORD|AIBRIX_KV_CACHE_OL_PRIS_PASSWORD|password=os\.environ|password=\w+\.\w+|password=None|password=\w+\[|ATP_PASSWORD|DASHBOARD_PASSWORD|oracle_password|YourPassword123|password="secret"|assword=\$\{'
GPU_RE="X[0-9]{3}|htcore[0-9]+"

check_forbidden() {  # $1=目标（文件或目录）→ 0=干净
  local out real
  out=$(grep -rn -i -E "metax|maca|沐曦|mxgpu" "$1" --exclude-dir=.git 2>/dev/null)
  [ -z "$out" ] && return 0
  real=$(echo "$out" | grep -v -i -E "$FP_FILTER" | grep -v -E "$B64_LINE")
  if [ -n "$real" ]; then
    echo "$real"
    echo "!! 禁串命中（上方列表），逐条人工定性：真命中→清理后重扫；自然词误报→记录可放行"
    return 1
  fi
  echo "（仅自然词误报，已过滤）"
  return 0
}

check_gpu() {  # $1=文件 → 0=干净
  local out
  out=$(grep -n -E "$GPU_RE" "$1" 2>/dev/null)
  if [ -n "$out" ]; then
    echo "$out"
    echo "!! GPU 型号/架构编号命中，改泛称 \"Mars GPU\"（技术细节入 AGENTS.md）"
    return 1
  fi
  return 0
}

HITS=0

if [ "$1" = "--text" ]; then
  F="$2"
  [ -f "$F" ] || { echo "用法: bash audit.sh --text <commit信息或notes文件>"; exit 2; }
  echo "== 1. 禁串扫描（子串级、大小写不敏感）=="
  check_forbidden "$F" || HITS=1
  echo "== 2. GPU 型号标识 =="
  check_gpu "$F" || HITS=1
  echo "== 3. 版本号模式（commit/notes 正文零版本号）=="
  VER=$(grep -n -E "[0-9]+\.[0-9]+" "$F" 2>/dev/null)
  if [ -n "$VER" ]; then
    echo "$VER"
    echo "!! 疑似版本号命中（如 2.6.3 / 3.10.2.6 / 0.35.0）；专有名词含数字可豁免，逐条人工确认"
    HITS=1
  else
    echo "无命中"
  fi
else
  DIR="${1:-.}"
  [ -d "$DIR" ] || { echo "用法: bash audit.sh <repo目录> | bash audit.sh --text <文件>"; exit 2; }

  echo "== 1. 禁串扫描（子串级、大小写不敏感）=="
  check_forbidden "$DIR" || HITS=1

  echo "== 2. CI/治理文件检查 =="
  CI_FOUND=$(find "$DIR" -maxdepth 3 \
    \( -name ".github" -o -name ".gitlab-ci.yml" -o -name "azure-pipelines.yml" \
       -o -name ".travis.yml" -o -name ".ci" -o -name "CODEOWNERS" \
       -o -name ".pre-commit-config.yaml" -o -name ".circleci" \) 2>/dev/null)
  if [ -n "$CI_FOUND" ]; then
    echo "$CI_FOUND"
    echo "!! 发现 CI/治理文件，按约定移除（含 dependabot 分支清理：git push origin --delete dependabot/*）"
    HITS=1
  else
    echo "无 CI 文件"
  fi

  echo "== 3. 运维信息抽查（凭据/内网迹象）=="
  # /static/ 为 web 静态资源目录（压缩 UI 框架代码含 Password= 类组件名，已知误报，排除）
  OPS=$(grep -rn -i -E "sshpass|password=|BEGIN (RSA|OPENSSH) PRIVATE KEY" "$DIR" --exclude-dir=.git 2>/dev/null | grep -v -i -E "$OPS_FP" | grep -v "/static/" | head -20)
  if [ -n "$OPS" ]; then
    echo "$OPS"
    echo "!! 发现疑似凭据/密钥内容，严禁推送"
    HITS=1
  else
    echo "无命中"
  fi

  echo "== 4. README GPU 型号标识（README 禁；AGENTS.md/源码豁免）=="
  RHITS=0
  while IFS= read -r f; do
    check_gpu "$f" && continue
    RHITS=1
  done < <(find "$DIR" -maxdepth 2 -iname "README*.md" 2>/dev/null)
  [ "$RHITS" -eq 0 ] && echo "无命中"
  HITS=$((HITS + RHITS))

  echo
  if [ "$HITS" -eq 0 ]; then echo "AUDIT PASS"; else echo "AUDIT FAIL（见上方命中项）"; fi
fi
exit "$HITS"