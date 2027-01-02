#!/bin/bash
# 推送前红线审计（规则见 mars-hpcc-github SKILL.md §0）。
# 用法:
#   bash audit.sh <repo目录>          # 全树审计: 禁串 + CI 文件 + 运维信息 + X系型号全树 + README GPU 型号 + README SDK 版本号
#   bash audit.sh --text <文件>       # commit message / release notes 正文审计:
#                                     #   禁串 + GPU 型号 + 版本号模式
#   bash audit.sh --desc <repo名>     # 远端仓库描述回读审计（org=mzyuan-metax）:
#                                     #   X 系型号 / 厂商标识 / 模板正确性（发布后必跑，§0.6/§4.2）
#   bash audit.sh --names <产物名>...  # 发布产物名审计（§3 产物命名卫生）:
#                                     #   tag/Release/wheel/二进制/.so/tar/.run/镜像名禁含 none/empty/
#                                     #   placeholder 等不明标识（wheel py3-none-any 兼容标签豁免）；
#                                     #   亦可 stdin 逐行读名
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
#   组织名豁免: mzyuan-metax（§0.7 默认 org，git clone URL / org 引用必然包含；
#           系用户自有公开 org 名，非厂商泄露——与 --desc 模式 ORG=mzyuan-metax 一致）
# GPU 型号误报（上游图像格式/布局记号，非 GPU 型号）:
#   NVCV_*（CV-CUDA 上游）图像格式宏实参 X000/X128 等通道格式码（NVCV_DETAIL_MAKE_* /
#   NVCV_IMAGE_FORMAT_* / NVCV_DATA_TYPE_* / MAKE_PIX_TYPE 行）与 swizzle 记号示例行
# GPU 型号标识（2026-12-21 修订）:
#   X 系型号（X201/X203/X204 等）——全仓禁止（含 AGENTS.md/源码注释/构建脚本/仓库描述/Projects）;
#   架构编号（htcore1000/1500/1600 等）——commit/notes/README/描述禁止，AGENTS.md/源码/构建
#   资料可保留（编译所需技术口径）。一律泛称 "Mars GPU"。

FP_FILTER="macaw|macaque|macarena|macabre|macaron|obamacare|ocamare|semacam|macaulay|macademia|MACaddress|gpuDirectRDMA|TMACache|MmaCallback|mmaCall|vmaCalculate|SchemaCalculate|amacare|macam|macarthur|macau|vmacache|mzyuan-metax"
B64_LINE='[A-Za-z0-9+/=]{60,}'
#   password=password（上游 populate_clickhouse_owners.py:65 关键字参数同名变量传递、
#           非凭据——pytorch-mars 2.16 移植全树审计实证 2027-01-02，老板批加白）
OPS_FP='ssl_keyfile_password|ssl_key_password|APPLE_PASSWORD|CLICKHOUSE_PASSWORD|AIBRIX_KV_CACHE_OL_PRIS_PASSWORD|password=os\.environ|password=\w+\.\w+|password=None|password=\w+\[|ATP_PASSWORD|DASHBOARD_PASSWORD|oracle_password|YourPassword123|password="secret"|assword=\$\{|password=password'
GPU_RE="X[0-9]{3}|htcore[0-9]+"
# GPU 型号误报过滤（行级上下文；仅排除上游图像格式/布局/数据类型记号行，真实型号命中不受影响）
#   flake8_linter.py（上游 pytorch tools/linter/adapters 的 X000 linting 占位码正则、
#           非 GPU 型号——判例库在册 2026-12-24 全版本分支复现；2027-01-02 老板批加白）
GPU_FP='NVCV_DETAIL_MAKE|NVCV_IMAGE_FORMAT|NVCV_DATA_TYPE|MAKE_PIX_TYPE|swizzle|MAKE_DATA_TYPE_ABBREV|FMT_IMAGE_PARAMS|DEF_PLANE_SWIZZLE|NVCV_PACKING|flake8_linter\.py'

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
  local real
  real=$(echo "$out" | grep -v -E "$GPU_FP")
  if [ -n "$real" ]; then
    echo "$real"
    echo "!! GPU 型号/架构编号命中，改泛称 \"Mars GPU\"（技术细节入 AGENTS.md）"
    return 1
  fi
  if [ -n "$out" ]; then
    local n
    n=$(echo "$out" | wc -l)
    echo "（仅上游图像格式记号误报，已过滤 $n 行）"
  fi
  return 0
}

HITS=0

if [ "$1" = "--desc" ]; then
  R="${2:?用法: bash audit.sh --desc <repo名>（org 固定 mzyuan-metax，可用 MZYUAN_ORG 覆盖）}"
  ORG="${MZYUAN_ORG:-mzyuan-metax}"
  T=$(printf "protocol=https\nhost=github.com\n\n" | git credential fill 2>/dev/null | grep '^password=' | cut -d= -f2)
  [ -z "$T" ] && { echo TOKEN_EMPTY; exit 1; }
  D=$(curl -s -H "Authorization: token $T" "https://api.github.com/repos/$ORG/$R" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("description") or "")')
  echo "== 远端描述回读: $ORG/$R =="
  echo "description: $D"
  RC=0
  if echo "$D" | grep -qE "\bX[0-9]{3}\b"; then
    echo "!! 描述含 X 系 GPU 型号（§0.6/§4.2 禁止），改为「<名称> on Mars HTHPCC Platform」后 PATCH 重验"; RC=1
  fi
  if echo "$D" | grep -qE "htcore[0-9]+"; then
    echo "!! 描述含架构编号（§4.2 禁止）"; RC=1
  fi
  if echo "$D" | grep -q -i -E "metax|maca|沐曦|mxgpu"; then
    echo "!! 描述含厂商标识（§0.1 红线）"; RC=1
  fi
  case "$D" in
    *" on Mars HTHPCC Platform") ;;
    "") echo "（描述为空——按 §4.2 模板设置）"; RC=1 ;;
    *) echo "?? 描述非固定模板（§4.2）——人工确认是否有意为之";;
  esac
  [ "$RC" -eq 0 ] && echo "DESC PASS" || echo "DESC FAIL"
  exit "$RC"
elif [ "$1" = "--text" ]; then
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
elif [ "$1" = "--names" ]; then
  # 发布产物名占位标识审计（§3 产物命名卫生，2026-12-24 确立）：
  # 检查 tag/Release/wheel/二进制/.so/tar/.run/镜像名是否含 none/empty/null/undefined/
  # unknown/placeholder/tbd 等不明确占位标识。
  # 用法: bash audit.sh --names <名1> <名2> ...  或  printf '%s\n' <名> | bash audit.sh --names
  # 豁免: wheel 标准兼容性标签（py3-none-any / cp312-none-linux_x86_64 等，
  #   ABI 位 "none" 为 PEP 425 合法值）。
  shift
  NAMES=("$@")
  if [ ${#NAMES[@]} -eq 0 ] && [ ! -t 0 ]; then
    while IFS= read -r line; do [ -n "$line" ] && NAMES+=("$line"); done
  fi
  if [ ${#NAMES[@]} -eq 0 ]; then
    echo "用法: bash audit.sh --names <产物名>...  （或 stdin 逐行读产物名）"; exit 2
  fi
  echo "== 发布产物名占位标识检查（禁 none/empty/null/undefined/unknown/placeholder/tbd）=="
  NHITS=0
  for name in "${NAMES[@]}"; do
    # 豁免 wheel 兼容性标签：py3-none-any / cp312-none-<platform>（ABI 位 none 合法）
    clean=$(printf '%s' "$name" | sed -E 's/(py[0-9]+|cp[0-9]+|pp[0-9]+)-(none|abi3)-([A-Za-z0-9_.]+\.whl)/\1-WHEELTAG-\3/')
    if printf '%s' "$clean" | grep -qiE '(^|[-_.:/])(none|empty|null|undefined|unknown|placeholder|tbd)([-_.:/]|$)'; then
      echo "  !! $name"
      NHITS=1
    fi
  done
  if [ "$NHITS" -eq 0 ]; then
    echo "无命中（产物名不含不明确占位标识）"
  else
    echo "!! 产物名含不明确占位标识——发布前替换为具体版本/平台/栈标识（§3 产物命名卫生）"
  fi
  exit "$NHITS"
else
  DIR="${1:-.}"
  [ -d "$DIR" ] || { echo "用法: bash audit.sh <repo目录> | --text <文件> | --names <产物名>... | --desc <repo名>"; exit 2; }

  # 永久豁免（2026-12-24）：组织 profile 仓库（mzyuan-metax/.github）不是 *-mars 移植仓，
  # 其内容由 mars-hpcc-agents/org-profile/ 权威源与 sync-sanitize.sh 门禁保证。
  # 判定：仓库根为 .github 且含 profile/README.md（GitHub），或 remote 指向 mzyuan-metax/.github（Gitee）。
  PROFILE_DIR=0
  if [ "$(basename "$DIR")" = ".github" ] && [ -f "$DIR/profile/README.md" ]; then
    PROFILE_DIR=1
  elif git -C "$DIR" remote -v 2>/dev/null | grep -qE '[:/]mzyuan-metax/\.github(\.git)?[[:space:]]'; then
    PROFILE_DIR=1
  fi
  if [ "$PROFILE_DIR" -eq 1 ]; then
    echo "== 组织 profile 仓库永久豁免 =="
    echo "AUDIT PASS (org profile exempt — 权威源 org-profile/ + sync-sanitize.sh 门禁)"
    exit 0
  fi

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
  done < <(find "$DIR" -maxdepth 2 -iname "README*.md" ! -name "*.orig.md" 2>/dev/null)
  [ "$RHITS" -eq 0 ] && echo "无命中"
  HITS=$((HITS + RHITS))

  echo "== 5. X 系 GPU 型号全树检查（全仓禁止，含 AGENTS.md/源码/构建脚本；2026-12-21 新规）=="
  # 上游词表/测试数据中如出现 X### 类巧合串，逐条人工定性（真命中→清理后重扫）；
  # GPU_FP 行级过滤上游图像格式/布局记号（NVCV_* 宏实参 X000/X128 等、swizzle 示例）
  XHITS=$(grep -rn --binary-files=without-match -E "\bX[0-9]{3}\b" "$DIR" --exclude-dir=.git 2>/dev/null | grep -v -E "$B64_LINE" | grep -v -E "$GPU_FP" | head -20)
  if [ -n "$XHITS" ]; then
    echo "$XHITS"
    echo "!! X 系 GPU 型号命中（仓库元数据全位置禁止，含描述/Projects），改泛称 \"Mars GPU\" 后重扫"
    HITS=$((HITS + 1))
  else
    echo "无命中"
  fi

  echo "== 6. README SDK 版本号检查（公共变量，README 禁；2026-12-23 新规，≥约束豁免）=="
  # SDK 版本在文档中的主要载体：mars 版本标识（-hpcc<SDK版本>）与 "SDK <版本号>"；
  # 「版本」小节表中的上游版本号（如 2.6.3）允许，不在本检查范围。
  # 例外（§5.2 修订）：① 最低版本约束 "HTHPCC SDK ≥ X.Y.Z" / "至少/最低 X.Y.Z" 允许——
  #   项目兼容性门槛，非构建环境快照（≥/>/至少/最低 豁免）；
  #   ② 具体包文件名允许——安装说明需具体可复制包名，.run/.tar.gz/.whl 等包名中
  #     SDK 版本保留（hpcc 版本 + 包扩展名连续 token 豁免）。
  # AGENTS.md / mars/ 允许出现 SDK 版本号（仓内唯一载体，SKILL.md §3/§5.2）。
  # 例外③（2026-12-25 新增，用户批准）：版本分支名/tag 名 `sdk-<SDK版本>` 豁免——
  #   分支名/tag 名是版本合法载体（§0.2「版本信息只由 tag 名、Release 标题、分支名承载」），
  #   非正文裸版本号；如 sdk-patches `sdk-3.10.2.6` 分支/Release tag。
  SDKHITS=0
  while IFS= read -r f; do
    H=$(grep -n -i -E "hpcc[0-9]+\.[0-9]+|SDK[^A-Za-z]{0,4}[0-9]+\.[0-9]+\.[0-9]+" "$f" 2>/dev/null \
        | grep -v -i -E "(≥|>=|>|至少|最低|minimum)[^0-9A-Za-z]{0,3}[0-9]+\.[0-9]" \
        | grep -v -E "hpcc[0-9][0-9.]*[-_A-Za-z0-9]*\.(run|tar\.gz|tgz|whl|zip|deb|rpm|txz)" \
        | grep -v -E "sdk-[0-9]+\.[0-9]+")
    if [ -n "$H" ]; then
      echo "$f:"
      echo "$H"
      SDKHITS=1
    fi
  done < <(find "$DIR" -maxdepth 2 -iname "README*.md" ! -name "*.orig.md" 2>/dev/null)
  if [ "$SDKHITS" -eq 0 ]; then
    echo "无命中"
  else
    echo "!! README 命中 SDK 版本号（公共变量、环境级信息）——移至 AGENTS.md §1 / wheel 版本段 / Release 后重扫；最低约束请写 HTHPCC SDK ≥ X.Y.Z"
    HITS=$((HITS + 1))
  fi

  echo
  if [ "$HITS" -eq 0 ]; then echo "AUDIT PASS"; else echo "AUDIT FAIL（见上方命中项）"; fi
fi
exit "$HITS"
