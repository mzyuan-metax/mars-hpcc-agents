# mars-hpcc-agents

> Chinese version: [README_CN.md](README_CN.md)
> 中文版本：[README_CN.md](README_CN.md)

## 1. Overview

Agent skills and knowledge base for the Mars HTHPCC software stack (Mars GPU), supporting the
porting and iteration of AI frameworks onto the Mars platform. Currently 80 agent skills,
tracking the porting, build, test, and release status of 64 AI frameworks plus 1 SDK patch
library.

> Maintained by the mzyuan-metax organization; [MIT](LICENSE) licensed. English organization
> facade: [mzyuan-metax/.github](https://github.com/mzyuan-metax/.github).

## 2. Features

- **Skill installation**: 80 agent skills (one maintenance skill per repository plus platform
  development / hardware specification / release-convention knowledge bases), covering framework
  migration, offline real-card builds, image migration, platform development, and release
  conventions; one-command install via CLI or prompt;
- **Framework porting tracking**: porting / build / test / release status for 64 frameworks and
  the SDK boundary patch library (PyTorch, vLLM, SGLang, Triton, attention / operator / RAPIDS /
  bioinformatics families);
- **Engineering experience**: key lessons and pitfalls (build chain, namespace rewriting,
  verification gates, offline engineering) referenced directly by later iterations.

## 4. Prompts

Install (DSH): copy the skill pack into the DSH skill directory `~/.dsh/skills/`; effective in a
new session.

**Method 1: CLI**

```bash
git clone git@github.com:mzyuan-metax/mars-hpcc-agents.git
cp -a mars-hpcc-agents/skills/mars-hpcc-* mars-hpcc-agents/skills/mars-metax-* ~/.dsh/skills/
```

**Method 2: prompt** (paste to the agent platform)

```text
Clone github.com/mzyuan-metax/mars-hpcc-agents
Copy skills/mars-hpcc-* and skills/mars-metax-* into ~/.dsh/skills/
Open a new session to take effect
```

82 skills in total; see [skills/README.md](skills/README.md) for the list.

## 9. Release Status

Repositories ported / adapted to Mars HTHPCC (68: 67 AI frameworks / libraries + 1 SDK patch
library, grouped by layer); each row = repository link, supported versions, maintenance skill.
Version lines and release identifiers (including SDK version) live in each repository's
AGENTS.md and tags; this section records upstream versions only.

### Release (2026-12-29)

#### Inference Serving

| Framework | Description | Supported versions | Maintenance skill |
|---|---|---|---|
| [vLLM-mars](https://github.com/mzyuan-metax/vLLM-mars) | vLLM inference engine | 0.30.0 / 0.32.0 / 0.34.0 / 0.35.0 / 0.36.0 | [mars-hpcc-vllm](skills/mars-hpcc-vllm/) |
| [vllm-omni-mars](https://github.com/mzyuan-metax/vllm-omni-mars) | vLLM Omni multimodal plugin | 0.30.0 / 0.32.0 / 0.34.0 / 0.35.0 | [mars-hpcc-vllm-omni](skills/mars-hpcc-vllm-omni/) |
| [sglang-mars](https://github.com/mzyuan-metax/sglang-mars) | SGLang inference framework | 0.5.14 / 0.5.21 / 0.5.23 / 0.5.23.1 / 1.0.0 / 1.0.0.1 | [mars-hpcc-sglang](skills/mars-hpcc-sglang/) |
| [sglang-omni-mars](https://github.com/mzyuan-metax/sglang-omni-mars) | SGLang-Omni multistage omni / speech / TTS runtime | 0.3.0 | [mars-hpcc-sglang-omni](skills/mars-hpcc-sglang-omni/) |
| [deep-ep-mars](https://github.com/mzyuan-metax/deep-ep-mars) | DeepEP MoE expert-parallel communication library | 1.0.0 / 1.1.0 | [mars-hpcc-deep-ep](skills/mars-hpcc-deep-ep/) |
| [lmcache-mars](https://github.com/mzyuan-metax/lmcache-mars) | LMCache KV-cache management layer | 0.5.4 | [mars-hpcc-lmcache](skills/mars-hpcc-lmcache/) |
| [mooncake-mars](https://github.com/mzyuan-metax/mooncake-mars) | Mooncake Transfer Engine KVCache transport engine | 0.3.12 | [mars-hpcc-mooncake](skills/mars-hpcc-mooncake/) |
| [llama.cpp-mars](https://github.com/mzyuan-metax/llama.cpp-mars) | llama.cpp inference engine | 1.2.0 | [mars-hpcc-llamacpp](skills/mars-hpcc-llamacpp/) |
| [ollama-mars](https://github.com/mzyuan-metax/ollama-mars) | Ollama local LLM server (zero-source-patch integration) | 0.40.23 | [mars-hpcc-ollama](skills/mars-hpcc-ollama/) |
| [triton-inference-server-mars](https://github.com/mzyuan-metax/triton-inference-server-mars) | Triton Inference Server serving stack | 2.77.0 | [mars-hpcc-triton-server](skills/mars-hpcc-triton-server/) |
| [ctranslate2-mars](https://github.com/mzyuan-metax/ctranslate2-mars) | CTranslate2 Transformer inference library (cuDNN conv1d + Qwen3 LLM e2e) | 4.9.4 | [mars-hpcc-ctranslate2](skills/mars-hpcc-ctranslate2/) |
| [whisperx-mars](https://github.com/mzyuan-metax/whisperx-mars) | whisperX time-precise speech recognition (transcribe GPU ≈3.9× / alignment ≈70×) | 3.8.6 | [mars-hpcc-whisperx](skills/mars-hpcc-whisperx/) |

#### Main Framework Layer

| Framework | Description | Supported versions | Maintenance skill |
|---|---|---|---|
| [pytorch-mars](https://github.com/mzyuan-metax/pytorch-mars) | PyTorch main framework | 2.0.0 / 2.4.0 / 2.6.0 / 2.8.0 / 2.10.0 / 2.13.0 / 2.13.1 / 2.14.0 / 2.15.0 | [mars-hpcc-torch](skills/mars-hpcc-torch/) |
| [torchvision-mars](https://github.com/mzyuan-metax/torchvision-mars) | torchvision extension library | 0.25.0 | [mars-hpcc-torchvision](skills/mars-hpcc-torchvision/) |
| [torchaudio-mars](https://github.com/mzyuan-metax/torchaudio-mars) | torchaudio extension library | 2.4.1 | [mars-hpcc-torchaudio](skills/mars-hpcc-torchaudio/) |
| [apex-mars](https://github.com/mzyuan-metax/apex-mars) | Apex fused-optimizer extension | 0.1 | [mars-hpcc-apex](skills/mars-hpcc-apex/) |
| [ggml-mars](https://github.com/mzyuan-metax/ggml-mars) | ggml tensor library (shim approach) | 1.3.0 | [mars-hpcc-ggml](skills/mars-hpcc-ggml/) |
| [onnxruntime-mars](https://github.com/mzyuan-metax/onnxruntime-mars) | ONNX Runtime inference runtime (HPCC EP contract surface) | 1.12.0 | [mars-hpcc-onnxruntime](skills/mars-hpcc-onnxruntime/) |
| [transformer-engine-mars](https://github.com/mzyuan-metax/transformer-engine-mars) | Transformer Engine (Python API contract layer, FP8 hardware-gated) | 2.22 | [mars-hpcc-transformer-engine](skills/mars-hpcc-transformer-engine/) |
| [DiffSynth-Studio-mars](https://github.com/mzyuan-metax/DiffSynth-Studio-mars) | DiffSynth-Studio diffusion inference / training framework (zero source change; multi-card CFG/SP unlocked) | 2.2.5 | [mars-hpcc-diffsynth](skills/mars-hpcc-diffsynth/) |
| [pyg-mars](https://github.com/mzyuan-metax/pyg-mars) | PyTorch Geometric GNN library (zero semantic change; GNN ops 12/12) | 2.8.1 | [mars-hpcc-pyg](skills/mars-hpcc-pyg/) |

#### Operator & Kernel Library Layer

| Framework | Description | Supported versions | Maintenance skill |
|---|---|---|---|
| [flash-attention-mars](https://github.com/mzyuan-metax/flash-attention-mars) | FlashAttention-2 attention operators | 2.6.3 / 2.8.3 | [mars-hpcc-flash-attention](skills/mars-hpcc-flash-attention/) |
| [flash-attn-3-mars](https://github.com/mzyuan-metax/flash-attn-3-mars) | FlashAttention-3 (API adapter → native HCFLASH kernel generation) | 3.0.0 / 3.0.0-hcflash / 3.1.0 | [mars-hpcc-flash-attn-3](skills/mars-hpcc-flash-attn-3/) |
| [flash-prefill-mars](https://github.com/mzyuan-metax/flash-prefill-mars) | FlashPrefill attention operator | 1.0.0 | [mars-hpcc-flash-prefill](skills/mars-hpcc-flash-prefill/) |
| [flash-mla-mars](https://github.com/mzyuan-metax/flash-mla-mars) | FlashMLA attention operator | 1.0.1 | [mars-hpcc-flash-mla](skills/mars-hpcc-flash-mla/) |
| [flash-moba-mars](https://github.com/mzyuan-metax/flash-moba-mars) | FlashMoBA attention operator | 2.0.0 | [mars-hpcc-flash-moba](skills/mars-hpcc-flash-moba/) |
| [flash-kda-mars](https://github.com/mzyuan-metax/flash-kda-mars) | FlashKDA attention operator | 0.0.1 / 0.0.2 | [mars-hpcc-flash-kda](skills/mars-hpcc-flash-kda/) |
| [flash-linear-attention-mars](https://github.com/mzyuan-metax/flash-linear-attention-mars) | linear-attention operator family | 0.5.0 | [mars-hpcc-flash-linear-attention](skills/mars-hpcc-flash-linear-attention/) |
| [qwen-sparse-attn-mars](https://github.com/mzyuan-metax/qwen-sparse-attn-mars) | Qwen4 sparse paged attention | 1.0.1 | [mars-hpcc-qwen-sparse-attn](skills/mars-hpcc-qwen-sparse-attn/) |
| [mamba-ssm-mars](https://github.com/mzyuan-metax/mamba-ssm-mars) | Mamba state-space model operators | 2.2.4 | [mars-hpcc-mamba-ssm](skills/mars-hpcc-mamba-ssm/) |
| [block-sparse-attn-mars](https://github.com/mzyuan-metax/block-sparse-attn-mars) | block-sparse attention operator | 0.0.2 | [mars-hpcc-block-sparse-attn](skills/mars-hpcc-block-sparse-attn/) |
| [causal-conv1d-mars](https://github.com/mzyuan-metax/causal-conv1d-mars) | causal conv1d operator | 1.7.0 | [mars-hpcc-causal-conv1d](skills/mars-hpcc-causal-conv1d/) |
| [fast-hadamard-transform-mars](https://github.com/mzyuan-metax/fast-hadamard-transform-mars) | fast Hadamard transform operator | 1.1.0 | [mars-hpcc-fast-hadamard](skills/mars-hpcc-fast-hadamard/) |
| [spconv-mars](https://github.com/mzyuan-metax/spconv-mars) | spatial sparse convolution library (3D detection) | 2.1.0 / 2.1.1 | [mars-hpcc-spconv](skills/mars-hpcc-spconv/) |
| [torchcodec-mars](https://github.com/mzyuan-metax/torchcodec-mars) | video / audio decoding library | 0.6.0 | [mars-hpcc-torchcodec](skills/mars-hpcc-torchcodec/) |
| [xformers-mars](https://github.com/mzyuan-metax/xformers-mars) | xFormers operator library | 0.0.22 | [mars-hpcc-xformers](skills/mars-hpcc-xformers/) |
| [flashinfer-mars](https://github.com/mzyuan-metax/flashinfer-mars) | FlashInfer LLM inference kernel library | 0.2.6 | [mars-hpcc-flashinfer](skills/mars-hpcc-flashinfer/) |
| [hstu-attn-mars](https://github.com/mzyuan-metax/hstu-attn-mars) | HSTU attention operator (hcTriton rewrite) | 1.0 | [mars-hpcc-hstu-attn](skills/mars-hpcc-hstu-attn/) |
| [deep-gemm-mars](https://github.com/mzyuan-metax/deep-gemm-mars) | DeepGEMM FP8/BF16 GEMM + MQA scoring | 0.5.0 / 0.5.1 / 0.5.2 | [mars-hpcc-deep-gemm](skills/mars-hpcc-deep-gemm/) |
| [deepinfer-mars](https://github.com/mzyuan-metax/deepinfer-mars) | DeepInfer TileLang kernels + DeepSelect TopK (Phase 1 extraction; 53/53 jit entries build on-card) | 0.1.0 | [mars-hpcc-deepinfer](skills/mars-hpcc-deepinfer/) |
| [hcoplib](https://github.com/mzyuan-metax/hcoplib) | prebuilt operator library | 0.4.17 / 0.4.18 | [mars-hpcc-hcoplib](skills/mars-hpcc-hcoplib/) |
| [bitsandbytes-mars](https://github.com/mzyuan-metax/bitsandbytes-mars) | bitsandbytes k-bit quantization (LLM.int8 / 8-bit optimizers / NF4) | 0.45.2 | [mars-hpcc-bitsandbytes](skills/mars-hpcc-bitsandbytes/) |
| [sageattention-mars](https://github.com/mzyuan-metax/sageattention-mars) | SageAttention quantized attention (QK INT8 + PV FP8/FP16) | 2.0.1 | [mars-hpcc-sageattention](skills/mars-hpcc-sageattention/) |
| [spargeattn-mars](https://github.com/mzyuan-metax/spargeattn-mars) | SpargeAttention block-sparse quantized attention | 2.0.1 | [mars-hpcc-spargeattention](skills/mars-hpcc-spargeattention/) |
| [cv-cuda-mars](https://github.com/mzyuan-metax/cv-cuda-mars) | CV-CUDA GPU-accelerated computer-vision operator library | 0.7.0-beta | [mars-hpcc-cv-cuda](skills/mars-hpcc-cv-cuda/) |
| [deepjit-mars](https://github.com/mzyuan-metax/deepjit-mars) | DeepJIT JIT kernel compile + BF16 GEMM production path | 0.1.0 – 0.1.9 | [mars-hpcc-deepjit](skills/mars-hpcc-deepjit/) |
| [cupy-mars](https://github.com/mzyuan-metax/cupy-mars) | CuPy GPU NumPy/SciPy (cu-bridge SoftLink; dual version lines) | 14.3.0 / 12.0.0 | [mars-hpcc-cupy](skills/mars-hpcc-cupy/) |
| [faiss-mars](https://github.com/mzyuan-metax/faiss-mars) | Faiss similarity search (CPU + GPU source-built dual routes; official oracle parity) | 1.16.1 / 1.16.1-gpu / 1.10.0 | [mars-hpcc-faiss](skills/mars-hpcc-faiss/) |
| [flash-attn-4-mars](https://github.com/mzyuan-metax/flash-attn-4-mars) | FlashAttention-4 standalone kernels (built-in codegen → htcc) | 0.1.0 / 0.2.0 | [mars-hpcc-flash-attn-4](skills/mars-hpcc-flash-attn-4/) |
| [cugraph-mars](https://github.com/mzyuan-metax/cugraph-mars) | cuGraph single-GPU graph-algorithm subset (six algorithms GO; dual-channel vs networkx) | 26.12.00 | [mars-hpcc-cugraph](skills/mars-hpcc-cugraph/) |
| [cuml-mars](https://github.com/mzyuan-metax/cuml-mars) | cuML scikit-learn-compatible GPU ML library (single-card cuvs-free subset; 55/55 dual-track) | 26.12.00 | [mars-hpcc-cuml](skills/mars-hpcc-cuml/) |
| [raft-mars](https://github.com/mzyuan-metax/raft-mars) | RAPIDS raft shared algorithm library (17 surgeries + CCCL wall patches; pytest 53/0) | 26.12.00 | [mars-hpcc-raft](skills/mars-hpcc-raft/) |
| [cudf-mars](https://github.com/mzyuan-metax/cudf-mars) | cuDF GPU DataFrame library (CCCL wall surgeries + pandas parity 22/0/0) | 26.12.00 | [mars-hpcc-cudf](skills/mars-hpcc-cudf/) |

#### Compiler & Kernel DSL Layer

| Framework | Description | Supported versions | Maintenance skill |
|---|---|---|---|
| [triton-mars](https://github.com/mzyuan-metax/triton-mars) | Triton compiler & kernel language | 3.6 / 3.9 | [mars-hpcc-triton](skills/mars-hpcc-triton/) |
| [flagtree-mars](https://github.com/mzyuan-metax/flagtree-mars) | FlagTree Triton mars backend | 0.5.0 | [mars-hpcc-flagtree](skills/mars-hpcc-flagtree/) |
| [tilelang-mars](https://github.com/mzyuan-metax/tilelang-mars) | TileLang kernel DSL | 0.1.13 / 0.1.13.1 | [mars-hpcc-tilelang](skills/mars-hpcc-tilelang/) |
| [tileops-mars](https://github.com/mzyuan-metax/tileops-mars) | TileOPs spec-driven operator library (on TileLang) | 0.1.0 | [mars-hpcc-tileops](skills/mars-hpcc-tileops/) |
| [tvm-mars](https://github.com/mzyuan-metax/tvm-mars) | TVM compiler stack | 0.18 / 0.27 | [mars-hpcc-tvm](skills/mars-hpcc-tvm/) |
| [tvm-ffi-mars](https://github.com/mzyuan-metax/tvm-ffi-mars) | TVM FFI (first-class hpcc device type; DLPack tensor exchange) | 0.1.11 | [mars-hpcc-tvm-ffi](skills/mars-hpcc-tvm-ffi/) |
| [mars-hctlass-dsl](https://github.com/mzyuan-metax/mars-hctlass-dsl) | CuTeDSL-style kernel DSL (design + prototype) + fa4 FA4 API subpackage (FA4 lineage origin) | 0.1.0 / 0.2.0 / 0.3.0 | [mars-hctlass-dsl](skills/mars-hctlass-dsl/) |
| [llvm-mars](https://github.com/mzyuan-metax/llvm-mars) | LLVM/MLIR + HPCC dialect (GPUToHPCC contract rebuild; three version lines) | 24.0.0-b010a18d | [mars-hpcc-llvm](skills/mars-hpcc-llvm/) |
| [mars-hpcc-sdk-patches](https://github.com/mzyuan-metax/mars-hpcc-sdk-patches) | SDK boundary fixes & patch library (three-class gap taxonomy + probe delimitation; independent version line) | 0.2.0 / 0.3.0 / 0.4.0 | [mars-hpcc-sdk-patches](skills/mars-hpcc-sdk-patches/) |

#### GPU Management & Monitoring Layer

| Framework | Description | Supported versions | Maintenance skill |
|---|---|---|---|
| [pynvml-mars](https://github.com/mzyuan-metax/pynvml-mars) | pynvml (NVML Python bindings) adaptation, libhtsml backend | 13.620.70 / 13.620.70.1 | [mars-hpcc-pynvml](skills/mars-hpcc-pynvml/) |
| [rmm-mars](https://github.com/mzyuan-metax/rmm-mars) | RAPIDS rmm GPU memory management (cuda.bindings platform shim) | 26.12.00 | [mars-hpcc-rmm](skills/mars-hpcc-rmm/) |

#### Samples & Validation

| Framework | Description | Supported versions | Maintenance skill |
|---|---|---|---|
| [cuda-samples-mars](https://github.com/mzyuan-metax/cuda-samples-mars) | CUDA samples official set (12 branches = 6 versions × two states; coverage report) | 11.6 / 12.1 / 12.8 / 12.9 / 13.2 / main | [mars-hpcc-cuda-samples](skills/mars-hpcc-cuda-samples/) |

#### Scientific Computing & Bioinformatics

| Framework | Description | Supported versions | Maintenance skill |
|---|---|---|---|
| [gasal2-mars](https://github.com/mzyuan-metax/gasal2-mars) | GASAL2 GPU DNA/RNA alignment (zero kernel change; score parity 100/100) | main (106d94ee) | [mars-hpcc-gasal2](skills/mars-hpcc-gasal2/) |
| [ngia-mars](https://github.com/mzyuan-metax/ngia-mars) | nGIA sequence clustering (author-sample byte parity; 8 platform adaptations) | main (205e2443) | [mars-hpcc-ngia](skills/mars-hpcc-ngia/) |
| [autodock-gpu-mars](https://github.com/mzyuan-metax/autodock-gpu-mars) | AutoDock-GPU molecular docking (host zero change; oracle within 0.02 kcal/mol) | 1.6 | [mars-hpcc-autodock-gpu](skills/mars-hpcc-autodock-gpu/) |

## Directory Structure

| Directory | Description |
|---|---|
| [`skills/`](skills/) | general agent skill pack (80; see its README) |
| [`dsh/`](dsh/) | DSH plugin pack & skill-system experience notes |
| [`hpcc-dev/`](hpcc-dev/) | Mars HTHPCC development experience (pitfalls / decisions / retrospectives) |
| [`hpcc-ai/`](hpcc-ai/) | AI framework iteration history (vllm-mars, pytorch-mars) |
| [`workbuddy/`](workbuddy/) | workbuddy expert pack |
| [`org-profile/`](org-profile/) | organization facade authoritative source (syncs GitHub / Gitee org homepage; see AGENTS.md §12) |
| [`scripts/`](scripts/) | maintenance scripts (skill sanitize-sync, release tracking, org-profile sync) |
| [`AGENTS.md`](AGENTS.md) | repository conventions & rules |

## Disclaimer

The code in this repository is adapted from upstream open-source projects for research and
testing only. Users shall bear all risks including system exceptions, GPU hardware damage, data
loss, etc. The maintainers are not liable for any damages. By using this code, you agree to this
disclaimer.