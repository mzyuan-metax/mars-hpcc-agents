# vLLM-mars 迁移已知坑与人工审查清单

本文档记录 2026-12-15 对 vLLM-metax/vLLM-mars 实测分析中发现的问题与处理方式。
转换器（scripts/convert.py）已自动处理其中大部分；仍需人工审查的条目单独标出。

## 1. 盲替换损坏 tokenizer 词表（旧分支已中招）

`tools/models/*/tokenizer.json`、`vocab.json` 等词表文件包含自然语言词：
`Obamacare`、`semacam`（印尼语「某种」）、`bermacam`（「多样」）、`macare` 等，
它们内含 `maca` 子串。旧的盲替换（maca2hpcc CLI / postprocess.py 的 str.replace）会产出：

```
"Obamacare" → "Obahpccre"        （词表被破坏）
"semacam"   → "sehpccm"
```

实测 mars main / v0.33.0-dev 等旧分支已存在该损坏（如
`tools/models/GLM-5_2-W8A8-dummy-3layers/tokenizer.json` 中 `"ahpccre": 33662`）。

**处理**：本技能 convert.py 默认边界感知替换（token 两侧须非字母数字），自然词不受影响。
若改用 maca2hpcc CLI（盲替换），必须：排除 `tools/models/**` 词表文件，或事后还原。
**人工审查**：旧分支（main/v0.30.0-dev/v0.32.0-dev/v0.33.0-dev）的词表损坏是否回刷，由维护者决定。

## 2. 不是厂商 token 的相似词（禁止替换）

| token | 真实含义 | 出现处 |
|---|---|---|
| `MX_SCALE` | Triton 内核参数，OCP MX 浮点格式的 scale（与 MetaX 无关） | vllm_mars/models/deepseek_v4*/common/ops/*.py（7 处；verify 的 MC_/MX_ 宏模式会命中它，属预期误报） |
| `dsml` / `<dsml:` | DeepSeek tokenizer 的特殊标记语言标签 | tools/models/DeepSeek-V4-*/tokenizer.json |
| `MXFp4`/`mxfp4` | MX 浮点格式（MXFP4） | 量化配置/代码 |
| `compute`/`maximum`/`memory`/`MATCH`/`MAX`/`MIX` | 普通英文词 | 各处（prefix 规则边界已保护） |

## 3. vendor 包版本后缀与依赖口径

- MACA 版 torch：`torch==2.13.0+metax3.10.1.3` → 转换后 `torch==2.13.0+mars3.10.1.3`。
  mars 侧 torch 实际口径实测为 `2.10.0+mars3.10.2.6`（pytorch-mars 源码 version.txt）——
  **机械转换保留原版本号，实际安装版本以 hpcc 侧已发布包为准，需人工对齐**。
- `mcoplib==0.4.16+gefeffa6.maca3.10.1.11.torch2.13` → `hcoplib==...+hpcc3.10.1.11...`（同上，版本号人工对齐）。
- `lmcache==0.5.4+maca3.10.1.0`、`deep_gemm==0.5.0+maca0.0.0.0torch2.13` 同理。
- hpcc 侧 PyPI 源：`--extra-index-url https://repos.mars-tech.com/r/hpcc-pypi/simple`
  （metax-tech.com→mars-tech.com 为有意转换，mars 侧仓库实测用此域名；链接有效性待确认）。
- 依赖映射（hpcc-sdk-3.10.2.6 deb 实证）：
  mcblas→hcblas、mcblasLt→hcblasLt、mccl→hccl（+hccltests）、mcdnn→hcdnn（+hcdnnLt）、
  mxgpu_llvm→htgpu_llvm、mxsml→htsml（htsml-devel）、mcoplib→hcoplib（独立发布，不在 SDK deb 内）、
  mx-smi→ht-smi、mx-diagease→ht-diagease、mx-report→ht-report、mcacompile 类→hccompiler。
  注意：maca 侧 `mcanalyzer` 在 hpcc-sdk deb 列表中无直接对应包——若代码引用需人工确认。

## 4. 编译标志

- `-mllvm -metaxgpu-igroup=true -mllvm -metaxgpu-igroup-config=B8` →
  `-mllvm -marsgpu-igroup=true ...`（规则 metaxgpu→marsgpu）。
  实证：htgpu_llvm 3.10.2.6 的 clangd 内含 pass `marsgpu-igroup`、`marsgpu-igroup-config`、
  `marsgpu-igroup-cost`、`marsgpu-igroup-region`、`marsgpu-igroup-strategy`。
- `-maxmregcount=128`（q_gemm.cu 的 COMPILE_FLAGS）：实证（2026-12-15 编译测试）：
  mxcc（maca 侧）对该标志仅警告 `argument unused during compilation`（**无效标志**，rc=0 但不生效）；
  htcc（mars 侧）直接报错 `unknown argument '-maxmregcount=128'; did you mean '-maxrregcount=128'?`。
  转换规则 `maxmregcount→maxrregcount`（采纳 htcc 建议，保留作者限制寄存器数的意图；htcc 实测 rc=0）。
  若想与 maca 实际行为（无寄存器限制）完全一致，也可选择直接删除该标志。
  注：`-marsgpu-igroup` 系列标志 htcc 实测接受（metaxgpu→marsgpu 规则正确）。
- env.sh 口径：`HPCC_PATH=/opt/hpcc`、`CUCC_PATH=${HPCC_PATH}/tools/cu-bridge`、
  `CUDA_PATH=${HOME}/cu-bridge/CUDA_DIR`、`CUCC_CMAKE_ENTRY=2`、PATH 含 `htgpu_llvm`
  （cu-bridge/CUCC 为两栈共用的 CUDA 兼容层，**不替换**）。

## 5. 设备名与芯片名

- 代码/配置中的设备名 `MXC500`、`MXC550`、`MXC588`、`MXC600`、`MXN300`、`Device_4000`
  （fused_moe configs 文件名与内容、文档）**无转换规则，保持原样**（与旧分支一致）。
  若 mars 硬件运行时上报的设备名不同，需要运行时适配（设备名匹配逻辑），不属于机械替换范围。
- 文档口径 `Metax-C500` → `X201`（有规则）；`maca-c500-container` → `hpcc-x201-container`。

## 6. 类名/标识符大小写变体（旧分支残留，本管线修复）

旧规则只有全大写（MXSMLEX）与小写（mxsml），漏掉了 CamelCase：
`MacaPlatform`(101)、`MxsmlMacaPlatform`、`NonMxsmlMacaPlatform`、`MacaPlatformBase`、
`MacaMemBackend`、`MacaSparseAttnIndexer`、`MacaWorker`、`MacaFlashAttentionBackend`、
`MacaDeepseekV4*`、`MacaAutoAWQConfig`、`MacaAutoGPTQConfig` 等约 60 个类名在旧 mars 分支中未转换。
本管线用 camel 规则（Maca→Hpcc、Mxsml→Htsml）一致转换定义与全部引用
（如 `MacaPlatform`→`HpccPlatform`、`MxsmlMacaPlatform`→`HtsmlHpccPlatform`）。
camel 边界（禁止小写跟随）保护 `Macabre`/`Macarena` 类自然词（实测当前树中无此类词，但规则须防御）。

**编译器内建函数前缀（2026-12-15 编译测试实证）**：maca 侧 `__builtin_mxc_*`（pk_fma_f32、ubfe、
i16_to_f16、ldg_*/stg_*、mma_16x16x16*、barrier_*、arrive、byte_perm 等 20+ 种）对应 mars 侧
`__builtin_htc_*`（htgpu_llvm `lib/clang/19/include/__clang_hpcc_mma_functions.h` 实证；htcc 报错时
主动建议对应名）。规则 `mxc→htc`（alnum 边界：只转换 `__builtin_mxc_*` 这类下划线相邻形式，
保护 `mxcc`（编译器名，另有规则）与 `/dev/mxcd`（设备节点，另有规则））。
旧 mars 分支未做此转换（其 gptq/q_gemm 等内核编译会失败）。

## 7. 全大写宏（需人工审查）

prefix 规则不处理全大写 `MC_*`/`MX_*`（防误伤 MATCH/MAX/MIX）。规则已覆盖 `MCCL`、`MCTLASS`、`MCOPLIB`；
其余全大写宏（如可能存在的 `MC_ERROR_*`、`MX_*` 常量）在 csrc/ 与 Python 常量中逐个确认。
实测 mars main 中 `\bMC_[A-Z]|\bMX_[A-Z]` 命中仅 `MX_SCALE`（见第 2 条，非厂商宏）——
当前树干净，但新版本升级后须重跑 verify。

## 8. VLLM_METAX_* / METAX_* 环境变量：有意保留（与现有分支一致）

`VLLM_METAX_OPTIMIZED_DP_ALL2ALL`、`VLLM_METAX_USE_FP8_WO_A`、`VLLM_METAX_ENABLE_FA_SPLIT_FORWARD` 等
框架特性开关，以及 `.agents` 工具链的 `METAX_BRANCH_PORT_HOME`、`METAX_AGENT_HOME`、
`METAX_UPGRADE_ORIGINS_FILE` 等全大写环境变量，**不做转换**：

- 现有 4 个 mars 分支（main/v0.30.0-dev/v0.32.0-dev/v0.33.0-dev）全部保留原样
  （实测 mars main `mars_upgrade/environment.py` 中 `VLLM_METAX_*` 未转换，
  而 `MACA_VLLM_ENABLE_MCTLASS_FUSED_MOE` → `HPCC_VLLM_ENABLE_HCTLASS_FUSED_MOE` 已转换）。
- 若部署环境/外部脚本依赖这些环境变量名，改名会静默失效；保留是零风险选择。
- verify 模式已排除 `METAX_[A-Z]` 风格（其余 metax/MetaX/metax 残留仍会被标记）。
- 是否统一改名（如 VLLM_HPCC_*）由维护者决定；若改，需同步更新部署文档与环境配置。

## 9. 与旧分支 diff 的预期差异（v0.35.0-dev 实测 215 个文件）

新管线相对旧分支（main/v0.30.0-dev/v0.32.0-dev/v0.33.0-dev）的差异全部为规则改进，逐类可解释：

1. `Maca*`/`Mxsml*` 类名转换（旧分支遗留 ~60 个类名未转换，如 MacaPlatform→HpccPlatform）；
2. `MXSMLEX→HTSMLEX`、`MCCL→HCCL`、`mctlass/Mctlass/MCTlass→hctlass/Hctlass/HCTlass`
   （旧规则只有部分大写形式，小写与嵌合形式遗漏）；
3. `MetaXLink→MarsLink`（旧盲替换产生错误的 `marsLink`；SDK 头文件实证正确名为 MarsLink）；
4. tokenizer/vocab 词表修复（旧分支 `Obamacare→Obahpccre` 等损坏，新管线边界感知保留原词）；
5. `utils/mccl.py→utils/hccl.py` 文件改名（旧分支文件名遗漏）；
6. CRLF 行尾保留（旧管线把 30 个 CRLF 文件规范成了 LF；新管线保留源行尾）；
7. `.agents` 工具链中 `MX_BRANCH_RE` 变量与 `mx/` 分支前缀引用**有意保留**
   （指向源仓库 MetaX Gerrit 的 mx/ 分支命名，非厂商命名残留）。

## 10. 其他

- `use_existing_touch.py`（上游拼写错误）→ `use_existing_torch.py`（有规则，顺带修正）。
- `mx_envs`（`import vllm_metax.envs as mx_envs` 别名，107 处）→ `ht_envs`。
- 排除清单（24 文件）：`.github/`(20)、`docker/`(2)、`.readthedocs.yaml`、`use_existing_metax.py`。
  文件数公式：mars 分支文件数 = metax 源树 − 24。
- 提交约定：孤儿分支 + 单提交，信息 `vllm 0.X.Y`（main 为 `vllm master`），作者 pytorch-mars。
- 本机验证边界：无 hpcc SDK 运行环境时只能做「替换正确性」验证（convert/verify/compileall/与旧分支 diff）；
  编译（htcc + /opt/hpcc）与 e2e 需真机。
## mx→ht 前缀规则误伤上游 OCP Microscaling 标识符（2026-12-17，vllm_mars 0.35.0 e2e 实测）

- 案例：`vllm_mars/patch/enhancement/utils.py` 的 `moe_kernel_quantize_input` 参数
  `mx_alignment` 被 mx→ht 前缀规则改为 `ht_alignment`；宿主 vllm 0.35.0 以
  `mx_alignment=` 调用被 patch 替换后的函数 → `TypeError: unexpected keyword argument`。
  同类：`models/deepseek_v4/common/ops/fused_compress_quant_cache.py` 的 `mx_scale`→`ht_scale`
  （同文件内大写 `MX_SCALE` 未被改，形成不一致——本身即是误伤信号）。
- 根因：上游 vLLM 的 **OCP Microscaling(MX) 格式**标识符（mx_alignment/mx_scale/mx_block/
  mxfp8/mxfp4/mxfp6 等）与 MetaX 厂商前缀 mx 同形。大写 MXFP8/MX_SCALE 因前缀规则区分大小写而幸免，
  小写 mx_* 全部中招。
- 修复：三个技能（mars-hpcc-convert / mars-hpcc-vllm / maca2hpcc）的 rules.json
  `_do_not_replace` 已加入上述标识符 + 判别注记。
- **判别法（人工审查必查项）**：凡 vllm_mars 中 `ht_*` 标识符，若上游 vllm 源码存在对应
  `mx_*` 且该标识符出现在宿主调用点（patch 函数参数、被宿主 import 的符号），即为误伤，须还原。
  patch/ 目录下 @patch 装饰的函数参数名必须与上游 vllm 同名函数签名逐一比对。

## mcr blind 规则命中词内子串：memcreate/hamcrest 损坏（2026-12-17，vllm_mars 0.35.0 e2e 发现）

- 现象：vllm_mars 0.35.0 转换树中 `csrc/cumem_allocator.cpp` 的 `get_memcreate_chunk_size` 变成
  `get_mehcreate_chunk_size`；`tools/models/*/tokenizer.json` 词表 `".hamcrest"` 变成 `".hahcrest"`
  （merges.txt 未被转换、仍引用 `.hamcrest` → vocab/merges 不一致 → 公共 tokenizers 0.2x 加载报
  "Token `.hamcrest` out of vocabulary"——**该报错是真实的，不是 tokenizers 库 bug**；
  曾误判为「MetaX 产物与公共 tokenizers 不兼容」，实为本侧转换损坏 metax 源文件所致）。
- 根因：exact 规则 `mcr→hcr`（boundary: blind）命中词内子串：me**mcr**eate、ha**mcr**est。
  cudaMemcpy/hipMemcpy 等不含 "mcr" 故幸免；libmcruntime 属预期转换（另有 mcruntime 规则覆盖）。
- 修复：① 三个技能 rules.json 的裸 mcr 规则去 blind（词边界感知）；② 转换树/真机还原损坏标识符
  与数据文件；③ **数据文件铁律**：`tools/models/**` 的资产文件（tokenizer.json/vocab.json/
  trim_manifest.json/validation_*.json/config 资产）一律逐字节保留源内容，绝不转换；仅其中的
  README/脚本做品牌转换。④ **转换后审计**（必做）：
  - 数据文件与源 diff 必须为空；
  - 对源树中所有词内含 mc/mx 的标识符（`grep -rhoE "[A-Za-z](mc|mx)[A-Za-z]"` 去重），
    逐一核对转换树中对应 token：只允许 token 边界的命名空间转换，词内子串变更即损坏；
  - e2e 前用公共 tokenizers `Tokenizer.from_file` 冒烟加载各 dummy tokenizer.json。
- 教训：「真机 e2e 失败 ≠ 上游产物问题」——先在源文件与转换文件间做逐字节 diff，排除本侧损坏。

## convert.py 已机械化两道防线（2026-12-17，0.32 重适配时落地）

1. **`_do_not_replace` 白名单生效**：apply_text 现在把每个匹配扩展为完整 token 后查白名单，
   名单内（mx_alignment/mx_scale/mx_block/mxfp8/mxfp4/mxfp6/mqa_logits_use_mx_scales/
   swizzle_mx_scale）保留原文。此前白名单仅是文档、convert.py 并不读取——0.32 重适配首跑
   仍产生 ht_alignment，修复后保留 mx_alignment。
2. **数据文件铁律代码化**：`tools/models/` 下除 .py/.sh/.md 外的文件（tokenizer.json/vocab.json/
   merges.txt/trim_manifest.json/validation_*.json/config 资产等）一律跳过内容替换、逐字节保留。
   词表条目无法穷举进白名单（ĠmxArray→ĠhtArray 案例），故按目录+后缀机械跳过。
3. 审计口诀（每次转换后必做）：`--verify` 全 OK + compileall + 文件数=源−24 +
   数据文件与源 cmp 为空 + `grep ĠhtArray/mehcreate/hahcrest` 为 0 + __builtin_htc_ 就位。

## vllm-mars 运行时适配：MTP 投机解码 + mars 缺 CUDA flash-attn 扩展（2026-12-17，Qwen4-35B-A3B 实测，commit 17de166）

**症状**：Qwen4-35B-A3B（model_type=`qwen4_moe`，生产名）加 `--speculative-config '{"method":"mtp","num_speculative_tokens":1}'` 后两类失败：

1. **MTP draft 不装配**（无 `Qwen4ExpMTP` 解析）——vllm host 的 MTP 映射（`SpeculativeConfig.hf_config_override`，speculative.py:1069）只认 `qwen4_exp/qwen4_exp_text`，`qwen4_moe` 不映射为 `qwen4_exp_mtp`；transformers 也不原生认识 `qwen4_moe`（靠 vllm_mars 注册 Qwen4MoeConfig）。
   → 修复：`vllm_mars/patch/models/qwen/qwen4_moe_mtp.py` 包装 `hf_config_override`，在 host 映射前把 `qwen4_moe/qwen4_moe_text` 改写为 `qwen4_exp`（Qwen4Moe* config 是 Qwen4Exp* 的字段全同子类），复用 host 的 Qwen4ExpMTP 装配（n_predict=mtp_num_hidden_layers、hc_mult=hc_count）。补丁经 `patch/models/qwen/__init__.py` 导入、`_ensure_global_patch()` 生效。

2. **warmup 崩溃** `ImportError: vllm.vllm_flash_attn requires the CUDA flash attention extensions (_vllm_fa2_C or _vllm_fa3_C)`——QSA indexer rope（`qwen4_exp/mars/qsa_indexer.py` + `indexer_qsa.py` 的 `apply_qsa_rope`）1D positions 路径用 `rotary_emb.apply_rotary_emb.forward_cuda` → 导入 vllm_flash_attn（CUDA 扩展，mars 无）。
   → 修复：`forward_cuda` → `forward_native`（纯 torch `forward_static`，mars 兼容）。

**可复用教训**：
- 移植 vllm 模型代码到 mars 时，凡 `forward_cuda` 依赖 `vllm_flash_attn`/CUDA 扩展（_vllm_fa2_C/_vllm_fa3_C）必在 mars 失败——改用 `forward_native`/纯 torch 实现或 mars 内核（hcoplib）。排查命令：`grep -rn "forward_cuda\|vllm_flash_attn" vllm_mars/`。
- 某模型 MTP 不装配 → 先查其 model_type 是否在 host MTP 映射集（speculative.py `hf_config_override` 的 `model_type in {...}` 与 `MTPModelTypes`）；不在则按 qwen4_moe_mtp 模式加映射补丁（生产名 ↔ 架构名的 model_type 桥接）。
- 启用命令（真实权重，TP=2）：在基础 `vllm serve` 命令上追加 `--speculative-config '{"method":"mtp","num_speculative_tokens":1}'`；验证看日志 `Resolved architecture: Qwen4ExpMTP` + 生成连贯。
