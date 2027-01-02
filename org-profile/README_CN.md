# Mars HTHPCC 适配 <sub><em>by mzyuan</em></sub>

> 面向 Mars HTHPCC 平台（Mars GPU）的 AI 框架、算子库与开发者工具链的开源适配与性能优化。

> English version: [README.md](README.md)

## 1. 概述

本组织承载社区适配与优化工作，把上游开源 AI 框架、算子库与开发者工具链带到 Mars HTHPCC 平台（Mars GPU）。各仓 `main` 承载最新上游 release 适配；版本 tag 保留各 release 的专项工作。

- **端到端流程**：适配 → 功能测试 → 性能基准 → Mars 专项优化 → 可运行 demo → 发布。
- **工程资产**：技能、开发约定、测试标准与受控自进化环维护于 [mars-hpcc-agents](https://github.com/mzyuan-metax/mars-hpcc-agents)。
- **自主开发与编排**：适配、迭代优化与发布由 DSH Agent 在这些约定下自主驱动，生态自动化与多 Agent 编排运行在 **Orca**。所有发布均为**社区构建、非上游或厂商官方发布**。
- **双端发布**：release 镜像到 [GitHub](https://github.com/mzyuan-metax) 与 [Gitee](https://gitee.com/mzyuan-metax)，发布产物与进度在组织 Projects 跟踪。

## 2. Agent

- **技能与规范**：[mars-hpcc-agents](https://github.com/mzyuan-metax/mars-hpcc-agents) 持有全部维护技能、生命周期规则与 `mars/` 项目布局约定。
- **安装**：把 `mars-hpcc-agents` 的 `skills/mars-hpcc-*` 拷入 `~/.dsh/skills/`、新开会话生效。
- **质量门禁**：`mars-hpcc-audit` 技能经确定性脚本（`audit.sh`）执行红线检查、命名卫生与误报定性。

## 3. 仓库

全部适配到 Mars HTHPCC 栈的仓库、按类分组。**Version** 列 = 最新适配上游版本。

### 3.1 推理服务

在线服务 LLM、VLM 与 Omni 负载。

| 框架 | 版本 | 简介 |
|---|---|---|
| [vllm-omni-mars](https://github.com/mzyuan-metax/vllm-omni-mars) | 0.35.0 | vLLM 多模态 / omni 服务扩展 |
| [sglang-omni-mars](https://github.com/mzyuan-metax/sglang-omni-mars) | 0.3.0 | SGLang 多阶段 omni / 语音 / TTS 服务运行时 |
| [vLLM-mars](https://github.com/mzyuan-metax/vLLM-mars) | 0.36.0 | 高吞吐 LLM 服务引擎 |
| [sglang-mars](https://github.com/mzyuan-metax/sglang-mars) | 1.0.1 | 快速结构化生成 LLM 服务框架 |

### 3.2 本地与专项推理

本地、嵌入式与专项推理引擎。

| 框架 | 版本 | 简介 |
|---|---|---|
| [whisperx-mars](https://github.com/mzyuan-metax/whisperx-mars) | 3.8.6 | 词级时间戳与对齐的语音识别 |
| [ctranslate2-mars](https://github.com/mzyuan-metax/ctranslate2-mars) | 4.9.4 | Transformer 模型优化推理引擎 |
| [DiffSynth-Studio-mars](https://github.com/mzyuan-metax/DiffSynth-Studio-mars) | 2.2.5 | 扩散模型推理与训练框架 |
| [llama.cpp-mars](https://github.com/mzyuan-metax/llama.cpp-mars) | 1.2.0 | 轻量 GGUF LLM 推理引擎、CLI 与 OpenAI 兼容服务 |
| [ollama-mars](https://github.com/mzyuan-metax/ollama-mars) | 0.40.23 | 零源码补丁集成的本地 LLM 服务 |
| [onnxruntime-mars](https://github.com/mzyuan-metax/onnxruntime-mars) | 1.12.0 | 带 HPCC 执行提供器的 ONNX Runtime |
| [triton-inference-server-mars](https://github.com/mzyuan-metax/triton-inference-server-mars) | 2.77.0 | KServe v2 协议模型服务栈 |

### 3.3 训练

训练框架与分布式训练栈。

| 框架 | 版本 | 简介 |
|---|---|---|
| *暂无仓库* | — | 预留后续适配 |

### 3.4 框架

通用深度学习框架。

| 框架 | 版本 | 简介 |
|---|---|---|
| [torchvision-mars](https://github.com/mzyuan-metax/torchvision-mars) | 0.25.0 | 视觉数据集、变换与模型库 |
| [torchaudio-mars](https://github.com/mzyuan-metax/torchaudio-mars) | 2.4.1 | 音频 I/O 与音频处理算子 |
| [torchcodec-mars](https://github.com/mzyuan-metax/torchcodec-mars) | 0.6.0 | 视频与音频解码绑定 |
| [pytorch-mars](https://github.com/mzyuan-metax/pytorch-mars) | 2.15.0 | PyTorch 核心框架适配 |

### 3.5 注意力与序列模型

注意力算法、线性与稀疏注意力、序列模型。

| 框架 | 版本 | 简介 |
|---|---|---|
| [flash-mla-mars](https://github.com/mzyuan-metax/flash-mla-mars) | 1.0.1 | 多头潜注意力 + 分页 KV cache |
| [block-sparse-attn-mars](https://github.com/mzyuan-metax/block-sparse-attn-mars) | 0.0.2 | 块稀疏注意力（深度 kernel 重写） |
| [flash-moba-mars](https://github.com/mzyuan-metax/flash-moba-mars) | 2.0.0 | 长上下文块混合注意力 |
| [spargeattn-mars](https://github.com/mzyuan-metax/spargeattn-mars) | 2.0.1 | 块稀疏量化注意力 |
| [sageattention-mars](https://github.com/mzyuan-metax/sageattention-mars) | 2.0.1 | 量化注意力 kernel |
| [xformers-mars](https://github.com/mzyuan-metax/xformers-mars) | 0.0.22 | Transformer 算子库（CPU-native 构建） |
| [flash-attn-4-mars](https://github.com/mzyuan-metax/flash-attn-4-mars) | 0.2.0 | FlashAttention-4 独立 kernel 实现（内置 codegen） |
| [flash-attn-3-mars](https://github.com/mzyuan-metax/flash-attn-3-mars) | 3.1.0 | FlashAttention-3 公共 API + 原生 HCFLASH kernel 绑定 |
| [flash-attention-mars](https://github.com/mzyuan-metax/flash-attention-mars) | 2.8.3-optimized | 快速精确注意力 + 4 个独立打包子库 |
| [flash-linear-attention-mars](https://github.com/mzyuan-metax/flash-linear-attention-mars) | 0.5.0 | 线性注意力（FLA）Python + Triton kernel |
| [qwen-sparse-attn-mars](https://github.com/mzyuan-metax/qwen-sparse-attn-mars) | 1.0.1 | 稀疏分页 GQA 注意力 + split-K 选择 |
| [hstu-attn-mars](https://github.com/mzyuan-metax/hstu-attn-mars) | 1.0 | 生成式推荐层次序列转换注意力 |
| [mamba-ssm-mars](https://github.com/mzyuan-metax/mamba-ssm-mars) | 2.2.4 | 选择性扫描状态空间模型 kernel |
| [flash-prefill-mars](https://github.com/mzyuan-metax/flash-prefill-mars) | 1.0.0 | 经 hcTriton 的块稀疏 prefill 注意力 |
| [flash-kda-mars](https://github.com/mzyuan-metax/flash-kda-mars) | 0.0.2 | KDA 融合递归注意力算子 |
| [causal-conv1d-mars](https://github.com/mzyuan-metax/causal-conv1d-mars) | 1.7.0 | 因果深度可分离一维卷积（cu-bridge CUDA 扩展） |

### 3.6 算子与内核库

通用 GPU 算子、量化、融合与通信库。

| 框架 | 版本 | 简介 |
|---|---|---|
| [spconv-mars](https://github.com/mzyuan-metax/spconv-mars) | 2.1.1 | 稀疏卷积（PyTorch 原语后端） |
| [cupy-mars](https://github.com/mzyuan-metax/cupy-mars) | 14.3.0 | GPU 加速 NumPy/SciPy 数组计算 |
| [deepjit-mars](https://github.com/mzyuan-metax/deepjit-mars) | 0.1.9 | JIT kernel 编译 + 调优 BF16 GEMM 路径 |
| [deep-gemm-mars](https://github.com/mzyuan-metax/deep-gemm-mars) | 0.5.2 | FP8/BF16 GEMM 与 MQA 打分 kernel |
| [transformer-engine-mars](https://github.com/mzyuan-metax/transformer-engine-mars) | 2.22 | Transformer Engine Python API 兼容层 |
| [bitsandbytes-mars](https://github.com/mzyuan-metax/bitsandbytes-mars) | 0.45.2 | k-bit 量化、LLM.int8、NF4 / FP4 数据类型 |
| [fast-hadamard-transform-mars](https://github.com/mzyuan-metax/fast-hadamard-transform-mars) | 1.1.0 | 快速 Hadamard 变换 CUDA 扩展 |
| [deep-ep-mars](https://github.com/mzyuan-metax/deep-ep-mars) | 1.1.0 | MoE 推理专家并行通信 |
| [cv-cuda-mars](https://github.com/mzyuan-metax/cv-cuda-mars) | 0.7.0-beta | GPU 加速计算机视觉算子库 |
| [ggml-mars](https://github.com/mzyuan-metax/ggml-mars) | 1.3.0 | 张量库（双宏 vendor shim） |
| [hcoplib](https://github.com/mzyuan-metax/hcoplib) | 0.4.18 | 服务栈预编译推理算子库 |
| [apex-mars](https://github.com/mzyuan-metax/apex-mars) | 0.1 | 融合优化器与归一化扩展 |
| [flashinfer-mars](https://github.com/mzyuan-metax/flashinfer-mars) | 0.2.6 | LLM 推理 kernel 库 |

### 3.7 编译器、运行时与内存

编译后端、kernel DSL、内存管理与 KV cache。

| 框架 | 版本 | 简介 |
|---|---|---|
| [flagtree-mars](https://github.com/mzyuan-metax/flagtree-mars) | 0.5.0 | FlagTree Triton 编译器 + mars codegen 后端 |
| [mooncake-mars](https://github.com/mzyuan-metax/mooncake-mars) | 0.3.12 | KVCache 解耦传输引擎 |
| [lmcache-mars](https://github.com/mzyuan-metax/lmcache-mars) | 0.5.4 | LLM 推理 KV cache 管理层 |
| [tvm-ffi-mars](https://github.com/mzyuan-metax/tvm-ffi-mars) | 0.1.11 | TVM FFI（一等 hpcc 设备类型） |
| [tilelang-mars](https://github.com/mzyuan-metax/tilelang-mars) | 0.1.13.1 | TileLang DSL + hpcc codegen 后端（TIR → htcc） |
| [tileops-mars](https://github.com/mzyuan-metax/tileops-mars) | 0.1.0 | 基于 tilelang.hpcc 的 spec 驱动 LLM 算子库 |
| [pynvml-mars](https://github.com/mzyuan-metax/pynvml-mars) | 13.620.70.1 | GPU 管理清洁室 Python 绑定 |
| [rmm-mars](https://github.com/mzyuan-metax/rmm-mars) | 26.12.00 | GPU 内存管理 + 平台替身层 |
| [llvm-mars](https://github.com/mzyuan-metax/llvm-mars) | 24.0.0-b010a18d-source | LLVM/MLIR + HPCC 方言扩展 |
| [triton-mars](https://github.com/mzyuan-metax/triton-mars) | 3.9.1 | Triton 编译器 + mars codegen 后端 |
| [tvm-mars](https://github.com/mzyuan-metax/tvm-mars) | 0.27.1 | TVM 编译器栈 + hpcc 目标后端 |

### 3.8 基准

验证用样例套件与基准 case。

| 框架 | 版本 | 简介 |
|---|---|---|
| [cuda-samples-mars](https://github.com/mzyuan-metax/cuda-samples-mars) | main | 官方 CUDA samples 适配 + 逐 case 验证 |

### 3.9 科学计算

GPU 加速科学计算与数据分析。

| 框架 | 版本 | 简介 |
|---|---|---|
| [faiss-mars](https://github.com/mzyuan-metax/faiss-mars) | 1.16.1 | 相似度搜索与稠密向量聚类 |
| [cudf-mars](https://github.com/mzyuan-metax/cudf-mars) | 26.12.00 | Mars HTHPCC 平台上的 cuDF |
| [cugraph-mars](https://github.com/mzyuan-metax/cugraph-mars) | 26.12.00 | GPU 加速图分析 |
| [cuml-mars](https://github.com/mzyuan-metax/cuml-mars) | 26.12.00 | GPU 加速机器学习 |
| [raft-mars](https://github.com/mzyuan-metax/raft-mars) | 26.12.00 | RAPIDS 核心原语与工具 |

### 3.10 AI4S

科学智能、图学习与基因组学。

| 框架 | 版本 | 简介 |
|---|---|---|
| [autodock-gpu-mars](https://github.com/mzyuan-metax/autodock-gpu-mars) | -main | GPU 加速分子对接流水线 |
| [ngia-mars](https://github.com/mzyuan-metax/ngia-mars) | -main | GPU 加速基因组索引与比对 |
| [gasal2-mars](https://github.com/mzyuan-metax/gasal2-mars) | -main | GPU 加速生物序列比对 |
| [pyg-mars](https://github.com/mzyuan-metax/pyg-mars) | 2.8.1 | PyTorch Geometric 图机器学习库 |

## 4. 维护

- **规范**：仓库生命周期、README 布局、`mars/` 结构、测试覆盖与发布约定定义于 `mars-hpcc-github`。
- **审计**：`mars-hpcc-audit` 管理红线检查、误报定性、审计台账与反哺技能。
- **自进化**：项目迭代经受控 RSI 环反哺项目技能、Mars 平台技能与规范技能。

## 5. 支持

<table><tr>
<td align="center"><img src="images/donate.png" alt="Donate" width="140" /><br/>捐赠</td>
<td></td>
<td align="center"><img src="images/wechat.png" alt="WeChat" width="140" /><br/>微信</td>
</tr></table>

## 免责声明

本组织代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。