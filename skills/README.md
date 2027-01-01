# skills/ —— mars-hpcc 技能包存储

通用 Agent 技能包（SKILL.md 标准格式，平台无关），本机适配 DSH（`~/.dsh/skills/`），本目录为其权威存储。每个子目录一个技能。

## 技能清单（82 个，2027-01-01）

### 迁移工具链（把沐曦 maca 资产迁到 Mars hpcc）

| 技能 | 用途 |
|---|---|
| `mars-hpcc-convert` | 通用 maca→hpcc 符号替换 CLI（scan/apply/verify），规则表驱动 |
| `mars-hpcc-vllm` | vLLM 专属迁移管线：规则表+边界感知转换+孤儿分支发布约定 |
| `mars-hpcc-torch` | 框架级（PyTorch 范式）移植方法论 S1~S7 + 验证门禁 |
| `mars-metax-vllm` | 上游适配：vLLM 官方 → vLLM-metax（沐曦侧） |
| `mars-hpcc-offline-build` | 离线真卡机 venv 编译 + 真卡功能测试 |
| `mars-hpcc-audit` | 审计规范与门禁技能：策略/判定/误报判例库/审计 ledger/RSI 反哺，以 `audit.sh` 与 `sync-sanitize.sh` 为确定性执行引擎 |
| `mars-metax-docker-image` | 阿里云 ACR 镜像迁移（SSH 调度 + 命名规则 + 留痕） |
| `mars-hpcc-docker` | 推理 Docker 镜像构建与发布（air-gapped 离线构建 + 真卡验证门禁 + crane 推 ACR + tag 命名约定） |
| `mars-hpcc-llamacpp` | llama.cpp → llama.cpp-mars：GGML_USE_HIP+GGML_USE_HPCC 双宏 shim、手工 htcc/CMake 双构建路径、HF→GGUF 量化管线、验证门禁与发布约定 |

> 更名历史：`maca2hpcc`→`mars-hpcc-convert`、`mars`→`mars-hpcc-vllm`、`metax`→`mars-metax-vllm`、
> `offline-hpcc-build`→`mars-hpcc-offline-build`、`acr-image-migrate`→`mars-metax-docker-image`。
> 旧版目录已删除，需要时从 git 历史恢复（初始提交 929e8fe）。

### 仓库维护技能（一仓一技能：依赖关系 / 移植经验 / 编译 / 测试 / 更新说明）

> pytorch-mars、vLLM-mars、llama.cpp-mars 的维护技能即上表的
> `mars-hpcc-torch` / `mars-hpcc-vllm` / `mars-hpcc-llamacpp`；其余仓库各有一个：

| 技能 | 维护仓库 |
|---|---|
| `mars-hpcc-flash-attention` | flash-attention-mars（含 fa-subs 4 子包） |
| `mars-hpcc-flash-prefill` | flash-prefill-mars |
| `mars-hpcc-causal-conv1d` | causal-conv1d-mars |
| `mars-hpcc-fast-hadamard` | fast-hadamard-transform-mars |
| `mars-hpcc-block-sparse-attn` | block-sparse-attn-mars |
| `mars-hpcc-torchvision` | torchvision-mars |
| `mars-hpcc-torchaudio` | torchaudio-mars |
| `mars-hpcc-apex` | apex-mars |
| `mars-hpcc-hcoplib` | hcoplib |
| `mars-hpcc-triton` | triton-mars（3.6 / 3.9 双线） |
| `mars-hpcc-tilelang` | tilelang-mars |
| `mars-hpcc-tileops` | tileops-mars |
| `mars-hctlass-dsl` | mars-hctlass-dsl（CuTeDSL 风格 kernel DSL + fa4 FA4 API 子包，FA4 谱系起点） |
| `mars-hpcc-tvm` | tvm-mars（0.18 / 0.27 双线） |
| `mars-hpcc-sglang` | sglang-mars |
| `mars-hpcc-vllm-omni` | vllm-omni-mars |
| `mars-hpcc-flash-attn-3` | flash-attn-3-mars（FA3 Python API 适配层） |
| `mars-hpcc-flash-mla` | flash-mla-mars |
| `mars-hpcc-flash-moba` | flash-moba-mars |
| `mars-hpcc-flash-kda` | flash-kda-mars（纯 Python 实现轨） |
| `mars-hpcc-mamba-ssm` | mamba-ssm-mars |
| `mars-hpcc-flash-linear-attention` | flash-linear-attention-mars |
| `mars-hpcc-qwen-sparse-attn` | qwen-sparse-attn-mars |
| `mars-hpcc-flagtree` | flagtree-mars |
| `mars-hpcc-deep-ep` | deep-ep-mars |
| `mars-hpcc-sglang-omni` | sglang-omni-mars |
| `mars-hpcc-spconv` | spconv-mars |
| `mars-hpcc-torchcodec` | torchcodec-mars |
| `mars-hpcc-xformers` | xformers-mars |
| `mars-hpcc-deep-gemm` | deep-gemm-mars |
| `mars-hpcc-deepinfer` | deepinfer-mars（TileLang kernel 集 + DeepSelect TopK，Phase 1 kernel 提取） |
| `mars-hpcc-ggml` | ggml-mars |
| `mars-hpcc-hstu-attn` | hstu-attn-mars |
| `mars-hpcc-flashinfer` | flashinfer-mars |
| `mars-hpcc-lmcache` | lmcache-mars |
| `mars-hpcc-mooncake` | mooncake-mars |
| `mars-hpcc-pynvml` | pynvml-mars |
| `mars-hpcc-bitsandbytes` | bitsandbytes-mars |
| `mars-hpcc-ollama` | ollama-mars |
| `mars-hpcc-onnxruntime` | onnxruntime-mars |
| `mars-hpcc-triton-server` | triton-inference-server-mars |
| `mars-hpcc-tvm-ffi` | tvm-ffi-mars |
| `mars-hpcc-llvm` | llvm-mars（三版本线） |
| `mars-hpcc-sageattention` | sageattention-mars |
| `mars-hpcc-spargeattention` | spargeattn-mars |
| `mars-hpcc-cv-cuda` | cv-cuda-mars |
| `mars-hpcc-deepjit` | deepjit-mars |
| `mars-hpcc-transformer-engine` | transformer-engine-mars |
| `mars-hpcc-cuda-samples` | cuda-samples-mars |
| `mars-hpcc-diffsynth` | DiffSynth-Studio-mars |
| `mars-hpcc-cupy` | cupy-mars（14.3.0 主线 / 12.0 对齐线） |
| `mars-hpcc-faiss` | faiss-mars（CPU + GPU 源码自建双路线） |
| `mars-hpcc-flash-attn-4` | flash-attn-4-mars |
| `mars-hpcc-rmm` | rmm-mars |
| `mars-hpcc-ctranslate2` | ctranslate2-mars |
| `mars-hpcc-whisperx` | whisperx-mars |
| `mars-hpcc-cugraph` | cugraph-mars |
| `mars-hpcc-cuml` | cuml-mars |
| `mars-hpcc-raft` | raft-mars |
| `mars-hpcc-pyg` | pyg-mars |
| `mars-hpcc-gasal2` | gasal2-mars |
| `mars-hpcc-ngia` | ngia-mars |
| `mars-hpcc-autodock-gpu` | autodock-gpu-mars |
| `mars-hpcc-cudf` | cudf-mars |
| `mars-hpcc-sdk-patches` | mars-hpcc-sdk-patches（SDK 边界修复与补丁库，独立版本线） |

### 平台开发知识库（mars-hpcc-dev-*，Mars X201 / HTHPCC 3.10.2.6 真机校准）

| 技能 | 内容 |
|---|---|
| `mars-hpcc-dev-overview` | 软件栈总览、驱动/SDK 安装、ht-smi 等平台工具、hc→cuda 命名对照 |
| `mars-hpcc-dev-runtime` | hc_runtime API 全量参考（15 模块 181 API，含真机校准） |
| `mars-hpcc-dev-cpp` | 设备端 C++ 语言扩展与 Cooperative Groups |
| `mars-hpcc-dev-frameworks` | hcPyTorch / hcApex / hcTriton 适配与调优 |
| `mars-hpcc-dev-hccl` | HCCL 集合通信（API/分布式/调试/HCCL_* 环境变量） |
| `mars-hpcc-dev-libraries` | hcBLAS/hcDNN/hcFFT 等计算库与算子库 |
| `mars-hpcc-dev-apps` | 应用开发与部署（HpccRT、推理栈、VPU/FFmpeg、科学计算） |
| `mars-hpcc-dev-profiling` | hcProfiler / hcTracer 性能分析与调试 |

### 硬件产品规格（产品规格书 V02 摘要）

| 技能 | 用途 |
|---|---|
| `mars-hpcc-gpu-specs` | X201（PCIe 卡，htcore1000）/ X203（OAM1.5 / OAM2.0 模块，htcore1500）产品规格速查：算力（含 INT4 量化 AWQ/W4A16/GPTQ-INT4）、显存、功耗供电、MarsLink 互联、散热与过温保护、订购料号与选型对照；另含 CUDA kernel 移植与调优优化指南 |

### GitHub 发布规范（移植仓库通用）

| 技能 | 用途 |
|---|---|
| `mars-hpcc-github` | GitHub 侧规范：commit 极简、Release notes、mars 版本命名、README/AGENTS.md 分工、禁串红线审计、secret-scanning 误报清洗、发布工具链（audit/gh_api/gh_upload 脚本） |

## 安装方法（DSH）

```bash
git clone git@github.com:mzyuan-metax/mars-hpcc-agents.git
cp -a mars-hpcc-agents/skills/mars-hpcc-* mars-hpcc-agents/skills/mars-metax-* ~/.dsh/skills/
# 新开会话生效
```

含凭据的技能（`mars-metax-docker-image`）安装后需自建 `config.json`：
复制 `config.example.json` 填入真实配置（**该文件永不提交 git**）。

## 入库脱敏规则（强制）

1. 真实 `config.json` 一律不入库，只留 `config.example.json`；
2. 服务器/内网 IP 用 `<占位符>` 替换；
3. 脚本禁止硬编码密码默认值，凭据走环境变量；
4. 提交前扫描：`grep -rInE "([0-9]{1,3}\.){3}[0-9]{1,3}"` + password/token/secret 赋值检查。
