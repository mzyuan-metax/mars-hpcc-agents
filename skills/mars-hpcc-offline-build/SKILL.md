---
name: mars-hpcc-offline-build
description: 在离线真卡机（air-gapped、无 docker、无外网）上编译运行 HPCC/Mars 栈项目（flash-attention-mars、triton-mars、torchvision-mars 等）：conda-py312+venv 离线装依赖、cu-bridge(nvcc/gnu→cucc→htcc) 编译链、make kernel 全量 GPU kernel + setup.py 出 wheel、ht-smi 查 GPU + 真卡功能测试。触发词：离线机编译、真卡编译运行、离线安装依赖、venv 编译、HPCC 离线编译、mars 真卡、真卡验证、离线编译 flash-attention/triton/torchvision、cu-bridge 编译环境、无 docker 编译、offline build、realcard test、libhtomp 运行解析、torch inductor hpcc 补丁、ffmpeg xcb wrapper、gpu-run 超时、find_library、set -u source 坑。
---

# mars-hpcc-offline-build —— 离线真卡机 venv 编译运行

在**离线（air-gapped）真 GPU 机**上，把迁移好的 HPCC/Mars 栈源码包编译成 wheel 并真卡跑通功能测试。
不用 docker、不联网——所有依赖本地预下载后 rsync 带入。

## 何时用

- 需要在离线真卡机上编译验证迁移后的 HPCC 栈包（flash-attention-mars / triton-mars / torchvision-mars / torchaudio-mars / apex-mars …）
- 本地机无 GPU / 内存不足以编全量 kernel，但本地能上 PyPI 且能 SSH 到离线机
- 离线机已有：HPCC SDK（`/opt/hpcc`）+ cu-bridge + gcc + GPU；缺 conda/python3.12/cmake/torch

## 与其它技能的分工

| 技能 | 角色 |
|---|---|
| `mars-hpcc-convert` | 通用 maca→hpcc 符号盲替换 |
| `mars-hpcc-vllm` / `mars-metax-vllm` | vLLM 专属迁移管线（源码适配） |
| **本技能** | 迁移**之后**的离线真卡机**编译 + 真卡运行验证** |

## 核心流程（详细命令见 `AGENTS.md`）

1. **备料**（本地）：下齐全部离线依赖轮子——torch 轮子（包内）+ cmake/ninja + 构建依赖（packaging/wheel）+ 包运行依赖（einops/PyYAML/numpy 等）
2. **传输**：rsync/scp `conda-py312 环境 + torch 轮子 + 依赖轮子 + 源码` 到离线机（ssh 加 `-F /dev/null` 绕开损坏的 ssh_config）
3. **环境**：sudo 解压 conda 到 `/opt/conda` → 建 venv → 离线 `pip install --no-index --find-links`
4. **编译链**：cu-bridge 包装器（`nvcc`/`gnu`→`cucc`）+ include 软链 + HPCC 环境变量 + `HTCC_TOOLCHAIN_PROGRAM_TIMEOUT`
5. **构建**：`make kernel`（全量 GPU kernel）→ `setup.py bdist_wheel`
6. **真卡运行**：`ht-smi` 查 GPU 空闲 → 装 wheel → 功能测试（前向/反向 vs 参考注意力）

## 已知坑（详见 `AGENTS.md`）

- `setup.py` 的 `lib_dir=Path(CUDA_HOME).parent.parent/"lib"` 随 fa-cudir 目录层级解析到不同位置（`/home/lib` vs `~/lib`）→ 需软链对应目录到 `/opt/hpcc/lib`
- 离线缺构建/运行依赖（packaging/wheel/einops/PyYAML/numpy）→ 本地下齐带入（torch 不依赖 triton，可省）
- SDK 的 cu-bridge `gnu` 坏（缺 `gnu_wrapper`）、`bin/nvcc` 不存在 → 自建 `nvcc`/`gnu`→`cucc` 包装器
- **cmake_mock 暂存的工具包 `CUDA_DIR/bin/nvcc` 是 mock**（`mock_nvcc.py`：仅响应 CMake 探测、真实编译 no-op 且退出码 0——假成功）；make 类构建直用 `CUDA_PATH/bin/nvcc` 时须先替换为真实 cu-bridge 包装器，否则 .o 不生成、链接空产物（cuda-samples 11.6 线实证，2026-12-25）
- **无 GPU 会话机的伪 HOME 编译验证**（cuda-samples warp64 复验实证，2026-12-25）：会话机装有 SDK（/opt/hpcc + cu-bridge）但**无 GPU 设备节点**时，仍可编译验证（htcc 显式 `-gencode` 不依赖 GPU，仅报「No MarS GPU detected」警告、不影响产物）。做法：① 伪 HOME 落在工作区（`HOME=<workspace>/.localhome`，内含 fa-cudir 包装器 + fa-venv 的 cmake/ninja 软链），令 harness 的 `BASE=~/cs-mars` 等全部落工作区（宿主 home 只读时尤其必要——cucc 写 `$HOME/_nvcc/`、凭据锁 `$HOME/.git-credentials.lock` 都需可写）；② 把拷入的 `CUDA_DIR/bin/nvcc` mock 晋升为真实 cu-bridge 包装器；③ 只跑 build 阶段（run 需真卡）。**仅编译验证，运行证据须来自真卡机**（两者不可混淆宣称）。
- paramiko `exec_command` 跑长命令/nohup 会超时 → 用 `nohup+setsid` detach + 轮询，或本地后台 watcher
- 真卡功能测试的参考注意力必须 permute `[B,S,H,D]→[B,H,S,D]`（否则比对是错的）
- cu-bridge 驱动依赖自身目录定位 `conf.json` → **不要软链 cucc/nvcc 进中转目录**，`CUDA_HOME` 直接指 `$HPCC_PATH/tools/cu-bridge` 本尊（apex-mars 教训）
- 老源码 `setup.py` 的 `pkg_resources` 导入在 setuptools≥82/py3.12 下必炸 → 改 `importlib.metadata`+`packaging.version`（apex/torchvision 均踩）
- 框架 JIT CUDA 内核在 htcc 下（sglang-mars 实战）：拒 `=f`/`=h` asm 输出约束 + `%%laneid` warp PTX（本栈 warp=64）+ libdevice `__nv_*` 符号（`__nv_erff` 等，链接期 undefined）→ 相关 SGL_DEVICE 助手加 `__HPCC__` 软件回退/改标准设备数学；64KB smem/块需降 Triton tile/num_stages
- 逐包适配要点（apex-mars / torchvision-mars / torchaudio-mars / sglang-mars 实战）→ 见 `AGENTS.md` §7.1
- hcTriton 缺口（2026-12 批次实证）：bf16 tile `tl.sum` lowering 失败（绕=fp32 累加）、`hpcc.shfl.sync` 未注册（chunk 型 kernel 全灭，绕=token 递归）、private memory 4KB/线程溢出文案 "32 bit too large" 具误导（真因=寄存器溢出区超限）
- htcc asm 约束仅 32 位整型寄存器（=f/=d/=h/=l 全 invalid）；cu-bridge 仅 flag 级翻译、**无 PTX 指令级翻译**（mma.sync/wgmma/TMA 全拒）
- 主机侧 C++ USE_CUDA 构建：libsymbol_cu.so（291 个 cuda* 符号）使 runtime 链接面可行，但止步点多在构建携带的设备传输组件的 driver API 命名面（**可配置 ≠ 可构建**；mooncake 实证——先枚举组件 driver API 依赖再定路线）
- 硬件门控：fp8 attention 需 htcore1600 系列；splitkv kernel htcore1000 num_splits>1 即 ATU trap；64-lane warp 下 32-warp 配置（2048 线程）必超限
- **gitlink 子模块与嵌套依赖物化纪律**（pytorch-mars 框架线实证）：离线包中 gitlink-only 子模块是占位目录——上游新版本线的子模块完整性检查（遍历 .gitmodules 要求 CMakeLists.txt/LICENSE 等）会直接 FATAL_ERROR；按 pin 物化命中目录，**子模块的嵌套依赖（fmt/googletest/json/dynolog 类）不随 tarball 携带，需按嵌套 pin 逐个带入**；`git submodule status` 全量核对（勿只抽查大子模块）；configure 失败残留半配置 build/ 目录会致重跑产出骨架 wheel——重跑前 `rm -rf build dist`
- **SDK hcpti 为 CUPTI ~11.6 世代**：上游 profiling 组件（kineto 类）按 CUPTI 12.x 世代携带元数据字段目录 → 消费侧字段级降级（宏占位/哨兵值/门控），且编译定义须传播进该组件 CMake（否则树内 #ifdef 门控全失效）
- **SDK 版本头可能虚高**：HCCL_VERSION_CODE 满足上游阈值门控，但 hcclConfig 结构/API 面滞后（如 config 仍 v21400 少数几字段、弹性/信号 API 缺席）→ API/config 面以 nm 探 libhccl.so 实符号定论（勿信版本头）；缺失逐 API/字段门控或映射 hccl 对应物，保留传统后端路径兜底
- 厂商 wheel 取证四件套 + A-lite 路线决策树 + htcore 原生重写件套 + GitHub 发布工具链教训（9 包批次方法论）→ 见 `AGENTS.md` §7.2；框架线（pytorch-mars）构建坑平台级通用项 → 见 `AGENTS.md` §7.3
- 删 tag 重建后旧 release 可能不自动消失——重写式发布后必查 release 数并清理
- **cmake find_library 关键字坑：单数 `NAME` vs 复数 `NAMES`**（nvjitlink-shim 生产化探针 D-2 真机实测，2026-12-27，cmake 4.5.1）：`find_library(<VAR> NAME <lib>)` 配 prefix 路径（CMAKE_PREFIX_PATH 默认搜索）存在 **NOTFOUND 不命中**情形；`NAMES`（复数）+ prefix / `NAMES`+PATHS / 裸位形式+prefix 均命中；单数 `NAME` + 显式 `PATHS` 可命中（上游 cuda-samples 12.9 jitLto CMakeLists 即此形态——可用）。**新接线一律 `NAMES`（规范关键字）**。证据 = 双载体：最小载体 find_path/find_library 命中 + 编译链接运行闭环；12.9 jitLto 上游 CMakeLists 原样载体 configure 命中 + 链接命令含目标库。详录 sdk-patches `patches/nvjitlink-shim/README.md`「cmake find_library 集成」节。
- **`set -u` + source 环境文件 unbound 变量坑（探针/脚本实践）**：脚本 `set -u` 下 source 环境文件（env.sh 族），该文件引用未设变量（`LD_LIBRARY_PATH` 等）即崩于未定义变量——**兜底模式 = source 前对可被引用变量给默认值**（`export LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}"`）**或条件 source**（守卫 + `source ... || true` 容错）；sdk-patches `probes/probe-nvjitlink-gap/scripts/` 探针族全量 `set -u`、以此兜底可复跑。

## 运行环境坑（torch 音频/媒体链，2026-12-24 whisperx-mars 真机验证）

纯 Python 项目（whisperX 等）运行期依赖 torch 家族 + 音频链（torchaudio/ffmpeg/pyannote），
真机**运行时**高频坑（区别于构建期坑）：

- **libhtomp.so 运行解析**：mars 扩展 wheel（torchaudio/torchvision/torchcodec 等）RUNPATH
  指向构建机路径，`libhtomp.so` 实在 `${HPCC_PATH}/htgpu_llvm/lib`。非交互 ssh shell 不读
  `~/.bashrc` → 直接跑 torch 音频/媒体导入链即 `OSError: libhtomp.so: cannot open shared
  object file`（全套测试 wiped）。规避：项目 env 脚本（如 `env_mars.sh`）把
  `${HPCC_PATH}/htgpu_llvm/lib` 加入 `LD_LIBRARY_PATH`，运行前必须 source。验证：补路径后
  whisperx-mars `run_all.sh` env_probe/imports/audio/vad/transcribe_cpu 全 PASS。
- **torch inductor hpcc 导出补丁**：平台 torch build 的 `_inductor/config.py` 缺 `hpcc`
  模块级导出 → 任何触及 torch._inductor 的导入链（torchvision/torchcodec/pyannote/
  lightning 等）`ImportError: cannot import name 'hpcc' from 'torch._inductor.config'`。
  规避：幂等补丁脚本向 venv 内 torch 追加 `from torch._inductor.config_hpcc import hpcc`
  （venv 局部补丁、非上游源码；重建 venv 须重打）。
- **ffmpeg xcb wrapper**：真机 `/usr/bin/ffmpeg` 依赖 miniconda 自带 xcb 库
  （`libxcb-shm.so.0` 等）→ `error while loading shared libraries`。规避：`bin/ffmpeg`
  wrapper 脚本局部注入库路径（不污染全局环境），wrapper 目录前置 PATH。
- **gpu-run `-t` 须覆盖「排队 + 全套」时长**：`-t` 防假死之外，全量 CPU+CUDA 套件
  （transcribe/alignment/cli × 双设备，cli e2e 单项 47–78s）+ GPU 排队等待可超 900s——
  实测 `run_all.sh` 被 `-t 900` 在 alignment_cpu 段 kill（无 SUMMARY；GPU 令牌正常归还）。
  全套用 `-t ≥1800` 或拆 CPU/CUDA 两轮跑。

## 文件导览

- `AGENTS.md` —— **详细 runbook**（完整命令、全部坑与修复、凭据处理、逐包适配、验证清单）
- `references/dependency-wheels.md` —— 离线依赖轮子清单（怎么凑齐、易漏项）
- `scripts/remote_run.py` —— paramiko SSH 运行器（离线机跑命令/传文件）
- `scripts/setup_cubridge.sh` —— cu-bridge 包装器 + include + 环境搭建
- `scripts/build_offline.sh` —— 构建脚本模板（环境 + make kernel + setup.py）
- `scripts/test_flash_attn.py` —— 真卡功能测试模板（前向/causal/反向/bf16 vs 参考）
- `scripts/watch_build.sh` —— 构建完成监视器（轮询远程日志，完成即退）
- `scripts/gpu-run.sh` + `references/gpu-run-scheduler.md` —— 真 GPU 测试排队机制（按卡数调度：1 卡任务并行 2 个 / 2 卡任务独占串行 / 超时防假死 / 编译并行；含部署与 DSH 超时配合）

## 凭据与安全（重要）

**真机访问 = 密钥 ssh 直连（2026-12-27 确立，Boss 会话实证）**：`ssh test@<真机>`——
`~/.ssh`（id_ed25519/id_rsa）已在真机侧授权，无需密码（BatchMode ssh 连通实证）。
**旧 `RH`/`RU`/`RP` + sshpass 注入约定废止**——属技能口径缺陷：mars-dev 曾因只认
RH/RU/RP 约定误判真机不可达（真机实为密钥直连可达）。存量脚本/引用仍按旧约定的，
一律改密钥 ssh 优先；旧约定仅作历史兼容注记。
**边界：sudo 需密码**（`sudo -n` 失败实证，RP 未配置）——需 sudo 的操作先问 Boss，
不自行尝试绕过。

技能维护 = 资产库 `mars-hpcc-agents/skills/` 权威源 + `~/.dsh/skills` 本地副本
（双写，更新链见 SOUL/AGENTS）。**严禁**把真机 IP/密码/内网路径写进任何项目或仓库的
`AGENTS.md`、README、会被 git 提交/推送的文件——那些会随仓库泄露（资产库自身亦过
`sync-sanitize.sh` 脱敏门禁）。运维知识只留在本技能（本地副本 + 脱敏资产库）里。
## 真机 GPU 测试排队机制（共享机多会话并发，强制）

WSL 上的 DSH 多会话远程驱动同一台离线真卡机时，GPU 测试必须按卡数排队（编译可并行）：

- `-g 1` 任务最多并行 2 个（2 卡机）；`-g 2` 任务独占串行，等前序任务结束。
- CPU 上限自动分档：脚本扫到编译进程（cmake/ninja/make/htcc/gcc…）→ 保守档 GPU 50%（1卡32核/2卡64核）、CPU 50%；无编译 → 高档 GPU 90%（1卡57核/2卡114核）、CPU 85%（`-g 0` 纯 CPU 任务，不占 GPU 令牌）。`systemd-run --user --scope -p CPUQuota` 硬限制，防止测试自旋打满 CPU 让 sshd 拿不到时间片。
- 每个 GPU 任务用 `timeout` 包裹（`-t <秒>`），超时 kill 进程组并释放令牌——防止假死占卡（GPU 0% + CPU 100% 自旋是典型症状）。
- 用 `~/gpu-run.sh`（`scripts/gpu-run.sh` 部署）统一入口，`flock` 保护卡数状态；SSH 断开也可归还令牌。
- **性能测量必须钉卡 + 复跑验证（2026-12-24 AutoDock-GPU v1.6 实证）**：共享卡上墙时可被外部争用夸大数十倍——同一设备代码的固定预算基准，未钉 `--devnum` 时 180.5s vs 钉到确认空闲卡 3.37s（~53×差；两次独立运行复现 3.374/3.375s；两基线 oracle 级吞吐一致 130–170K eval/s，证明差异源于测量环境而非代码）。纪律：测量前 `ht-smi` Process 段确认目标卡空闲；应用层 `--devnum`/`--device-id` 钉到该卡；至少复跑 2 次确认可重复；发布性能数据注明测量条件（卡号/负载态/gpu-run 模式）。墙时数据入库前先与同口径吞吐交叉核对。
- **一卡一任务串行（老板 2026-12-27 定，平台纪律）**：GPU 测试任务全机一卡一任务串行（jobs=1），排队不抢卡。**gpu-run 令牌共卡风险（实证，改进未实施）**：令牌只计卡数不钉物理卡（无 CUDA_VISIBLE_DEVICES 分配）→ 两个 `-g 1` 任务可能落同一张卡（争用 + 功率叠加，硬件劣化窗口风险放大）；改进建议 = 按令牌分配 CUDA_VISIBLE_DEVICES（1 卡任务钉 0/1 各半）——落地前串行纪律为硬约束。来源：cuda-samples-mars 12-27 崩溃窗复盘 + sglang-mars 波次 1 同套纪律。
- DSH 侧配合：长测试用 `nohup setsid ... &` 后台化 + 轮询，或把 shell 工具超时提到 300s+，避免 60s 默认超时触发重试、重复下发任务。
- 完整规则、调用模板与验证记录：`references/gpu-run-scheduler.md`。

## 真机 GPU 测试周期闭环（强制，所有项目适用）

真机是共享资源。任何"部署服务 → 占用 GPU → 测试 → 结束"的周期必须完整闭环，
**测试完毕必须释放 GPU 资源**：

1. **部署前**：`ht-smi | tail -12` 查 GPU 占用；目标卡有外部负载时避免同卡测试
   （队列创建可能无限超时挂起：`htkwCreateQueueBlock ioctl ... timeout`）。
2. **部署**：按项目口径启动服务（ollama serve / llama-server / vllm 等）。
3. **测试**：完成验证门禁。
4. **释放（强制）**：`ht-smi` Process 段列出 PID → 按 PID 逐个 `kill` → 复核
   `ht-smi | tail -12` 为 `no process found` 且相关进程数为 0。
5. **下次再拉起**：不依赖遗留进程。

**禁止** `pkill -f` 模式匹配（ssh 自身命令行会被匹配导致会话 exit 255）——
用 `ht-smi` Process 段或 `ss -ltnp` 取 PID 后精确 kill。

工作区级规则见 `/home/yuanmingzhuo/dsh-space/AGENTS.md`（会话自动加载）。

## 共享真机硬件不稳应对（NMI/GHES，跨项目晋升 2/2，2026-12-27）

共享真机存在慢性硬件不稳实证（GHES/NMI 既有史：12-22 起持续、三天累计数万次、扛住多
轮全量测试未崩；12-27 重 GPU 负载窗口劣化为两次崩溃；内核证据 = NMI reason 30/20 +
"strange power saving mode" 提示 + ghes_notify NMI 超时，GHES/APEI firmware-first 源 →
电源/固件层方向）。**重 GPU 负载用例执行前必须负载量级评估，并熔断伴生或排除**：

1. **负载量级评估**：300s+ 不收敛基准 / 统一内存压力 / 多 GPU 压测 / 大容量排序类 =
   高危（崩溃窗触发模式实证：UnifiedMemoryPerf 型）。
2. **nmi-breaker 熔断伴生**（cuda-samples-mars `work/nmi-breaker.sh` 先例）：journalctl -k
   错误关键字轮询（10s）+ boot 良性行白名单（BENIGN：`APEI firmware first mode` /
   `NMI watchdog: Enabled`，不误杀）+ 启动基线计数（只判新增）→ 命中即现场存档（NMI 行 +
   ht-smi Process 段 + 进程树快照）+ 进程组优先 kill（回退 PID+子树，禁 pkill -f）+
   fired 标记跨段守卫 + 一次性熔断不自动恢复。**检测链验证法（Test A/B）**：真实历史窗口
   验证（崩溃窗 boot=9 命中 / 干净 boot=0 零误报 / BENIGN 不误触发）+ 动作链自测。
3. **重负载排除集方法学**：高危用例归 skipped_hw（本机口径不支持，非代码缺陷）；
   安全排除（非肇事者但指示排除）与高危排除分列；**健康机复测解锁**——机房排查恢复后
   重跑，经「初判不支持→转支持」机制（mars-hpcc-github 四态口径）解锁非超时项。
4. **NMI 基线与终态复核**：开工前 NMI 基线 = boot 后 journalctl -k 零硬件错误；每轮测毕
   按 PID kill + ht-smi 复核（终态 no process found、零 guard/breaker 遗留、零内核错误行）。
5. **崩溃/失联处置**：停手待裁决（不硬跑；重试/等待由协调器与 Boss 裁决）；**OUTAGE-TIMELINE
   取证**——时间线（UTC 双标 + 每事件证据列：last reboot / journalctl -b -1 / ht-smi /
   日志时间戳）+ 关键观察（崩溃窗与负载关系）+ 排查方向（PSU 功率瞬态 / BMC SEL /
   BIOS C-state/ASPM / 单卡 vs 双卡对照）；文件含内网敏感信息不入库，仅本地存档。

实证来源（2/2 晋升）：cuda-samples-mars（12-27 崩溃窗 + 熔断真实窗口验证 + jobs=1 串行
重跑闭环）+ sglang-mars 波次 1（nmi-breaker 每轮伴跑零触发 + NMI 基线 + 按 PID 释放 +
ht-smi 复核，2026-12-27）。校准：HTHPCC SDK 3.10.2.6 线 / Mars X201。

## 待验证 / 已知缺口
- [x] 硬件不稳应对/排队纪律跨项目晋升：2/2（cuda-samples-mars + sglang-mars，2026-12-27）→ 已入「共享真机硬件不稳应对」节与排队机制节（一卡一任务串行 + 令牌共卡风险）；gpu-run.sh 按令牌钉物理卡改进待实施
- [ ] torch 扩展 ninja PATH 坑：ninja 不在 PATH → torch 回退 distutils → 绕过 monkey-patch 的 `_write_ninja_file` → 丢 per-file `--offload-arch` → cute/hctlass 模板编译失败；构建前必检 ninja PATH；验证条件：无 ninja 环境重建复现 + 修复后复验；来源：flash-mla-mars KI-MLA-01（HEAD 重建 wheel 实测复现并修复）
- [ ] hcTriton 融合算子缺口：`tl.math.pow` 未注册（rope_padded 类 kernel CompilationError）/ gelu 激活融合分支 CompilationError（纯 matmul 可用）；验证条件：对应 kernel 在 hcTriton 编译复验；来源：xformers-mars KI-XF-10/KI-XF-11（初判不支持待深挖）
- [ ] torio ffmpeg 扩展 libxcb-shm 依赖链：torio 经 libavdevice 依赖 libxcb-shm.so.0（torchaudio/torchcodec/whisperx 同源媒体栈 ≥2 项目复现候选）——LD_LIBRARY_PATH 缺项致历史日志伪失败；xcb 库已固化 fa-offline/xcb-libs；验证条件：媒体栈 venv + libsox/libxcb 缺项对照；来源：torchaudio-mars 环境定界（env_mars.sh 固化）
- [ ] SDK 库版本串前缀致 int() 解析失败类问题：SDK 基线库版本串带前缀（如 `n4.4.3`）时消费侧 int() 解析失败——验证条件：版本串解析路径 + SDK 版本；来源：torchcodec-mars KI-TC-01
- [ ] venv 运行库闭包取证法：厂商/本包 wheel 运行所需运行库闭包经 objdump/readelf NEEDED 逐项取证（torchcodec FFmpeg 三件套 libavcodec.so.58 系→后缀 4 + libruntime_cu/libhcruntime 显式 NEEDED 实证）；来源：torchcodec-mars 验证方法

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
- [ ] whisperx-mars 全量测试套件在 gpu-run `-t 1800` 下的端到端时长待实测校准（实测 `-t 900` 不足、套件中段被 kill；来源 whisperx-mars 2026-12-24）
