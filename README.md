# mars-hpcc-agents

Mars HTHPCC 生态的 Agent 技能与经验仓库：DSH 技能包存储、开发经验总结、AI 框架（vllm-mars / pytorch-mars）迭代记录。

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

## 更新记录

- **v0.1.0（2026-12-18）**：初始版本。14 个现行技能 + 5 个存档；DSH 技能经验总结；hpcc-dev 关键经验；hpcc-ai 迭代历史。全部入库前已脱敏。

## 安全

本仓库不含任何真实凭据；服务器地址、密码一律为占位符。真实配置仅存于使用者本机（`~/.dsh/skills/<技能>/config.json`），永不提交。