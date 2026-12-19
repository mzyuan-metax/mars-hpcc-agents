#!/bin/bash
# GitHub REST API 辅助（token 经 git credential store 内部读取，不出现在命令行）。
# 用法: bash gh_api.sh <METHOD> <api-path> [json-data-file]
# 例:   bash gh_api.sh GET repos/<org>/<repo>
#       bash gh_api.sh POST orgs/<org>/repos /tmp/repo.json
#       bash gh_api.sh DELETE repos/<org>/<repo>/releases/<id>
M="$1"; P="$2"; D="$3"
T=$(printf "protocol=https\nhost=github.com\n\n" | git credential fill 2>/dev/null | grep '^password=' | cut -d= -f2)
[ -z "$T" ] && { echo TOKEN_EMPTY; exit 1; }
if [ -n "$D" ]; then
  curl -s -X "$M" -H "Authorization: token $T" -H "Content-Type: application/json" --data @"$D" "https://api.github.com/$P"
else
  curl -s -X "$M" -H "Authorization: token $T" "https://api.github.com/$P"
fi