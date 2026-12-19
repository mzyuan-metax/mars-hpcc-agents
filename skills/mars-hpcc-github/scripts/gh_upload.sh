#!/bin/bash
# GitHub release asset 上传辅助（token 经 git credential store 内部读取）。
# 用法: bash gh_upload.sh <owner/repo> <release-id> <file> [label]
# 注意: 空响应=瞬态失败 → 调用方幂等重试；成功后核对返回 size 与本地一致。
R="$1"; RID="$2"; F="$3"; L="${4:-$(basename "$F")}"
T=$(printf "protocol=https\nhost=github.com\n\n" | git credential fill 2>/dev/null | grep '^password=' | cut -d= -f2)
[ -z "$T" ] && { echo TOKEN_EMPTY; exit 1; }
curl -s -X POST -H "Authorization: token $T" -H "Content-Type: application/octet-stream" \
  --data-binary @"$F" \
  "https://uploads.github.com/repos/$R/releases/$RID/assets?name=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$L")" \
  | python3 -c "import json,sys
d=json.load(sys.stdin)
print('  uploaded:', d.get('name'), d.get('size'), 'id=', d.get('id')) if d.get('name') else print('  UPLOAD_ERR:', str(d)[:200])"