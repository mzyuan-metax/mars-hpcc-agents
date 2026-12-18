#!/bin/bash
# watch_build.sh —— 在【本地机】运行：轮询离线机构建日志，见完成标记即退出并汇总。
# 背景：make kernel 数十分钟，paramiko/ssh 直跑长命令会超时/挂 channel；
#       正确做法是远程 nohup+setsid detach 构建，本脚本轻量轮询日志标记。
# 前提：已 remote_run.py --setup-key 设好免密（本脚本走 ssh 密钥，不用密码）。
#
# 用法：
#   RH=<真机内网IP> RU=test LOG='~/fa-build/build.log' bash watch_build.sh
# 可调：MARKER(完成标记,默认ALLDONE) INTERVAL(秒,60) MAX(轮数,100)
RH=${RH:-<真机内网IP>}
RU=${RU:-test}
LOG=${LOG:-'~/fa-build/build.log'}     # 远程日志路径（~ 在远程展开；务必单引号保持字面 ~）
MARKER=${MARKER:-ALLDONE}
INTERVAL=${INTERVAL:-60}
MAX=${MAX:-100}
SSH="ssh -F /dev/null -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=15 -i $HOME/.ssh/id_ed25519 $RU@$RH"

for i in $(seq 1 "$MAX"); do
  st=$($SSH "grep -c $MARKER $LOG 2>/dev/null; grep -oE '\[ *[0-9]+%\]' $LOG 2>/dev/null | tail -1; pgrep -cf 'htcc|clang' 2>/dev/null" 2>/dev/null)
  done_cnt=$(echo "$st" | sed -n 1p | tr -d '[:space:]')
  pct=$(echo "$st" | sed -n 2p | tr -d ' ')
  nproc=$(echo "$st" | sed -n 3p | tr -d '[:space:]')
  echo "[$(date +%H:%M:%S)] poll=$i marker($MARKER)=$done_cnt prog=${pct:-?} htcc/clang=${nproc:-?}"
  # 判完成只认日志标记；别用 pgrep 判（ssh 命令自身含标记串会被误 match）
  if [ "$done_cnt" != "0" ] && [ -n "$done_cnt" ]; then echo ">>> 检测到 $MARKER，构建结束 <<<"; break; fi
  sleep "$INTERVAL"
done

echo
echo "======== 最终汇总 ========"
$SSH "echo '--- 退出标记 ---'; grep -E 'KERNEL_EXIT|WHEEL_EXIT|$MARKER' $LOG; \
      echo '--- 错误(排除误报) ---'; grep -iE 'error:|fatal error|No such file|undefined reference' $LOG | grep -viE 'allow-shlib-undefined|Werror|error\.h' | tail -8; \
      echo '--- 产物 wheel ---'; find ~/fa-build ~/fa-offline -name '*.whl' 2>/dev/null | head; \
      echo '--- 日志尾8 ---'; tail -8 $LOG" 2>/dev/null