# skills/ —— mars-hpcc 技能包存储

本目录是 DSH 技能包（`~/.dsh/skills/` 的 git 存档）的权威存储。每个子目录一个技能。

## 技能清单（19 个，2026-12-18）

### 迁移工具链（把沐曦 maca 资产迁到 Mars hpcc）

| 技能 | 状态 | 用途 |
|---|---|---|
| `mars-hpcc-convert` | ✅ 现行 | 通用 maca→hpcc 符号替换 CLI（scan/apply/verify），规则表驱动 |
| `mars-hpcc-vllm` | ✅ 现行 | vLLM 专属迁移管线：规则表+边界感知转换+孤儿分支发布约定 |
| `mars-hpcc-torch` | ✅ 现行 | 框架级（PyTorch 范式）移植方法论 S1~S7 + 验证门禁 |
| `mars-metax-vllm` | ✅ 现行 | 上游适配：vLLM 官方 → vLLM-metax（沐曦侧） |
| `mars-hpcc-offline-build` | ✅ 现行 | 离线真卡机 venv 编译 + 真卡功能测试 |
| `mars-metax-docker-image` | ✅ 现行 | 阿里云 ACR 镜像迁移（SSH 调度 + 命名规则 + 留痕） |
| `maca2hpcc` | ⚠️ 旧版 | 被 `mars-hpcc-convert` 取代，仅存档 |
| `mars` | ⚠️ 旧版 | 被 `mars-hpcc-vllm` 取代，仅存档 |
| `metax` | ⚠️ 旧版 | 被 `mars-metax-vllm` 取代，仅存档 |
| `offline-hpcc-build` | ⚠️ 旧版 | 被 `mars-hpcc-offline-build` 取代，仅存档 |
| `acr-image-migrate` | ⚠️ 旧版 | 被 `mars-metax-docker-image` 取代，仅存档 |

> ⚠️ 旧版技能与新技能触发词相同，**不要同时安装**；本机 `~/.dsh/skills/` 建议移除旧版。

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

## 安装方法（DSH）

```bash
# 安装全部现行技能（跳过旧版存档）
git clone git@github.com:mzyuan-metax/mars-hpcc-agents.git
cd mars-hpcc-agents/skills
for s in mars-hpcc-convert mars-hpcc-vllm mars-hpcc-torch mars-metax-vllm \
         mars-hpcc-offline-build mars-metax-docker-image \
         mars-hpcc-dev-overview mars-hpcc-dev-runtime mars-hpcc-dev-cpp \
         mars-hpcc-dev-frameworks mars-hpcc-dev-hccl mars-hpcc-dev-libraries \
         mars-hpcc-dev-apps mars-hpcc-dev-profiling; do
  cp -a "$s" ~/.dsh/skills/
done
# 新开会话生效；wsl 路径注意：Windows 侧访问 \\wsl$\... 或直接在本 WSL 内操作
```

含凭据的技能（`mars-metax-docker-image`）安装后需自建 `config.json`：
复制 `config.example.json` 填入真实配置（**该文件永不提交 git**）。

## 入库脱敏规则（强制）

1. 真实 `config.json` 一律不入库，只留 `config.example.json`；
2. 服务器/内网 IP 用 `<占位符>` 替换；
3. 脚本禁止硬编码密码默认值，凭据走环境变量；
4. 提交前扫描：`grep -rInE "([0-9]{1,3}\.){3}[0-9]{1,3}"` + password/token/secret 赋值检查。