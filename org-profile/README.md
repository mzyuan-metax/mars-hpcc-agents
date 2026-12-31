
# Mars HTHPCC Adaptation <sub><em>by mzyuan</em></sub>

> Open-source porting, adaptation, and performance optimization of AI frameworks,
> operator libraries, and developer toolchains for the Mars HTHPCC platform on Mars GPU.

## 1. Overview

This organization hosts community porting and optimization work that brings upstream
open-source AI frameworks, operator libraries, and developer toolchains to the Mars
HTHPCC platform on Mars GPU. Each repository's `main` branch carries the **latest
ported version line** — adaptation is based on the upstream framework's latest
release/tag (a fixed upstream version), not on tracking the upstream `main` branch.
Upstream tag branches maintain version-specific ports, fixes, and performance
improvements; a new upstream version gets its own version branch and is also
promoted to `main`.

- **End-to-end workflow**: adaptation → functional testing → performance benchmarking →
  Mars-specific optimization → runnable demos → release.
- **Engineering assets**: skills, development conventions, testing standards, and a
  controlled self-evolution loop are maintained in
  [mars-hpcc-agents](https://github.com/mzyuan-metax/mars-hpcc-agents).
- **Autonomous development & orchestration**: adaptation, iterative optimization, and
  publishing are driven autonomously by DSH Agents under these conventions, with
  ecosystem automation and multi-bot orchestration running on **Orca** — business-line
  bots per framework stack plus coordination and review lines, and scheduled
  automations (upstream release radar, project inventory, summary write-back). All
  releases are **community builds, not official upstream or vendor releases**.
- **Dual publishing**: releases are mirrored on
  [GitHub](https://github.com/mzyuan-metax) and [Gitee](https://gitee.com/mzyuan-metax),
  with release artifacts and progress tracked in the organization's Projects.

## 2. Agents

- **Skills & specifications**: [mars-hpcc-agents](https://github.com/mzyuan-metax/mars-hpcc-agents)
  holds all maintenance skills, lifecycle rules, and `mars/` project-layout conventions.
- **Setup**: copy `skills/mars-hpcc-*` from `mars-hpcc-agents` into `~/.dsh/skills/`
  and start a new agent session.
- **Quality gate**: the `mars-hpcc-audit` skill enforces red-line checks, naming hygiene,
  and false-positive classification through deterministic scripts (`audit.sh`).

## 3. Repositories

All repositories adapted to the Mars HTHPCC stack, grouped by category. The
**Version** column shows the latest adapted upstream version; the full list of
supported versions is shown on a separate line in each **Introduction**.

### 3.1 Inference Serving

Online serving for LLM, VLM, and Omni workloads.

| Framework | Version | Introduction |
|---|---|---|
| [vllm-omni-mars](https://github.com/mzyuan-metax/vllm-omni-mars) | 0.35.0 | Multimodal / omni serving extension for vLLM<br>Supported versions: 0.35.0, 0.34.0, 0.32.0, 0.30.0 |
| [sglang-omni-mars](https://github.com/mzyuan-metax/sglang-omni-mars) | 0.3.0 | Multistage omni / speech / TTS serving runtime for SGLang |
| [vLLM-mars](https://github.com/mzyuan-metax/vLLM-mars) | 0.35.0 | High-throughput LLM serving engine<br>Supported versions: 0.35.0, 0.34.0, 0.32.0, 0.30.0 |
| [sglang-mars](https://github.com/mzyuan-metax/sglang-mars) | 1.0.0 | Fast structured-generation LLM serving framework<br>Supported versions: 1.0.0, 0.5.23, 0.5.21, 0.5.14 |

### 3.2 Local & Specialized Inference

Local, embedded, and specialized inference engines.

| Framework | Version | Introduction |
|---|---|---|
| [whisperx-mars](https://github.com/mzyuan-metax/whisperx-mars) | 3.8.6 | Speech recognition with word-level timestamps and alignment |
| [ctranslate2-mars](https://github.com/mzyuan-metax/ctranslate2-mars) | 4.9.4 | Optimized inference engine for Transformer models |
| [DiffSynth-Studio-mars](https://github.com/mzyuan-metax/DiffSynth-Studio-mars) | 2.2.5 | Diffusion model inference and training framework |
| [llama.cpp-mars](https://github.com/mzyuan-metax/llama.cpp-mars) | 1.2.0.1 | Lightweight GGUF LLM inference engine, CLI, and OpenAI-compatible server<br>Supported versions: 1.2.0.1, 1.2.0 |
| [ollama-mars](https://github.com/mzyuan-metax/ollama-mars) | 0.40.23 | Local LLM service with zero-source-patch integration |
| [onnxruntime-mars](https://github.com/mzyuan-metax/onnxruntime-mars) | 1.12.0 | ONNX Runtime with HPCC execution provider |
| [triton-inference-server-mars](https://github.com/mzyuan-metax/triton-inference-server-mars) | 2.77.0 | Model serving stack with KServe v2 protocol |

### 3.3 Training

Training frameworks and distributed training stacks.

| Framework | Version | Introduction |
|---|---|---|
| *No repositories yet* | — | Reserved for upcoming ports |

### 3.4 Frameworks

General-purpose deep learning frameworks.

| Framework | Version | Introduction |
|---|---|---|
| [torchvision-mars](https://github.com/mzyuan-metax/torchvision-mars) | 0.25.0 | Vision datasets, transforms and model zoo |
| [torchaudio-mars](https://github.com/mzyuan-metax/torchaudio-mars) | 2.4.1 | Audio I/O and audio processing operations |
| [torchcodec-mars](https://github.com/mzyuan-metax/torchcodec-mars) | 0.6.0 | Video and audio decoding bindings |
| [pytorch-mars](https://github.com/mzyuan-metax/pytorch-mars) | 2.15.0 | Core PyTorch framework port<br>Supported versions: 2.15.0, 2.13.1, 2.13.0, 2.10.0, 2.8.0, 2.6.0, 2.4.0, 2.0.0 |

### 3.5 Attention & Sequence Models

Attention algorithms, linear and sparse attention, and sequence models.

| Framework | Version | Introduction |
|---|---|---|
| [flash-mla-mars](https://github.com/mzyuan-metax/flash-mla-mars) | 1.0.1 | Multi-head latent attention with paged KV cache |
| [block-sparse-attn-mars](https://github.com/mzyuan-metax/block-sparse-attn-mars) | 0.0.2 | Block-sparse attention with deep kernel rewrites |
| [flash-moba-mars](https://github.com/mzyuan-metax/flash-moba-mars) | 2.0.0 | Mixture-of-blocks attention for long contexts |
| [spargeattn-mars](https://github.com/mzyuan-metax/spargeattn-mars) | 2.0.1 | Block-sparse quantized attention |
| [sageattention-mars](https://github.com/mzyuan-metax/sageattention-mars) | 2.0.1 | Quantized attention kernels |
| [xformers-mars](https://github.com/mzyuan-metax/xformers-mars) | 0.0.22 | Transformer operator library (CPU-native build) |
| [flash-attn-4-mars](https://github.com/mzyuan-metax/flash-attn-4-mars) | 0.2.0 | Standalone FlashAttention-4 kernel implementation with built-in codegen<br>Supported versions: 0.2.0, 0.1.0 |
| [flash-attn-3-mars](https://github.com/mzyuan-metax/flash-attn-3-mars) | 3.1.0 | FlashAttention-3 public API with native HCFLASH kernel binding<br>Supported versions: 3.1.0, 3.0.0 |
| [flash-attention-mars](https://github.com/mzyuan-metax/flash-attention-mars) | 2.6.3 | Fast exact attention with 4 independently packaged sub-libraries |
| [flash-linear-attention-mars](https://github.com/mzyuan-metax/flash-linear-attention-mars) | 0.5.0 | Linear attention (FLA) Python + Triton kernels |
| [qwen-sparse-attn-mars](https://github.com/mzyuan-metax/qwen-sparse-attn-mars) | 1.0.1 | Sparse paged GQA attention with split-K selection |
| [hstu-attn-mars](https://github.com/mzyuan-metax/hstu-attn-mars) | 1.0 | Hierarchical sequential transduction attention for generative recommendation |
| [mamba-ssm-mars](https://github.com/mzyuan-metax/mamba-ssm-mars) | 2.2.4 | Selective scan state-space model kernels |
| [flash-prefill-mars](https://github.com/mzyuan-metax/flash-prefill-mars) | 1.0.0 | Block-sparse prefill attention via hcTriton |
| [flash-kda-mars](https://github.com/mzyuan-metax/flash-kda-mars) | 0.0.1 | KDA fused recurrent attention operator |
| [causal-conv1d-mars](https://github.com/mzyuan-metax/causal-conv1d-mars) | 1.7.0 | Causal depthwise 1D convolution (CUDA extension via cu-bridge) |

### 3.6 Operator & Kernel Libraries

General GPU operators, quantization, fusion, and communication libraries.

| Framework | Version | Introduction |
|---|---|---|
| [spconv-mars](https://github.com/mzyuan-metax/spconv-mars) | 2.1.0 | Sparse convolution with PyTorch-primitive backend |
| [cupy-mars](https://github.com/mzyuan-metax/cupy-mars) | 14.3.0 | GPU-accelerated NumPy/SciPy array computing<br>Supported versions: 14.3.0, 12.0.0 |
| [deepjit-mars](https://github.com/mzyuan-metax/deepjit-mars) | 0.1.9 | JIT kernel compilation with tuned BF16 GEMM path<br>Supported versions: 0.1.9, 0.1.8, 0.1.7, 0.1.6, 0.1.5, 0.1.4, 0.1.3, 0.1.2, 0.1.1, 0.1.0 |
| [deep-gemm-mars](https://github.com/mzyuan-metax/deep-gemm-mars) | 0.5.1 | FP8/BF16 GEMM and MQA scoring kernels<br>Supported versions: 0.5.1, 0.5.0 |
| [transformer-engine-mars](https://github.com/mzyuan-metax/transformer-engine-mars) | 2.22 | Transformer Engine Python API compatibility layer |
| [bitsandbytes-mars](https://github.com/mzyuan-metax/bitsandbytes-mars) | 0.45.2 | k-bit quantization, LLM.int8, NF4 / FP4 data types |
| [fast-hadamard-transform-mars](https://github.com/mzyuan-metax/fast-hadamard-transform-mars) | 1.1.0 | Fast Hadamard transform CUDA extension |
| [deep-ep-mars](https://github.com/mzyuan-metax/deep-ep-mars) | 1.1.0 | Expert-parallel communication for MoE inference<br>Supported versions: 1.1.0, 1.0.0 |
| [cv-cuda-mars](https://github.com/mzyuan-metax/cv-cuda-mars) | 0.7.0-beta | GPU-accelerated computer vision operator library |
| [ggml-mars](https://github.com/mzyuan-metax/ggml-mars) | 1.3.0 | Tensor library with dual-macro vendor shim |
| [hcoplib](https://github.com/mzyuan-metax/hcoplib) | 0.4.17 | Precompiled inference operator library for serving stacks |
| [apex-mars](https://github.com/mzyuan-metax/apex-mars) | 0.1 | Fused optimizer and normalization extensions |
| [flashinfer-mars](https://github.com/mzyuan-metax/flashinfer-mars) | 0.2.6 | LLM inference kernel library |

### 3.7 Compilers, Runtimes & Memory

Compiler backends, kernel DSLs, memory management, and KV cache.

| Framework | Version | Introduction |
|---|---|---|
| [flagtree-mars](https://github.com/mzyuan-metax/flagtree-mars) | 0.5.0 | FlagTree Triton compiler with mars codegen backend |
| [mooncake-mars](https://github.com/mzyuan-metax/mooncake-mars) | 0.3.12 | KVCache disaggregation transfer engine |
| [lmcache-mars](https://github.com/mzyuan-metax/lmcache-mars) | 0.5.4 | LLM inference KV cache management layer |
| [tvm-ffi-mars](https://github.com/mzyuan-metax/tvm-ffi-mars) | 0.1.11 | TVM FFI with first-class hpcc device type |
| [tilelang-mars](https://github.com/mzyuan-metax/tilelang-mars) | 0.1.13 | TileLang DSL with hpcc codegen backend (TIR → htcc) |
| [tileops-mars](https://github.com/mzyuan-metax/tileops-mars) | 0.1.0 | Spec-driven LLM operator library on tilelang.hpcc |
| [pynvml-mars](https://github.com/mzyuan-metax/pynvml-mars) | 13.620.70 | Clean-room Python binding for GPU management |
| [rmm-mars](https://github.com/mzyuan-metax/rmm-mars) | 26.12.00 | GPU memory management with platform shim layer |
| [llvm-mars](https://github.com/mzyuan-metax/llvm-mars) | 24.0.0-b010a18d-source | LLVM/MLIR with HPCC dialect extensions<br>Supported versions: 24.0.0-b010a18d-source, 24.0.0-b010a18d, 3.10.2.6 |
| [triton-mars](https://github.com/mzyuan-metax/triton-mars) | 3.9.0 | Triton compiler with mars codegen backend<br>Supported versions: 3.9.0, 3.6.0 |
| [tvm-mars](https://github.com/mzyuan-metax/tvm-mars) | 0.27.0 | TVM compiler stack with hpcc target backend<br>Supported versions: 0.27.0, 0.18.0 |

### 3.8 Benchmarks

Sample suites and benchmark cases for validation.

| Framework | Version | Introduction |
|---|---|---|
| [cuda-samples-mars](https://github.com/mzyuan-metax/cuda-samples-mars) | 12.9 | Official CUDA samples ported with per-case validation<br>Supported versions: 12.9, main, 13.2, 12.8, 11.6 |

### 3.9 Scientific Computing

GPU-accelerated scientific computing and data analytics.

| Framework | Version | Introduction |
|---|---|---|
| [faiss-mars](https://github.com/mzyuan-metax/faiss-mars) | 1.16.1 | Similarity search and dense vector clustering |
| [cudf-mars](https://github.com/mzyuan-metax/cudf-mars) | 26.12.00 | cuDF on Mars HTHPCC Platform |
| [cugraph-mars](https://github.com/mzyuan-metax/cugraph-mars) | 26.12.00 | GPU-accelerated graph analytics |
| [cuml-mars](https://github.com/mzyuan-metax/cuml-mars) | 26.12.00 | GPU-accelerated machine learning |
| [raft-mars](https://github.com/mzyuan-metax/raft-mars) | 26.12.00 | RAPIDS core primitives and utilities |

### 3.10 AI4S

AI for Science, graph learning, and genomics.

| Framework | Version | Introduction |
|---|---|---|
| [autodock-gpu-mars](https://github.com/mzyuan-metax/autodock-gpu-mars) | -main | GPU-accelerated molecular docking pipeline<br>Supported versions: -main, 1.6 |
| [ngia-mars](https://github.com/mzyuan-metax/ngia-mars) | -main | GPU-accelerated genomic indexing and alignment |
| [gasal2-mars](https://github.com/mzyuan-metax/gasal2-mars) | -main | GPU-accelerated biological sequence alignment |
| [pyg-mars](https://github.com/mzyuan-metax/pyg-mars) | 2.8.1 | PyTorch Geometric graph machine learning library |
## 4. Maintenance

- **Specifications**: repository lifecycle, README layout, `mars/` structure, testing
  coverage, and release conventions are defined in `mars-hpcc-github`.
- **Audit**: `mars-hpcc-audit` governs red-line checks, false-positive classification,
  audit ledger, and feedback into skills.
- **Self-evolution**: project iterations feed back into project skills, Mars platform
  skills, and specification skills through a controlled RSI loop.

## 5. Support

<table><tr>
<td align="center"><img src="images/donate.png" alt="Donate" width="140" /><br/>Donate</td>
<td></td>
<td align="center"><img src="images/wechat.png" alt="WeChat" width="140" /><br/>WeChat</td>
</tr></table>

## Disclaimer

The code in this organization is adapted from upstream open-source projects for research
and testing only. Users shall bear all risks including system exceptions, GPU hardware
damage, data loss, etc. The maintainers are not liable for any damages. By using this
code, you agree to this disclaimer. Contact: labelnet@foxmail.com.
