# Mars HTHPCC 已完成移植框架总表（dsh-space）

> 事实基准：2026-12-18 对 `~/dsh-space/` 工作区 + 各状态文档的核查（调查员报告经抽查验证）。
> 详细出处以各文档为准：`MARS_ITERATION_PLANS.md`、`VLLM_OMNI_MARS_STATUS.md`、
> `VLLM_MARS_E2E_TEST_REPORT.md`、`TRITON_39_PORTING_PLAN.md`、`S2_BATCH_NOTES.md` 等。

## 1. 总表

图例：✅ 完成（wheel+测试+发布）｜🔄 进行中｜❌ 阻塞/不发布｜— 未确认

| 框架 | 版本 | 移植 | 编译 | 测试 | 发布 |
|---|---|---|---|---|---|
| flash-attention | 2.6.3（main）+2.25.2 分支 | ✅ | ✅ 离线 | ✅ 真卡 test_flash_attn.py | ✅ Release v2.6.3 + wheel 附件（12-18 核实） |
| apex | 0.1 | ✅ a0e7f2e | ✅ 12 扩展 | ✅ 真卡 6/6 | ✅ wheel（fa-release）；缺 group_norm/fast_layer_norm（等 htcc） |
| torchvision | 0.25.0 | ✅ 1a4de39 | ✅ 三扩展 | ✅ 真卡 10/10 | ✅ wheel（fa-release） |
| torchaudio | 2.4.1 | ✅ 5d482f1 | ✅ 8 库 | ✅ 真卡 6/6（CUCTC 一致） | ✅ wheel（fa-release）；libsox 分发策略待定 |
| triton | 3.6 + 3.9 双线 | ✅ | ✅ | ✅ 3.6 真卡 PASS；3.9 五 kernel PASS（matmul fp16 rel 5.3e-07） | ✅ main=3.9.0+mars3.10.2.6（eb78270）、分支 3.6 |
| hcoplib | 0.4.17 | ✅ main=d534fe3 | ✅ wheel 383MB | ✅ 真卡单测 13/14 文件 PASS（103 断言） | ✅ Release v0.4.17（12-18 核实） |
| vllm_mars | 0.35.0 | ✅ | ✅ 27.5MB wheel+3 原生扩展 | ✅ e2e + Qwen4-35B 真实权重 106GB TP=2 + MTP 投机解码全 PASS | ✅ Release v0.35.0；镜像 rc1839 推送未完成（见 §3.7） |
| vllm_mars | 0.32.0 | ✅ 重适配 60e9ec6（1586 文件） | 需 torch2.10 匹配环境建 wheel | 未跑 | ✅ Release v0.32.0（prerelease 源码版） |
| vllm_mars | 0.30.0 | ✅ 树含 3 处转换修复 | ✅ 真机构建 | ✅ 0.30 全栈探针 12/12、CLI rc=0 | wheel +g3af142a（fa-release 12-18）；分支重推待决策 |
| vllm_omni_mars | 0.30.0+gabb79a | ✅ abb79a7 已推送 | ✅ 纯 Python wheel | ✅ 0.30 venv 探针 12/12 | omni-release/；生成循环 e2e 未做 |
| vllm_omni_mars | 0.32.0+g1c80511 | ✅ main=1c80511 | ✅ wheel | ⛔ 探针被 host 版本错配阻断（需配套时代 host） | omni-release/ |
| sglang | 0.5.14 | ✅ 6f90b60（分支 0.5.14+main） | ✅ 纯 Python wheel | ✅ /generate 与 /v1/chat/completions 连贯稳定；triton 广度 16/16 maxdiff=0 | ✅ mzyuan-metax/sglang-mars tag v0.5.14（无 Release 对象，wheel 未挂附件） |
| tilelang | 0.1.13 | ✅ f80f81a | ✅ USE_HPCC=1 源码构建 | ✅ 支撑 tileops 全套 | ✅ mzyuan-metax/tilelang-mars main+tag v0.1.13 |
| tileops | 0.1.0 | ✅ 37451ea | ✅ | ✅ 真卡 271 passed/1 xfailed/1 xpassed | ✅ main+tag v0.1.0 |
| tvm | 0.27 + 0.18 两线 | ✅ 0.27 main=7e9d143；0.18 分支 701bb1e | ✅ scikit-build-core | 0.27：126 passed/8 failed（fp16 MMA tensorize 已知限制）；0.18：4/4 PASS | ✅ 两 tag + release |
| causal-conv1d | 1.7.0 | ✅ cu-bridge 构建 | ✅ | ✅ 真卡 9404 passed/81 failed（全部 varlen dweight ~2e-3 已知限制；fwd/dx/dbias <1e-6） | ✅ Release v1.7.0（无 wheel 附件） |
| fast-hadamard-transform | 1.1.0 | ✅ | ✅ | ✅ 真卡 51 passed，无已知限制 | ✅ Release v1.1.0（无 wheel 附件） |
| block-sparse-attn | 0.0.2 | ✅ 深度移植（htcore 64-lane/16x16x16 MMA 执行模型重写，非改名） | ✅ wheel 54MB（.bsa-cmp/dist） | FWD 432 用例（ledger 截断，完整结果未确认） | ✅ Release v0.0.2 + wheel 附件 |
| flash-attn-3（FA3/FA4） | — | 🔄 缺口分析 | — | — | —（厂商参考 wheel 在 hpcc-pytorch2.13-pkg） |
| flash-mla | 1.0.1 | ✅ 孤儿提交 76fdfc7（setup.py 含 hpcc） | 未确认 | 未确认 | —（厂商参考 wheel 存在） |
| flash-moba | 2.0.0 | 🔄（HEAD=e9f8481 上游，未转换） | — | — | — |
| flash-prefill | 1.0 | 🔄（上游克隆 baa6120） | — | — | — |
| mamba-ssm | 2.2.4 | 🔄（95d8aba，已删 .github/publish） | — | — | — |
| flash-kda | 0.0.1 | ❌ 结构性不兼容：SM90 TMA+WGMMA 专属，htcore1000 无支持 | 不可编译 | — | 不发布；唯一出路=htcore 原生重写（超移植范围） |
| tvm-ffi | 0.1.11 | 参考 wheel `apache_tvm_ffi-0.1.11+hpcc`（tvm-deps-wheels）；独立移植树未确认 | — | — | — |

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
| vllm_omni_mars-0.30.0+gabb79a / 0.32.0+g1c80511（纯 Python） | 63/61KB | 12-18 |

旧版 vllm_mars-0.30.0+g01d2695 已移 `backups/superseded-wheels/`。
厂商参考轮：`hpcc-pytorch2.13-pkg/extracted/3.10.2.6/wheel/` 31 个（torch/flash_attn_3/flash_mla/
flash_moba/flash_prefill/flash_kda/mamba_ssm/causal_conv1d/block_sparse_attn/flashinfer/hctlassEx/
hpcc_tile/sageattention/xformers 等）——源码重编的对照基准，仅作参考。

## 3. vLLM / omni 线要点（下轮迭代直接相关）

1. **0.35.0 是最完整线**：Release + wheel + 真机 e2e/真实权重/MTP 全 PASS + Docker 镜像。
2. **0.30.0 线（omni 配套）**：真 0.30.0 分支 abb79a7 已推送；真机构建含 3 处转换修复
   （`-maxmregcount`→`-maxrregcount`、184 处 `__builtin_mxc_*`→`__builtin_htc_*`、
   `libmcruntime`→`libhcruntime`）；0.30 全栈独立 venv 探针 12/12 全绿。
   **待决策**：修复树与分支 01d2695 分歧（是否重推 v0.30.0-dev）、GitHub Release、0.32 线是否同修。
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

## 4. 基础设施

- **cu-bridge-src / fa-cudir**：nvcc/gnu→cucc→htcc 编译桥（离线真卡编译底座）。
- **pylibs**：离线 Python 依赖（paramiko 等，SSH 真机运维用）。
- **MARS_DEPS_INVENTORY.md**：两张镜像（vLLM-mars 0.32 / sglang 0.5.14）41 个 +mars/+hpcc 包盘点
  （A 工作区已覆盖 12 / B 公开 fork 可迁 6 / C 上游重建 18 / D 闭源 5 / E 待实测 4）。
- **MARS_SOURCE_REBUILD_LIST.md**：41 包源码重编清单，构建波次 S0 底座→S6 镜像。
- **hcoplib-work**：hcoplib 0.4.17 线源码（vLLM/SGLang/LMDeploy 推理算子库，abi3）。

## 5. 下轮迭代待办（汇总自各状态文档）

1. **S2 批次进行中**（S2_BATCH_NOTES.md）：fa-subs（4 子包 wheel）、fa3（hopper 缺口分析）、
   mamba-ssm 2.2.4、flash-moba 2.0.0、flash-prefill 1.0。
2. **vllm 0.30 线收尾**：分支重推决策、GitHub Release、0.32 线是否同修、生成循环 e2e、镜像。
3. **发布确认补账**（✅ 12-18 已核实）：13 个仓库 Release 确认——hcoplib v0.4.17、
   causal-conv1d v1.7.0、fast-hadamard v1.1.0、block-sparse-attn v0.0.2（含 wheel）、
   flash-attention v2.6.3（含 wheel）、apex v0.1、torchvision v0.25.0、torchaudio v2.4.1、
   triton v3.9.0/v3.6.0、tileops v0.1.0、tvm v0.27.0/v0.18.0、vLLM-mars v0.35.0/v0.32.0、
   tilelang v0.1.13。**遗留缺口**：sglang 无 Release 对象（仅 tag）；causal-conv1d/fast-hadamard
   Release 无 wheel 附件；vllm-mars 镜像 manifest 缺失（重推需重建镜像）。
4. **镜像依赖重建**：按 MARS_SOURCE_REBUILD_LIST 波次推进（41 包，18 个需上游重建）。
5. **flash-kda 决策留档**：结构性不兼容已定论（不发布），后续若做=htcore 原生重写立项。