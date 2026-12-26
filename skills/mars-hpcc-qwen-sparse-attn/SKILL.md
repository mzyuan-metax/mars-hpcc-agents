---
name: mars-hpcc-qwen-sparse-attn
description: 维护 qwen-sparse-attn-mars 仓库（Qwen4 QSA 稀疏分页 GQA 注意力 → Mars HTHPCC，纯 Python+hcTriton）：路线 A=移植 vLLM-mars Qwen4Exp Triton 参考 kernel、厂商 wheel 为 API 契约与行为 oracle、split-K 稀疏 GQA + packed 选择缓冲语义。触发词：qwen-sparse-attn-mars 维护、QSA 移植、qsa_sparse_paged_attention、Qwen4 稀疏注意力。
---

# mars-hpcc-qwen-sparse-attn —— qwen-sparse-attn-mars 仓库维护

> 维护 `mzyuan-metax/qwen-sparse-attn-mars`（tag v1.0.1）——QSA（稀疏分页 GQA 注意力）
> 在 Mars X201 / HTHPCC 的源码移植树。**纯 Python + Triton（hcTriton），无 native
> extension、无 cu-bridge 编译**，wheel 为 `py3-none-any`（~8KB）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/qwen-sparse-attn-mars（tag v1.0.1，12-19 已发布；tag=规范化孤儿提交 71de96d） |
| main 历史 | 孤儿单提交发布（71de96d "Port Qwen Sparse Attention to Mars HTHPCC"）；此后为增量 Conventional Commits（test:/docs:/style:，无版本号）。远端曾规范化重写（旧 6bca47b 已废），**动手前先 git fetch 比对、落后则 reset --hard origin/main 对齐再做增量**；本地 tag 若指向重写前提交需 `git tag -f v1.0.1 <孤儿提交>` 对齐 |
| API 契约 | 与厂商 wheel `qwen_sparse_attn-1.0.1+mars<SDK>torch<torch>` 一致 |
| 工作树 | dsh-space `qwen-sparse-attn-mars-work/`（AGENTS.md 为权威详情） |
| 双仓库 | GitHub（规范全文）+ Gitee 镜像（gitee.com/mzyuan-metax/qwen-sparse-attn-mars）；**Gitee SSH 需 `~/.ssh/id_rsa`（ed25519 未授权）**；sync-gitee.sh 可用（tag 已存在被拒属正常，核对两侧 tag 指向一致即可） |
| 目录规范 | `mars/` 统一目录已就位：PROMPT.md / requirements.txt / reports/（ops+api 覆盖率清单）/ tests/（一键 run_all.sh + 5 脚本）/ scripts/install_deps.sh；tests/ 原在仓库根，2026-12-24 已迁 mars/tests/（注意 sys.path 层级）；无公开上游 → 无 README.orig.md（AGENTS.md 有记录） |

## 依赖关系

**运行依赖**：Mars 版 torch（2.13.0+mars）、hcTriton（3.6.0+mars）、Python 3.12。
**来源关系**：实现移植自 **vLLM-mars Qwen4Exp Triton 参考 kernel**
（`vllm_mars/models/qwen4_exp/mars/ops/qsa.py`，Apache-2.0）；厂商 wheel 自述其数据流
"matching the dataflow of the Triton qsa_sparse_paged_attention reference kernel"。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-vllm` | 参考 kernel 来源（vLLM-mars 树内 Qwen4Exp QSA） |
| `mars-hpcc-flash-mla` | 同族稀疏注意力背景（厂商实现 Adapted from FlashMLA） |

## 移植经验（路线决策）

**API 契约**（厂商 wheel 一致）：`qsa_sparse_paged_attention(q, k_cache, v_cache,
logical_indices, block_table, token_to_req, use_prefill_config, out=None,
compress_ratio=None, selection_count_hint=None)`——BF16，packed 选择缓冲（末列=行有效项数）。

| 路线 | 结论 | 依据 |
|---|---|---|
| **A. hcTriton 移植 Triton 参考 kernel** | **采用** | 参考 kernel 已在 vLLM-mars 树内且带 HPCC 调优（N tile≤16、M tile≥16、num_stages=1）；远端 bench 日志示 QWEN4_EXP_QSA_TRITON 后端已在 X201 跑过 Qwen4 基准；flash-prefill/flash-kda 先例已证纯 Python+Triton 路线可行 |
| B. FlashMLA 系 C++/hctlass 扩展适配 | 否决 | 厂商实现为私有树（.so 内嵌源文件名 qsa_paged_hdim256_m16n16_bf16_*_htcore*.cu + run_qsa_fwd.cpp），**源码不可得**；从零写 CuTe 稀疏分页 GQA kernel = 全部工作量所在，高风险长周期 |

**移植范围**（保留）：split-K 稀疏 GQA kernel + merge kernel 完整数据流、packed 选择缓冲
语义（末列计数=tile 循环上界）、HPCC 配置表与调优约束、int64 物理页地址防溢出、
无效项掩码（logical_token≥0 且 logical_page<PAGE_TABLE_WIDTH 且物理页在界内）。
**刻意裁剪**：BF16 only（厂商契约 "only support bf16 q/k/v for now"；FP8-e4m3 缓存不支持）、
仅前向、head_dim ≥16 的 2 的幂（上游契约）。

**门控口径（易错，2026-12-24 澄清）**：`output_gate` 是**内部 API** 扩展
（`qsa_kernels.qsa_fwd_paged(output_gate=...)`，GATED constexpr），**公共入口
`qsa_sparse_paged_attention` 不暴露**（厂商契约无 gate，默认路径=契约语义）。
文档不得写成公共参数。

## 编译

纯 Python 构建（无 GPU/cu-bridge 要求）；setuptools 打 py3-none-any wheel。
真机构建口径：`python3 setup.py bdist_wheel -d dist` → venv-qsa 离线
`pip install --no-index --no-deps --force-reinstall`（留日志）。

## 功能测试闭环（2026-12-24 全量复测，mars/tests/ 一键）

**一键入口**：`CUDA_VISIBLE_DEVICES=1 bash mars/tests/run_all.sh`——自动
HPCC_PATH export + 共享 GPU 锁排队（`flock -w ~/.gpu-test.lock`，锁文件存在时）
+ 双 venv 编排（venv-qsa=本树、venv-qsa-vendor=厂商 oracle，缺失自动跳过），5 步：

1. **契约断言**（CPU，`test_contract_assertions.py`）：文档断言集 11 项逐条触发验证；
2. **内核功能**（`test_qsa_mars.py`）：11 形状矩阵 × 3 项检查（FP32 参考对拍 ≤3e-2 /
   prefill-flag 不变量 diff=0 / out= 原地）+ 门控扩展例；`--dump-cases` 产出 oracle 输入；
3. **跨进程逐位确定性**（`test_determinism.py`，save→compare 两进程 bitwise 相同）；
4. **厂商 oracle**（`run_vendor_oracle.py`，vendor venv 内）；
5. **三方对比**（`compare_vendor.py`：ours/ref/vendor，判过线 3e-2）。

**覆盖率结论**：算子 2/2 = 100%（split-K 主 kernel + merge kernel；矩阵 11 形状：
head_dim 64/128/256 × GQA 分组 1–16 × decode/prefill × 边界行）；函数 API 7/10 = 70%
（公共函数 1/1、参数面 10/10、断言集 11/11；不支持项=backward/FP8-e4m3/公共门控，
均契约级缺项含原因）。清单：`mars/reports/ops-coverage.md` / `api-coverage.md`。

**判据**：vs FP32 PyTorch 参考语义 + vs 厂商 wheel oracle 双对照；厂商可运行形态
（h_kv=1 且 d=256）4 例三方对比全过，edge-hkv1 厂商侧偏离（F3，ours 正确）。

## 已知坑与环境口径（2026-12-24 批次实证）

- **HPCC_PATH 门控（必守）**：Mars 版 torch `USE_HPCC = bool(os.getenv("HPCC_PATH"))`
  在 **import 期**读取——测试脚本必须在 `import torch` 之前
  `os.environ.setdefault("HPCC_PATH", "/opt/hpcc")`（mars/tests/ 全脚本与 run_all.sh
  已内置；新增脚本必须遵守，否则设备后端不启用直接失败）。
- **torch `.t()` 仅 ≤2 维**：3 维转置用 `.transpose(0,1)` 或 `as_strided` 构造
  （本批契约测试曾因此崩溃）。
- **CPU→GPU `.cuda()` 非连续 stride（本 torch 构建）**：4 维张量搬运后 stride 异常
  → 必须 `.contiguous()`（生产路径 device 内分配不受影响）。
- **hcTriton JIT 首编译秒级开销**：`HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200`；
  triton 缓存命中后重跑秒级（全套 5 步复测 <2 分钟）。
- **厂商 wheel 行为 F1/F2/F3**（取证见 AGENTS.md §5，2026-12-24 逐字复现）：
  h_kv==1 only、head_dim=256 only、不掩码无效选择项（-1/越界 → 确定性错误输出，
  物理块 0 时设备 trap）。
- **远端规范化重写**：main 曾被重写为孤儿单提交；增量工作前先 fetch 对齐。
- **GPU 型号清理**：2026-12-24 已全树清理 X201（源码注释/setup.py/AGENTS.md →
  Mars GPU/HTHPCC）；新增内容遵守红线（GPU 泛称 Mars GPU，htcore 架构编号仅
  AGENTS.md/源码）。

## 测试与验证（历史口径，保留）

- 验证环境：Mars X201（htcore1000）真卡，SDK 3.10.2.6，torch 2.13.0+mars，
  hcTriton 3.6.0+mars，Python 3.12——真卡验证全部通过。
- 判据：**vs FP32 PyTorch 参考语义 + vs 厂商 wheel oracle** 双对照。
- 上游核查：GitHub 无公开 qsa_sparse_paged_attention 参考实现——Triton 参考以
  vLLM-mars 树内版本为准。
- 真机环境：venv-qsa（本树，独立 venv + fa-venv site-packages 桥接）、
  venv-qsa-vendor（厂商 wheel，只读）；真机源码目录 `~/qwen-sparse-attn-mars-src`；
  构建/测试日志 `~/qsa-build.log`、`~/qsa-test*.log`。

## SDK 兼容

纯 Python+Triton 随 hcTriton 走；换 SDK 重跑双对照验证。关联 vLLM-mars qsa_indexer
工作（Goal-2 系）——Qwen4 模型线演进时同步评估。

## 性能优化波次（2026-12-26 轮 #27 续闭环）

- **mars/PERF.md 在位**：QSA 稀疏分页核基线 **0.097 ms**（s_q=1 Lsel=256 bf16
  finite 自测）——split-K 稀疏 GQA 分页核健康。
- **wheel 完整性坑入档**：docker wheelhouse cp312 wheel 缺 qsa_kernels.py（引用即
  崩）——完整包 = worktree dist py3-none-any wheel。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
