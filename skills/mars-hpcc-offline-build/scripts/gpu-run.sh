#!/bin/bash
# gpu-run.sh — 真 GPU / CPU 任务统一调度器（Mars HTHPCC 2 卡机，128 核）
#
# 用法:
#   ./gpu-run.sh -g 1 -t 600 ./test-backend-ops -b HPCC0   # 1 卡任务，最多 2 个并行
#   ./gpu-run.sh -g 2 -t 900 ./llama-cli --split-mode tensor ... # 2 卡任务，独占串行
#   ./gpu-run.sh -g 0 -t 600 ./test-backend-ops -b CPU     # 纯 CPU 任务，不占 GPU 令牌
#   ./gpu-run.sh -g 0 -t 300 python3 bench.py             # 纯 CPU 任务（如 Python 基准）
#
# 调度与限额策略（自动，按编译任务存在与否分档）:
#   - 编译任务（cmake/ninja/make/htcc/gcc/g++/clang/cicc 等）优先：检测到任一编译进程在跑 → 保守档
#       保守档: GPU 任务整机 CPU 上限 50%（1卡=32核, 2卡=64核）；CPU 任务上限 50%（64核）
#   - 无编译任务 → 高档:
#       高档: GPU 任务整机 CPU 上限 90%（1卡=57核, 2卡=114核）；CPU 任务上限 85%（108核）
#   - 高档是"上限"而非"预留"：任务不一定吃满，只是允许用到该值；配额用 systemd-run CPUQuota 硬限制
#   - -g 0 的 CPU 任务不占 GPU 令牌（与 GPU 任务可并行），但同样受 CPUQuota + 超时约束
#   - 卡令牌: -g 1 最多 2 个并行；-g 2 独占串行；flock 保护
#   - timeout 包裹用户命令，超时 kill 进程组；trap EXIT 归还令牌
#   - 编译任务本身不要走本脚本，直接并行跑

set -u
source /etc/profile.d/hpcc.sh 2>/dev/null || true

STATE=/tmp/gpu-run.state
LOCK=/tmp/gpu-run.lock
GPUS=2
NEED=1
TIMEOUT=1800
POLL=3
TOTAL_CPUS=$(nproc 2>/dev/null || echo 128)
CAP_GPU_LOW=50        # 有编译任务时 GPU 任务整机 CPU 上限 %
CAP_GPU_HIGH=90       # 无编译任务时 GPU 任务整机 CPU 上限 %
CAP_CPU_LOW=50        # 有编译任务时 CPU 任务上限 %
CAP_CPU_HIGH=85       # 无编译任务时 CPU 任务上限 %
COMPILE_PATTERN='(^|/)(cmake|ninja|make|gmake|htcc|cicc|gcc|g\+\+|cc1plus|clang|clang\+\+|nvcc|cucc|ld|collect2)( |$)|[ /]make -j|cmake --build|setup.py.*build|pip install'
HAS_SYSTEMD=0
command -v systemd-run >/dev/null 2>&1 && systemctl --user is-system-running >/dev/null 2>&1 && HAS_SYSTEMD=1

die() { echo "gpu-run: $*" >&2; exit 2; }

while getopts "g:t:" opt; do
  case "$opt" in
    g) NEED="$OPTARG" ;;
    t) TIMEOUT="$OPTARG" ;;
    *) die "usage: $0 [-g 0|1|2] [-t seconds] <command> [args...]" ;;
  esac
done
shift $((OPTIND - 1))
[ $# -ge 1 ] || die "no command given"
[[ "$NEED" =~ ^[012]$ ]] || die "-g must be 0 (CPU), 1 or 2 (GPU)"
[[ "$TIMEOUT" =~ ^[0-9]+$ ]] || die "-t must be seconds"
command -v timeout >/dev/null || die "timeout not found"

# ---- 检测编译任务（自动分档） ----
compile_running() {
  ps -eo args= 2>/dev/null | grep -iE "$COMPILE_PATTERN" | grep -vE "gpu-run.sh|grep -iE|ps -eo" | grep -q . 
}

if compile_running; then
  MODE="compile-active (conservative)"
  if [ "$NEED" -eq 0 ]; then CAP=$CAP_CPU_LOW; else CAP=$CAP_GPU_LOW; fi
else
  MODE="no-compile (high)"
  if [ "$NEED" -eq 0 ]; then CAP=$CAP_CPU_HIGH; else CAP=$CAP_GPU_HIGH; fi
fi

# 计算本任务 CPU 配额（核数）
if [ "$NEED" -eq 0 ]; then
  # CPU 任务：整机上限按 caps 分给所有并发 CPU 任务；简化为每个任务最多 CAP% 整机
  CPU_QUOTA=$(( TOTAL_CPUS * CAP / 100 ))
else
  # GPU 任务：整机 GPU 上限按卡数分配（1卡=半份, 2卡=整份）
  CPU_QUOTA=$(( TOTAL_CPUS * CAP / 100 / GPUS * NEED ))
fi

: > "$LOCK" 2>/dev/null || die "cannot create $LOCK"

acquire() {
  [ "$NEED" -eq 0 ] && return 0    # CPU 任务不占 GPU 令牌
  while true; do
    used=$(flock -x "$LOCK" -c 'u=0; [ -f '"$STATE"' ] && read u < '"$STATE"' 2>/dev/null; echo ${u:-0}')
    if [ $((used + NEED)) -le "$GPUS" ]; then
      flock -x "$LOCK" -c 'u=0; [ -f '"$STATE"' ] && read u < '"$STATE"' 2>/dev/null; echo $(( ${u:-0} + '"$NEED"' )) > '"$STATE"
      return 0
    fi
    echo "gpu-run: waiting for GPU slot (need=$NEED used=$used/$GPUS) ..."
    sleep "$POLL"
  done
}

release() {
  [ "$NEED" -eq 0 ] && return 0
  flock -x "$LOCK" -c 'u=0; [ -f '"$STATE"' ] && read u < '"$STATE"' 2>/dev/null; echo $(( ${u:-0} - '"$NEED"' )) > '"$STATE"
}
trap release EXIT INT TERM

acquire
RUNNER=(timeout -k 10s "$TIMEOUT")
if [ "$HAS_SYSTEMD" -eq 1 ] && [ "$CPU_QUOTA" -gt 0 ]; then
  QUOTA_PCT=$(( CPU_QUOTA * 100 ))
  RUNNER=(systemd-run --user --scope -p "CPUQuota=${QUOTA_PCT}%" -p CPUQuotaPeriodSec=100ms -- "${RUNNER[@]}")
fi
echo "gpu-run: START g=$NEED mode=${MODE} cap=${CAP}% quota=${CPU_QUOTA}cores timeout=${TIMEOUT}s :: $*"
set +e
"${RUNNER[@]}" "$@"
rc=$?
set -e
if [ "$rc" -eq 124 ] || [ "$rc" -eq 137 ]; then
  echo "gpu-run: TIMEOUT/KILLED after ${TIMEOUT}s :: $* (rc=$rc) — 已释放令牌，请检查是否假死占卡" >&2
else
  echo "gpu-run: END rc=$rc :: $*"
fi
exit "$rc"
