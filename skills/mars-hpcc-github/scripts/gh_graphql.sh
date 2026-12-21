#!/bin/bash
# GitHub GraphQL API 辅助（ProjectsV2 等仅 GraphQL 的接口用）。
# token 经 git credential store 内部读取，不出现在命令行。
# 用法: bash gh_graphql.sh <graphql-query文件> [variables-json文件]
# 例:   bash gh_graphql.sh q.graphql vars.json
Q="$1"; V="${2:-}"
[ -f "$Q" ] || { echo "用法: bash gh_graphql.sh <query文件> [vars文件]"; exit 2; }
T=$(printf "protocol=https\nhost=github.com\n\n" | git credential fill 2>/dev/null | grep '^password=' | cut -d= -f2)
[ -z "$T" ] && { echo TOKEN_EMPTY; exit 1; }
PAYLOAD=$(mktemp)
trap 'rm -f "$PAYLOAD"' EXIT
if [ -n "$V" ]; then
  python3 -c '
import json,sys
q=open(sys.argv[1]).read(); v=json.load(open(sys.argv[2]))
json.dump({"query":q,"variables":v},open(sys.argv[3],"w"))' "$Q" "$V" "$PAYLOAD"
else
  python3 -c '
import json,sys
json.dump({"query":open(sys.argv[1]).read()},open(sys.argv[2],"w"))' "$Q" "$PAYLOAD"
fi
curl -s -X POST -H "Authorization: bearer $T" -H "Content-Type: application/json" \
  --data @"$PAYLOAD" https://api.github.com/graphql