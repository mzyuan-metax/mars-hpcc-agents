# 真 GPU 测试排队机制（按卡数调度 + 超时防假死）

适用：WSL 上的 DSH 会话远程驱动**离线真卡机**（如 <真机IP>，2×Mars X201）编译/测试；会话结束回传状态到 DSH 工作区，有结论后再同步代码仓库。

## 背景：为什么需要调度器

真实事故（2026-12-22）：`gates-v1201.sh` 串行跑 `test-backend-ops -b HPCC0/HPCC1/CPU`，三个测试**都没有 timeout 包裹**，逐个在 CPU 侧自旋假死（GPU 0% + CPU 958%~1065%，持续 25~37 分钟），load average 冲到 41~43，占住 SSH 会话让 5 条 DSH 会话看起来"阻塞"。根因不是会话数、不是网络带宽（真机网卡 10Gbps），而是**假死任务占卡 + 长命令超 DSH 60s 工具超时被重试**。

结论：
- 编译（htcc/cmake/make）**可以并行**，不进调度器；
- 真 GPU 运行测试必须排队，按任务所需卡数调度；
- 每个 GPU 任务必须有超时，超时即杀进程组、释放令牌；
- 禁止对整个脚本用 `pkill -f` 清理（会命中 ssh 自身命令行导致 exit 255）——用 `ht-smi` Process 段或 PID 精确 kill。

## 调度规则（2 卡机）

| 任务类型 | 并发策略 |
|---|---|
| `-g 1`（需 1 张卡） | 已占用 0/1 卡时取令牌运行 → **最多 2 个并行**；被 2 卡任务独占时等待 |
| `-g 2`（需 2 张卡，如 tensor split/HCCL 多卡） | 必须占用为 0 → **独占串行**，等前一个 2 卡任务结束 |
| 编译任务 | 不走调度器，直接并行 |
| 任一 GPU 任务 | `-t <秒>` 超时，`timeout -k 10s` 包裹；超时 kill 整个进程组并归还令牌 |
| CPU 上限（自动分档） | 脚本启动时扫编译进程（cmake/ninja/make/htcc/gcc/g++/clang/cicc…）：**有编译** → 保守档 GPU 50%（1卡32核/2卡64核）、CPU 50%（64核）；**无编译** → 高档 GPU 90%（1卡57核/2卡114核）、CPU 85%（108核）。用 `systemd-run --user --scope -p CPUQuota=<N>%`（相对单核，3200%=32 核）。高档是"允许用到此上限"而非预留，任务仍按实际需要占用；systemd 不可用时降级 |

## 部署位置与脚本

- 真机：`~/gpu-run.sh`（本技能 `scripts/gpu-run.sh` 同步过去，`chmod +x`）。
- 状态文件：`/tmp/gpu-run.state`（当前占用卡数 0/1/2），锁：`/tmp/gpu-run.lock`（`flock -x`）。
- `trap EXIT INT TERM` 释放令牌：SSH 断开 / Ctrl-C 也能归还，不留幽灵占用。
- CPU 限制（动态分档）：脚本顶部 `CAP_GPU_LOW=50` / `CAP_GPU_HIGH=90` / `CAP_CPU_LOW=50` / `CAP_CPU_HIGH=85` 可配置；`compile_running()` 扫进程自动选档。GPU 任务 `CPU_QUOTA = 总核数*CAP/2*NEED`（1卡=半份、2卡=整份）；`-g 0` CPU 任务 `CPU_QUOTA = 总核数*CAP`、`acquire()` 直接跳过（不占 GPU 令牌）。执行链为 `systemd-run --user --scope -p CPUQuota=<核数*100>% -p CPUQuotaPeriodSec=100ms -- timeout -k 10s <T> <cmd>`。
  - 验证：运行日志 `gpu-run: START ... cpu_quota=32cores`（1 卡）/ `64cores`（2 卡）；`systemctl --user show <scope> | grep CPUQuotaPerSecUSec` 应显示 `32s` / `64s`。
  - 注意：`CPU_QUOTA` 必须在 `getopts` 解析出 `-g`（NEED）**之后**计算，否则 2 卡任务会错误地按 1 卡限 32 核（2026-12-22 实测踩过）。
  - 动机：2026-12-22 事故中裸跑的 `test-backend-ops` 吃到 958%~1065% CPU，load 143，sshd 拿不到时间片、SSH banner 超时 10 分钟——CPU 上限保证系统进程始终有余量。

## 调用模板（DSH 会话远程命令）

```bash
cd ~
# 1 卡任务（可同时下发 2 个，第三个自动等待）
./gpu-run.sh -g 1 -t 600 ./test-backend-ops -b HPCC0
./gpu-run.sh -g 1 -t 600 ./test-backend-ops -b HPCC1

# 2 卡任务（独占，等所有 1 卡任务结束）
./gpu-run.sh -g 2 -t 900 ./llama-cli -m $M -ngl 99 --split-mode tensor -p "$PROMPT" -n 64

# 编译：直接并行跑，不进调度器
cmake --build build-cmake -j 16
```

## 与 DSH 工具超时的配合（关键）

- DSH 默认 bash 工具 `timeoutMs: 60000`（60s），远程 GPU 测试动辄 10~30 分钟 → 必须在会话侧配合，否则超时重试会重复下发任务、加剧拥堵。
- 方式 A（推荐）：远程用 `nohup setsid ./gpu-run.sh ... > log 2>&1 & echo $!`，DSH 立刻拿到 PID 返回；随后用轮询命令查 `ps -p <pid>` / `tail log` 取结论（见本技能「paramiko 长命令 nohup+setsid  detach + 轮询」坑）。
- 方式 B：在 DSH profile 把 shell 工具 `timeoutMs` 提到 300000ms（5 分钟）以上；长测试仍应走方式 A。
- 每个 `gpu-run.sh` 自带 `-t` 超时，是最后一道防线：即使 DSH 轮询断了，真机上的任务也不会永久占卡。

## 验证记录（2026-12-22 真机）

- 两个 `-g 1 -t 20 sleep 4` 并行：总耗时 4s（非 8s）→ 1 卡并行 2 个 ✓
- `-g 1 sleep 5` + `-g 2 sleep 2`：2 卡任务日志出现 `waiting for GPU slot (need=2 used=1/2)`，等 1 卡任务结束后才启动 → 2 卡串行 ✓
- `-g 2 -t 2 sleep 30`：rc=124，日志 `TIMEOUT/KILLED ... 令牌已释放`，state 回 0 → 超时防假死 ✓
- 清理事故现场：`kill -TERM` 精确杀 gates 脚本 PID + `pkill -TERM -f` 子进程（谨慎，仅确认无自身匹配时）→ load 从 40+ 降到个位数 ✓

## 维护

- 换机/换卡数：修改 `gpu-run.sh` 顶部 `GPUS=2` 与 `source /etc/profile.d/hpcc.sh` 路径。
- 若 GPU 任务结束但 `ht-smi` 仍显示进程：按 Process 段 PID 精确 kill，并手动 `echo 0 > /tmp/gpu-run.state` 复位（先确认无任务在跑）。
- `gates-v1201.sh` 类脚本：务必给每个 `test-backend-ops` 加 `timeout 600 ...`，不要只给 llama 命令加。
