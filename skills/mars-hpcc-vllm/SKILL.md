---
name: mars-hpcc-vllm
description: 将 vLLM 官方仓库（经 vLLM-metax 适配层）迁移为 vLLM-mars（Mars HTHPCC 栈）源码并发布 v0.X.Y-dev 分支。完整管线：导出 metax 版本状态 → 排除约定文件 → 边界感知命名转换(maca/metasx→hpcc/mars) → 残留核查 → 孤儿单提交发布到 mzyuan-metax/vLLM-mars。含最终规则表与已知坑（tokenizer 误伤、MX_SCALE、版本后缀、编译器标志）。触发词：vLLM-mars、mars 迁移、hpcc 移植、vllm-mars 分支、maca 转 mars、vLLM 版本 mars 迁移、vllm_mars。
---

# mars-hpcc-vllm —— vLLM 官方仓库 → vLLM-mars 适配

把 vLLM-metax（沐曦 MACA 侧）的某个版本状态转换为 vLLM-mars（Mars HTHPCC 侧）对应源码，
以 `v0.X.Y-dev` 分支发布到 `mzyuan-metax/vLLM-mars`。

与其他技能的分工：

| 技能 | 角色 |
|---|---|
| `mars-metax-vllm` | vLLM 官方版本 → vLLM-metax 的适配（上游；本技能的前置） |
| `mars-hpcc-convert` | 通用 maca→hpcc 符号替换 CLI（盲替换，无 vLLM 专属约定；**会误伤 tokenizer 词表，见坑 1**） |
| 本技能 | vLLM 专属迁移管线：最终规则表 + 边界感知转换器 + 分支/发布约定 + 已知坑 |

## 仓库与分支约定

| 项 | 约定 |
|---|---|
| 源 | https://github.com/MetaX-MACA/vLLM-metax 的对应 `v0.X.Y-dev` 分支；**无对应 dev 分支时用 `master`**（master 始终对齐最新 vLLM 版本） |
| 目标 | https://github.com/mzyuan-metax/vLLM-mars（SSH: git@github.com:mzyuan-metax/vLLM-mars.git；推送也可用 https + 凭据） |
| 分支名 | `v0.X.Y-dev`（版本线）；`main` 对应 metax master（提交信息 `vllm master`） |
| 提交形态 | **孤儿分支 + 单个提交**，提交信息 `vllm 0.X.Y`（与现有分支一致，无父提交） |
| 作者 | pytorch-mars <dev@pytorch-mars.org>（与现有分支一致） |
| 文件集合 | = metax 源树 − 24 个文件（见排除清单）；现有分支实测：1572−24=1548(main)、1603−24=1579(v0.33.0-dev)、1610−24=1586(v0.32.0-dev)、1429−24=1405(v0.30.0-dev) |

## 管线 SOP（7 步）

```bash
SKILL=~/.dsh/skills/mars-hpcc-vllm
BUILD=<工作目录>/mars-build

# 1) 选源并导出（示例：0.35.0 ← metax master；若有 v0.X.Y-dev 分支则优先用它）
git -C <vLLM-metax-clone> archive master | tar -x -C $BUILD/src
#    源版本确认：metax master 的 README/提交日志应声明对齐的目标 vLLM 版本；
#    可用 metax skill 的 classify_delta.py 对比官方 tag 树验证对齐画像。

# 2) 排除（与现有 4 个分支约定一致，共 24 个文件）
rm -rf $BUILD/src/.github $BUILD/src/docker \
       $BUILD/src/.readthedocs.yaml $BUILD/src/use_existing_metax.py

# 3) 预演（只看计划，不落盘）
python3 $SKILL/scripts/convert.py $SKILL/references/rules.json $BUILD/src --dry-run

# 4) 正式转换（内容替换 + 目录/文件改名，边界感知）
python3 $SKILL/scripts/convert.py $SKILL/references/rules.json $BUILD/src

# 5) 残留核查 + 人工审查（输出按模式分组；对照 known-issues.md 逐条确认）
python3 $SKILL/scripts/convert.py $SKILL/references/rules.json $BUILD/src --verify

# 6) 完整性校验
find $BUILD/src -type f | wc -l          # 应 = metax 源文件数 − 24
python3 -m compileall -q $BUILD/src/vllm_mars   # 语法完整性
#    与上一个 mars 分支对比（可选但推荐）：差异应全部是规则改进项（htsml/HCCL/hcoplib/类名转换等）

# 7) 发布（孤儿分支 + 单提交 + 推送）
git clone https://github.com/mzyuan-metax/vLLM-mars.git <fork目录>
cd <fork目录>
git checkout --orphan v0.35.0-dev
git rm -rf .
cp -a $BUILD/src/. .
git add -A
git commit -m "vllm 0.35.0"
git push origin v0.35.0-dev
```

## 命名规则（references/rules.json 为准）

三类规则，按数组顺序执行（长/specific 在前）：

- **exact**（边界感知）：token 两侧必须非字母数字（允许 `_ - .` 等相邻）。
  防止 `Obamacare`/`semacam`/`Macabre` 类自然词误伤，同时覆盖 `_maca_bfloat16` 等标识符。
- **camel**（`Maca`/`Mxsml` 专用）：`(?<![A-Z])FROM(?![a-z])` —— 允许大写/分隔符跟随（MacaPlatform→HpccPlatform），
  禁止小写跟随（保护 Macabre/Macarena）。
- **prefix**：词首 `mc`/`mx` + 后接大写字母 → `hc`/`ht`（`mcError_t`→`hcError_t`、`mxDevice`→`htDevice`）。

主要映射（完整表见 rules.json）：

| maca 侧 | mars 侧 | 备注 |
|---|---|---|
| MXMACA / MACA / maca | HTHPCC / HPCC / hpcc | 栈名主映射 |
| MetaX / metax | mars | vllm_metax→vllm_mars、metax-tech.com→mars-tech.com |
| mxgpu_llvm | htgpu_llvm | 编译器目录 |
| metaxgpu（编译标志） | marsgpu | 实测 htgpu_llvm 内 pass 名为 `-marsgpu-igroup` |
| MCCL / mccl | HCCL / hccl | utils/mccl.py→utils/hccl.py |
| mcoplib / MCOPLIB | hcoplib / HCOPLIB | 预编译内核库 |
| MCTLASS / mctlass | HCTLASS / hctlass | |
| MXSMLEX / MXSML / mxsml / pymxsml | HTSMLEX / HTSML / htsml / pyhtsml | htsml-devel deb 实证（含 pyhtsml wheel；对应 maca 侧 mxsml-devel） |
| MetaXLink | MarsLink | 互连技术名；SDK 头文件对实证（mxSmlExDeviceGetMetaXLinkState ↔ HtSmlMcmMarsLinkRemoteInfo） |
| Mxsml* / Maca*（类名） | Htsml* / Hpcc* | 如 MacaPlatform→HpccPlatform、MxsmlMacaPlatform→HtsmlHpccPlatform |
| mx_envs | ht_envs | envs 模块别名（107 处） |
| MACA_PATH / MACA_CLANG_PATH / MACA_INSTALL_TARGET_DIR | HPCC_PATH / HPCC_CLANG_PATH / HPCC_INSTALL_TARGET_DIR | |
| /opt/maca、/dev/mxcd | /opt/hpcc、/dev/htcd | |
| mx-smi / mx-diagease / mx-report | ht-smi / ht-diagease / ht-report | CLI 工具 |
| maca3 / maca2 / maca0（版本后缀） | hpcc3 / hpcc2 / hpcc0 | `+maca3.10.1.11`→`+hpcc3.10.1.11` |
| metax3（版本后缀） | mars3 | `torch==2.13.0+mars3.10.1.3`（mars 侧 torch 实测 `2.10.0+mars3.10.2.6`） |
| Metax-C500 | X201 | 文档口径芯片名 |
| use_existing_maca | use_existing_mars | |
| use_existing_touch | use_existing_torch | 顺带修正上游拼写 |
| .maca / .mcfb | .hpcc / .hcfb | 文件后缀 |
| mcblas/mcdnn/mccub/mcsparse/mcsolver/mcrand/mcfft/mcjpeg/mcthrust/mcapex/mcconnect | hcblas/hcdnn/hccub/hcsparse/hcsolver/hcrand/hcfft/hcjpeg/hcthrust/hcapex/hcconnect | 库名 |
| mc_runtime.h / mc_common.h | hc_runtime.h / hc_common.h | 头文件 |

**明确不替换**（CUDA 兼容语义，两栈共用）：`cuda`、`cucc`、`CUDA`、`CUDA_PATH`、`CUCC_PATH`、`cu-bridge`、
`sm_80`/`sm80`、`threadIdx`、`blockDim`、`warpSize`、`__device__`/`__host__`/`__global__`、`__threadfence*`、
`mtreg`、`streg`。另：`MX_SCALE`（Triton MX 浮点格式参数）、`dsml`（DeepSeek tokenizer 标记）不是厂商 token，不替换。

## 排除清单（24 个文件，与现有分支一致）

- `.github/`（20 个文件）—— MetaX 的 CI/Issue 模板，mars 侧不需要
- `docker/`（2 个文件）—— mars 镜像另行构建
- `.readthedocs.yaml`
- `use_existing_metax.py`

文件数校验公式：`mars 分支文件数 = metax 源树文件数 − 24`。

## 功能测试闭环（2026-12-25，§5A）

- **契约 runner**：`bash mars/tests/run_all.sh`（vllm+vllm_mars 导入 + torch.cuda +
  `vllm.platform_plugins` entry-point 注册核验 + CLI；e2e 门控 SKIP）。v0.30.0-dev 线
  真机终验 **ALL PASS**（omni030-venv）；0.10.2 线镜像入库（真机待：无 venv 资产）。
- **跨线复用验证（批 26）**：v0.32.0-dev 线同口径真机 **ALL PASS**（omni032-venv）；
  v0.33.0-dev / 0.10.2 线镜像入库（真机待：无 venv 资产）。
- **跨线复用验证（批 27）**：v0.34.0-dev 线同口径真机 **ALL PASS**（omni034-venv）；
  venv 代际映射入档：omni030/032/034-venv ↔ v0.30/0.32/0.34 线，omni035-venv（0.36 代）↔ main 线。
- **bring-up 坑入档**：0.30 线 vllm 无 `platform_plugins` 子模块（后续版本才有）→
  探针改 entry-point 核验（与 omni runner 同口径）。
- 四态清单：service-api 契约面 2/2 + api 插件面 1/1（端点逐项 ⏳ 归 omni 清单管理）。

## 验证清单

- [ ] 文件数 = 源 − 24
- [ ] `--verify` 无代码级厂商 token 残留（已知误报项逐条人工确认，见 known-issues.md）
- [ ] `compileall` 通过（改名后 import 关系一致）
- [ ] 与上一版本 mars 分支 diff：差异全部可解释（规则改进：htsml/HCCL/hcoplib/类名/版本后缀）
- [ ] 孤儿单提交、信息 `vllm 0.X.Y`、已推送 mzyuan-metax/vLLM-mars
- [ ] （真机）hpcc 环境编译 + 最小 e2e（本机无 SDK 时只能做替换正确性验证）

## 已知坑（详见 references/known-issues.md）

1. **盲替换会损坏 tokenizer 词表**：旧 mars 分支已出现 `Obamacare→Obahpccre`；本管线默认边界感知替换规避。
2. **依赖版本以 hpcc 侧实际发布为准**（repos.mars-tech.com/r/hpcc-pypi/simple）；机械转换的版本号可能需人工对齐。
3. **`-maxmregcount` 未在 htgpu_llvm SDK 中找到**——保持原样，真机编译验证。
4. **MXC500/MXN300 等设备名无转换规则**——保持原样；若 mars 硬件上报不同设备名需运行时适配。
5. **全大写 MC_*/MX_* 宏**（MCCL/MCTLASS/MCOPLIB 之外）需人工审查（prefix 规则不处理全大写）。
6. **本机无 hpcc 运行环境**——编译（htcc + /opt/hpcc）与 e2e 需真机。

## 真机运行与部署已知坑（vllm-mars / vllm-omni-mars，2026-12 实证）

迁移正确（规则表 + compileall + import 核实）**不等于**真机能跑。以下为真机编译/部署/
e2e 迭代中反复踩到的坑，按"核实盲区 → 运行时崩溃 → 部署配置"排列：

7. **import 级核实覆盖不到对象属性/签名漂移**（0.34 线 e2e 迭代实证，3 处）：上游版本升级会
   迁移 config 属性（`use_batched_activation_format`：FusedMoEParallelConfig→FusedMoEConfig）、
   收窄函数签名（`bind_kv_cache_to_layers` 4参→2参）、删除配置项（`use_v2_model_runner`——
   MRV2 无条件化）。`from vllm...` import 核实全过仍会在真机 e2e 崩。**新增核实维度**：config
   对象属性读取改 `getattr(X, "attr", <安全默认>)`；或以真机 e2e 冒烟（文生图/生成 API）为门禁。
8. **cuda_view_compat.cpp 需 torch 版本门控**：跨 torch 版本（2.10→2.13）移植时按目标版本加门控
   （0.35 树有先例，字节级同体移植）。
9. **vllm_mars MRV2 同步输出补丁 ↔ omni OmniAsyncOutput 冲突**：vllm_mars
   `patch/enhancement/MRV2/model_runner.py`（envs 默认启用）把非池化模型 `output_copy_stream`
   置 None，omni `OmniAsyncOutput.__init__` 无条件 `copy_stream.wait_stream()` → warmup
   AttributeError。修复 = omni 插件 patch 在 runner init 后恢复真实 D2H 流
   （`mars_mrv2_output_stream_patch`；vllm-mars 0.35 冻结 → 修复落 omni 侧，0.34/0.35 对称）。
10. **mars torch `torch.cat` 不接受 rank 不匹配的空张量**：`torch.cat([torch.tensor([]), 高秩张量], dim=-2)`
    上游正常、mars 报 `Dimension out of range...got 2`。transformers 5.x `DynamicLayer`（默认 KV
    缓存）用 `torch.tensor([])` 初始化 → **所有 transformers 原生模型**（Qwen-Image / MiniMax-H3
    的 Qwen3-VL 文本编码器等）在 mars 必崩（dummy run / 首次请求均崩溃）。修复 = rank-safe
    空初始化 `key_states[:, :, :0, :]`，落为 vllm-omni-mars 插件 patch 4.9 `mars_transformers_cache_patch`。
11. **transformers 5.x hub-kernels 离线必崩**：默认 `USE_HUB_KERNELS=YES` 拉取 `kernels-community/*`，
    离线 mars 报 orchestrator init 失败。部署任何 transformers 原生模型须 `export USE_HUB_KERNELS=NO`。
12. **64GB 卡跑大 diffusion 模型 = 层模式 offload**：MiniMax-H3-Image（~127GB：DiT 33.1B + Qwen3-VL
    33.4B + VAE）单卡须 `--diffusion-offload-config '{"mode":"layer","components":["dit","text_encoder"]}'`
    （峰值 ~8GB；`--enable-cpu-offload` 是**模型级**、DiT 整体仍超显存 → OOM，勿用）。Qwen-Image-2.1
    （~32GB）单卡可 resident，双卡 `--cfg-parallel-size 2`。serve diffusion 模型必须带 `--omni`。
13. **Ulysses 序列并行（USP）在 mars 需 nccl a2a 后端**：默认 `copy_engine` all-to-all 直接调
    CUDA 运行时 API（`cudaMemcpy2D/3DAsync` + CUDA symm_mem）→ mars 崩溃（`_ce_runtime` 报
    "CE Ulysses requires the CUDA platform" 或 libcudart 符号缺失）。**修复 = `--ulysses-a2a-backend
    nccl`**（NCCL 在 mars 映射 HCCL，绕开 copy_engine）。由此 `--usp 2` 双卡可用（MiniMax-H3
    t2i+edit 验证通过，两卡均载 ~10GB）。注意：单图延迟高于单卡层 offload（2 卡硬件 ~37s vs ~11s）
    —— USP 价值在扩展/并发或单卡显存不足；diffusion 双卡另一路径 = Qwen-Image `--cfg-parallel-size 2`。
14. **外部负载会伪装成栈缺陷**：真机上他人进程（如 sglang scheduler）占卡可致 `htkwCreateQueueBlock
    ioctl timeout` 使所有 vllm CLI/引擎挂起。**对照实验**（用已知正常的旧栈 venv 跑同一命令）区分
    "栈缺陷" vs "外部争用"，勿误判。

15. **上游 ≥0.36 原生 Qwen4Exp 与 mars 实现算子注册冲突**：上游 vLLM ≥0.36 原生自带 Qwen4Exp
    实现（仅 CUDA/ROCm）并映射生产名 `Qwen4MoeForConditionalGeneration`。mars 注册表缺该生产名
    条目时，主模型落入上游 nvidia 实现（导入即注册 `qwen4_exp_low_latency_gemm`），MTP 草稿模型
    走 mars 实现（注册同名算子）→ 同一进程重复注册（`Tried to register an operator ... multiple
    times` + `Model architectures [...] failed to be inspected`，worker 初始化失败）。修复 =
    补 mars 注册表条目（生产名 → mars 实现）；全部 qwen4_moe* 解析到 mars 后上游模块不再被导入，
    冲突面消失。适用条件：上游原生自带与 mars 同名的模型实现时；排查此报错先看 mars 注册表条目。
16. **MergedColumnParallelLinear 显式 padding 段破坏权重加载**：把 padding 写成显式第三输出尺寸段
    （`[a, b] + [pad]`）会使权重 loader 期待该段的 checkpoint 张量（`.weight.2` →
    `Following weights were not initialized from checkpoint`）。正确形式 = `padding_size=` 参数：
    物理布局相同（真实输出后追加置零行），loader 语义正确（padding 行不从 checkpoint 读取）。
    合并上游变更时勿把「显式 padding 段」写法带入 mars 模型文件。
17. **vllm serve 普通 kill 孤儿 worker 占卡**：只 kill 前端 PID 会遗留 EngineCore/Worker 进程
    （继续占用显存，~60GB/卡量级），下一 TP 块 serve 同卡 OOM（易误判为外部争用）。正确做法：
    serve 用 `setsid` 独立进程组启动（`set +m` 保证 setsid 原地 exec、`$!` 即真实 PID/PGID），
    停止 = `kill -- -PGID` 整组删除，`ht-smi` Process 段复核显存归零后再起下一块。
    （跨项目可泛化：GPU 卫生口径晋升候选，见「待验证」。）
18. **移植丢失条件赋值块的 `= None` 初始化 → 上游新调用路径 UnboundLocalError**：移植/合并含
    「条件赋值 + 无条件读取」模式的代码块（`if cond: x = ...` 后接无条件 `if x is None` /
    `x ...` 读取）时，若初始化行（`x = None`）丢失，cond 为假的上游新调用路径即崩。实证：
    vllm_mars/models/qwen3_vl.py get_dummy_mm_data 缺 `capped_max_pixels = None`（上游同文件有），
    上游 0.36 新 multimodal profiling 路径（get_dummy_encoder_profile_inputs）走到假分支 →
    UnboundLocalError（旧调用路径不触发，移植期不可见）。教训：合并/移植条件赋值块必须核对
    变量全部读取点；上游新调用路径会暴露潜在移植遗漏——版本升级后首跑新模型/新路径时优先排查。
19. **mars 代码直接调用宿主 `forward_cuda` 绕过平台分发 → empty 宿主构建 ImportError**：
    CustomOp 分发在 mars 选 `forward_oot`（`is_out_of_tree()`）；宿主 `forward_cuda` 会懒加载
    `vllm.vllm_flash_attn`（empty 宿主构建无编译扩展 `_vllm_fa2_C/_vllm_fa3_C` → 包级门控
    ImportError）。实证：vllm_mars/models/qwen4_exp/mars/qsa_indexer.py（indexer_qsa.py 同）
    apply_qsa_rope 直接 `rotary_emb.apply_rotary_emb.forward_cuda(...)` → 崩；正常 attention
    rope 走 CustomOp 入口分发 → HpccApplyRotaryEmb.forward_oot（flash_attn wheel）→ 正常。
    教训：mars 代码一律经 CustomOp 入口（实例调用）走分发，不直接调用宿主 forward_* 平台实现；
    宿主侧懒加载门控模块（vllm_flash_attn 等）在 empty 构建下对直接调用者不可用。


## 验证清单（真机）

- [ ] import 探针（S0-S11）+ 平台探测 True
- [ ] **生成/文生图 e2e**（真实权重或合成模型）——不止 import：覆盖 config 属性读取、函数签名、
      KV cache 路径（坑 7/10）；diffusion 模型跑通 `/v1/images/generations`（+ `/v1/images/edits`）
- [ ] 大模型显存 profile（层 offload 峰值、双卡占用）

## 资源

- `references/rules.json` —— 最终规则表（exact/camel/prefix + 不替换清单）
- `references/known-issues.md` —— 已知坑与人工审查清单
- `references/compile-test-recipe.md` —— 编译测试配方（无 GPU 机器 + hpcc/maca SDK；含 vllm-mars 0.35.0 全量编译实录与 vllm-metax 阻塞分析）
- `scripts/convert.py` —— 边界感知转换器（替换 + 改名 + verify/dry-run）
- `mars-metax-vllm` skill —— 上游适配方法；`mars-hpcc-convert` skill —— 通用替换 CLI

## 上游 main 同步与性能矩阵口径（2026-12-26 实证）

**main 同步（迭代三方合并）**：base = 上一上游 tag 树（如 v0.36.0），ours = 版本分支当前树
（含全部已解决冲突），theirs = 官方 main 工作树。解决原则（75 文件 / 48 冲突实证）：
- 薄重定向 / OOT 注册 / patch 式模块（ours 远小于上游：单行 import 重定向、`register_oot`
  子类、patch 文件）：保留 ours——上游增量由 host 包吸收，逐行合并反破坏重定向结构；
- 与上游结构性不同的 mars-only 模块：保留 ours（同理）；
- 上游「被干净区调用」的重构（提取的方法、新函数签名）：采用 theirs——否则调用点悬空；
  新旧调用点混合时用混合签名（可选参数 + 平台门控）；
- OURS-EMPTY hunk（mars 有意删除的区域）一律保留 ours。
验证门禁：全树 compileall + **import-parity 零回归**（分支树与合并树跑同一 import 闭包核查，
差异必须为空）+ 禁串扫描。main 分支形态 = 孤儿单提交（`vllm master`）+ 后续增量提交。

**性能矩阵 v2 口径**（用户确立，对齐 test-non.py 基准脚本）：
- `num_prompts = 并发数`（非 4×并发）：低并发 cell 从分钟级降到秒级，全矩阵时长约减半；
- 单模型（model × TP）直接跑完：serve 一次 → 全部 IO × 并发 cell → 停止；块排序 = 缺口/失败块优先；
- VLM 双组：文本组（`/v1/completions`）+ 多模态组（`/v1/chat/completions` + `random-mm` 224×224 bucket）；
- GPU 卫生：serve 前空闲检查（busy 排队、禁抢卡）、进程组 kill 清理（已知坑 17）、
  每 cell JSON + marker 可续跑；
- 模型级配置坑：hybrid Mamba 模型单卡受 Mamba cache block 预算约束（`max_num_seqs` 须 ≤ block 数，
  否则 CUDA graph 捕获失败；27B 级单卡 ~30 blocks → `--max-num-seqs 24`）；小模型 TP2 的 KV 池
  填满 90% 预算后预热 `logits.sort` 临时 ~2GiB 确定性 OOM → 降 `--gpu-memory-utilization 0.80` +
  `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`（吞吐结论不受影响：工作集远小于池容量）。

## 待验证 / 已知缺口

- [ ] main 线真机 e2e：main 分支同步官方 main 基线后，main 线 venv 构建 + 生成 e2e 未跑（验证条件：main 线 host wheel + vllm_mars wheel 同代安装；涉及版本：main）
- [ ] MXFP4 MoE mars TRITON 路由 main 线重适配：main 线采用上游后端集，测试 MXFP4 MoE 模型前需重适配（验证条件：真卡 MXFP4 checkpoint；涉及版本：main）
- [x] Qwen4-35B-A3B 0.36 性能：结论——完整 serve 打通（三缺陷修复链：算子注册 坑15 / 权重加载 坑16 / `capped_max_pixels` 初始化 坑18 / QSA 分发现路 坑19），MTP 接受长度 ~2.6，矩阵 60/60 cell（文本 + 224×224 多模态双组），v0.36.0 已发布（台账 mars/PERF.md）
- [x] Qwen3.5-4B TP2 预热 OOM 结论：0.90 下确定性 OOM（KV 池填满预算后 logits.sort 临时 ~2.1GiB，两次复现）；0.80 + expandable_segments 补充跑 60/60 完整，吞吐结论不受影响（工作集远小于池容量）；已回填 mars/PERF.md §4
- [ ] 已知坑 17（进程组 kill）跨项目晋升候选：vllm-mars 已实证，≥2 项目复现后晋升平台技能（mars-hpcc-offline-build / gpu-specs）

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
