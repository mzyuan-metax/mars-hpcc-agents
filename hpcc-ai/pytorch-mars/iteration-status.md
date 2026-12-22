# pytorch-mars 工作区状态（dsh-space-torch）

> 面向下轮迭代的工作区全貌：目录、产物、测试、发布、待办。
> 事实基准：`team/STATUS.md`（2026-12-18 13:45）+ 2026-12-18 工作区核查。
> 方法论见 [iteration-history.md](iteration-history.md)。

## 1. 总体状态

**2.0 / 2.4 / 2.6 / 2.8 / 2.10 / 2.13 / 2.15 七条版本线全部完成全链发布**
（移植 → 真机构建 → 真卡测试 → 分支/tag 推送 → GitHub Release），无待发布版本、无硬性阻塞。
2.15.0 于 12-18 发布，同日补完分布式（传统 ProcessGroupNCCL + hccl 5/5，功能 27/27）。

- 发布仓库：`github.com/mzyuan-metax/pytorch-mars`（本地工作副本 `pytorch-mars/`）
- 版本 tag（不带 v）：`2.0.0-mars3.10.2.6` … `2.13.0-mars3.10.2.6` ×6，均已推送
- 分支 2.0/2.4/2.6/2.8/2.10/2.13/main 与 origin 全部同步（ahead=0）；main 跟踪 2.13
- 远端默认分支 HEAD→`2.10`（仓库设置，未改动）

## 2. 版本线明细

| 版本 | wheel（统一戳 +mars3.10.2.6） | Python | 发布日 | 归档 |
|---|---|---|---|---|
| 2.15.0 | torch-2.15.0…cp312（281MB，sha256 d907caa1…） | cp312 | 2026-12-18 | `team/release/archive/2.15.0-mars3.10.2.6/` |
| 2.13.0 | torch-2.13.0…cp312（273MB） | cp312 | 2026-12-17 | `team/release/archive/2.13.0-mars3.10.2.6/` |
| 2.10.0 | torch-2.10.0…cp312 | cp312 | 2026-12-17 | 同上目录族 |
| 2.4.0 | torch-2.4.0…cp312 | cp312 | 2026-12-17 | 〃 |
| 2.0.0 | torch-2.0.0…**cp310** | cp310（上游 ABI 边界） | 2026-12-17 | 〃 |
| 2.6.0 | torch-2.6.0…cp312 | cp312 | 2026-12-18 | 〃 |
| 2.8.0 | torch-2.8.0…cp312 | cp312 | 2026-12-18 | 〃 |

各归档目录含：wheel + release-notes + test-evidence + SHA256SUMS（sha256sum -c 全 OK）。
发布记录：`team/release/release-record{,-old-versions,-2.6,-2.8,-2.15}.md`。

2.13 门禁史：G0(12-15) → G1(12-16) → G2 算子精度 445 PASS/0 FAIL → G3 框架测试 152/0 →
G4 三签(12-16/17) → G5 发布。2.13 发布后追加 CI 清理 + README 改进 3 commit（已推送）。

## 3. 测试结论（最近一轮）

- **G2 算子精度（2.13）**：450 测量点，445 PASS / 0 FAIL / 3 SKIP / 2 WARN。
  `torch.where` P0 迁移回归已修复（9d7f574b，连带治愈 SDPA）；int4mm hctlass 实做 24/24 超参照。
  报告：`team/operator/reports/g2-accuracy-report-20261216.md`
- **G3 框架测试（2.13）**：152 passed / 0 failed；P0 102/102、P1 50/50；
  覆盖率 C1=100%、C2=52.19%（≥50% 门槛）。torch.compile 可用（parity probe-skip，triton 未装）。
  报告：`team/test/test-report.md`
- **e2e/功能（全版本）**：真卡功能 27/27 + 分布式 5/5（Mars X201、hccl、TF32 off）。
  日志存档：`team/test/old-versions/evidence/`、`archive/<tag>/test-evidence/`
- **G4 一致性**：CA-2.1 torch.ops schema 4362=4362 完美一致；三签通过
  （`team/quality/approval-record-G4-20261216.md`）

## 4. 工作区目录地图（`~/dsh-space-torch/`）

| 目录/文件 | 角色 |
|---|---|
| `pytorch-mars/` | 发布仓库工作副本（当前分支 2.13） |
| `worktrees/pt-2.0\|2.4\|2.8\|2.10` | 各版本分支的 git worktree（发布锁定 commit，建树/打包用） |
| `adapted-2.6-work/` | 2.6 适配终态源树（官方 v2.6.0 + mcPytorch 2.4 三方合并 + hpcc 替换；非活跃 git 仓库，仅作源树） |
| `mcpytorch-2.4/` | MetaX 官方 mcPytorch 2.4 参照树（三方合并 theirs 侧） |
| `official-pytorch-2.4.0/`、`official-pytorch-2.6.0/` | 官方基线克隆（merge base / 逐字节对照） |
| `tmp-bundles/` | 多版本中转：子模块 tarball、merge 脚本、patch、`wheel-2.6|wheel-2.8/` 产物副本、py310 依赖 |
| `offline_bundle/` | 2.13 离线包：src.tar.gz(5.7G) + docker tgz + offline_build.sh + pip_deps(47 wheel) |
| `hpcc-pytorch2.13-py312-3.10.2.6-x86_64.tar.xz`（5.7G） | 官方参照包（wheel-only，一致性基线） |
| `hpcc_renamer.py`、`wheel_overlay.py` | 命名替换 / wheel 修补工具 |
| `.compare-2.6/`、`.dryrun/`、`.branch26*`、`.commit-msgs/` | 2.6/2.8 plumbing 建树与对照的中间产物 |

⚠️ 构建树在**远程真卡机**（`/home/test/mars-build/torch-*`），本地仅源码/wheel/证据。

## 4.5 版本线更新（12-19）

- **2.15.0 已发布（12-18）**：分支 `2.15`（plumbing 6 commit，非 FF 新建）+ tag
  `2.15.0-mars3.10.2.6`（HEAD `41e5e8ed`）+ GitHub Release + 归档；基线=官方 v2.15.0
  （`31a77fc9`），MetaX 2.13 适配层三方合并 + hpcc 命名替换 + 工具链适配；
  同日补完分布式（传统 ProcessGroupNCCL + hccl 5/5，功能 27/27）。
  发布记录 `team/release/release-record-2.15.md`。
- **P2 清理提交**：`790de7d4`（fix: P2×5 迁移遗留清理）——**12-22 已进远端**：
  12-19 17:56 origin/2.13 被重写为孤儿单提交 `f61d968b`「Port PyTorch to Mars HTHPCC」
  （tag `2.13.0-mars3.10.2.6`；P2 未带入）；12-22 在孤儿 tip 上 cherry-pick P2 →
  `c03c838a`，fast-forward 推送（无 force，tag/Release 不动）。P2 触及 7 文件在
  孤儿树与 2.13.1 树（`d210ab63`，12-20 4D H2D 修复发布）均逐字节一致，零冲突；
  推送前红线审计零命中（禁串/GPU 型号/版本号模式）。本地旧历史分支（…aee8b1e0 →
  790de7d4 → cdc356159）保留于 dsh-space-torch/pytorch-mars 未动。
- **2.15 远端核实（12-19）**：分支 HEAD `41e5e8ed`（README 重写 + 分布式启用 + CI 清理）、
  tag `2.15.0-mars3.10.2.6` 在远端——发布链完整。

## 5. 下轮迭代待办

1. **文档化功能缺口**（用户已裁决接收）：AsyncMM（sm90 TMA/hccl 原语缺失）、
   GroupMM bf16 fast path、RowwiseScaledMM/ScaledGroupMM fp8×fp8、2.0 MHA-BLAS 符号缺口。
2. ~~**P2×5 清理提交推送**~~：✅ 已完成（12-22，`c03c838a` 进 origin/2.13，见 §4.5）。
3. 远端默认分支 HEAD→2.10 是否改 main/2.13（仓库设置，待决策）。
4. 版本升级移植（如 2.16+/新 SDK）：按 iteration-history.md 的 S1~S7 三方合并法执行
   （2.15 先例：官方 tag 基线 + 上一版适配层三方合并 + plumbing 建树发布）。
