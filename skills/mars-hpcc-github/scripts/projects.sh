#!/bin/bash
# GitHub Projects (ProjectsV2) 维护工具 —— 规范见 mars-hpcc-github SKILL.md §11。
# 一仓一看板（标题=仓库名）；看板固定结构 = 三个跟踪 Draft item（2027-01-02 迁移）：
#   版本状态 / 已知问题 / 待执行计划（issue 仅 bug/特性；原跟踪 issue 已关闭）
# token 经 git credential store 内部读取（需 project + repo scopes），不出现在命令行。
# 用法:
#   bash projects.sh list                               # 列出 org 全部看板
#   bash projects.sh show <repo>                        # 看板详情（字段/条目）
#   bash projects.sh ensure <repo>                      # 缺看板则建（标题=仓库名；幂等）
#   bash projects.sh items <repo>                       # 列看板条目（issue/PR + Status）
#   bash projects.sh link-issue <repo> <issue编号>      # 把 bug/特性 issue 挂到看板
#   bash projects.sh status <repo> <item-id> <Todo|In Progress|Done>
#   bash projects.sh seed <repo>                        # [DEPRECATED 2027-01-02] 不再创建跟踪 issue
set -u
ORG="${MZYUAN_ORG:-mzyuan-metax}"

die(){ echo "ERROR: $*" >&2; exit 1; }

tok(){ printf "protocol=https\nhost=github.com\n\n" | git credential fill 2>/dev/null | grep '^password=' | cut -d= -f2; }

rest(){ # METHOD PATH [datafile]
  local T M P D
  T=$(tok); [ -n "$T" ] || die "TOKEN_EMPTY"
  M="$1"; P="$2"; D="${3:-}"
  if [ -n "$D" ]; then
    curl -s -X "$M" -H "Authorization: token $T" -H "Content-Type: application/json" --data @"$D" "https://api.github.com/$P"
  else
    curl -s -X "$M" -H "Authorization: token $T" "https://api.github.com/$P"
  fi
}

gql(){ # QUERY_FILE [VARS_FILE] → 响应 JSON
  local T Q V PAYLOAD
  T=$(tok); [ -n "$T" ] || die "TOKEN_EMPTY"
  Q="$1"; V="${2:-}"
  PAYLOAD=$(mktemp)
  if [ -n "$V" ]; then
    python3 -c 'import json,sys
q=open(sys.argv[1]).read(); v=json.load(open(sys.argv[2]))
json.dump({"query":q,"variables":v},open(sys.argv[3],"w"))' "$Q" "$V" "$PAYLOAD"
  else
    python3 -c 'import json,sys
json.dump({"query":open(sys.argv[1]).read()},open(sys.argv[2],"w"))' "$Q" "$PAYLOAD"
  fi
  curl -s -X POST -H "Authorization: bearer $T" -H "Content-Type: application/json" \
    --data @"$PAYLOAD" https://api.github.com/graphql
  rm -f "$PAYLOAD"
}

# 查询 org 全部看板 → "number<TAB>id<TAB>url<TAB>title" 行
list_boards(){
  local Q; Q=$(mktemp)
  cat > "$Q" <<'EOF'
{
  organization(login: "ORG_PLACEHOLDER") {
    projectsV2(first: 100) {
      nodes { number title id url }
    }
  }
}
EOF
  sed -i "s/ORG_PLACEHOLDER/$ORG/" "$Q"
  gql "$Q" | python3 -c 'import json,sys
d=json.load(sys.stdin)
if "errors" in d: print("GQL_ERRORS:", json.dumps(d["errors"])[:400], file=sys.stderr); sys.exit(1)
for n in d["data"]["organization"]["projectsV2"]["nodes"]:
    print("\t".join([str(n["number"]), n["id"], n["url"], n["title"]]))'
  rm -f "$Q"
}

board_of(){ # <repo> → "number<TAB>id<TAB>url"（无则空）
  list_boards | awk -F'\t' -v r="$1" '$4==r {print $1"\t"$2"\t"$3}'
}

org_node_id(){
  local Q; Q=$(mktemp)
  cat > "$Q" <<EOF
{ organization(login: "$ORG") { id } }
EOF
  gql "$Q" | python3 -c 'import json,sys; print(json.load(sys.stdin)["data"]["organization"]["id"])'
  rm -f "$Q"
}

ensure(){ # <repo>
  local repo="$1" line num id url
  line=$(board_of "$repo")
  if [ -n "$line" ]; then
    num=$(echo "$line" | cut -f1); id=$(echo "$line" | cut -f2); url=$(echo "$line" | cut -f3)
    echo "BOARD_EXISTS $repo #$num $url"
    return 0
  fi
  local oid Q V R
  oid=$(org_node_id) || die "org node_id 获取失败"
  Q=$(mktemp); V=$(mktemp)
  cat > "$Q" <<'EOF'
mutation($ownerId: ID!, $title: String!) {
  createProjectV2(input: {ownerId: $ownerId, title: $title}) {
    projectV2 { id number title url }
  }
}
EOF
  python3 -c "import json,sys; json.dump({'ownerId':sys.argv[1],'title':sys.argv[2]},open(sys.argv[3],'w'))" "$oid" "$repo" "$V"
  R=$(gql "$Q" "$V")
  rm -f "$Q" "$V"
  echo "$R" | python3 -c 'import json,sys
d=json.load(sys.stdin)
if "errors" in d: print("GQL_ERRORS:", json.dumps(d["errors"])[:400], file=sys.stderr); sys.exit(1)
p=d["data"]["createProjectV2"]["projectV2"]
print("BOARD_CREATED " + p["title"] + " #" + str(p["number"]) + " " + p["url"])' || die "建板失败: $R"
}

items_q(){ # <number> → 响应 JSON
  local num="$1" Q V
  Q=$(mktemp); V=$(mktemp)
  cat > "$Q" <<'EOF'
query($login: String!, $number: Int!) {
  organization(login: $login) {
    projectV2(number: $number) {
      title url
      fields(first: 30) {
        nodes { ... on ProjectV2SingleSelectField { id name options { id name } } }
      }
      items(first: 100) {
        nodes {
          id
          content {
            __typename
            ... on Issue { number title state }
            ... on PullRequest { number title state }
            ... on DraftIssue { title }
          }
          fieldValues(first: 20) {
            nodes { ... on ProjectV2ItemFieldSingleSelectValue {
              field { ... on ProjectV2FieldCommon { name } } name } }
          }
        }
      }
    }
  }
}
EOF
  python3 -c "import json,sys; json.dump({'login':sys.argv[1],'number':int(sys.argv[2])},open(sys.argv[3],'w'))" "$ORG" "$num" "$V"
  gql "$Q" "$V"
  rm -f "$Q" "$V"
}

items(){ # <repo>
  local repo="$1" line num
  line=$(board_of "$repo"); [ -n "$line" ] || die "看板不存在: $repo（先 ensure）"
  num=$(echo "$line" | cut -f1)
  items_q "$num" | python3 -c 'import json,sys
d=json.load(sys.stdin)
if "errors" in d: print("GQL_ERRORS:", json.dumps(d["errors"])[:400], file=sys.stderr); sys.exit(1)
p=d["data"]["organization"]["projectV2"]
print("# " + p["title"] + " — " + p["url"])
for it in p["items"]["nodes"]:
    c=it["content"]; t=c.get("__typename","")
    if t=="Issue": label="issue#%s [%s] %s" % (c["number"], c["state"], c["title"])
    elif t=="PullRequest": label="PR#%s [%s] %s" % (c["number"], c["state"], c["title"])
    else: label="draft: " + c.get("title","?")
    st=""
    for fv in it["fieldValues"]["nodes"]:
        if fv.get("field",{}).get("name")=="Status": st=fv.get("name","")
    print("  %s  [%-11s]  %s" % (it["id"], st or "-", label))'
}

show(){ # <repo>
  local repo="$1" line num
  line=$(board_of "$repo"); [ -n "$line" ] || die "看板不存在: $repo（先 ensure）"
  num=$(echo "$line" | cut -f1)
  items_q "$num" | python3 -c 'import json,sys
d=json.load(sys.stdin)
if "errors" in d: print("GQL_ERRORS:", json.dumps(d["errors"])[:400], file=sys.stderr); sys.exit(1)
p=d["data"]["organization"]["projectV2"]
print("# " + p["title"] + " — " + p["url"])
print("## 单选字段:")
for f in p["fields"]["nodes"]:
    if not f.get("name"): continue
    opts=", ".join(o["name"] for o in f.get("options",[]))
    print("  " + f["name"] + ": " + opts)
print("## 条目（%d）:" % len(p["items"]["nodes"]))'
  items "$repo"
}

link_issue(){ # <repo> <issue-number>
  local repo="$1" n="$2" line num node_id R
  [ -n "$n" ] || die "用法: projects.sh link-issue <repo> <issue编号>"
  line=$(board_of "$repo"); [ -n "$line" ] || die "看板不存在: $repo（先 ensure）"
  num=$(echo "$line" | cut -f1); local bid; bid=$(echo "$line" | cut -f2)
  node_id=$(rest GET "repos/$ORG/$repo/issues/$n" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("node_id",""))')
  [ -n "$node_id" ] || die "issue 获取失败: $repo#$n"
  local Q V
  Q=$(mktemp); V=$(mktemp)
  cat > "$Q" <<'EOF'
mutation($projectId: ID!, $contentId: ID!) {
  addProjectV2ItemById(input: {projectId: $projectId, contentId: $contentId}) {
    item { id }
  }
}
EOF
  python3 -c "import json,sys; json.dump({'projectId':sys.argv[1],'contentId':sys.argv[2]},open(sys.argv[3],'w'))" "$bid" "$node_id" "$V"
  R=$(gql "$Q" "$V"); rm -f "$Q" "$V"
  echo "$R" | python3 -c 'import json,sys
d=json.load(sys.stdin)
if "errors" in d: print("GQL_ERRORS:", json.dumps(d["errors"])[:400], file=sys.stderr); sys.exit(1)
it=d["data"]["addProjectV2ItemById"]["item"]
print("LINKED item=" + (it["id"] if it else "?"))'
}

set_status(){ # <repo> <item-id> <Todo|In Progress|Done>
  local repo="$1" item="$2" val="$3" line num bid R
  [ -n "$item" ] && [ -n "$val" ] || die "用法: projects.sh status <repo> <item-id> <Todo|In Progress|Done>"
  line=$(board_of "$repo"); [ -n "$line" ] || die "看板不存在: $repo（先 ensure）"
  num=$(echo "$line" | cut -f1); bid=$(echo "$line" | cut -f2)
  # 找 Status 字段与选项 id
  local FS; FS=$(items_q "$num" | python3 -c 'import json,sys
d=json.load(sys.stdin)
if "errors" in d: sys.exit(1)
for f in d["data"]["organization"]["projectV2"]["fields"]["nodes"]:
    if f.get("name")=="Status":
        for o in f["options"]:
            print(f["id"] + "\t" + o["id"] + "\t" + o["name"])
        break')
  [ -n "$FS" ] || die "看板无 Status 字段: $repo"
  local fid oid
  fid=$(echo "$FS" | awk -F'\t' -v v="$val" '$3==v {print $1; exit}')
  oid=$(echo "$FS" | awk -F'\t' -v v="$val" '$3==v {print $2; exit}')
  [ -n "$fid" ] || die "Status 无选项: $val"
  local Q V
  Q=$(mktemp); V=$(mktemp)
  cat > "$Q" <<'EOF'
mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $optionId: String!) {
  updateProjectV2ItemFieldValue(input: {projectId: $projectId, itemId: $itemId, fieldId: $fieldId, value: {singleSelectOptionId: $optionId}}) {
    projectV2Item { id }
  }
}
EOF
  python3 -c "import json,sys; json.dump({'projectId':sys.argv[1],'itemId':sys.argv[2],'fieldId':sys.argv[3],'optionId':sys.argv[4]},open(sys.argv[5],'w'))" "$bid" "$item" "$fid" "$oid" "$V"
  R=$(gql "$Q" "$V"); rm -f "$Q" "$V"
  echo "$R" | python3 -c 'import json,sys
d=json.load(sys.stdin)
if "errors" in d: print("GQL_ERRORS:", json.dumps(d["errors"])[:400], file=sys.stderr); sys.exit(1)
it=((d.get("data") or {}).get("updateProjectV2ItemFieldValue") or {}).get("projectV2Item")
print("STATUS_SET " + (it["id"] if it else "?"))'
}

ensure_labels(){ # <repo>
  local repo="$1" name
  for name in version-status known-issue plan; do
    rest GET "repos/$ORG/$repo/labels" | python3 -c "import json,sys; sys.exit(0 if any(l['name']=='$name' for l in json.load(sys.stdin)) else 1)" && continue
    local D; D=$(mktemp)
    python3 -c "import json,sys; json.dump({'name':sys.argv[1],'color':'1d76db','description':'mars-hpcc-github Projects 跟踪标签'},open(sys.argv[2],'w'))" "$name" "$D"
    rest POST "repos/$ORG/$repo/labels" "$D" > /dev/null
    rm -f "$D"
    echo "LABEL_CREATED $name"
  done
}

create_issue(){ # <repo> <title> <label> <body-file> → issue number
  local repo="$1" title="$2" label="$3" body="$4" D
  D=$(mktemp)
  python3 -c "import json,sys; json.dump({'title':sys.argv[1],'labels':[sys.argv[2]],'body':open(sys.argv[3]).read()},open(sys.argv[4],'w'))" "$title" "$label" "$body" "$D"
  rest POST "repos/$ORG/$repo/issues" "$D" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d.get("number",""))'
  rm -f "$D"
}

issue_exists(){ # <repo> <title> → 0=存在
  local repo="$1" title="$2"
  rest GET "repos/$ORG/$repo/issues?state=all&per_page=100" | python3 -c "import json,sys
d=json.load(sys.stdin)
sys.exit(0 if any(i['title']=='''$title''' and 'pull_request' not in i for i in d) else 1)"
}

seed(){ # <repo>
  local repo="$1" line num today body n
  echo "[DEPRECATED 2027-01-02] seed 已废止：跟踪内容已迁各仓 Project Draft item（原 222 条跟踪 issue 已关闭），不再创建跟踪 issue；新仓看板初始化用 ensure + 建 Draft item（SKILL.md §11.5）。" >&2
  return 1
  today=$(date +%F)
  ensure "$repo" > /dev/null || die "ensure 失败"
  line=$(board_of "$repo"); num=$(echo "$line" | cut -f1); local bid; bid=$(echo "$line" | cut -f2)
  ensure_labels "$repo"

  body=$(mktemp)
  cat > "$body" <<EOF
## 当前版本状态（跟踪基线）

- **已支持版本**：<由维护 agent 填写：版本列表与最新 tag>
- **HPCC SDK**：<SDK 版本>
- **最新 tag/Release/wheel/镜像**：<由维护 agent 填写>
- **维护技能**：\`<技能名>\`
- **最近核实**：$today

> 新版本发布后更新本 issue；bug 见「已知问题」、计划见「待执行计划」（同仓库标签过滤）。
EOF
  if issue_exists "$repo" "版本状态"; then echo "ISSUE_EXISTS 版本状态"; else
    n=$(create_issue "$repo" "版本状态" "version-status" "$body"); echo "ISSUE_CREATED 版本状态 #$n"
  fi
  cat > "$body" <<EOF
## 已知问题 / 限制

- （暂无——新发现 bug/限制请追加评论，或在仓库新建 issue 打 \`known-issue\` 标签并挂看板）

> 逐条格式：现象 → 位置 → 状态。来源：维护技能与真机验证记录。修复后更新状态。
EOF
  if issue_exists "$repo" "已知问题"; then echo "ISSUE_EXISTS 已知问题"; else
    n=$(create_issue "$repo" "已知问题" "known-issue" "$body"); echo "ISSUE_CREATED 已知问题 #$n"
  fi
  cat > "$body" <<EOF
## 待执行计划（待做清单）

- [ ] <由维护 agent 填写：功能/优化/待决策；多工作区 agent 均可提交条目>

> 完成项勾选并附证据（commit SHA / tag / wheel / 镜像 tag）。项目维护 agent 读取本清单干活。
EOF
  if issue_exists "$repo" "待执行计划"; then echo "ISSUE_EXISTS 待执行计划"; else
    n=$(create_issue "$repo" "待执行计划" "plan" "$body"); echo "ISSUE_CREATED 待执行计划 #$n"
  fi
  rm -f "$body"

  # 挂看板（幂等：已挂会报已存在错误，容忍）+ 置 Status=Todo
  for t in "版本状态" "已知问题" "待执行计划"; do
    n=$(rest GET "repos/$ORG/$repo/issues?state=all&per_page=100" | python3 -c "import json,sys
d=json.load(sys.stdin)
print(next((str(i['number']) for i in d if i['title']=='''$t''' and 'pull_request' not in i),''))")
    [ -n "$n" ] || { echo "SKIP $t（issue 未找到）"; continue; }
    node_id=$(rest GET "repos/$ORG/$repo/issues/$n" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("node_id",""))')
    Q=$(mktemp); V=$(mktemp)
    cat > "$Q" <<'EOF'
mutation($projectId: ID!, $contentId: ID!) {
  addProjectV2ItemById(input: {projectId: $projectId, contentId: $contentId}) { item { id } }
}
EOF
    python3 -c "import json,sys; json.dump({'projectId':sys.argv[1],'contentId':sys.argv[2]},open(sys.argv[3],'w'))" "$bid" "$node_id" "$V"
    for attempt in 1 2; do
      R=$(gql "$Q" "$V")
      iid=$(echo "$R" | python3 -c 'import json,sys
d=json.load(sys.stdin)
node=(d.get("data") or {}).get("addProjectV2ItemById") or {}
it=node.get("item")
print(it["id"] if it else "")')
      [ -n "$iid" ] && break
      sleep 3   # 瞬态错误（temporarily ...）重试一次
    done
    rm -f "$Q" "$V"
    if [ -z "$iid" ]; then echo "LINK_NOTE $t: $(echo "$R" | head -c 200)"; continue; fi
    st=$(set_status "$repo" "$iid" "Todo" 2>/dev/null || true)
    echo "LINKED $t #$n item=$iid ${st:-}"
  done
}

cmd="${1:-}"; shift || true
case "$cmd" in
  list)       list_boards | awk -F'\t' '{printf "#%-4s %s  %s\n", $1, $4, $3}' ;;
  show)       show "${1:?用法: projects.sh show <repo>}" ;;
  ensure)     ensure "${1:?用法: projects.sh ensure <repo>}" ;;
  items)      items "${1:?用法: projects.sh items <repo>}" ;;
  link-issue) link_issue "${1:?用法: projects.sh link-issue <repo> <issue编号>}" "${2:?}" ;;
  status)     set_status "${1:?用法: projects.sh status <repo> <item-id> <Todo|In Progress|Done>}" "${2:?}" "${3:?}" ;;
  seed)       seed "${1:?用法: projects.sh seed <repo>}" ;;
  *) echo "用法: bash projects.sh {list|show|ensure|items|link-issue|status|seed} ..."; exit 2 ;;
esac
