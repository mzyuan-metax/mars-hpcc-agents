# mars-hpcc-agents

Mars HTHPCC 生态的 Agent 技能与经验仓库：DSH 技能包存储、开发经验总结、AI 框架（xxx-mars）移植迭代记录。

## 目录结构

| 目录 | 说明 |
|---|---|
| [`skills/`](skills/) | DSH 技能包：14 个现行 + 5 个旧版存档 |
| [`dsh/`](dsh/) | DSH 插件包与技能体系经验总结 |
| [`hpcc-dev/`](hpcc-dev/) | Mars HTHPCC 开发经验（坑 / 决策 / 复盘） |
| [`hpcc-ai/`](hpcc-ai/) | AI 框架迭代历史（vllm-mars、pytorch-mars） |
| [`workbuddy/`](workbuddy/) | workbuddy 专家包 |
| [`AGENTS.md`](AGENTS.md) | 仓库约定与规则 |

## 安装（DSH）

```bash
git clone git@github.com:mzyuan-metax/mars-hpcc-agents.git
cp -a mars-hpcc-agents/skills/mars-hpcc-* mars-hpcc-agents/skills/mars-metax-* ~/.dsh/skills/
```

新开会话生效。skills/ 下的旧版（maca2hpcc、mars、metax、offline-hpcc-build、acr-image-migrate）仅为存档，不安装。

**提示词版**（复制给 Agent 平台）：

```text
克隆 github.com/mzyuan-metax/mars-hpcc-agents，把 skills/ 下的 mars-hpcc-* 和 mars-metax-* 目录复制到 ~/.dsh/skills/，新会话生效。
```

需要配置的技能：`mars-metax-docker-image` 安装后复制 `config.example.json` 为 `config.json` 填入真实配置（勿提交 git）。

## 核心结论

Mars HTHPCC 与沐曦 MXMACA 同源同构，唯一差异是命名空间前缀（mc/mx/maca → hc/ht/hpcc）；迁移 = 系统化命名替换 + 构建对齐 + 门禁验证。技能分工详见 [skills/README.md](skills/README.md)。

## 已支持的 AI 框架

### 已发布（Release/tag 已核实，2026-12-18）

| 框架 | 简要说明 | 已支持版本 |
|---|---|---|
| pytorch-mars | PyTorch 主框架移植（保留 torch.cuda 命名空间，cu-bridge 构建链） | 2.0.0 / 2.4.0 / 2.6.0 / 2.8.0 / 2.10.0 / 2.13.0 |
| vLLM-mars | vLLM 推理引擎（FA2 路径；真实权重 e2e + MTP 投机解码已验证） | 0.30.0 / 0.32.0 / 0.35.0 |
| vllm-omni-mars | vLLM Omni 多模态插件（须配套时代一致 host 独立 venv） | 0.30.0 / 0.32.0 |
| sglang-mars | SGLang 推理框架（纯 Python 插件形态，生成/对话接口已验证） | 0.5.14 |
| triton-mars | Triton 编译器与 kernel 语言（3.9 自 pin LLVM 24-git 方案） | 3.6 / 3.9 |
| flash-attention-mars | FlashAttention-2 注意力算子 | 2.6.3（另有 2.25.2 分支） |
| torchvision-mars | torchvision 生态扩展（三扩展全后端） | 0.25.0 |
| torchaudio-mars | torchaudio 生态扩展（8 库，CUCTC 与参考一致） | 2.4.1 |
| apex-mars | NVIDIA Apex 融合优化器扩展（12 扩展） | 0.1 |
| causal-conv1d-mars | 因果卷积 1D 算子（Mamba 生态） | 1.7.0 |
| block-sparse-attn-mars | 块稀疏注意力（htcore MMA 执行模型深度移植，非改名） | 0.0.2 |
| fast-hadamard-transform-mars | 快速 Hadamard 变换算子 | 1.1.0 |
| tilelang-mars | TileLang kernel DSL | 0.1.13 |
| tileops-mars | TileOPs 算子库 | 0.1.0 |
| tvm-mars | TVM 编译器栈（双线维护） | 0.18 / 0.27 |
| hcoplib | 预编译算子库（vLLM/SGLang/LMDeploy 推理依赖，abi3） | 0.4.17 |

### 进行中 / 已定论

| 框架 | 状态 |
|---|---|
| flash-moba 2.0.0 / flash-prefill 1.0 / mamba-ssm 2.2.4 | 🔄 移植进行中（S2 批次） |
| flash-mla 1.0.1 | 源码已适配，构建/测试待确认 |
| flash-attn-3（FA3/FA4） | ❌ ISA 级不兼容（wgmma/TMA 为 X201 硬件缺失）；最短路径=向厂商索取私有 flash_attn_3 组件；缺口分析见 flash-attn-3-mars-work/FA3_GAP_ANALYSIS.md |
| flash-kda 0.0.1 | ❌ SM90 TMA+WGMMA 结构性不兼容，不发布；唯一出路=htcore 原生重写（超移植范围） |

wheel 版本戳约定：`+mars<HPCC SDK 版本>`（如 `+mars3.10.2.6`）。各框架移植/编译/测试/发布详情见 [hpcc-ai/frameworks-status.md](hpcc-ai/frameworks-status.md)。

## 更新记录

- **2026-12-18（二）**：README 新增「已支持的 AI 框架」清单（16 个已发布 + 4 个进行中/定论），含版本戳约定。
- **v0.1.0（2026-12-18）**：初始版本。14 个现行技能 + 5 个存档；DSH 技能经验总结；hpcc-dev 关键经验；hpcc-ai 迭代历史。全部入库前已脱敏。

## 安全

本仓库不含任何真实凭据；服务器地址、密码一律为占位符。真实配置仅存于使用者本机（`~/.dsh/skills/<技能>/config.json`），永不提交。