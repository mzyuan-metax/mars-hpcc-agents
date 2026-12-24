# 技能更新追踪流水（skills/CHANGELOG.md）

> 维护规则见 [../AGENTS.md](../AGENTS.md) §11；反哺三类与三道闸门见
> `skills/mars-hpcc-github/SKILL.md` §0.10 / §0.11。
> 本地技能在 `~/.dsh/skills/` 更新 → `scripts/sync-sanitize.sh` 脱敏同步 → 登记本流水 → 提交。

## 格式

`日期 | 类别①②③ | 目标技能 | 经验摘要 | 验证来源（项目+真卡/实测证据） | 同步状态`

- 类别：① 项目技能（项目迭代经验）/ ② Mars 平台技能（平台性质适配/性能优化）/ ③ 项目规范技能（可通用化设计/规范）
- 验证来源：必须指向实测/真卡证据或经确认的规范迭代（经验证有效才可入库，§0.10 实证闸）
- 同步状态：本地已更新 / 已脱敏同步 / 已提交

## 流水

| 日期 | 类别 | 目标技能 | 经验摘要 | 验证来源 | 同步状态 |
|---|---|---|---|---|---|
| 2026-12-24 | ③ | `mars-hpcc-github` | 建立全生命周期与 `mars/` 目录规范（§0B/§6A 17 条）：会话门禁+平台技能底座、分支拓扑、README 十节、五类覆盖四态与「初判不支持→转支持」、回归门禁、PERF/benchmarks、docs 四件套、ENV、samples、三类反哺与受控 RSI | 规范迭代（用户约定 + 本会话实践校验） | 已脱敏同步 |
| 2026-12-24 | ①② | 其他本地技能（bitsandbytes/causal-conv1d/dev-overview/fast-hadamard/flash-kda/flash-prefill 等） | 本地既有迭代随本次 `sync-sanitize.sh` 一并同步入库（脱敏门禁通过，敏感串替换 15 处） | 各项目真卡/实测（见各技能正文） | 已脱敏同步 |
| 2026-12-24 | ③ | `mars-hpcc-github` + 资产库 AGENTS.md §11 | RSI 覆盖补全：全 68 技能统一「待验证/已知缺口」节、跨项目模式晋升（≥2 项目）、自主待办队列、L1 补 `mars-hpcc-docker`、L3 排除 | 规范自演进（递归审视 §0.9/§0.10/§0.11） | 已脱敏同步 |
| 2026-12-24 | ③ | `mars-hpcc-audit`（新增）+ `mars-hpcc-github` | 新增独立审计技能：策略/场景编排/误报判例库/审计 ledger/RSI 反哺；保留 `audit.sh` 与 `sync-sanitize.sh` 为确定性执行引擎；§0.9/§0B/§8 同步 | 规范迭代（用户提议 + 维护会话落地） | 已脱敏同步 |
| 2026-12-24 | ③ | 资产库 AGENTS.md §12 + `scripts/update-org-profile.py` | 组织 profile 仓库 `mzyuan-metax/mzyuan-metax` 纳入本库维护：全英文 README + 二维码 + 近期适配清单维护脚本 | 组织 profile 仓库首推 `bf2eeb1` + 远端回读/AUDIT PASS | 本地已更新 |
| 2026-12-24 | ③ | `mars-hpcc-audit` | 审计 ledger：pytorch-mars 规范适配（7 版本分支）全树审计——新误报 `X000`（flake8_linter.py 正则占位错误码，全版本分支复现）确认入判例库；audit.sh 是否加同类过滤待用户审批（§0.11 审批闸） | pytorch-mars 2.15 全树审计（唯一剩余命中即 X000，其余五类零命中） | 本地已更新 |

| 2026-12-24 | ③ | 资产库 §12 + `scripts/update-org-profile.py` | 组织 profile 自动更新：以资产库规则为主、随迭代自动同步、`--days` 必填无默认、并发拉取+审计门禁+自动推送 | 资产库迭代（用户约定） | 本地已更新 |

| 2026-12-24 | ③ | 资产库 §12 + `scripts/update-org-profile.py` | 组织 Overview 修正为 `.github/profile/README.md`（GitHub 官方规则），同名仓库不显示；已验证组织主页渲染 | 组织主页 HTML 渲染验证 | 本地已更新 |

| 2026-12-24 | ③ | `org-profile/` + 资产库 §12 | 组织门面权威源纳入资产库，GitHub `.github` + Gitee 双端同步；二维码一行三列靠左 Donate/空/WeChat | 远端渲染验证 | 本地已更新 |


| 2026-12-24 | ① | `mars-hpcc-flash-attention` | 新增「性能调优」节：host dispatch config selector（MHA_FWD_CFG 默认 m128n64 + per-shape 表、MHA_BWD_CFG 默认 d128 m32n128/d64 m16n128）与 grid 默认 block_type=4 的真卡收益（前向 +38%/+18%、fwdbwd +12~36%、grid 均值 +9%）与回退 env；split-KV 前向全 config Xnack/ATU trap 禁忌、未实例化 config 链接坑、升级无收益结论；frontmatter 触发词扩充 | flash-attention-mars 真机实测（commit cd768b0/bd714d7/6635ae6/9d249f8，`mars/reports/FA2_FWD_DISPATCH_TUNING.md`，verify_grads 12/12 PASS）；项目 PORT-HISTORY「反哺去向」互链 | 已脱敏同步（随 6a52c09 入库） |
| 2026-12-24 | ① | `mars-hpcc-flash-attn-3` | 补全 HCFLASH 代际（v3.0.0-hcflash / v3.1.0）现状：ctypes 直绑 SDK libhcFlashAttn.so、反向与 combine 超集实现契约（GQA group-reduce、LSE 布局转换）、厂商 FA3 二进制取证（FA2 库内 FA3 API 内核、无 tuning 层、d64 回退）与厂商 wheel 三处缺陷纠正、5 实现同轮对比表（本包 1.36× 厂商、自编译 FA3 亦超厂商 1.28×）；frontmatter 描述更新为当代际 | flash-attn-3-mars 真卡 e2e 32/32 + backward 32/32 + 5 实现基准（`FA2_FA3_5WAY_REPORT.md`、`VERSIONS_PERFORMANCE.md`）；项目 PORT-HISTORY「反哺去向」互链 | 已脱敏同步（随 6a52c09 入库） |
| 2026-12-24 | ② | `mars-hpcc-gpu-specs` | `references/x201-optimization-guide.md` 新增 §14「Host 侧 dispatch 调优」：config/grid/table 模式、已实例化集合交集防 undefined symbol、多点重复计时防粗测误判、同机同次对比、split-KV trap 判据与进程隔离跑危险探针；SKILL.md 与缺口队列同步 | FA2 移植 host 调优真机实测（含早期 gtype 误判被 24 点复测推翻、splitkv trap cfg0 亦复现） | 本地已更新，待提交 |
| 2026-12-24 | ② | `mars-hpcc-dev-libraries` | 新增 HCFLASH（`libhcFlashAttn.so`）条目与实测 C API 契约要点（mha_fwd/varlen/kvcache/bwd、extend inline 结构体、GQA group-reduce、lse 布局、split-KV 无 trap、与厂商 wheel 区别）；frontmatter 触发词补 HCFLASH/libhcFlashAttn/mha_* | flash-attn-3-mars `_hcflash.py` ctypes 直绑真卡验证（mha_bwd 32/32、split-KV 3.0e-5 无 trap） | 本地已更新，待提交 |

| 2026-12-24 | ① | `mars-hpcc-flash-linear-attention` | 功能测试闭环沉淀：算子 29/32 族（90.6%）/API 253/255（99.2%）聚焦套件 111 PASS；STATIC_WARPS 32→16 教训、shfl.sync 新命中（chunk_dplr/chunk_rwkv7，跨项目晋升候选）、chunk_log_linear PassManager、moba/deltaformer 外部 flash-attn 依赖、mean_pooling 上游缺陷、公共 API kwargs 不转发、RWKV6/7 LAPACK 缺口；gdn-demo 真机结果与上游 pytest 矩阵入档 | flash-linear-attention-mars 真机实测（commit 1eeedab/c8de540/133004a，mars/reports/ 四态清单）；项目 PORT-HISTORY「反哺去向」互链 | 已脱敏同步 |
| 2026-12-24 | ② | `mars-hpcc-offline-build` | 新增「运行环境坑（torch 音频/媒体链）」节：libhtomp.so 运行解析（`htgpu_llvm/lib` + 非交互 shell 须 source env 脚本）、torch inductor hpcc 导出 venv 补丁、ffmpeg xcb wrapper、gpu-run `-t` 须覆盖排队+全套时长（实测 900s 中段 kill）；frontmatter 触发词扩充；缺口队列 +1（全套 1800s 校准） | whisperx-mars 真机实测（run_all.sh 重跑：libhtomp 修复后 env_probe/imports/audio/vad/transcribe_cpu 全 PASS；`-t 900` kill 复现；项目 commit 18a45aa，PORT-HISTORY「反哺去向」互链） | 已脱敏同步 |
| 2026-12-24 | ③ | `mars-hpcc-github` | Runner 可复现门禁（§5A 新段 + §8 新检查项）：AGENTS 宣称的测试结论必须可被入库 `mars/tests/` runner 复现、runner 相对路径须对仓库结构自检；§0B 悬空引用修正（`§6A.11–14,18–19`→`§6A.11–14,17`，§6A 实止 17 条） | whisperx-mars 真机实测（run_all.sh upstream_pytest 路径 bug：宣称 12/12 却 rc=4 不可复现，修正后 PATH_OK）；**用户批准 A+B（§0.11 审批闸）** | 已脱敏同步 |

| 2026-12-24 | ② | `mars-hpcc-offline-build` | 主机侧 C++ USE_CUDA 构建面：libsymbol_cu.so（291 个 cuda* 符号）使 runtime 链接面可行 + 构建侧适配三件套（兼容头/libcudart 替身/-I/-L+存根库）；「可配置 ≠ 可构建」——止步点多在构建携带设备传输组件的 driver API 命名面（CUmemFabricHandle/export_handle 类，mooncake p2p_device_transport 实证） | mooncake-mars 2026-12-24 真机 USE_CUDA 构建实验系列日志 + KI-5 定界 | 已脱敏同步 |

| 2026-12-24 | ① | `mars-hpcc-mooncake` | 功能测试闭环沉淀：四态 API 31/34（91.2%）/CLI 2/6（33.3%，4 项上游二进制未打包）；43 项 0 失败（34 PASS+9 INFO，复跑可复现）；KI-5 *_on_cuda 4 API 已定界（cu-bridge 可配置但止步设备传输组件 driver API 命名面，转支持方向=构建侧门控+命名适配）；8 条新坑（报告计数滞后复跑核验、无 RDMA 设备 TCP 验证面等） | mooncake-mars 真机实测（commit 626c2fe/14a7dd1/921e7ab，mars/reports/ 四态清单+复跑日志入库）；平台经验 USE_CUDA 构建面已随类别②入 offline-build（ae4dc6f） | 已脱敏同步 |

| 2026-12-24 | ① | `mars-hpcc-deep-gemm` | 功能测试闭环沉淀：main 六套件 ALL PASS + v0.5.0 独立树 ALL PASS；四态算子 21/32（65.6%）/API 78/107（72.9%，含转支持 2）；初判清零（dist 探针转支持）；**FP4 静默别名诚实性缺陷修复**（packed FP4 按 FP8 解释不报错数值全错 max-rel 683.8→显式 HardwareGapError，v0.5.0 已发布不回填）；FP8 门控双口径（与 TE 批互证：API 面可用 vs 硬件加速缺口分列）；性能基线 bf16 187.5/213.2 TFLOPS、fp8 语义轨 4.54e-6 | deep-gemm-mars 真机实测（commit 335d38e/63994bf，mars/reports/ 四态清单 + benchmarks/ 原始 JSON）；PORT-HISTORY 反哺去向三行 | 已脱敏同步 |
| 2026-12-24 | ② | `mars-hpcc-gpu-specs` | warp64 32 位掩码行为主张冲突裁决完成（AutoDock-GPU 移植步①探针，真机 8 测试全过）：shfl/any 子组场景 H1「独立 32 组」成立（段相对寻址）、半 warp 参与无死锁、部分 warp 正确；策略 A 落地验证（warp 逻辑零改动 + 5 系统 .dlg 结果级对拍）；32-lane 硬编码适配模式复现计数 2/2（cv-cuda-mars + AutoDock-GPU）晋升正文门槛达标——正文晋升与优化指南 §4 冲突主张修正待 lead 审批（审批闸）；ballot 未覆盖留待验证子项 | AutoDock-GPU 移植真卡验证（探针 + oracle + REPRO 确定性矩阵，SDK 3.10.2.6） | 已脱敏同步 |
| 2026-12-24 | ① | 9 新仓维护技能（ctranslate2/whisperx/cugraph/cuml/raft/pyg/gasal2/ngia/autodock-gpu） | 每日盘点批次：从各仓 AGENTS.md 取材新建（技能总数 80）；README Release 表登记 9 新仓并新增「科学计算与生信」层（gasal2/ngia/autodock）；skills/README 清单同步 | 各仓真卡验证（oracle/字节对拍/pytest/功能闭环，见各技能正文与仓库 COVERAGE/reports） | 已脱敏同步 |
| 2026-12-24 | ③ | `scripts/update-org-profile.py` | org-profile 同步两处 bug 修复：① 审计容器名误报——克隆目录名 ".github" 触发 audit.sh 检查 #2 `find -name ".github"` 自匹配（profile 仓库本体即 .github 仓、内容无 CI 文件），克隆目录改中性名 "repo" 让审计按树内容评估；② Gitee push remote 名——克隆默认 remote 为 origin 而 push 目标名为 remote 参数（"gitee"），克隆后 remote≠origin 时更名 | 每日盘点首跑（2026-12-24）复现两处失败 → 修复后双端成功（GitHub 2caa42a / Gitee dbe3f8c，exit 0） | 已脱敏同步 |
| 2026-12-24 | ③ | org-profile 自动更新（§12.7 登记） | 每日盘点口径首跑：`--days 1`；§3 Repositories 清单 31 仓（9 分类）；GitHub `.github/profile` @ 2caa42a、Gitee `.github` @ dbe3f8c；审计门禁通过（容器名修复后）；双端回读校验 | `scripts/update-org-profile.py --auto --days 1`（exit 0） | 已脱敏同步 |
| 2026-12-24 | ③ | `scripts/update-org-profile.py` + 资产库 §12.4 | §3 Repositories 全量化修复：时间窗过滤（--days 1）致 vLLM/sglang/vllm-omni/sglang-omni/llama.cpp/DiffSynth/cuda-samples 等主力框架从远端消失（用户发现）；build_sections 去窗改全量（63 -mars + hcoplib = 64 仓），REPO_CATEGORY/INTRO 补全至 64 仓十类分组，HEADER 改全量措辞，--days 降兼容参数；中文清单确认 README Release 表全覆盖 | 远端回读 64 行核验（vLLM 等主力框架回位）；红线扫描仅 org URL（与既有 profile 一致） | 已脱敏同步 |
| 2026-12-24 | ③ | org-profile 自动更新（§12.7 登记） | 全量化修复后同步：§3 Repositories 64 仓（十类分组：Inference Serving 7 / Model Toolchains 7 / Frameworks 3 / Attention 16 / Quantization-Kernels 12 / Compilers-Memory 11 / Benchmarks 1 / Scientific Computing 3 / AI4S 4 / Training 0 占位）；GitHub `.github/profile` @ 05fbce5、Gitee `.github` @ 342dfd3；审计门禁通过；双端回读 64 行核验（主力框架全回位） | `scripts/update-org-profile.py --auto`（exit 0） | 已脱敏同步 |
| 2026-12-24 | ① | `mars-hpcc-torch` | pytorch-mars 会话反哺，新增 4 坑（pitfalls B14/B15/C10/C11 + SKILL.md S1/S3/S4/S6 同步 + top 清单扩至 top-16 + version-and-gates §2.1/§2.6 补充）：wheel 本地版本段 PEP 427 归一化（文件名/METADATA `-`→`.`、安装后 __version__ 保留原形 → CA-1 门禁预期名按归一化形态书写）、上游新增子模块完整性检查阻断 configure（按 gitlink pin 物化命中目录、仅物化命中）、失败 configure 残留 build 目录 → 骨架 wheel 新变体（重跑前 rm -rf build dist）、三方合并重移植版本标识脚本滞后（合并提交后核对版本脚本输出） | pytorch-mars 真机实测（2026-12-24：版本线重发布门禁失配、oneDNN/fbjni 子模块拦截、骨架 wheel、版本脚本滞后——四项均复现并闭环） | 已脱敏同步 |
| 2026-12-24 | ③ | `mars-hpcc-github` | §9.18 新增已知坑：本机 ssh 系统配置损坏 → Gitee SSH 推送/ls-remote 报「Bad owner or permissions」→ `GIT_SSH_COMMAND="ssh -F /dev/null"` 前缀执行（与 §9.5 同口径、补 git 场景）；Gitee API token 与 git 凭据可能不同源（credential store 条目或为 git 口令）→ API 401 勿反复重试、标记待用户补充令牌；§12.2 凭据条目同步注记 | pytorch-mars 双端 tag 推送实测（2026-12-24：SSH 推送成功、API 401） | 已脱敏同步 |
| 2026-12-24 | ③ | `mars-hpcc-audit` | §3A 新增全树审计噪声定性口径：子模块物化的第三方内容（证书类型名/测试 mock 自然词/CI 文件/测试证书）大量命中但超级工程仅跟踪 gitlink、不在推送面——先 git ls-files 核对跟踪状态，未跟踪=记录定性即可；更干净做法 git archive 导出干净树再审计；§2 判定流程步骤 2 同步指针 | pytorch-mars 七分支审计实测（2026-12-24：主工作树数十条命中、干净导出树仅剩判例库误报） | 已脱敏同步 |

| 2026-12-24 | ① | `mars-hpcc-deepjit` | 功能测试闭环沉淀：10 分支等价矩阵（树等价 2/仅文档差异 1/真机独立 7 全 PASS，tree SHA+祖先核实+差异分类三步法）；四态算子 8/9（88.9%）/API 17/18（94.4%）+1 初判（cooperative）；Runner 可复现门禁首执（run_all ALL_PASS rc=0，冷编译 521ms→缓存 1.9ms ~274×）；header digest runtime 缓存契约（B5 实证）；GEMM 115.6 TFLOPS + P7 hcBLAS 平台基线对拍；KI-1–KI-10 入 KNOWN-ISSUES | deepjit-mars 真机实测（commit 645750a/7f8e517/e3d18ca，mars/reports/ 四态清单 + benchmarks/ 原始数据）；PORT-HISTORY 反哺去向；③ 建议：pgrep -f 自匹配陷阱（与 pkill -f 同族） | 已脱敏同步 |

| 2026-12-24 | ①+② | `mars-hpcc-flagtree` + `mars-hpcc-dev-frameworks` | flagtree 功能测试闭环：四态算子 12/15（80%）/API 23/27（85.2%）+3 初判；runner 42/42 实跑全过；wheel mars-only 口径核验；**KI-FT-01 tl.trans 独立 store 后端血统级缺口**（双安装交叉实证→按 §0.11 晋升写入 dev-frameworks 缺口队列，xfail 跟踪+诊断脚本固化）；浅克隆 tag 残留致 Gitee 误推即时回正教训（tag 推送前 SHA 比对） | flagtree-mars 真机实测（commit cff7e0da..e1d126db，mars/reports/ 四态清单+realcard 日志）；PORT-HISTORY 反哺去向 | 已脱敏同步 |

| 2026-12-24 | ①+② | `mars-hpcc-cupy` + `mars-hpcc-dev-libraries` | cupy 双线功能测试闭环（main=14.3.0 / 12.0 厂商对齐线分别构建验证）：算子 main 14/14 族 100%、12.0 13/13；API main 113/116=97.4%、12.0 102/104=98.1%+9 初判（ndimage jitify 转支持候选）；parity 21/21×双线 + JIT 9/9×双线 + SoftLink 8/8×双线 + 补丁面 26/26+18/18；runner 五步双线 ALL PASS；**KI-CUPY-06 hcspCoo2CsrKernel 重复项 ATU trap**（隔离取证→晋升 dev-libraries 缺口队列）；KI-CUPY-01 fp32 GEMM=TF32 级（平台库行为，对拍须 fp64 严格口径）；PERF：hcBLAS 直调 27–29 vs CuPy 28.5–28.6 TFLOPS 桥接无 measurable 损失 | cupy-mars 真机实测（main 4fdee6d / 12.0 75c233b，mars/reports/ 四态清单分线注明）；PORT-HISTORY 反哺去向（③ 覆盖率数据卫生候选只记录） | 已脱敏同步 |

| 2026-12-25 | ① | `mars-hpcc-faiss` | 功能测试闭环复核：索引 108/108=100%（全集口径 76.6%，GPU 族 33 项架构性定界❌）、API 751/751=100%（成员级 0 不匹配）；Track A 12/12 + Track B oracle 4/4（labels 全等 match_fraction=1.0、距离 rel err=0.0 逐位一致）复核通过；**dd SIMD dispatch 专项 7/7 新增**（SPR 分派与 /proc/cpuinfo 一致、AVX2 降级回退后搜索逐位精确——-mavx512fp16 剥离后运行时分派正确性实证）；runner 六步 PASS=10 FAIL=0；samples ann_search 真机结果（Flat 38K/IVF 126K/HNSW 167K QPS）；KI-05 SWIG property 不可 int() | faiss-mars 真机实测（commit b7bf9fd..e890185 双分支，mars/reports/ 四态清单+benchmarks 绝对值）；PORT-HISTORY 反哺去向 | 已脱敏同步 |

| 2026-12-25 | ① | `mars-hpcc-spconv` | 功能测试闭环：四态算子 16/17=94.1%（含 4 转支持⬆️ 2D 路径四模块）、API 103/104=99.0%+29 初判；CPU 参考路径厂商 oracle 逐位一致（0.0）+ GPU oracle 15/15 + fp64/fp32 严格对拍 ≤8.1e-6；backend.py CSR 编码修复补完 4 处（前代理意图核实+完成，含 inverse 维度 bug/kernel_hash 契约/_devoxelize_backward 块索引）；runner 实跑 PASS (all tracks)；samples SECOND demo 真机跑通（60k 点→59949 体素→BEV 10196 cells）；benchmarks subm3d 1267 GFLOP/s vs SDK 稠密参照 45281（优化空间入 PERF.md）；KI-1~KI-10 登记 | spconv-mars 真机实测（commit c6eb2f4..8416977 main / 8552d3d 2.1.0，mars/reports/ 四态清单）；PORT-HISTORY 反哺去向（②平台候选：双权重布局陷阱+双 venv 缺陷定界法） | 已脱敏同步 |

| 2026-12-25 | ①+② | `mars-hpcc-torchcodec` + `mars-hpcc-offline-build` | torchcodec 功能测试闭环：树等价（main==0.6.0 同提交 6ba05ed）；四态算子 17/20=85.0%、API 54/55=98.2%+1 初判（VPU）；双轨 oracle 165 项 failures=0（H.264 双流/HEVC/AV1/AAC/PCM/file-like/cuda 探针）+ golden ≤3/255 舍入带定性 + ffmpeg CLI 双流字节级一致；上游套件 ours==vendor 逐项一致判据（509f/197p/2s 为 SDK 基线属性非移植缺口）；**新发现 KI-TC-08**：SDK FFmpeg 4.4.3 纯 fmt PCM WAV 返回 0 通道帧（厂商同状）；runner 5 遍实跑终遍 8/8 PASS；PERF nasa best 1975.5 fps = CLI 基线 1.32×；②晋升 offline-build 缺口队列 2 项（SDK 版本串 int() 解析/venv 运行库闭包取证法） | torchcodec-mars 真机实测（commit 90595ca/f2ee20a/e38a3e0，mars/reports/ 四态清单+benchmarks JSON）；PORT-HISTORY 反哺去向 | 已脱敏同步 |

| 2026-12-25 | ①+② | `mars-hpcc-torchaudio` + `mars-hpcc-offline-build` | torchaudio 功能测试闭环：双检出对齐（主=检出 B，A 为历史快照仅文档层差异）；树等价（main=2.4.1=tag 同指 2f24c4a）；四态算子 61/66=92.4%（CUCTC GPU 解码 10/10 vs 纯 torch 贪心参考完全一致 + CPU 51/51；linalg 5 项=平台 torch 无 CPU LAPACK 约束非移植缺口）、API 118/124=95.2%；上游套件子集 3169 项通过（含 cuda_ctc_decoder_test 3/3、sox CLI oracle 322/330），失败 2408 项全部归因环境/平台**零项归因移植缺陷**；**新发现上游缺陷 KI-TA-12** CUCTC nbest>1 IndexError（移植保真不修）；runner 8 轮实跑终轮 overall PASS；torio/xcb 依赖链定界（libavdevice→libxcb-shm）晋升 offline-build 缺口队列；CUCTC 吞吐峰值 73,004 frames/s | torchaudio-mars 真机实测（commit cc0d5d6/3c8e962/d923a7f main + 6624067 2.4.1，mars/reports/ 四态清单+benchmarks）；PORT-HISTORY 反哺去向 | 已脱敏同步 |

| 2026-12-25 | ①+② | `mars-hpcc-torchvision` + `mars-hpcc-dev-libraries` | torchvision 功能测试闭环：双检出对齐（主=检出 B，A 旧快照仅 CI/文档差异）；树等价（main==0.25.0==tag 同指 8827d65）；四态算子 26/29=89.7%（_C 9/9、image 13/15、video_reader 4/5）、API 441/443=99.5%（7 模块族）；功能测试 73/73 PASS（8 套件 GPU1）；**KI-TV-01 hcjpeg 最小尺寸边界**（≥48px 安全/≤40px ret=4096 垃圾——黑盒定界晋升 dev-libraries 缺口队列）；KI-TV-04 TORCHVISION_USE_FFMPEG 默认 0 陷阱（eco-wheels 缺 video_reader.so）；nvjpeg 判过口径复现（decode_jpeg GPU vs PIL mean=2.26）；VideoReader vs ffmpeg rawvideo mean=0.40；GPU JPEG ≥1024² 反超 CPU 1.6–2.3×；runner 3 轮实跑终轮 8/8 PASS | torchvision-mars 真机实测（commit 78b3e05/d3405f4/e2711f1 main + 2dc9da1 0.25.0，mars/reports/ 四态清单+benchmarks 原始数据）；PORT-HISTORY 反哺去向 | 已脱敏同步 |

| 2026-12-25 | ①+② | `mars-hpcc-xformers` + 平台技能×2 | xformers 功能测试闭环：树等价（main==0.0.22 同指 7981fa7）；run4 全量 71/71 PASS；**fmha 委派三方对拍位级一致**（xformers 委派 vs flash_attn 直调 vs SDPA：fp16/bf16 fwd/causal/bwd max_diff=0.0；fp32 经 bf16 路径 5.3e-3 预期）；四态算子 14/28=50.0%、API 23/30=76.7%——cutlass/CUDA 核族 14 项=参考 wheel 蓝图不含（诚实缺口非缺陷）；厂商对照本仓守护后更宽无回归；CPU_ONLY 13 .cpp 真机重建 wheel 闭环；**新定界 KI-XF-09 fuser mcr/hc_runtime.h**（→dev-frameworks 缺口队列）、KI-XF-10/11 hcTriton pow/gelu 融合缺口（→offline-build 缺口队列）、KI-XF-12 sputnik 级联规避；委派吞吐峰值 86–88 TFLOPS、稳态委派开销 ≈1.0×；runner flock re-exec 丢参 bug 修复 | xformers-mars 真机实测（commit 6e38cde..dba5b6c main + 0bd4ce8/32ba7f9 0.0.22，mars/reports/ 四态清单+benchmarks 两轮原始数据）；PORT-HISTORY 反哺去向 | 已脱敏同步 |

| 2026-12-25 | ①+② | `mars-hpcc-sageattention` + `mars-hpcc-gpu-specs` | sageattention 功能测试闭环：树等价（main==2.0.1，远端孤儿重写对齐+本地 tag 修正）；四态算子 8/8=100%（INT8-QK+FP16-PV 17 配置网格 53 项、FP8 两路径门控+强制 54/54、hcTriton 三量化器）、API 12/13=92.3%（唯一不支持 sageattn_varlen=有意裁剪）；厂商契约分层对照 A 11/11 + B1 6/6 + B2 有意偏离 5 配置逐项一致；runner 7 步端到端 PASS（含「安装包==仓库树」sha256 门禁）；性能未调优如实（0.79–5.05 vs FA2 9–63 TFLOPS，6 项优化空间登记 PERF）；②晋升 gpu-specs 缺口队列 2 项（Partialreduce64 行归约/ALayout==CLayout+INT8 收缩路线 ≥2 候选） | sageattention-mars 真机实测（commit bdf930b..328a885 main + 2bfcfee 2.0.1，mars/reports/ 四态清单+benchmarks JSON）；PORT-HISTORY 反哺去向 | 已脱敏同步 |

| 2026-12-25 | ①+② | `mars-hpcc-spargeattention` + 平台技能×2 | spargeattention 功能测试闭环：树等价（main/2.0.1/origin 同指 462f62a）；四态算子 7/9=77.8%（融合量化器/top-cdf 块选择/稀疏注意力内核/PV-skip/GQA/bottom-right causal/LSE；不支持=LUT 公开路径+fp8/fp4/int4 双缺）、API 6/10=60.0%（不支持=HND 布局 NHD-only 断言/varlen/反向/公开 LUT）；真机 136+28+35+11 全过 + oracle 归因 11/11（DEV=11/VENDOR-FAIL=2 参照缺陷预期形态 MINE-FAIL=0）；厂商 .so Arch1000 符号 116 处/Arch1500-1600 零固化回归门禁；**KI-SP08 masked-load 无 other 尾块未定义面**（厂商逐行保留保真不修→dev-frameworks 缺口队列，探针面口径）；HCFLASH 同口径基线如实（当前实现 0.12–0.39×，内核级块跳过收益 ~1.4×@topk=0.8，优化台账登记）；②gpu-specs INT8 收缩路线第 2 项目复现（晋升计数 +1） | spargeattention-mars 真机实测（commit 96962cd/44c8e8a/085a245 main + 796e4db 2.0.1，mars/reports/ 四态清单+benchmarks JSON）；PORT-HISTORY 反哺去向 | 已脱敏同步 |

## 自主待办队列（按技能索引，会话启动读、收尾写）

> 全 68 个 `mars-hpcc-*` 技能统一维护「待验证 / 已知缺口」节（见 `mars-hpcc-github` §0.10）。
> 此表汇总跨项目候选与全局缺口；项目会话启动时读取相关条目纳入计划，收尾写回结论并勾选。

| 技能 | 待验证 / 已知缺口 | 来源项目 | 状态 |
|---|---|---|---|
| `mars-hpcc-github` | 跨项目模式晋升计数口径（≥2 项目）待多项目实测校准 | 规范自演进 | ⏳ |
| `mars-hpcc-github` | 全 68 技能「待验证 / 已知缺口」节补齐进度 | 规范自演进 | 🔄 |
| `mars-hpcc-offline-build` | whisperx-mars 全量测试套件在 gpu-run `-t 1800` 下的端到端时长待实测校准（实测 `-t 900` 不足、套件中段被 kill） | whisperx-mars | ⏳ |
| `mars-hpcc-gpu-specs` | warp64 32 位掩码裁决完成：shfl/any 子组=独立 32 组（段相对寻址）、半 warp 无死锁、部分 warp 正确；32-lane 硬编码适配模式 2/2（cv-cuda-mars + AutoDock-GPU）晋升正文门槛达标——正文晋升 + 优化指南 §4 冲突主张修正待 lead 审批；ballot 未覆盖留待验证 | AutoDock-GPU + cv-cuda-mars 真卡 | ✅ 已裁决，晋升待审批 |
| 2026-12-24 | ② | `mars-hpcc-gpu-specs` | §4 冲突主张修正 + 32-lane 适配模式晋升正文：§4「0xffffffff 一律静默算错」全称主张修正为按原语区分（shfl/any=独立 32 组可用 / ballot/all/reduce=静默算错，对齐 §4.1 实证表）；32-lane 硬编码适配模式清单+策略 A/B+AutoDock 落地结论晋升 x201-optimization-guide.md §4 正文（2/2 跨项目晋升门槛达标） | AutoDock-GPU 真机探针 8 测试全过 + cv-cuda-mars 同结论（2/2）+ cudf-mars W7 掩码语义实证；用户审批（§0.11 审批闸 2026-12-24） | 已提交 |
| 2026-12-24 | ① | `mars-hpcc-vllm-omni` | 0.35 线状态更新（main=0.35 线）；Music3 双卡 2gpu YAML gmu 标定坑 + SSE 流式契约；H3 矩阵/Ref2VA 真机结论；TTS MRv2 MTP 缺口；四态覆盖口径与「框架不支持不实测」约定；mars/ 规范文件落点 | vllm-omni-mars 真机（22/22+4/4、11/11） | 已提交 |
| 2026-12-24 | ② | `mars-hpcc-gpu-specs` | cudf-mars W8 warp64 运行时正确性反哺：① ballot 遗留子项裁决（32 位 ballot 全 lane 返低 32-lane ballot/上子组损坏；64 位 ballot 正确 bit k=hw lane k；all 恒假；redux 32-lane 子组）；② match_any/shfl 64-lane 语义实证正确 + **32 位截断原语模式**（__ffs/__popc/lane%32/uint32<<lane 丢 64-lane peers 高位 → leader-follower 算法上子组行全丢；修复范式 tid&63 + ctzll/popcountll + uint64 掩码，跨项目 2/2：cudf P89b + raft S16，晋升候选）；③ 返回 T&& 的 functor 经嵌套 transform_iterator htcc 误编译全 0（P88a 门控规避，1/2 候选）；④ 诚实 trap 条件宽度纪律（sizeof>8 误伤 24B 复合累加器，P88b） | cudf-mars 真机探针 w7_probe_warp/validif/matchany/shflmask/reduce2/3 + join/groupby/reductions 修复后 21 PASS 验证 | 已脱敏同步 |
| 2026-12-24 | ② | `mars-hpcc-gpu-specs`（审计 ledger 联动） | cudf-mars W8 审计场景：W8 补丁链（p87/p88/p89）注释与文档禁串自查零命中；io/parquet wcuMemHostAlloc = 跨仓 facade 资产诚实缺口（非本仓审计范围） | audit.sh --text 交付文档 + 补丁脚本 | 本地已更新 |
| 2026-12-24 | ① | `mars-hpcc-cuda-samples` | v12.9 版本线反哺：单分支模型（§1A）首版落地（基线孤儿导入+适配增量提交，无伴生 -mars）；编译 136/188、运行 120/188、四态 119/1/68/0；环境层修复入技能正文（culibos 空桩、__macro_htcc.h 补链、mock nvcc/gnu 包装、并发约束）；待验证节勾验 2 项 + 晋升候选 1/2 登记 | cuda-samples-mars v12.9 真卡（188 case 编译+运行） | 已脱敏同步 |
| 2026-12-24 | ② | `mars-hpcc-audit` | 新误报判例：`Whatchamacallit`（上游 rapidsai/cudf skills/ 评测夹具自然英语词，含 "maca" 子串）——cudf-mars 全树审计实证；上游 eval 内容保留、记录放行；audit.sh FP_FILTER 加白建议待用户审批 | cudf-mars 推送树全树审计（2026-12-24，唯一命中即此） | 已脱敏同步 |
| 2026-12-24 | ② | `mars-hpcc-offline-build` | 性能测量钉卡纪律（AutoDock-GPU v1.6 实证）：共享卡墙时争用可夸大 ~53×（同设备代码固定预算基准 180.5s 未钉卡 vs 3.37s 钉空闲卡，复现 2 次；oracle 级吞吐两基线一致 130–170K eval/s 证差异源于测量环境）→ 钉空闲卡+复跑 2 次+吞吐交叉核对后才发布性能数据 | autodock-gpu-mars 1.6 分支真机 perf 对拍 | 已脱敏同步 |
| 2026-12-24 | ① | `mars-hpcc-autodock-gpu` | v1.6 版本分支制备记录：基线核对法（git diff tag develop 判适配面逐字节一致 → 1:1 重放）；分支 1.6 + tag v1.6-hpcc3.10.2.6 制备完成；1stp 预算匹配全局最小差 0.01、REPRO 100/100 逐位一致 | autodock-gpu-mars v1.6 真卡验证（5 系统 oracle + REPRO + perf） | 已脱敏同步 |
