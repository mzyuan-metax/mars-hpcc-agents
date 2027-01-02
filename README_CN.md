# mars-hpcc-agents

> English version: [README.md](README.md)
> 中文版本（本页）：[README_CN.md](README_CN.md)

## 1. 概述

面向 Mars HTHPCC 软件栈（Mars GPU）的 Agent 技能与知识库，支撑 AI 框架向 Mars 平台的
移植与迭代；当前 80 个 Agent 技能，跟踪 64 个 AI 框架与 1 个 SDK 补丁库的移植、编译、测试与发布状态。

> 本仓库由 mzyuan-metax 组织维护；[MIT](LICENSE) 许可。英文组织门面见
> [mzyuan-metax/.github](https://github.com/mzyuan-metax/.github)。

## 2. 特性

- **技能安装**：提供 80 个 Agent 技能（一仓一维护技能 + 平台开发 / 硬件规格 / 发布规范知识库），覆盖框架迁移、离线真卡编译、镜像迁移、平台开发与发布规范，支持命令行或提示词一键安装；
- **框架移植跟踪**：记录 PyTorch、vLLM、SGLang、Triton 及注意力 / 算子 / RAPIDS / 生信等 64 个框架与 SDK 边界补丁库的移植、编译、测试与发布状态；
- **开发经验沉淀**：编译链、命名替换、验证门禁、离线工程等关键经验与坑点，供后续迭代直接引用。

## 4. 提示词

安装（DSH）：把技能包复制到 DSH 技能目录 `~/.dsh/skills/`，新开会话生效。

**方式一：命令行**

```bash
git clone git@github.com:mzyuan-metax/mars-hpcc-agents.git
cp -a mars-hpcc-agents/skills/mars-hpcc-* mars-hpcc-agents/skills/mars-metax-* ~/.dsh/skills/
```

**方式二：提示词**（复制给 Agent 平台）

```text
克隆 github.com/mzyuan-metax/mars-hpcc-agents
把 skills/ 下的 mars-hpcc-* 和 mars-metax-* 目录复制到 ~/.dsh/skills/
新开会话生效
```

共安装 82 个技能，清单见 [skills/README.md](skills/README.md)。

## 9. Release 情况

已移植/适配到 Mars HTHPCC 的仓库（68 个：67 个 AI 框架/库 + 1 个 SDK 补丁库，按层分类）；每行含仓库链接、已支持版本与
维护技能。版本线与发布标识（含 SDK 版本）见各仓 AGENTS.md 与 tags，本节只记上游版本。

### Release（2026-12-29）

#### 推理服务层

| 框架 | 简要说明 | 已支持版本 | 维护技能 |
|---|---|---|---|
| [vLLM-mars](https://github.com/mzyuan-metax/vLLM-mars) | vLLM 推理引擎 | 0.30.0 / 0.32.0 / 0.34.0 / 0.35.0 / 0.36.0 | [mars-hpcc-vllm](skills/mars-hpcc-vllm/) |
| [vllm-omni-mars](https://github.com/mzyuan-metax/vllm-omni-mars) | vLLM Omni 多模态插件 | 0.30.0 / 0.32.0 / 0.34.0 / 0.35.0 | [mars-hpcc-vllm-omni](skills/mars-hpcc-vllm-omni/) |
| [sglang-mars](https://github.com/mzyuan-metax/sglang-mars) | SGLang 推理框架 | 0.5.14 / 0.5.21 / 0.5.23 / 0.5.23.1 / 1.0.0 / 1.0.0.1 | [mars-hpcc-sglang](skills/mars-hpcc-sglang/) |
| [sglang-omni-mars](https://github.com/mzyuan-metax/sglang-omni-mars) | SGLang-Omni 多阶段 omni/语音/TTS 运行时 | 0.3.0 | [mars-hpcc-sglang-omni](skills/mars-hpcc-sglang-omni/) |
| [deep-ep-mars](https://github.com/mzyuan-metax/deep-ep-mars) | DeepEP MoE 专家并行通信库 | 1.0.0 / 1.1.0 | [mars-hpcc-deep-ep](skills/mars-hpcc-deep-ep/) |
| [lmcache-mars](https://github.com/mzyuan-metax/lmcache-mars) | LMCache KV cache 管理层 | 0.5.4 | [mars-hpcc-lmcache](skills/mars-hpcc-lmcache/) |
| [mooncake-mars](https://github.com/mzyuan-metax/mooncake-mars) | Mooncake Transfer Engine KVCache 传输引擎 | 0.3.12 | [mars-hpcc-mooncake](skills/mars-hpcc-mooncake/) |
| [llama.cpp-mars](https://github.com/mzyuan-metax/llama.cpp-mars) | llama.cpp 推理引擎 | 1.2.0 | [mars-hpcc-llamacpp](skills/mars-hpcc-llamacpp/) |
| [ollama-mars](https://github.com/mzyuan-metax/ollama-mars) | Ollama 本地 LLM 服务（零源码补丁集成） | 0.40.23 | [mars-hpcc-ollama](skills/mars-hpcc-ollama/) |
| [triton-inference-server-mars](https://github.com/mzyuan-metax/triton-inference-server-mars) | Triton Inference Server 推理服务栈 | 2.77.0 | [mars-hpcc-triton-server](skills/mars-hpcc-triton-server/) |
| [ctranslate2-mars](https://github.com/mzyuan-metax/ctranslate2-mars) | CTranslate2 Transformer 推理库（cuDNN conv1d + Qwen3 LLM 端到端） | 4.9.4 | [mars-hpcc-ctranslate2](skills/mars-hpcc-ctranslate2/) |
| [whisperx-mars](https://github.com/mzyuan-metax/whisperx-mars) | whisperX 时间精确语音识别（transcribe GPU ≈3.9× / alignment ≈70×） | 3.8.6 | [mars-hpcc-whisperx](skills/mars-hpcc-whisperx/) |

#### 主框架层

| 框架 | 简要说明 | 已支持版本 | 维护技能 |
|---|---|---|---|
| [pytorch-mars](https://github.com/mzyuan-metax/pytorch-mars) | PyTorch 主框架 | 2.0.0 / 2.4.0 / 2.6.0 / 2.8.0 / 2.10.0 / 2.13.0 / 2.13.1 / 2.14.0 / 2.15.0 | [mars-hpcc-torch](skills/mars-hpcc-torch/) |
| [torchvision-mars](https://github.com/mzyuan-metax/torchvision-mars) | torchvision 扩展库 | 0.25.0 | [mars-hpcc-torchvision](skills/mars-hpcc-torchvision/) |
| [torchaudio-mars](https://github.com/mzyuan-metax/torchaudio-mars) | torchaudio 扩展库 | 2.4.1 | [mars-hpcc-torchaudio](skills/mars-hpcc-torchaudio/) |
| [apex-mars](https://github.com/mzyuan-metax/apex-mars) | Apex 融合优化器扩展 | 0.1 | [mars-hpcc-apex](skills/mars-hpcc-apex/) |
| [ggml-mars](https://github.com/mzyuan-metax/ggml-mars) | ggml 张量库（shim 方案） | 1.3.0 | [mars-hpcc-ggml](skills/mars-hpcc-ggml/) |
| [onnxruntime-mars](https://github.com/mzyuan-metax/onnxruntime-mars) | ONNX Runtime 推理运行时（HPCC EP 契约面） | 1.12.0 | [mars-hpcc-onnxruntime](skills/mars-hpcc-onnxruntime/) |
| [transformer-engine-mars](https://github.com/mzyuan-metax/transformer-engine-mars) | Transformer Engine（Python API 契约层，FP8 硬件门控） | 2.22 | [mars-hpcc-transformer-engine](skills/mars-hpcc-transformer-engine/) |
| [DiffSynth-Studio-mars](https://github.com/mzyuan-metax/DiffSynth-Studio-mars) | DiffSynth-Studio 扩散模型推理/训练框架（零源码修改，多卡 CFG/SP 解锁） | 2.2.5 | [mars-hpcc-diffsynth](skills/mars-hpcc-diffsynth/) |
| [pyg-mars](https://github.com/mzyuan-metax/pyg-mars) | PyTorch Geometric 图神经网络库（零源码语义改动，GNN 算子 12/12） | 2.8.1 | [mars-hpcc-pyg](skills/mars-hpcc-pyg/) |

#### 算子与内核库层

| 框架 | 简要说明 | 已支持版本 | 维护技能 |
|---|---|---|---|
| [flash-attention-mars](https://github.com/mzyuan-metax/flash-attention-mars) | FlashAttention-2 注意力算子 | 2.6.3 / 2.8.3 | [mars-hpcc-flash-attention](skills/mars-hpcc-flash-attention/) |
| [flash-attn-3-mars](https://github.com/mzyuan-metax/flash-attn-3-mars) | FlashAttention-3（API 适配层 → 原生 HCFLASH 内核代际） | 3.0.0 / 3.0.0-hcflash / 3.1.0 | [mars-hpcc-flash-attn-3](skills/mars-hpcc-flash-attn-3/) |
| [flash-prefill-mars](https://github.com/mzyuan-metax/flash-prefill-mars) | FlashPrefill 注意力算子 | 1.0.0 | [mars-hpcc-flash-prefill](skills/mars-hpcc-flash-prefill/) |
| [flash-mla-mars](https://github.com/mzyuan-metax/flash-mla-mars) | FlashMLA 注意力算子 | 1.0.1 | [mars-hpcc-flash-mla](skills/mars-hpcc-flash-mla/) |
| [flash-moba-mars](https://github.com/mzyuan-metax/flash-moba-mars) | FlashMoBA 注意力算子 | 2.0.0 | [mars-hpcc-flash-moba](skills/mars-hpcc-flash-moba/) |
| [flash-kda-mars](https://github.com/mzyuan-metax/flash-kda-mars) | FlashKDA 注意力算子 | 0.0.1 / 0.0.2 | [mars-hpcc-flash-kda](skills/mars-hpcc-flash-kda/) |
| [flash-linear-attention-mars](https://github.com/mzyuan-metax/flash-linear-attention-mars) | 线性注意力算子族 | 0.5.0 | [mars-hpcc-flash-linear-attention](skills/mars-hpcc-flash-linear-attention/) |
| [qwen-sparse-attn-mars](https://github.com/mzyuan-metax/qwen-sparse-attn-mars) | Qwen4 稀疏分页注意力 | 1.0.1 | [mars-hpcc-qwen-sparse-attn](skills/mars-hpcc-qwen-sparse-attn/) |
| [mamba-ssm-mars](https://github.com/mzyuan-metax/mamba-ssm-mars) | Mamba 状态空间模型算子 | 2.2.4 | [mars-hpcc-mamba-ssm](skills/mars-hpcc-mamba-ssm/) |
| [block-sparse-attn-mars](https://github.com/mzyuan-metax/block-sparse-attn-mars) | 块稀疏注意力算子 | 0.0.2 | [mars-hpcc-block-sparse-attn](skills/mars-hpcc-block-sparse-attn/) |
| [causal-conv1d-mars](https://github.com/mzyuan-metax/causal-conv1d-mars) | 因果卷积 1D 算子 | 1.7.0 | [mars-hpcc-causal-conv1d](skills/mars-hpcc-causal-conv1d/) |
| [fast-hadamard-transform-mars](https://github.com/mzyuan-metax/fast-hadamard-transform-mars) | 快速 Hadamard 变换算子 | 1.1.0 | [mars-hpcc-fast-hadamard](skills/mars-hpcc-fast-hadamard/) |
| [spconv-mars](https://github.com/mzyuan-metax/spconv-mars) | 空间稀疏卷积库（3D 检测） | 2.1.0 / 2.1.1 | [mars-hpcc-spconv](skills/mars-hpcc-spconv/) |
| [torchcodec-mars](https://github.com/mzyuan-metax/torchcodec-mars) | 视频/音频解码库 | 0.6.0 | [mars-hpcc-torchcodec](skills/mars-hpcc-torchcodec/) |
| [xformers-mars](https://github.com/mzyuan-metax/xformers-mars) | xFormers 算子库 | 0.0.22 | [mars-hpcc-xformers](skills/mars-hpcc-xformers/) |
| [flashinfer-mars](https://github.com/mzyuan-metax/flashinfer-mars) | FlashInfer LLM 推理内核库 | 0.2.6 | [mars-hpcc-flashinfer](skills/mars-hpcc-flashinfer/) |
| [hstu-attn-mars](https://github.com/mzyuan-metax/hstu-attn-mars) | HSTU 注意力算子（hcTriton 重写） | 1.0 | [mars-hpcc-hstu-attn](skills/mars-hpcc-hstu-attn/) |
| [deep-gemm-mars](https://github.com/mzyuan-metax/deep-gemm-mars) | DeepGEMM FP8/BF16 GEMM + MQA 打分 | 0.5.0 / 0.5.1 / 0.5.2 | [mars-hpcc-deep-gemm](skills/mars-hpcc-deep-gemm/) |
| [deepinfer-mars](https://github.com/mzyuan-metax/deepinfer-mars) | DeepInfer TileLang kernel 集 + DeepSelect TopK 算子（Phase 1 kernel 提取，53/53 jit entry 真机编译） | 0.1.0 | [mars-hpcc-deepinfer](skills/mars-hpcc-deepinfer/) |
| [hcoplib](https://github.com/mzyuan-metax/hcoplib) | 预编译算子库 | 0.4.17 / 0.4.18 | [mars-hpcc-hcoplib](skills/mars-hpcc-hcoplib/) |
| [bitsandbytes-mars](https://github.com/mzyuan-metax/bitsandbytes-mars) | bitsandbytes k-bit 量化库（LLM.int8/8-bit 优化器/NF4） | 0.45.2 | [mars-hpcc-bitsandbytes](skills/mars-hpcc-bitsandbytes/) |
| [sageattention-mars](https://github.com/mzyuan-metax/sageattention-mars) | SageAttention 量化注意力（QK INT8 + PV FP8/FP16） | 2.0.1 | [mars-hpcc-sageattention](skills/mars-hpcc-sageattention/) |
| [spargeattn-mars](https://github.com/mzyuan-metax/spargeattn-mars) | SpargeAttention 块稀疏量化注意力 | 2.0.1 | [mars-hpcc-spargeattention](skills/mars-hpcc-spargeattention/) |
| [cv-cuda-mars](https://github.com/mzyuan-metax/cv-cuda-mars) | CV-CUDA GPU 加速计算机视觉算子库 | 0.7.0-beta | [mars-hpcc-cv-cuda](skills/mars-hpcc-cv-cuda/) |
| [deepjit-mars](https://github.com/mzyuan-metax/deepjit-mars) | DeepJIT JIT kernel 编译 + BF16 GEMM 生产路径 | 0.1.0 – 0.1.9 | [mars-hpcc-deepjit](skills/mars-hpcc-deepjit/) |
| [cupy-mars](https://github.com/mzyuan-metax/cupy-mars) | CuPy GPU NumPy/SciPy 库（cu-bridge SoftLink 适配，双版本线） | 14.3.0 / 12.0.0 | [mars-hpcc-cupy](skills/mars-hpcc-cupy/) |
| [faiss-mars](https://github.com/mzyuan-metax/faiss-mars) | Faiss 相似度搜索库（CPU + GPU 源码自建双路线，官方 oracle 对拍） | 1.16.1 / 1.16.1-gpu / 1.10.0 | [mars-hpcc-faiss](skills/mars-hpcc-faiss/) |
| [flash-attn-4-mars](https://github.com/mzyuan-metax/flash-attn-4-mars) | FlashAttention-4 独立 kernel（内置 codegen → htcc） | 0.1.0 / 0.2.0 | [mars-hpcc-flash-attn-4](skills/mars-hpcc-flash-attn-4/) |
| [cugraph-mars](https://github.com/mzyuan-metax/cugraph-mars) | cuGraph 单 GPU 图算法子集（六算法 GO，双通道 vs networkx） | 26.12.00 | [mars-hpcc-cugraph](skills/mars-hpcc-cugraph/) |
| [cuml-mars](https://github.com/mzyuan-metax/cuml-mars) | cuML scikit-learn 兼容 GPU 机器学习库（单卡 cuvs-free 子集，双轨 55/55） | 26.12.00 | [mars-hpcc-cuml](skills/mars-hpcc-cuml/) |
| [raft-mars](https://github.com/mzyuan-metax/raft-mars) | RAPIDS raft 共享算法库（17 项手术 + CCCL 墙补丁，pytest 53/0） | 26.12.00 | [mars-hpcc-raft](skills/mars-hpcc-raft/) |
| [cudf-mars](https://github.com/mzyuan-metax/cudf-mars) | cuDF GPU DataFrame 库（CCCL 墙手术 + pandas 对拍 22/0/0） | 26.12.00 | [mars-hpcc-cudf](skills/mars-hpcc-cudf/) |

#### 编译器与 Kernel DSL 层

| 框架 | 简要说明 | 已支持版本 | 维护技能 |
|---|---|---|---|
| [triton-mars](https://github.com/mzyuan-metax/triton-mars) | Triton 编译器与 kernel 语言 | 3.6 / 3.9 | [mars-hpcc-triton](skills/mars-hpcc-triton/) |
| [flagtree-mars](https://github.com/mzyuan-metax/flagtree-mars) | FlagTree Triton mars 后端 | 0.5.0 | [mars-hpcc-flagtree](skills/mars-hpcc-flagtree/) |
| [tilelang-mars](https://github.com/mzyuan-metax/tilelang-mars) | TileLang kernel DSL | 0.1.13 / 0.1.13.1 | [mars-hpcc-tilelang](skills/mars-hpcc-tilelang/) |
| [tileops-mars](https://github.com/mzyuan-metax/tileops-mars) | TileOPs spec 驱动算子库（基于 TileLang） | 0.1.0 | [mars-hpcc-tileops](skills/mars-hpcc-tileops/) |
| [tvm-mars](https://github.com/mzyuan-metax/tvm-mars) | TVM 编译器栈 | 0.18 / 0.27 | [mars-hpcc-tvm](skills/mars-hpcc-tvm/) |
| [tvm-ffi-mars](https://github.com/mzyuan-metax/tvm-ffi-mars) | TVM FFI（一等 hpcc 设备类型，DLPack 张量交换） | 0.1.11 | [mars-hpcc-tvm-ffi](skills/mars-hpcc-tvm-ffi/) |
| [mars-hctlass-dsl](https://github.com/mzyuan-metax/mars-hctlass-dsl) | CuTeDSL 风格 kernel DSL（设计 + 原型）+ fa4 FA4 API 子包（FA4 谱系起点） | 0.1.0 / 0.2.0 / 0.3.0 | [mars-hctlass-dsl](skills/mars-hctlass-dsl/) |
| [llvm-mars](https://github.com/mzyuan-metax/llvm-mars) | LLVM/MLIR + HPCC 方言（GPUToHPCC 契约重建，三版本线） | 24.0.0-b010a18d | [mars-hpcc-llvm](skills/mars-hpcc-llvm/) |
| [mars-hpcc-sdk-patches](https://github.com/mzyuan-metax/mars-hpcc-sdk-patches) | SDK 边界修复与补丁库（缺口三分类 + 探针定界，独立版本线） | 0.2.0 / 0.3.0 / 0.4.0 | [mars-hpcc-sdk-patches](skills/mars-hpcc-sdk-patches/) |

#### GPU 管理与监控层

| 框架 | 简要说明 | 已支持版本 | 维护技能 |
|---|---|---|---|
| [pynvml-mars](https://github.com/mzyuan-metax/pynvml-mars) | pynvml（NVML Python 绑定）适配，libhtsml 底座 | 13.620.70 / 13.620.70.1 | [mars-hpcc-pynvml](skills/mars-hpcc-pynvml/) |
| [rmm-mars](https://github.com/mzyuan-metax/rmm-mars) | RAPIDS rmm GPU 内存管理库（cuda.bindings 平台替身层） | 26.12.00 | [mars-hpcc-rmm](skills/mars-hpcc-rmm/) |

#### 样例与验证

| 框架 | 简要说明 | 已支持版本 | 维护技能 |
|---|---|---|---|
| [cuda-samples-mars](https://github.com/mzyuan-metax/cuda-samples-mars) | CUDA samples 官方示例集（12 分支 = 6 版本 × 两态，覆盖率报告） | 11.6 / 12.1 / 12.8 / 12.9 / 13.2 / main | [mars-hpcc-cuda-samples](skills/mars-hpcc-cuda-samples/) |

#### 科学计算与生信

| 框架 | 简要说明 | 已支持版本 | 维护技能 |
|---|---|---|---|
| [gasal2-mars](https://github.com/mzyuan-metax/gasal2-mars) | GASAL2 GPU DNA/RNA 序列比对（kernel 零改动，score 对拍 100/100） | main（106d94ee） | [mars-hpcc-gasal2](skills/mars-hpcc-gasal2/) |
| [ngia-mars](https://github.com/mzyuan-metax/ngia-mars) | nGIA 序列聚类（作者样例字节对拍，8 项平台适配） | main（205e2443） | [mars-hpcc-ngia](skills/mars-hpcc-ngia/) |
| [autodock-gpu-mars](https://github.com/mzyuan-metax/autodock-gpu-mars) | AutoDock-GPU 分子对接（host 零改动，oracle 0.02 kcal/mol 内） | 1.6 | [mars-hpcc-autodock-gpu](skills/mars-hpcc-autodock-gpu/) |

## 目录结构

| 目录 | 说明 |
|---|---|
| [`skills/`](skills/) | 通用 Agent 技能包（80 个，清单见其 README） |
| [`dsh/`](dsh/) | DSH 插件包与技能体系经验总结 |
| [`hpcc-dev/`](hpcc-dev/) | Mars HTHPCC 开发经验（坑 / 决策 / 复盘） |
| [`hpcc-ai/`](hpcc-ai/) | AI 框架迭代历史（vllm-mars、pytorch-mars） |
| [`workbuddy/`](workbuddy/) | workbuddy 专家包 |
| [`org-profile/`](org-profile/) | 组织门面权威源（同步 GitHub / Gitee 组织主页，见 AGENTS.md §12） |
| [`scripts/`](scripts/) | 维护脚本（技能脱敏同步、发布跟踪、org-profile 同步） |
| [`AGENTS.md`](AGENTS.md) | 仓库约定与规则 |

## Disclaimer / 免责声明

本仓库代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。

The code in this repository is adapted from upstream open-source projects for research and testing only. Users shall bear all risks including system exceptions, GPU hardware damage, data loss, etc. The maintainers are not liable for any damages. By using this code, you agree to this disclaimer.
