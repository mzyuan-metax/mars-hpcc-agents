# LoopForge × Mars HTHPCC LOOP 流程套件（v3 · GitHub 开发规范）

> 2026-12-26 建立，同日 v2 重构、**v3 迁移**。平台：`http://localhost:8090`（WSL Docker Compose）。
> 中枢项目：`mars-loopforge`（LOOP 套件单一事实源）+ 66 仓库项目全镜像（§1.1）。
> 重建脚本：本目录 `build-loops.py`。
> v2 变更：① 交付尾改 GitHub 规范流（特性分支→PR→评审→合并收尾）；② 真机 GPU 测试
> 一律经 `gpu-run.sh` 排队（不抢卡）；③ 14 个核心技能装入 LoopForge 并绑定角色。
> v3 变更：① 项目拓扑改「1 中枢 + 66 仓库项目」全镜像（§1.1）；② v2.1 标记文件机制
> （`.build-cmd` 等，脚本节点优先执行，§6.2）；③ 迁移排坑两项（§6.1/§6.2）。

## 1. 执行架构

```
LoopForge 平台（WSL Docker，:8090）
  └─ Runner: wsl-mars（native 沙箱可用，并发 10）
       └─ 沙箱: wsl-native（bwrap，driver=native，shared）
            ├─ Agent 节点: dsh 0.2.2-rc.1 + /models/Qwen4-35B-A3B（effort=high）
            ├─ 脚本节点: WSL 工具链（git/ssh/rsync）
            └─ SSH → Mars 真机 test@<REAL_MACHINE_HOST>（SDK 3.10.2.6，2× Mars GPU，离线内网）
                   └─ GPU 任务经 ~/gpu-run.sh（flock+卡令牌排队）
```

沙箱约束（脚本节点已内置处理）：
- 宿主文件系统**只读**：技能、资产库、补丁仓、gpu-run.sh 可读；产物一律进工作区 `work/`、`artifacts/`；
- CLI HOME 隔离：SSH 必须 `-F /dev/null -i <私钥> -o UserKnownHostsFile=$PWD/.known_hosts`；
- git 凭据：LoopForge 个人配置已连接 GitHub（2026-12-26 确认）——clone/push/PR 原生可用；
  凭据缺失时 pr 节点 fail-fast 并产出宿主侧 runbook（不会静默假成功）。

### 1.1 项目拓扑（v3 迁移，2026-12-26）

- **中枢项目 `mars-loopforge`**：LOOP 套件单一事实源——7 流程 + 6 角色 + 14 技能
  （全部 `shared=true`），由 `build-loops.py` 维护/重建；LOOP 定义在该项目 UI 可见可编辑；
- **66 仓库项目**：全镜像资产库 `scripts/update-org-profile.py` 权威清单（`REPO_CATEGORY`），
  id=仓库名、描述=分类+简介；需求/运行/审批/PR 跟踪发生在对应仓库项目；
- **跨项目复用（模式 A）**：LOOP/角色/技能从中枢共享，引擎跨项目派发已实证可行；
  运行记录与审批在各仓库项目 UI 发生（LOOP 列表页需共享可见性参数，派发经 API/中枢）；
- **执行配置统一**：wsl-mars 共享给全部 67 项目 + 项目级默认机器（一次性脚本配置，
  新项目需补跑 `PUT /api/runners/<id>/shared-projects` + `PUT /api/runners/default?projectId=`）；
- **标记文件机制（v2.1）**：Agent 节点写 `work/.build-cmd` / `.test-cmd` / `.bench-cmd` /
  `.verify-cmd`（+ `.gpu-need` / `.gpu-timeout`），脚本节点**优先执行标记命令**，
  无标记回退约定探测（build.sh / mars/tests/run_all.sh / probes 等）——
  根治「仓库构建口径各异」类失败（fast-hadamard 首案实证，§6.2）。

## 2. GPU 共享不抢占机制（三层）

**第 1 层·真机（核心，已有资产 gpu-run.sh）**：
- flock 锁（/tmp/gpu-run.lock）+ 卡令牌（/tmp/gpu-run.state）：`-g 1` 单卡任务最多 2 并行、
  `-g 2` 双卡任务独占串行、`-g 0` 纯 CPU 不占令牌；
- timeout 包裹超时 kill 进程组（防挂死占卡）；systemd-run CPUQuota 硬限额；
- 自动分档：检测到编译任务在跑→保守档（GPU 任务整机 CPU 50%），无编译→高档（90%）；
- **约定：编译任务不走调度器直接并行，测试/基准必须走调度器**。
- v2 接入：ftest/rebench/verify/probe 节点统一 `~/gpu-run.sh -g $NEED -t $TMO <cmd>`；
  卡数读 `work/.gpu-need`（Agent 按任务写 1/2），超时读 `work/.gpu-timeout`（默认 3600s）；
  真机缺调度器时 preflight 自动从宿主部署（`rs gpu-run.sh → ~/gpu-run.sh`）。

**第 2 层·Runner（LoopForge 配置）**：
- wsl-mars 并发 10 = 可同时开工的任务数；GPU 排队发生在 gpu-run.sh 层，
  所以高并发≠抢卡——只是更多任务在 GPU 阶段排队，Agent 分析/WSL 编译等非 GPU 阶段并行受益；
- 需更保守：机器卡片调低「最多同时运行」。

**第 3 层·平台（LoopForge 原生）**：
- 审批闸门（人不过→后续不执行）；run lease/重试机制防重复派发；
- 触发任务（定时）有 maxDispatch 防爆发；env-patrol 定时巡检真机可用性。

## 3. LOOP 套件（7 条，全部 published，沙箱 wsl-native）

GitHub 规范流公共尾：`pr`（推分支+建 PR 附测试报告；无凭据→runbook+fail）→
`review`（审批=合并闸门，rejectTo 返工节点）→ `merge`（gh 自动合并或网页指引 +
gitee 镜像/tag/双写等宿主侧收尾清单）。分支约定 `loopforge/<需求短名>`，
Conventional Commits，禁直推 main。

| LOOP | 节点链 |
|---|---|
| `mars-port` 移植/适配 | preflight(含 gpu-run 部署)→adapt(Agent)→build(编译直跑)→ftest(gpu-run)→audit→pr→review→merge |
| `mars-perf` 性能优化 | baseline(gpu-run)→optimize(Agent)→rebench(重编译+gpu-run A/B)→audit→pr→review→merge(PERF 回写)→capture |
| `mars-sdk-patch` SDK 补丁 | scope(Agent)→develop(Agent)→verify(gpu-run 探针)→probe(转支持告警)→pr(补丁仓)→review→merge(GAPS 台账) |
| `skill-rsi` 技能反哺 | extract(Agent)→draft(Agent staging)→sanitize(脱敏门禁)→review(RSI 三闸门)→pr(资产库)→merge(双写清单) |
| `agents-asset` 资产库维护 | scan(全树审计+建分支)→fix(Agent)→gate(脱敏+复审)→pr→review→merge(org-profile 同步清单) |
| `platform-dev` 平台开发 | clarify(Agent)→implement(Agent)→build(WSL)→verify(gpu-run)→pr→review→merge(交付打包) |
| `env-patrol` 环境巡检 | ssh-check→gpu-check→disk-tools→summary（纯脚本，建议挂每日定时） |

## 4. 角色与技能（6 角色，executor=dsh / effort=high）

| 角色 | 绑定技能（LoopForge 资产，源=资产库 skills/ 镜像） |
|---|---|
| `agent-mars-porter` | mars-hpcc-github / offline-build / convert / audit |
| `agent-mars-perf` | mars-hpcc-github / gpu-specs / dev-profiling |
| `agent-mars-sdk` | mars-hpcc-sdk-patches / audit |
| `agent-mars-rsi` | mars-hpcc-github / audit |
| `agent-mars-asset` | mars-hpcc-audit / mars-hpcc-github |
| `agent-mars-dev` | dev-overview / dev-apps / dev-runtime / dev-cpp / dev-frameworks / dev-libraries / dev-hccl / dev-profiling |

技能 82 个全量安装、**按项目归属**（2026-12-26，资产库=单一事实源）：
- **中枢项目 18 个**：14 核心技能（绑定角色，角色共享级联 `shared=true`）+ 4 个
  跨仓/方法论技能（docker / torch / metax-vllm / metax-docker-image）；
- **64 个仓库项目各 1 个**：按仓维护技能（归属=所属项目，`shared=false`，
  该项目「能力资产」可见）；
- 归属判定：`build-loops.py` 模式解析 SKILL.md 描述（`维护 X 仓库` /
  `发布到 mzyuan-metax/X` / `迁移为 X`）对照 `update-org-profile.py` 的
  REPO_CATEGORY；无匹配留中枢。重建内置**归属纠正**（发现资产技能位于非归属
  项目自动删除重建）；
- 当前 LOOP 角色只绑定核心技能；项目技能由 Agent 节点按需求书经宿主只读路径
  读取（`~/.dsh/skills/<技能>/SKILL.md`），将来建仓库专属角色时可按需绑定。
技能脚本类引擎（audit.sh/sync-sanitize.sh）脚本节点仍走宿主只读路径
`~/.dsh/skills/`（可执行、单一事实源）；角色提示词只写铁律+技能索引，技能更新后 LOOP 行为自动跟随。

## 5. 运行方式

- **需求驱动（GitHub 规范主路径）**：项目建需求（issue）→ 选 LOOP → 派发；
  LOOP 推分支建 PR 后 LoopForge 自动登记 PR 到需求，**合并后需求自动标记完成**；
- **对话驱动**：新对话选 wsl-mars + wsl-native，探索性任务；
- **定时**：env-patrol 挂「触发任务」每日巡检；
- **审批**：review 节点在「待我确认」处理，打回自动回返工节点。

## 6. 前置条件与已知边界

已就绪：✅ GitHub 凭据（个人配置）✅ 真机 SSH ✅ wsl-mars Runner ✅ wsl-native 沙箱
✅ 14 技能 ✅ 67 项目（1 中枢 + 66 仓库）全部机器共享 + 项目级默认机器。

### 6.1 LOOP 调度门槛坑（2026-12-26 实证，四要素）

- **现象**：env-patrol 首跑失败，节点报 `bwrap sandbox unavailable: executable file
  not found in $PATH`；Runner 心跳/轮询正常但从未领到任务。
- **根因**（两层门槛叠加）：① 平台管理员经 API 创建项目时 `OwnerID` 不自动填充
  （=0）→ `HasWritableMember` 全员 false → 机器共享被拒、自动分配候选为空；
  ② LOOP 调度的 `CanUseInProject` **只认显式共享**（对话工作区认 owned 机器，
  LOOP 不认）；两者都不满足时 run 落回**平台本地执行**——Compose 容器内无 bwrap，
  native 沙箱创建必然失败。
- **处置**（三步 API，均为一次性配置）：
  1. `PUT /api/projects` 显式 `ownerId`（修管理员建项目无主缺陷）；
  2. `PUT /api/runners/<id>/shared-projects {"projectIds":[...]}` 共享机器到项目；
  3. `PUT /api/runners/default?projectId=<pid> {"runnerId":"<id>"}` 设**项目级**
     默认执行机器（不用个人级默认，避免把体验项目的 generic-docker LOOP 也拽上
     Runner——WSL 上 Docker 跨内核共享 socket 不可靠）。
- **实证**：修复后重跑 env-patrol 四节点全绿，`executionMode=runner`，summary
  产物含真机 ht-smi 实时输出（2×GPU，SDK 3.10.2.6）。

### 6.2 构建口径失配与技能共享级联（2026-12-26 迁移实证）

- **现象 1**：fast-hadamard 移植首案 build 节点 `NO-ENTRY`——该仓走
  setup.py + `FAST_HADAMARD_TRANSFORM_FORCE_BUILD=TRUE` 口径，约定探测
  （build.sh/mars/build.sh/build_mars.sh/Makefile）不覆盖；
- **根因 1**：脚本节点只认固定约定入口，而各仓构建口径不一（FORCE_BUILD 系
  环境变量 / cmake_hpcc / conda venv / setup.py 等）；
- **处置 1**：v2.1 标记文件机制（§1.1）——adapt/develop/optimize/implement 节点
  写 `.build-cmd`/`.test-cmd`/`.bench-cmd`/`.verify-cmd`（口径取仓库 mars/PROMPT.md
  与项目技能），脚本节点优先执行标记、约定探测降级为回退；
- **现象 2**：迁移重建时 4 个旧技能删除 409「共享状态的技能不能删除」；
- **根因 2**：**角色共享会级联其引用技能 `shared=true`**（平台行为实证：手动共享
  agent-mars-porter 后其 4 个技能随之不可删）；
- **处置 2**：build-loops.py 删除阶段对技能「查旧属主项目 → PUT shared:false →
  DELETE」（与角色删除同模式），重建全幂等（v2.1 实测 errors=0）。

### 6.3 其他边界（演进队列）
1. gitee 镜像推送在 merge 节点是宿主侧清单（LoopForge 原生只跟踪 GitHub）；
2. 资产库/补丁仓的 PR 目标分支与 tag 规范（sdk-<版本>、孤儿单提交等仓库特有约定）
   写在 merge 收尾清单里，合并动作本身走标准 GitHub 流；
3. 项目未登记仓库——源码经宿主只读路径复制或 clone（凭据已通）；登记仓库后可用平台检出+缓存；
4. `work/.gpu-need` / `.gpu-timeout` 由 Agent 节点按需求写入（双卡任务=2）；
5. dsh effort 档位只有 none/low/high/max（无 medium），当前用 high；
6. build-loops.py 幂等性：重跑先 DELETE 旧资产（流程→角色→技能，含取消共享）
   再重建（v2.1 实测 errors=0）；`LF_PROJECT_ID` 环境变量可切中枢项目；
7. 新建仓库项目后需补跑两步执行配置（机器共享 + 项目默认机器，见 §1.1）。

## 7. 重建

```bash
export MARS_REAL_HOST=test@<REAL_MACHINE_HOST>  # 真机 SSH 地址（§3 占位符规范，不入库）
export LF_PROJECT_ID=mars-loopforge             # 中枢项目 id（默认即此值）
printf '<平台密码>' > /tmp/.lfpass               # umask 077，用完即删
python3 build-loops.py                          # 删旧(流程/角色/技能,含取消共享)→传技能→建角色→建 LOOP→发布→验证
rm -f /tmp/.lfpass
```

真机地址经 `MARS_REAL_HOST` 环境变量注入（AGENTS.md §3：内网 IP 不入库）；
平台上的 LOOP 定义存于 LoopForge 数据库（本机私有实例），不受仓库脱敏约束。

修改流程：小改用平台 UI 流程模板编辑器（有 revision 管理）；结构性改动改本脚本重建。
