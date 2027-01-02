# Mars HTHPCC 已完成移植框架总表（dsh-space）

> 事实基准：2026-12-18 14:25 盘点 + 16:00 复查（S2 批次与 vllm 0.30 线最新进展已并入）。
> 详细出处以各文档为准：`MARS_ITERATION_PLANS.md`、`VLLM_OMNI_MARS_STATUS.md`、
> `VLLM_MARS_E2E_TEST_REPORT.md`、`TRITON_39_PORTING_PLAN.md`、`S2_BATCH_NOTES.md` 等。

## 1. 总表

图例：✅ 完成（wheel+测试+发布）｜🔄 进行中｜❌ 阻塞/不发布｜— 未确认

| 框架 | 版本 | 移植 | 编译 | 测试 | 发布 |
|---|---|---|---|---|---|
| flash-attention | 2.6.3（main）+2.25.2 分支 | ✅ | ✅ 离线 | ✅ 真卡 test_flash_attn.py；4 子包冒烟 50/50 | ✅ Release v2.6.3 重建：5 附件（主包 + fused_dense_lib/xentropy_cuda_lib/dropout_layer_norm/rotary_emb） |
| apex | 0.1 | ✅ a0e7f2e | ✅ 12 扩展 | ✅ 真卡 6/6 | ✅ wheel（fa-release）；缺 group_norm/fast_layer_norm（等 htcc） |
| torchvision | 0.25.0 | ✅ 1a4de39 | ✅ 三扩展 | ✅ 真卡 10/10 | ✅ wheel（fa-release） |
| torchaudio | 2.4.1 | ✅ 5d482f1 | ✅ 8 库 | ✅ 真卡 6/6（CUCTC 一致） | ✅ wheel（fa-release）；libsox 分发策略待定 |
| triton | 3.6 + 3.9 双线 | ✅ | ✅ | ✅ 3.6 真卡 PASS；3.9 五 kernel PASS（matmul fp16 rel 5.3e-07） | ✅ main=3.9.0+mars3.10.2.6（eb78270）、分支 3.6 |
| hcoplib | 0.4.17 | ✅ main=d534fe3 | ✅ wheel 383MB | ✅ 真卡单测 13/14 文件 PASS（103 断言） | ✅ Release v0.4.17（12-18 核实） |
| vllm_mars | 0.35.0 | ✅ | ✅ 27.5MB wheel+3 原生扩展 | ✅ e2e + Qwen4-35B 真实权重 106GB TP=2 + MTP 投机解码全 PASS | ✅ Release v0.35.0；镜像 rc1839 推送未完成（见 §3.7） |
| vllm_mars | 0.32.0 | ✅ 重适配 60e9ec6（1586 文件） | 需 torch2.10 匹配环境建 wheel | 未跑 | ✅ Release v0.32.0（prerelease 源码版） |
| vllm_mars | 0.30.0 | ✅ 树含 5 处转换修复 | ✅ 真机构建 | ✅ 0.30 全栈探针 12/12、CLI rc=0、生成循环 e2e OK | ✅ 分支重推完成 v0.30.0-dev=3af142a；wheel +g3af142a（fa-release 12-18） |
| vllm_omni_mars | 0.30.0+gabb79a | ✅ abb79a7 已推送 | ✅ 纯 Python wheel | ✅ 0.30 venv 探针 12/12、生成循环 e2e 通过 | omni-release/ |
| vllm_omni_mars | 0.32.0+g128ac50 | ✅（新 commit 替换 1c80511） | ✅ wheel | ⛔ 探针被 host 版本错配阻断（需配套时代 host） | omni-release/ |
| vllm_omni_mars | 0.34.0 / 0.35.0 | ✅ 已发布（12-19 核实远端 tag v0.34.0 / v0.35.0 + 分支 v0.34.0-dev / v0.35.0-dev；与 vllm-mars 同 release train） | — | — | tag 已打 |
| sglang | 0.5.14 | ✅ 6f90b60（分支 0.5.14+main） | ✅ 纯 Python wheel | ✅ /generate 与 /v1/chat/completions 连贯稳定；triton 广度 16/16 maxdiff=0 | ✅ mzyuan-metax/sglang-mars tag v0.5.14（无 Release 对象，wheel 未挂附件） |
| tilelang | 0.1.13 | ✅ f80f81a | ✅ USE_HPCC=1 源码构建 | ✅ 支撑 tileops 全套 | ✅ mzyuan-metax/tilelang-mars main+tag v0.1.13 |
| tileops | 0.1.0 | ✅ 37451ea | ✅ | ✅ 真卡 271 passed/1 xfailed/1 xpassed | ✅ main+tag v0.1.0 |
| tvm | 0.27 + 0.18 两线 | ✅ 0.27 main=7e9d143；0.18 分支 701bb1e | ✅ scikit-build-core | 0.27：126 passed/8 failed（fp16 MMA tensorize 已知限制）；0.18：4/4 PASS | ✅ 两 tag + release |
| causal-conv1d | 1.7.0 | ✅ cu-bridge 构建 | ✅ | ✅ 真卡 9404 passed/81 failed（全部 varlen dweight ~2e-3 已知限制；fwd/dx/dbias <1e-6） | ✅ Release v1.7.0（无 wheel 附件） |
| fast-hadamard-transform | 1.1.0 | ✅ | ✅ | ✅ 真卡 51 passed，无已知限制 | ✅ Release v1.1.0（无 wheel 附件） |
| block-sparse-attn | 0.0.2 | ✅ 深度移植（htcore 64-lane/16x16x16 MMA 执行模型重写，非改名） | ✅ wheel 54MB（.bsa-cmp/dist） | FWD 432 用例（ledger 截断，完整结果未确认） | ✅ Release v0.0.2 + wheel 附件 |
| flash-attn-3-mars（FA3） | 3.0.0 | ❌ CUDA 内核轨定论不迁移（ISA 级不兼容，FA3_GAP_ANALYSIS.md）；✅ **Python API 层源码移植**（flash_attn_3 包 + API 契约层） | ✅ wheel | 厂商 wheel e2e 全 PASS（API 6 函数；fp8 需 htcore1600）= 行为 oracle | ✅ 已发布（flash-attn-3-mars tag v3.0.0，12-19 核实） |
| flash-mla-mars | 1.0.1 | ✅ 孤儿提交 76fdfc7（setup.py 含 hpcc） | ✅ | ✅ | ✅ 已发布（flash-mla-mars tag v1.0.1，12-19 核实） |
| flash-moba-mars | 2.0.0 | ✅ 移植完成（厂商 wheel 参照） | ✅ | ✅ | ✅ 已发布（flash-moba-mars tag v2.0.0，12-19 核实） |
| flash-prefill | 1.0.0 | ✅（纯 Python+hcTriton，6 项适配） | ✅ py3-none-any wheel 11.9KB | ✅ 真卡全绿（fp16/bf16/GQA/varlen） | ✅ flash-prefill-mars v1.0.0 + release + wheel 附件（12-18） |
| mamba-ssm-mars | 2.2.4 | ✅ 移植完成（厂商 wheel 参照） | ✅ | ✅ | ✅ 已发布（mamba-ssm-mars tag v2.2.4，12-19 核实） |
| flash-kda-mars | 0.0.1 | CUDA 内核轨死路定论（htcc asm 仅 32 位整型寄存器/无 TMA/WGMMA）；✅ **纯 Python 实现轨**（_impl + _vendor/fused_recurrent） | ✅ wheel | ✅ | ✅ 已发布（flash-kda-mars tag v0.0.1，12-19 核实）；厂商轻量原生 wheel（561KB）可 binary_only 备选 |
| tvm-ffi | 0.1.11 | 参考 wheel `apache_tvm_ffi-0.1.11+hpcc`（tvm-deps-wheels）；独立移植树未确认 | — | — | — |
| flash-linear-attention-mars | 0.5.0 | ✅ 移植完成 | ✅ wheel | ✅ | ✅ 已发布（flash-linear-attention-mars tag v0.5.0，12-19 核实） |
| flagtree-mars | 0.5.0 | ✅ 移植完成（FlagOS FlagTree=triton fork 含 mars 后端；driver.c 三重 md5 一致已证实） | ✅ | ✅ | ✅ 已发布（flagtree-mars tag v0.5.0，12-19 核实） |
| llvm-mars | 22.0git | 🔄 源码可得性排查（LLVM + MetaX HPCC 方言厂商 fork；HPCCOps.td 已在 triton-mars 仓） | — | — | 新增源码条目（用户定调重点） |
| qwen-sparse-attn-mars | 1.0.1 | ✅ 移植完成（FlashMLA 适配的稀疏分页 GQA；关联 vLLM-mars qsa_indexer） | ✅ | ✅ | ✅ 已发布（qwen-sparse-attn-mars tag v1.0.1，12-19 核实） |

上游对齐线：`vLLM-metax`（fork）master=f1ff4b68 对齐 vLLM v0.35.0，为 vLLM-mars 的源。
`qwen4-mars-work` 非框架移植：Qwen4 e2e 资产（dummy 4 层 config、真实 config、e2e-model-qwen4moe）。

## 2. 发布产物清单（fa-release/ + omni-release/，2026-12-18 核查）

| wheel | 大小 | 日期 |
|---|---|---|
| flash_attn-2.6.3+torch2.13-cp312 | 801MB | 12-16 |
| apex-0.1+mars3.10.2.6torch2.13-cp312 | 3.1MB | 12-16 |
| torchaudio-2.4.1+mars3.10.2.6torch2.13-cp312 | 1.7MB | 12-16 |
| torchvision-0.25.0+mars3.10.2.6torch2.13-cp312 | 1.9MB | 12-16 |
| hcoplib-0.4.17+gd534fe3.hpcc3.10.2.6.torch2.13-cp312 | 383MB | 12-17 |
| vllm_mars-0.35.0+hpcc3.10.2.6.torch2.13.0-cp312（另 +g4d38627/+g17de166/-qwen4moe 变体） | 27MB | 12-17 |
| vllm_mars-0.30.0+g3af142a.hpcc3.10.2.6.torch2.13.0-cp312 | 17MB | 12-18 |
| vllm_omni-0.30.0 / 0.32.0-py3（官方 wheel 构建） | 6.4/9.7MB | 12-18 |
| vllm_omni_mars-0.30.0+gabb79a / 0.32.0+g128ac50（纯 Python；0.32 新 commit 替换 g1c80511） | 63/61KB | 12-18 |
| fa-subs 4 子包：fused_dense_lib-2.6.3 / xentropy_cuda_lib-0.1 / dropout_layer_norm-0.1（137.5MB，57 kernel）/ rotary_emb-0.1 | 117KB~137.5MB | 12-18 |
| flash_prefill-1.0.0+mars3.10.2.6-py3-none-any | 11.9KB | 12-18 |

旧版 vllm_mars-0.30.0+g01d2695 已移 `backups/superseded-wheels/`。
厂商参考轮：`hpcc-pytorch2.13-pkg/extracted/3.10.2.6/wheel/` 31 个（torch/flash_attn_3/flash_mla/
flash_moba/flash_prefill/flash_kda/mamba_ssm/causal_conv1d/block_sparse_attn/flashinfer/hctlassEx/
hpcc_tile/sageattention/xformers 等）——源码重编的对照基准，仅作参考。

## 3. vLLM / omni 线要点（下轮迭代直接相关）

1. **0.35.0 是最完整线**：Release + wheel + 真机 e2e/真实权重/MTP 全 PASS + Docker 镜像。
2. **0.30.0 线（omni 配套）——已收尾（12-18）**：v0.30.0-dev 分支重推完成=3af142a
   （红线 Metax/maca 清零，替换旧 01d2695）；真机构建含 **5 处转换修复**
   （`-maxmregcount`→`-maxrregcount`、184 处 `__builtin_mxc_*`→`__builtin_htc_*`、
   `libmcruntime`→`libhcruntime`、`VLLM_METAX_*`→`VLLM_MARS_*` 49 处、`macamem`→`hcmem`）；
   0.30 全栈探针 12/12 全绿，**生成循环 dummy e2e 通过（OMNI030_E2E_OK）**；
   vLLM-omni-mars 0.30 线 abb79a7 已推送。剩余：GitHub Release、0.32 是否同修、镜像重建。
   **新版本线**：vllm-omni-mars 0.34.0 / 0.35.0 已发布（tag 已打）；vLLM-mars v0.34.0-dev 分支已建；pytorch-mars 2.15.0
   三方合并进行中（adapted-2.15-work + .compare-2.15）。
3. **host 时代匹配是硬约束**：0.32 omni 栈骑 0.35 host 失败（`VllmConfig.use_v2_model_runner`
   不存在，vllm-core API 漂移，非转换缺陷）——omni 必须配时代一致的 host 独立 venv。
4. **joy_image 回移植**：0.30 线必须保留（0.32 才进上游 PR #4112）；thinker capture patch 0.30 必需。
5. **模型覆盖（v0.32.0，82 模型族）**：已覆盖 5（qwen3_omni/qwen3_tts/wan2_2/minimax_h3/joy_image）、
   部分 59、未覆盖 18；0.30 比 0.32 少 11 族。
6. **e2e 报告更正**：「MetaX 产物不兼容」结论错误——tokenizer 词表损坏实为本侧 `mcr→hcr`
   blind 规则所致（hamcrest→hahcrest 类），已还原修复。教训：blind 规则必须边界感知。
7. 镜像：`vllm-mars:0.35.0-hpcc.ai3.10.2.6-torch2.13-py312-ubuntu24.04-amd64`（-rc1839）
   **推送未完成**——12-18 核实 registry 无此 manifest（crane 止于 blob 上传）；本地 docker 无该镜像、
   离线 tar.xz（11.26GB）未在工作区找到 → 重推需先重建镜像或找回 tar。

## 3.5 厂商预编 wheel 库与方向重定调（12-18）

- 厂商库 `/home/test/pkgs/3.10.2.6/wheel/` 31 件，全部 `+mars3.10.2.6torch2.13cp312`，
  与自建栈 ABI 完美匹配；S2/S4/S5 全系在列，另含清单外新包 ×2：flagtree-0.5.0、qwen_sparse_attn-1.0.1。
- **用户重定调（15:44）**：wheel = 源码移植的目标参照，非直接使用；新增源码条目
  **flagtree-mars、llvm-mars** 是重点；FA3 转「以厂商 wheel 为蓝图的源码移植轨」。
- mars_llvm tarball（865MB）= LLVM 22.0.0git + MetaX HPCC 方言/HTCore 内建厂商 fork
  （19 条 hpcc 添加物，含 IntrinsicsHTCore.h/.td 源文件；soname 22.0git 与机上已解包一致）。

## 4. 基础设施

- **cu-bridge-src / fa-cudir**：nvcc/gnu→cucc→htcc 编译桥（离线真卡编译底座）。
- **pylibs**：离线 Python 依赖（paramiko 等，SSH 真机运维用）。
- **MARS_DEPS_INVENTORY.md**：两张镜像（vLLM-mars 0.32 / sglang 0.5.14）41 个 +mars/+hpcc 包盘点
  （A 工作区已覆盖 12 / B 公开 fork 可迁 6 / C 上游重建 18 / D 闭源 5 / E 待实测 4）。
- **MARS_SOURCE_REBUILD_LIST.md**：41 包源码重编清单，构建波次 S0 底座→S6 镜像。
- **hcoplib-work**：hcoplib 0.4.17 线源码（vLLM/SGLang/LMDeploy 推理算子库，abi3）。

## 5. 待办清单（2026-12-18 状态）

**已完成（本会话）：**
- ~~发布确认补账~~：13 个仓库 Release 已核实（见 §1 表与 §3.7）；
- flash-kda 决策留档：结构性不兼容定论已记录（§1 表）。

**实施类待办（记录移交，非经验性会话执行；12-18 16:00 更新）：**
1. **S2 批次**：fa-subs ✅ 已发布（v2.6.3 Release 重建为 5 附件）、flash-prefill ✅ 已发布（v1.0.0）；
   mamba-ssm 2.2.4、flash-moba 2.0.0 进行中（厂商 wheel 参照情报已送达）。
2. **新版本线**：pytorch-mars 2.15.0 ✅ 已发布（12-18）；vllm-omni-mars 0.34.0 / 0.35.0 ✅ 已发布（tag 已打，12-19 核实）。
3. **新方向（用户定调）**：flagtree-mars（侦察中）、llvm-mars（源码可得性排查）、
   fa3-port（源码移植轨，厂商 wheel 为蓝图）、qwen_sparse_attn（排队立项评估）。
4. **vllm 0.30 线**：已收尾（分支重推 3af142a + 生成循环 e2e 通过）；
   剩余 = GitHub Release、0.32 是否同修、镜像重建重推（本地无镜像、离线 tar 缺失）。
5. **发布遗留缺口**：~~sglang 补 Release 对象~~ ✅ 12-22 核实已在位（v0.5.14 Release
   附件 sha256 与本地 wheel 逐字节一致）；causal-conv1d/fast-hadamard 补 wheel 附件（待核）。
6. **镜像依赖重建**：按 MARS_SOURCE_REBUILD_LIST 波次推进（41 包，18 个需上游重建）。
7. **pytorch-mars**：~~P2 清理提交待推送~~ ✅ 12-22 已进远端（`c03c838a` cherry-pick
   至孤儿分支 tip，fast-forward；详见 iteration-status.md §4.5）；**2.15 版本线已启动**。
## 6. 12-21 新发布批次（8 仓 + 登记修正）

> 盘点来源：org 仓库/tag/Release 实况核查（2026-12-21）；维护技能已建（见 skills/）。

| 仓库 | 版本（tag） | 形态要点 | 维护技能 |
|---|---|---|---|
| bitsandbytes-mars | v0.45.2 | 上游源码直移+构建适配；纯 ctypes 共享库不链 torch；INT8 GEMM 经 cublasLt→hcBLASLt 适配头落 IMMA | mars-hpcc-bitsandbytes |
| ollama-mars | v0.40.23+hpcc3.10.2.6 | 零源码补丁纯集成：Go 层经 llama-server 子进程驱动；GPU 引擎=llama.cpp-mars 产物；GGML backend probe dlopen 发现 | mars-hpcc-ollama |
| onnxruntime-mars | v1.12.0 | CUDA EP 经 cu-bridge + HPCC 契约面（HPCCExecutionProvider/OrtHPCCProviderOptions）；EP 实现复用零改动 | mars-hpcc-onnxruntime |
| triton-inference-server-mars | v2.77.0 | 零上游源码改动（适配全在 mars/ 构建编排层）；离线依赖镜像 insteadOf；CPU 服务端+minimal 后端 e2e；与 OpenAI Triton 不同物 | mars-hpcc-triton-server |
| tvm-ffi-mars | v0.1.11 | 一等 hpcc 设备类型（kDLHPCC）；注入式适配（CMake hook 注入 dlpack 子模块）；abi3 wheel；与 tilelang ABI 配对 | mars-hpcc-tvm-ffi |
| llvm-mars | v24.0.0-b010a18d（源码线）/ v24.0.0-b010a18d（编译依赖线）/ v3.10.2.6（二进制包线） | layer+patch+recipe 重建；GPUToHPCC 契约重建三支柱法（符号取证/oracle 校准/上游同构范式）；跨代纪律 22-git≠24-git | mars-hpcc-llvm |
| sageattention-mars | v2.0.1 | hcTriton 量化器 + hctlass cute 原生重写；INT8 走 FP16-MMA+FP32 累加精确整数收缩（零新硬件依赖） | mars-hpcc-sageattention |
| spargeattn-mars | v2.0.1 | hcTriton 融合量化器（厂商代码逐行保留）+ 原生重写内核；top-cdf 块选择管线；厂商 .so 仅 Arch1000 | mars-hpcc-spargeattention |

**登记修正（12-21）**：
- bitsandbytes-mars 仓库描述曾含 GPU 型号（违反 §4.2 新模板）→ 已修正为
  `bitsandbytes on Mars HTHPCC Platform` 并回读核验通过；
- llvm-mars 从 Features「计划中」升级为 Release（三版本线）；
- cuda-samples-mars / mars-samples 仓库已建但无 tag（示例整理中，暂留 Features）。

** Projects 跟踪**：8 仓看板与三个跟踪 issue 按 §11.5 ensure+seed 初始化（见各仓 Projects）。

## 7. 12-22 盘点批次（3 新仓 + cuda-samples 升级 + 新版本线）

> 盘点来源：每日盘点 SOP（org 仓库/tag/Release 实况核查，2026-12-22）；维护技能已建（见 skills/）。

| 仓库 | 版本（tag） | 形态要点 | 维护技能 |
|---|---|---|---|
| cv-cuda-mars | v0.7.0-beta | 上游 CUDA 源码直移 + cu-bridge 编译链适配（纯 CUDA 工程 cmake 构建首个案例）；htcc_coord_compat.h 坐标分量兼容头；全局 PIC + LTO 关；链接 --no-as-needed -lruntime_cu -lhccompiler -lhpcc_mathlib_host；warp 32-lane 子组语义实证保持（上游 warp 代码免重写）；厂商 Python 套件 469/472 对拍 | mars-hpcc-cv-cuda |
| deepjit-mars | v0.1.0 – v0.1.9 | header-only C++20 JIT 后端 + BF16 GEMM 生产路径（单 shared 缓冲 + 寄存器双缓冲，4096³ 115.2 TFLOPS）+ 注意力实验 kernel；kernel 名契约 extern "C"（tag==函数名）；async copy stride 缺陷实证（仅 PAD=0 正确）；PAD 偶数约束 | mars-hpcc-deepjit |
| transformer-engine-mars | v2.22 | Python API 契约层（评估+定界交付：C++ 核心 ~105K LOC 依赖链死路）；Linear/LayerNorm/RMSNorm torch 原语数值等价；FP8 家族诚实硬件门控（CC=(8,0) 天然判不可用，与上游门控契约一致）；torch._scaled_mm 软件 FP8 路径实证；真卡 24/24 | mars-hpcc-transformer-engine |
| cuda-samples-mars | 11.6 / 12.8 / 13.2 / main（× 原样/适配两态，8 tag / 8 Release） | 逐 case 编译与真机运行覆盖测试，覆盖率报告入各分支 README；适配五原则（warp 64-lane/头文件守卫顺序/SDK 声明缺口/内联 PTX 替换/链接标志）；harness 四阶段测试工具 | mars-hpcc-cuda-samples |

**新版本线（存量仓）**：
- deep-ep-mars v1.1.0（第 2 个 tag/Release）；
- deep-gemm-mars v0.5.1；
- （sglang-mars v1.0.0 已在 12-21 批次登记，本次核实 tag/Release 在位）。

**登记修正（12-22）**：
- cuda-samples-mars 从 Features「无 tag，示例整理中」升级为 Release 登记（8 tag / 8 Release 就位，
  README 新增「样例与验证」层）；
- skills/README 清单同步 65 个（补 12-21 批次漏登的 8 个技能）；
- 全部 49 个 -mars 仓描述合规扫描零违规；49 仓看板全覆盖（org 共 54 看板）。

## 8. 12-23 盘点批次（5 新仓 + flash-attn-3 HCFLASH 代际）

> 盘点来源：每日盘点 SOP（org 仓库/tag/Release 实况核查，2026-12-23）；维护技能已建（见 skills/）。

| 仓库 | 版本（tag） | 形态要点 | 维护技能 |
|---|---|---|---|
| DiffSynth-Studio-mars | v2.2.5 | 零源码修改（上游设备中立纯 PyTorch）；依赖栈对齐 + 真卡验证（SD1.5 175ms/step、Wan2.1 t2v 1.5s/step）；mars_dist_groups 插件解锁多卡 CFG 1.55x/SP 1.43x；13/13 一键复跑 | mars-hpcc-diffsynth |
| cupy-mars | v14.3.0 / v12.0.0 | use_cuda_python=False + cu-bridge 符号改名 + SoftLink hpcc 分支 + SDK cub/thrust 移植头；26 文件最小侵入补丁；numpy 对拍 21/21、JIT 9/9；12.0 线=厂商对齐线（差距分析已交付） | mars-hpcc-cupy |
| faiss-mars | v1.16.1 | CPU 路线零源码语义改动（dd 块 -mavx512fp16 探测剥离）；OpenBLAS 捆绑自足 wheel；官方 oracle labels 100% 全等 + 距离逐位一致；API 覆盖 100%（751/751） | mars-hpcc-faiss |
| flash-attn-4-mars | v0.1.0 / v0.2.0 | FA4 公共 API 独立 kernel（内置 codegen CuTeDSL 风格 → htcc + hctlass/cute 16×16×16 MMA）；不路由 FA2；真卡 47/47 PASS；21.16 TFLOPS（FA2 级上限） | mars-hpcc-flash-attn-4 |
| rmm-mars | v26.12.00 | 上游源码直移零删改 + CCCL 3.6 声明级 shim + cuda.bindings 平台替身层（随 wheel）；-DCUDA_VERSION=12020 三重作用；cu 驱动外观库 libcuda.so.1；上游 pytest 123/0、双轨 23/23 | mars-hpcc-rmm |

**新版本线（存量仓）**：
- flash-attn-3-mars：v3.0.0-hcflash + v3.1.0 —— 原生 HCFLASH 内核代际（v3.0.0 API 适配层
  forward-only 契约镜像 → hcflash 代 ctypes 调原生 HCFLASH 内核，forward+backward、
  dense/varlen/kvcache；v3.1.0 加纯 torch attention combine）；维护技能版本线代际条目已同步；

**登记修正（12-23）**：
- DiffSynth-Studio-mars 从 Features「仓库未建」升级为 Release 登记（v2.2.5，12-22 16:00 前
  发布树就绪、12-23 仓库建成发布）；Features 表清空；
- README 新增 5 仓登记：DiffSynth（主框架层）、cupy/faiss/flash-attn-4（算子与内核库层）、
  rmm（GPU 管理与监控层）；skills/README 清单同步 70 个；
- Gitee 镜像核查（§9 双仓库发布约定）：54 个 -mars 仓 Gitee 镜像全覆盖零缺失（另 7 个
  非 -mars 仓在镜像内；未镜像的 20 仓为厂商侧 *-metax 与 cuda-samples-hpcc/mars-samples）。

## 9. 12-24 盘点批次（9 新仓：RAPIDS 族/生信/GNN/语音/推理）

> 盘点来源：每日盘点 SOP（org 仓库/tag/Release 实况核查，2026-12-24）；维护技能已建（见 skills/）。

| 仓库 | 版本（tag） | 形态要点 | 维护技能 |
|---|---|---|---|
| ctranslate2-mars | v4.9.4 | CUDA/C++ 源码直移 + cu-bridge（cv-cuda 同路线）；thrust::hc 后端 + __device__-only functor __host__ 修复；cuDNN conv1d 经 bridge hcDNN；AWQ portable dequant 路由；Qwen3-0.6B 真实 LLM 端到端；FA2 四后端评估定界 | mars-hpcc-ctranslate2 |
| whisperx-mars | v3.8.6 | 零源码功能改动（纯 Python 依赖栈对齐 + pin 放宽）；运行环境三件修复（inductor hpcc 补丁/libhtomp/ffmpeg xcb）；transcribe GPU ≈3.9×、alignment ≈70× | mars-hpcc-whisperx |
| cugraph-mars | v26.12.00 | 六算法 GO 子集 + pylibcugraph 契约绑定；自定义构建 harness（非上游 CMake）；hcThrust tuple 代际墙 87/191 TU 定界；RTLD_LAZY 预载兼容 259 raw 未定义符号；双通道 21 PASS vs networkx | mars-hpcc-cugraph |
| cuml-mars | v26.12.00 | 单卡 cuvs-free estimator 子集；P0-P3 守护化 + C1/C3 墙补丁 + iota-diff；htcc int128×counting_iterator 墙与基类尾部不填充墙（W-C6）；双轨 55/55 vs sklearn/scipy | mars-hpcc-cuml |
| raft-mars | v26.12.00 | 17 项可审计手术 S1-S17 + staged CCCL 3.6 墙补丁 15 族；自包含 Random123 Philox；pytest 53/0、API surface 100%；svds TN 诚实定界（hcsparseSpMM TN status=10） | mars-hpcc-raft |
| pyg-mars | v2.8.1 | 零源码语义改动（版本串对齐 2 文件 2 行）；纯 Python 无 CUDA 扩展；HPCC_PATH 门控坑；GNN 算子 12/12 + pytest 子集 179/1 + API 面 84.9% | mars-hpcc-pyg |
| gasal2-mars | v-main-hpcc3.10.2.6 | thread-per-task 零 warp 敏感构造；源码适配仅 3 文件；上游 4 缺陷受控实证不修（移植保真）；MAX_QUERY_LEN≤768 边界；score 对拍全模式 100/100 | mars-hpcc-gasal2 |
| ngia-mars | v-main-hpcc3.10.2.6 | CUDA 原生直移 + 8 项平台适配（私有内存 4KB/线程 line 栈→全局 scratch 等）；作者样例字节对拍；__reduce_add_sync 32-lane 分组语义实证 | mars-hpcc-ngia |
| autodock-gpu-mars | v-main-hpcc3.10.2.6 | 设备端仅 5 文件 ~15 行；host 零改动（89 cuda* 经 bridge 映射）；warp 逻辑不变（32-lane 分组归约探针实证）；oracle 1stp 全局最小 0.02 kcal/mol 内；REPRO 确定性矩阵 | mars-hpcc-autodock-gpu |

**登记修正（12-24）**：
- README Release 表新增「科学计算与生信」层（gasal2/ngia/autodock）；
- skills/README 清单同步 80 个；CHANGELOG 流水登记（类别① 批次条目）。

## 10. 12-25/26 盘点批次（cudf-mars 登记 + cuda-samples 12.9 线）

> 盘点来源：每日盘点 SOP（org 仓库/tag/Release 实况核查，2026-12-25/26）；维护技能已建（见 skills/）。

| 仓库 | 版本（tag） | 形态要点 | 维护技能 |
|---|---|---|---|
| cudf-mars | v26.12.00 | RAPIDS cuDF GPU DataFrame 库直移 + CMake 编排层适配 + vanilla CCCL 3.6 墙手术（18+ 墙）；libcudf 570/570 对象 + pylibcudf 134 Cython 扩展 + 双 wheel；pandas 对拍 22 PASS / 0 FAIL / 0 CRASH（W6→W9 迭代收官，htcc int128 墙/P87 ballot/P88a/P88b/P89b/W9 facade 全符号面重导出精确根因化） | mars-hpcc-cudf |

**登记修正（12-25/26）**：
- cuda-samples-mars 新增 12.9 版本线（10 分支 = 5 版本 × 两态；README Release 表与技能
  描述同步，并行会话 12-25 迭代）；
- skills/README 清单同步 81 个；update-org-profile.py REPO_CATEGORY/INTRO 登记 cudf-mars
  （Scientific Computing）；CHANGELOG 流水登记。
- 并行会话 12-25 批次（本盘点前已入库）：多技能功能测试闭环反哺（cupy/cv-cuda/deep-ep/
  faiss/onnxruntime/torchaudio/torchcodec/torchvision/flagtree/sageattention/spargeattention/
  spconv/xformers/flash-moba/flash-linear-attention 等）+ mars-hpcc-sdk-patches 新技能与
  仓库（SDK 边界修复补丁库，tag v0.2.0）+ llvm/triton-server/tvm/hcoplib 性能波次收官。
- **sdk-patches 入册（用户定调 12-26）**：mars-hpcc-sdk-patches 纳入 profile §3 清单
  （EXTRA_REPOS，分类 Compilers, Runtimes & Memory）与 README Release 表（编译器与
  Kernel DSL 层，版本 0.2.0）；§3 清单 66 仓（64 -mars + hcoplib + sdk-patches）。

## 11. 12-26 晚间批次（faiss GPU 路线 + hcoplib/sdk-patches 新版本线）

> 盘点来源：每日盘点 SOP（2026-12-26 20:00）；并行会话 12-26 日间迭代（faiss GPU 源码
> 自建路线、sglang 1.0.1 移植与性能矩阵、tvm wmma codegen 修复、LoopForge v2 入册）。

| 仓库 | 版本（tag） | 形态要点 | 维护技能 |
|---|---|---|---|
| faiss-mars | v1.16.1 / v1.16.1-gpu / v1.10.0 | **GPU 源码自建路线新增**：warp-64 + cooperative_groups 自建（GpuIndexFlatL2/IVFFlat 真机对拍 PASS），与 CPU 路线（零语义改动 + oracle 对拍）双轨；v1.16.1-gpu / v1.10.0 双 Release | mars-hpcc-faiss |
| hcoplib | 0.4.18 | 新 tag（0.4.17 → 0.4.18 版本线推进） | mars-hpcc-hcoplib |
| mars-hpcc-sdk-patches | v0.3.0 | 独立版本线推进（v0.2.0 → v0.3.0，增量发布模型） | mars-hpcc-sdk-patches |

**登记修正（12-26 晚）**：
- README Release 表：faiss 行更新为双路线 + 三版本；hcoplib 0.4.18；sdk-patches 0.3.0；
  目录结构补 loopforge/ 行；skills/README faiss 行同步双路线表述；
- sglang 1.0.1 版本线在移植中（无 tag，README 只记已发布版本，待 tag 后登记）；
- LoopForge LOOP 流程套件 v2 入册（loopforge/，GitHub 规范流 + gpu-run 排队 + 14 技能
  绑定 6 角色，设计文档与幂等重建脚本随库）。

## 12. 12-27 盘点批次（deepinfer-mars 新仓入册）

> 盘点来源：每日盘点 SOP（2026-12-27 20:00）；并行会话 12-27 日间迭代
> （deepinfer-mars Phase 1 kernel 提取 + wheel 打包、sglang 波次 1 性能优化、
> cuda-samples 12.1 双 tag/Release 收尾、LoopForge 整体卸载）。

| 仓库 | 版本（tag） | 形态要点 | 维护技能 |
|---|---|---|---|
| deepinfer-mars | main（cdd32f0，无 tag） | **新仓**：DeepInfer TileLang kernel 集（34 模块/53 jit entry 真机编译全过）+ DeepSelect TopK（8/8 与 torch.topk 完全一致，v2 hybrid 全形状 1.04–1.27x）；Phase 1 kernel 提取（engine 不移植）；纯 Python wheel 打包完成（py3-none-any）待发 | mars-hpcc-deepinfer（本批次新建） |

**登记修正（12-27 晚）**：
- deepinfer-mars 入册：维护技能 `mars-hpcc-deepinfer` 新建（资产库 + ~/.dsh/skills 双写，
  脱敏门禁过）；update-org-profile.py REPO_CATEGORY/INTRO 登记（Operator & Kernel
  Libraries）→ §3 清单 67 仓（65 -mars + hcoplib + sdk-patches）；README Release 表
  算子与内核库层新增行；skills/README 计数 81。
- LoopForge 整体卸载（用户定调 12-27）：§10 所记 LOOP 套件 v2 入册随之失效
  （平台/Runner/工作区/本库 loopforge/ 目录已清理，见 AGENTS.md §10 更新记录）。
- sglang-mars 1.0.1 版本线在移植/优化中（分支已推、波次 1 性能优化闭环，**尚无
  tag/Release**——远端 tags 实况 v0.5.14/v0.5.21/v0.5.23/v1.0.0）；tag 后登记
  README Release 表 sglang 行。

## 13. 12-29 盘点批次（llama.cpp-mars v1.2.0 发布登记 + README 缺口修正）

> 盘点来源：每日盘点 SOP（2026-12-29）；12-28 定时盘点因端点窗故障未执行
> （dispatch_failed），本批补登记。全量 tags/releases 实况扫描：66 个 -mars 系仓
> （含 hcoplib）中 65 仓有 tag 且 tag↔Release 全量一一对应，唯一缺口 = deepinfer-mars。

| 仓库 | 版本（tag） | 形态要点 | 维护技能 |
|---|---|---|---|
| llama.cpp-mars | v1.2.0-hpcc3.10.2.6（12-28 发布） | 版本线归一后发布：v1.2.0.1 归一进 v1.2.0 线（旧 + 式 tag 与其 Release 已删、v1.2.0.1 分支保留）；Release 附 tarball + .run（- 式命名） | mars-hpcc-llamacpp |

**登记修正（12-29）**：
- README Release 表缺口修正 4 处（与远端 tags 全量比对发现）：vLLM-mars 补
  0.34.0/0.36.0、pytorch-mars 补 2.13.1/2.14.0、flash-attention-mars 补 2.8.3、
  cuda-samples-mars 补 12.1（12 分支 = 6 版本 × 两态）。
- deepinfer-mars 仍无 tag（wheel 打包完成待发；version-status issue 仍为 seed 
  模板，待维护线填写）——唯一发布缺口，非异常（Phase 1 迭代中）。
- sglang-mars 1.0.1 仍无 tag（分支已推、波次优化闭环）；tags 实况
  v0.5.14/v0.5.21/v0.5.23/v1.0.0 不变。
- **阻塞项**：Projects GraphQL token 缺 `project`/`read:project` scope（现仅
  gist/repo/workflow）→ 看板读写（ensure/seed/回写）受阻，本批 Projects 回写
  挂起，待 Boss/用户补 scope 后补做。
- org-profile 自动同步：§3 Repositories 67 仓；GitHub `.github/profile` @ 8b852f5、
  Gitee `.github` @ 3c81f2a（审计门禁通过，llama.cpp-mars 版本口径刷新）。

## 14. 01-01 盘点批次（近 3 日 12 个新 Release 登记 + README 缺口修正）

> 盘点来源：每日盘点 SOP（2027-01-01）。全量实况扫描：GitHub org 94 仓（在 scope
> 72 仓）；-mars 系 65 仓 tag↔Release 一一对应（唯一额外 tag = vLLM-mars archive
> 标记）；描述合规扫描零违规；Projects 看板 72/72 在位（gh OAuth token 读路径，
> PAT project scope 仍缺——Orca item 87）。

| 仓库 | 版本（tag） | 形态要点 | 维护技能 |
|---|---|---|---|
| sglang-mars | 0.5.23.1 / 1.0.0.1（12-29 发布） | 版本线补丁 Release（0.5.23 / 1.0.0 线） | mars-hpcc-sglang |
| deep-gemm-mars | 0.5.2（01-01 发布） | 版本线 0.5.x 延续（0.5.0→0.5.2） | mars-hpcc-deep-gemm |
| deepinfer-mars | 0.1.0（01-01 发布） | **发布缺口解除**：Phase 1 kernel 提取首个 tag+Release（纯 Python wheel） | mars-hpcc-deepinfer |
| flash-kda-mars | 0.0.2（01-01 发布） | 版本线 0.0.x 延续 | mars-hpcc-flash-kda |
| mars-hpcc-sdk-patches | 0.4.0（01-01 发布） | 独立版本线 0.x 延续（0.2.0→0.4.0） | mars-hpcc-sdk-patches |
| pynvml-mars | 13.620.70.1（01-01 发布） | 上游版本补丁 Release | mars-hpcc-pynvml |
| spconv-mars | 2.1.1（01-01 发布） | 版本线 2.1.x 延续 | mars-hpcc-spconv |
| tilelang-mars | 0.1.13.1（01-01 发布） | 版本线 0.1.13 补丁 Release | mars-hpcc-tilelang |
| triton-mars | 3.6.1 / 3.9.1（01-01 发布） | 两条版本线补丁 Release | mars-hpcc-triton |
| tvm-mars | 0.27.1（01-01 发布） | 0.27 线补丁 Release | mars-hpcc-tvm |

**登记修正（01-01）**：
- README Release 表版本列缺口修正 8 处（与远端 tags 全量比对发现）：sglang-mars 补
  0.5.23.1/1.0.0.1、flash-kda-mars 补 0.0.2、spconv-mars 补 2.1.1、deep-gemm-mars 补
  0.5.2、deepinfer-mars main（cdd32f0）→ 0.1.0（tag 已发布）、tilelang-mars 补
  0.1.13.1、mars-hpcc-sdk-patches 补 0.4.0、pynvml-mars 补 13.620.70.1。
- triton-mars（3.6 / 3.9）与 tvm-mars（0.18 / 0.27）行为版本线口径，补丁 Release
  （3.6.1/3.9.1、0.27.1）落在既有版本线内，不改行。
- 待处理项：mars-hctlass-dsl（tag v0.1.0–v0.3.0，FA4 谱系原型仓）无专属维护技能、
  未入 §3 清单（现行 §3 口径 = -mars 系 + hcoplib + sdk-patches，12-26 用户定调）——
  技能新建与入册扩围待老板决定，本批不擅动。
- **附记（01-01 晚，item 117 收口）**：老板决定「新建技能+入册（EXTRA_REPOS 扩围）」
  已执行——`mars-hctlass-dsl` 维护技能新建（取材仓内 AGENTS.md/DESIGN.md/fa4 README/
  mars-reports；资产库 + ~/.dsh/skills 双写）；update-org-profile.py 登记
  （EXTRA_REPOS + REPO_CATEGORY + INTRO，归 Compilers, Runtimes & Memory）→ §3 =
  68 仓（65 -mars + hcoplib + sdk-patches + mars-hctlass-dsl）；README Release 表
  编译器与 Kernel DSL 层新增行（0.1.0 / 0.2.0 / 0.3.0）；skills/README 计数 82。
- org-profile 自动同步：§3 Repositories 67 仓（近 3 日 12 个新 Release 版本线刷新）；
  GitHub `.github/profile` @ 73f2dab、Gitee `.github` @ ec4f655（审计门禁通过，
  回读核验新版本线在位）；CHANGELOG 登记 PR#39 已合并。
