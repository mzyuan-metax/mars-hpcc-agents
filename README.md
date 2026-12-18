# mars-hpcc-agents

Mars HTHPCC 生态的 Agent 技能与经验仓库：DSH 技能包存储、开发经验总结、AI 框架（xxx-mars）移植迭代记录。

## 目录结构

| 目录 | 说明 |
|---|---|
| [`skills/`](skills/) | DSH 技能包（14 个，清单见其 README） |
| [`dsh/`](dsh/) | DSH 插件包与技能体系经验总结 |
| [`hpcc-dev/`](hpcc-dev/) | Mars HTHPCC 开发经验（坑 / 决策 / 复盘） |
| [`hpcc-ai/`](hpcc-ai/) | AI 框架迭代历史（vllm-mars、pytorch-mars） |
| [`workbuddy/`](workbuddy/) | workbuddy 专家包 |
| [`AGENTS.md`](AGENTS.md) | 仓库约定与规则 |

## 安装（DSH）

把技能包复制到 DSH 技能目录 `~/.dsh/skills/`，新开会话生效。

**方式一：命令行**

```bash
git clone git@github.com:mzyuan-metax/mars-hpcc-agents.git
cp -a mars-hpcc-agents/skills/mars-hpcc-* mars-hpcc-agents/skills/mars-metax-* ~/.dsh/skills/
```

**方式二：提示词**（复制给 Agent 平台）

```text
克隆 github.com/mzyuan-metax/mars-hpcc-agents，把 skills/ 下的 mars-hpcc-* 和 mars-metax-* 目录复制到 ~/.dsh/skills/，新会话生效。
```

共安装 14 个技能，清单见 [skills/README.md](skills/README.md)。
其中 `mars-metax-docker-image` 需补配置：复制其 `config.example.json` 为 `config.json` 填入真实凭据（勿提交 git）。

## 已支持的 AI 框架

### 已发布（Release/tag 已核实，2026-12-18）

| 框架 | 简要说明 | 已支持版本 |
|---|---|---|
| [pytorch-mars](https://github.com/mzyuan-metax/pytorch-mars) | PyTorch 主框架 | 2.0.0 / 2.4.0 / 2.6.0 / 2.8.0 / 2.10.0 / 2.13.0 |
| [vLLM-mars](https://github.com/mzyuan-metax/vLLM-mars) | vLLM 推理引擎 | 0.30.0 / 0.32.0 / 0.35.0 |
| [vllm-omni-mars](https://github.com/mzyuan-metax/vllm-omni-mars) | vLLM Omni 多模态插件 | 0.30.0 / 0.32.0 |
| [sglang-mars](https://github.com/mzyuan-metax/sglang-mars) | SGLang 推理框架 | 0.5.14 |
| [triton-mars](https://github.com/mzyuan-metax/triton-mars) | Triton 编译器与 kernel 语言 | 3.6 / 3.9 |
| [flash-attention-mars](https://github.com/mzyuan-metax/flash-attention-mars) | FlashAttention-2 注意力算子 | 2.6.3 |
| [torchvision-mars](https://github.com/mzyuan-metax/torchvision-mars) | torchvision 扩展库 | 0.25.0 |
| [torchaudio-mars](https://github.com/mzyuan-metax/torchaudio-mars) | torchaudio 扩展库 | 2.4.1 |
| [apex-mars](https://github.com/mzyuan-metax/apex-mars) | Apex 融合优化器扩展 | 0.1 |
| [causal-conv1d-mars](https://github.com/mzyuan-metax/causal-conv1d-mars) | 因果卷积 1D 算子 | 1.7.0 |
| [block-sparse-attn-mars](https://github.com/mzyuan-metax/block-sparse-attn-mars) | 块稀疏注意力算子 | 0.0.2 |
| [fast-hadamard-transform-mars](https://github.com/mzyuan-metax/fast-hadamard-transform-mars) | 快速 Hadamard 变换算子 | 1.1.0 |
| [tilelang-mars](https://github.com/mzyuan-metax/tilelang-mars) | TileLang kernel DSL | 0.1.13 |
| [tileops-mars](https://github.com/mzyuan-metax/tileops-mars) | TileOPs 算子库 | 0.1.0 |
| [tvm-mars](https://github.com/mzyuan-metax/tvm-mars) | TVM 编译器栈 | 0.18 / 0.27 |
| [hcoplib](https://github.com/mzyuan-metax/hcoplib) | 预编译算子库 | 0.4.17 |

### 进行中 / 已定论

| 框架 | 状态 |
|---|---|
| [flash-prefill-mars](https://github.com/mzyuan-metax/flash-prefill-mars) / flash-moba / mamba-ssm | 🔄 移植进行中 |
| [flash-mla-mars](https://github.com/mzyuan-metax/flash-mla-mars) | 源码已适配，构建测试待确认 |
| flash-attn-3 | ❌ ISA 级不兼容，待厂商私有组件 |
| flash-kda | ❌ SM90 结构性不兼容，不发布 |

wheel 版本戳约定：`+mars<HPCC SDK 版本>`（如 `+mars3.10.2.6`）。各框架移植/编译/测试/发布详情见 [hpcc-ai/frameworks-status.md](hpcc-ai/frameworks-status.md)。