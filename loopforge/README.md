# LoopForge × Mars HTHPCC LOOP 流程套件（v2 · GitHub 开发规范）

> 2026-12-26 建立，同日 v2 重构。平台：`http://localhost:8090`（WSL Docker Compose）。
> 项目：`mars-hpcc`（Mars HTHPCC 移植工坊）。重建脚本：本目录 `build-loops.py`。
> v2 变更：① 交付尾改 GitHub 规范流（特性分支→PR→评审→合并收尾）；② 真机 GPU 测试
> 一律经 `gpu-run.sh` 排队（不抢卡）；③ 14 个核心技能装入 LoopForge 并绑定角色。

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

已上传 14 个核心技能（含 SKILL.md + references/ + scripts/ 全文件树）。
项目专属技能（60+，按仓库）不预装——移植具体仓库时按需追加上传并绑定。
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
✅ 14 技能 ✅ 机器共享到项目 + 项目级默认机器（mars-hpcc 与
fast-hadamard-transform-mars 两项目均已配置）。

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

### 6.2 其他边界（演进队列）
1. gitee 镜像推送在 merge 节点是宿主侧清单（LoopForge 原生只跟踪 GitHub）；
2. 资产库/补丁仓的 PR 目标分支与 tag 规范（sdk-<版本>、孤儿单提交等仓库特有约定）
   写在 merge 收尾清单里，合并动作本身走标准 GitHub 流；
3. 项目未登记仓库——源码经宿主只读路径复制或 clone（凭据已通）；登记仓库后可用平台检出+缓存；
4. `work/.gpu-need` / `.gpu-timeout` 由 Agent 节点按需求写入（双卡任务=2）；
5. dsh effort 档位只有 none/low/high/max（无 medium），当前用 high；
6. build-loops.py 幂等性：LOOP/角色已存在时重跑会 409（revision conflict）——
   先 DELETE 再 PUT（脚本内置了删除步骤，可直接重跑）。

## 7. 重建

```bash
export MARS_REAL_HOST=test@<REAL_MACHINE_HOST>  # 真机 SSH 地址（§3 占位符规范，不入库）
printf '<平台密码>' > /tmp/.lfpass               # umask 077，用完即删
python3 build-loops.py                          # 上传技能→删旧→建角色→建 LOOP→发布→验证
rm -f /tmp/.lfpass
```

真机地址经 `MARS_REAL_HOST` 环境变量注入（AGENTS.md §3：内网 IP 不入库）；
平台上的 LOOP 定义存于 LoopForge 数据库（本机私有实例），不受仓库脱敏约束。

修改流程：小改用平台 UI 流程模板编辑器（有 revision 管理）；结构性改动改本脚本重建。