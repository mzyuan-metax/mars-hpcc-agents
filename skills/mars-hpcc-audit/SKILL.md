---
name: mars-hpcc-audit
description: Mars HTHPCC 生态的审计规范与门禁技能：管理推送前全树红线审计、commit/release notes 文本审计、远端描述回读、发布产物命名卫生、技能资产库入库脱敏门禁；以 mars-hpcc-github/scripts/audit.sh 与 mars-hpcc-agents/scripts/sync-sanitize.sh 为确定性执行引擎，本技能承载策略、误报判定、审计 ledger 与 RSI 反哺。触发词：审计、红线审计、门禁、禁串、禁串扫描、GPU 型号检查、SDK 版本号检查、产物命名检查、描述回读、脱敏门禁、audit、误报定性、AUDIT PASS、AUDIT FAIL。
---

# mars-hpcc-audit —— 审计规范与门禁技能

Mars HTHPCC 生态**一切审计场景**的规范载体：策略、判定、误报定性、审计 ledger 与 RSI
反哺。确定性扫描由既有脚本执行，本技能负责「审什么、怎么判、怎么记录、怎么改进」。

## 与其他技能的分工

| 技能 | 角色 |
|---|---|
| `mars-hpcc-github` | 红线与发布规范的**权威定义**（§0 总铁律、§3 命名、§5.2 README、§8 清单）；提供执行引擎 `scripts/audit.sh` |
| `mars-hpcc-agents` | 技能资产库；提供入库脱敏引擎 `scripts/sync-sanitize.sh` 与追踪流水 `skills/CHANGELOG.md` |
| **本技能** | 审计侧：场景编排 + 结果判定 + 误报判例库 + 审计 ledger + 审计经验反哺 |

> 规范冲突时以 `mars-hpcc-github` 正文为权威；本技能不另立红线，只确保红线被正确执行与判定。

## 1. 审计场景与执行引擎

| 场景 | 触发时机 | 执行引擎 | 判定 |
|---|---|---|---|
| **全树红线**（§0） | 推送前、发布后 clone 复核 | `bash ~/.dsh/skills/mars-hpcc-github/scripts/audit.sh <repo目录>` | AUDIT PASS 或逐条定性 |
| **commit / notes 文本** | 提交前、Release 前 | `.../audit.sh --text <文件>` | 零版本号/零厂商/零 GPU 型号 |
| **远端描述回读** | 发布后必跑（§9.17） | `.../audit.sh --desc <repo>` | DESC PASS + 固定模板 |
| **产物命名卫生** | 打包/发版前 | `.../audit.sh --names <名>...`（或 stdin） | 无 `none`/`empty`/… 占位 |
| **技能入库脱敏** | 本地技能 → 资产库 | `bash ~/dsh-space-mars/mars-hpcc-agents/scripts/sync-sanitize.sh` 与 `--check` | 脱敏门禁通过 |

**四个模式的检查项**（与 `audit.sh` 对齐，规则细节以脚本为准）：
- 全树：① 禁串（子串级、大小写不敏感）② CI/治理文件 ③ 运维信息/凭据 ④ README GPU 型号
  ⑤ X 系型号全树 ⑥ README SDK 版本号（≥ 约束与具体包名豁免）
  （④⑥ 的 `README*.md` 扫描覆盖 `README.md` 与 `README_CN.md` 两版，红线同等适用）
- `--text`：禁串 + GPU 型号 + 版本号模式
- `--desc`：X 系型号 / 架构编号 / 厂商标识 / `on Mars HTHPCC Platform` 模板
- `--names`：占位标识（含大小写、`:`/`/` 分隔；wheel `py3-none-any` 等 ABI 标签豁免）

## 2. 判定流程（结果不是脚本说了算）

1. **先跑引擎**，保留完整输出（PASS/FAIL 与命中行）。
2. **逐条定性命中**：真命中 → 修复后重跑；误报 → 对照 §3 判例库（子模块物化内容按 §3A 口径）确认并说明理由。
3. **不可自动放行**：脚本已过滤已知自然词与白名单，剩余命中一律人工/agent 逐条确认；
   不得以"可能是误报"笼统放行。
4. **真命中修复优先级**：先修源码/文档/包名本身，再重跑门禁；不得改脚本放宽规则来"消警"
   （除非证明规则本身有误，须按 §4 反哺并留记录）。
5. **结论**：`PASS`（零真命中，误报已定性留痕）或 `FAIL`（存在真命中，禁止推送/发布）。
6. **数据更正核对（2026-12-29 确立）**：汇报/审计结论/台账引用任何基准或测试数字前，先核对
   数据仓有无更正 commit / 最新稳态盘点——数据仓项目 README 的 Correction 节（如
   item52-baseline-wave/README.md）是权威更正源；有更正用更正值，冷启动伪影数（run1）不作
   稳态结论（基准取数与冷启动判别规范见 `mars-hpcc-github` §6A.18）。

## 3. 误报判例库（已确认，可沿用）

| 命中串 | 定性 | 依据 |
|---|---|---|
| `mzyuan-metax` | 误报（白名单） | 默认 org 名，git clone URL 必含，非厂商泄露 |
| `X509` / `X509_free` | 误报 | OpenSSL 证书类型（vendor/cpp-httplib） |
| `X60` / `X100` / `X200` | 误报 | Spacemit RISC-V CPU 核名（上游文档） |
| `NVCV_*` 宏实参 `X000`/`X128` | 误报 | CV-CUDA 图像格式/通道记号 |
| `X000`（`tools/linter/adapters/flake8_linter.py` 的 `X000 linting` 正则） | 误报 | 上游 PyTorch lint 工具 flake8 超时错误占位码（非 GPU 型号）；pytorch-mars 全版本分支复现（2026-12-24 全树审计确认）；已入 audit.sh GPU_FP 加白（2027-01-02 老板批，§0.11 审批闸过） |
| `password=password`（上游 `populate_clickhouse_owners.py:65` 关键字参数同名变量传递） | 误报 | 非凭据（变量传参非字面密钥）；pytorch-mars 2.16 移植全树审计实证（2027-01-02，PORT-HISTORY 审计记录在案）；已入 audit.sh OPS_FP 加白（2027-01-02 老板批，带注记） |
| `macaw` / `macaron` / `MACaddress` / `gpuDirectRDMA` / `TMACache` / `MmaCallback` | 误报 | 自然词与上游标识符（脚本已过滤） |
| `Whatchamacallit`（watcha-**maca**-llit） | 误报 | 上游 rapidsai/cudf `skills/` 评测夹具自然英语词（cudf-csv-etl eval 产品名列表）；cudf-mars 全树审计实证（2026-12-24）——上游 eval 内容保留、记录放行；audit.sh FP_FILTER 加白建议待用户审批（§0.11 审批闸） |
| `py3-none-any` / `cp312-none-*` | 误报 | PEP 425 合法 ABI 标签，非占位符 |
| `HTHPCC SDK ≥ X.Y.Z` | 豁免 | README 最低版本约束（§5.2 例外①） |
| `*-hpcc<SDK>-x86_64.run` / `+mars<SDK>` | 豁免 | 具体包名 / wheel PEP 440 本地段（§5.2 例外②③、§3） |
| 上游库版本号（FlashAttention `2.6.3`/`2.8.3`、torch `2.13` 等公开专有名词） | 误报（豁免） | commit/release 正文中上游开源库版本号 ≠ HTHPCC SDK 版本（版本红线针对 SDK 版本串）；2026-12-27 FA 系技能 PR commit 审计实证（`--text` 命中「2.8.3」，人工定性豁免，mars-agents 执行记录建议入册）；注意区分：`+mars<SDK>`/`-hpcc<SDK>` 本地段与具体 SDK 版本号仍按既有口径处理 |
| `mzyuan-metax/.github` 组织 profile 仓库 | **永久豁免** | 非 `*-mars` 移植仓，`audit.sh` 全树模式直接 PASS；其权威源为 `mars-hpcc-agents/org-profile/`，由 `sync-sanitize.sh` 门禁保证（§12） |

**新误报**：确认后先追加到 `audit.sh` 的过滤清单（真规则误伤）或本判例库，并在 ledger 留痕；
不得仅口头放行。

### 3A. 全树审计噪声定性口径：子模块物化内容（2026-12-24 实测）

对含已物化子模块的构建工作树跑全树审计时，第三方子模块内容（加密库证书类型名、测试 mock 的 CPU 名/MAC 地址自然词、上游 CI 文件、测试证书等）会产生大量命中，但**超级工程仅跟踪 gitlink、子模块内容不在推送面**。定性口径：

1. 先 `git ls-files` 核对命中路径是否被超级工程跟踪——**未跟踪**（子模块物化内容）→ 非推送红线，记录定性即可；**已跟踪** → 按真命中处理，走 §2 流程。
2. 更干净的做法：对「将要推送的树」用 `git archive <branch>` 导出干净树再审计（导出树仅含超级工程跟踪内容，子模块噪声为零）。

实证：2026-12-24 某仓库七分支审计——主工作树命中数十条（均为子模块物化内容），干净导出树审计后仅剩判例库内误报。

## 4. 审计 ledger 与 RSI 反哺

- **ledger**：每次门禁结论记入**项目 `AGENTS.md`「审计记录」小节**（§6 验证状态或
  §5 已知问题与规避下）、`mars-hpcc-agents/skills/CHANGELOG.md`「审计记录」小节，
  或项目 `mars/docs/PORT-HISTORY.md`：`日期 | 场景 | 对象 | 结论 | 命中/误报定性 | 处理`。
  **严禁写入 `README.md` / `README_CN.md`**——README 是面向用户的门面，
  不承载审计日志、门禁输出、AUDIT PASS/FAIL 或误报定性过程（见 `mars-hpcc-github` §6）。
- **反哺（§0.10 ③）**：审计中出现的新红线、新误报模式、新场景 → 反哺本技能与
  `mars-hpcc-github`；规则性改动（改 `audit.sh` 过滤/检查项）须经实测验证并记入 ledger。
- **RSI 接入**：本技能同样维护「待验证 / 已知缺口」节；审计经验的跨项目复现（≥2 项目）
  按 `mars-hpcc-github` §0.11 晋升为平台级规则。

## 待验证 / 已知缺口

- [ ] 审计 ledger 统一落在 `mars-hpcc-agents/skills/CHANGELOG.md` 与项目 `PORT-HISTORY.md`
  的双写口径，待多个项目实测后校准
- [ ] 跨项目新误报模式晋升平台判例库的计数与审批流程（≥2 项目复现）待实测验证
