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