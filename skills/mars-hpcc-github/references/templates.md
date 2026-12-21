# templates.md —— README / AGENTS.md / commit / Release notes 模板

> 配套 SKILL.md §1–§6。所有模板默认满足总铁律：零厂商标识、零运维信息；
> commit 与 release notes 正文额外满足**零版本号、零 GPU 型号标识**（SKILL.md §0.2/§0.6）。
> 仓库描述（About）模板见 §5（2026-12-21 修订：**不含 GPU 型号**）。

## 1. README.md 模板（七节规范，2026-12-19）

````markdown
# <repo-name>

## 概述

<参考是做什么的、解决什么问题——取材对应开源仓库（上游 README 定位段）；
上游没有的，根据项目作用生成。2–4 句。>

> 上游源：[<org>/<repo>](https://github.com/<org>/<repo>)（<许可证>）。
> **Mars 版本**：`<框架名称><框架版本>-hpcc<SDK版本>`（如 `torch2.15-hpcc3.10.2.6`）——
> 本仓发布版本标识；其余版本线信息见 tags 与 [AGENTS.md](AGENTS.md)。

## 特性

**支持**：
- <支持项逐条：功能/算子/格式/模型/接口，与上游能力对齐的写明版本范围>

**不支持 / 已知限制**：
- <不支持项与限制逐条（简列；细节在 AGENTS.md）>

**分支与版本特性**：

| 分支 | 版本 | 特性要点 |
|---|---|---|
| `main` | <上游版本> | <当前版本线特性> |
| `<版本分支>` | <上游版本> | <该分支特性> |

## 编译

前置条件：<一句级前置（SDK/工具链/依赖概述；完整环境与包装目录在 AGENTS.md）>

```bash
<核心编译命令，最短可跑路径>
```

完整构建环境、依赖与实机注意事项见 [AGENTS.md](AGENTS.md)。

## 验证

```bash
<测试命令>
```

测试条件：<硬件（Mars GPU）/环境/数据条件；逐项测试数据在 AGENTS.md>

## 运行

```bash
<部署/运行命令>
```

- Demo 案例：<demo 运行方式/示例命令>
- 模型：<支持/验证过的模型>
- 算子性能：<性能概要；算子专项见 [OPS.md](OPS.md)（如有）>

## Release 情况

各版本以 tag 发布，预编译 wheel 见附件；见 [Releases](../../releases) 页。
许可与引用：见 [LICENSE](LICENSE)（<上游许可证>）；若对您的研究有帮助，请引用原始工作
（bibtex 可留）。

## Disclaimer / 免责声明

本仓库代码基于上游开源项目适配修改，仅供研究测试使用。运行产生的任何系统异常、GPU 硬件损坏、数据丢失等风险，均由使用者自行承担，仓库维护者不承担相关责任。使用即表示同意本声明。联系邮箱：labelnet@foxmail.com。

The code in this repository is adapted from upstream open-source projects for research and testing only. Users shall bear all risks including system exceptions, GPU hardware damage, data loss, etc. The maintainers are not liable for any damages. By using this code, you agree to this disclaimer. Contact: labelnet@foxmail.com.
````

> **免责条款为固定文案**（置 README 最末，**含联系邮箱 labelnet@foxmail.com**）：
> 措辞不得增删改、不得移除；已核验不含厂商标识/GPU 型号/版本号，不违反总铁律。

**专项文档引用**：算子相关内容可新建 `OPS.md`（算子清单/性能/使用），README「运行」节引用之；
其余专项（部署、调优）同理拆文档，由 AGENTS.md 汇总索引。

**仍属 AGENTS.md / 专项文档（不写进 README）**：环境变量全量 export 块、编译踩坑说明、
逐项测试数据、wheel 大小表、内网/SDK 内部路径、CI 徽章/工作流引用、厂商标识、
GPU 型号/架构编号（X201/htcore1000 等→泛称 "Mars GPU"）、多处版本号堆砌。

## 2. AGENTS.md 模板（八节骨架）

````markdown
# AGENTS.md — <repo-name>

> 面向 AI agent 与开发者：本仓库是什么、如何编译与测试、迁移概要，以及实机关键坑。
> 本文件不含厂商源码细节与运维凭据。

## 1. 仓库概述

- **项目**：<上游项目>，内部版本 **<版本线>**（见 <版本文件路径>）。
- **Mars 版本**：`<框架名称><框架版本>-hpcc<SDK版本>`（如 `torch2.15-hpcc3.10.2.6`）。
- **目标栈**：Mars HTHPCC（hpcc），GPU 架构 `htcore<xxx>`。
- **迁移概要**：<一段话：命名迁移/后端适配/原生重写，而非重写>。
- **分支**：`main`（基线）+ `<version>`（版本分支）。

## 2. 迁移规则与工具（固化在技能，本文件不赘列）

- **转换 CLI**：`mars-hpcc-convert` 技能（scan / apply / verify）。
- **权威规则表**：`mars-hpcc-vllm` 技能 `references/rules.json`。
- **本包迁移案例**：<本地技能案例文件名，若有>。

## 3. 目录结构

- `path/` — 一句话说明
- ...

## 4. 构建指南

### 4.1 前置（SDK / torch / 工具链）
### 4.2 环境变量（完整 export 块）
### 4.3 编译器包装目录（如需 cu-bridge wrapper）
### 4.4 构建步骤（命令 + 产物）
### 4.5 内存/资源提示（实机踩坑）

## 5. 已知问题与规避（实机编译总结）

1. **<现象>** → 规避：<做法>。
2. ...

## 6. 验证状态（真卡已完成）

- ✅ <迁移/编译/测试逐项结论，含关键数字>

## 7. 已知限制 / 边界

- <硬件门控 / 功能缺口 / 回退路径 / 取证结论，调用方须知>

## 8. 相关技能

- `mars-hpcc-convert` / `mars-hpcc-offline-build` / ...（仅名字，技能不随仓推送）
````

## 3. Release notes 模板

**标题**（版本唯一允许出现处）：`v<X.Y.Z>` 或 `v<X.Y.Z> — Mars HTHPCC port`

**正文模板**（≤3 句；禁：版本号、厂商标识、CI/徽章引用、GPU 型号编号）：

```
<上游项目> 的 Mars HTHPCC 移植版（<一句话能力定位，如：量化注意力/稀疏注意力>）。
在 Mars GPU 上完成构建与功能验证，附件为预编译 wheel。
构建说明见 README，注意事项与已知限制见 AGENTS.md。
```

**附件 wheel**：本地版本段用 mars 版本标识（SKILL.md §3），如
`torch-2.15.0+torch2.15-hpcc3.10.2.6-...whl`；正文仍不写版本号。

**好/坏对照**：

| 判定 | 示例 | 原因 |
|---|---|---|
| ✅ | `SageAttention (quantized attention: int8 QK / fp8 PV paths) for Mars HTHPCC. Built and functionally tested on Mars GPU.` | 无版本号、无厂商标识、≤3 句 |
| ❌ | `SageAttention 2.0.1 for MACA 3.10.2.6 / torch 2.13, migrated from MetaX ...` | 版本号 ×3 + 厂商标识 |
| ❌ | 大段 changelog / 迁移细节 / 基线 commit 说明 | 细节归 AGENTS.md 与台账 |

## 4. commit message 速查

| 场景 | 模板 | 例 |
|---|---|---|
| 移植导入（孤儿单提交） | `Port <Project> to Mars HTHPCC` | `Port FlashAttention to Mars HTHPCC` |
| 文档 | `docs: <祈使句>` | `docs: standardize README` |
| 修复 | `fix: <祈使句>` | `fix: guard fp8 path on unsupported arch` |
| 杂务 | `chore: <祈使句>` | `chore: remove CI configs` |
| 重构/测试/构建 | `refactor:` / `test:` / `build:` … | `test: add e2e generation check` |

共同约束：≤50 字符（硬限 72）、祈使句、无句号结尾、无版本号、无厂商标识、
无 GPU 型号/架构编号（X201/htcore1000 等）、无 CI/徽章/工作流引用、
无 body（除非必要——body 空一行起、72 字符换行、只讲 what/why）。

## 5. 仓库描述（About）模板（2026-12-21 修订）

```
<开源仓库名称> on Mars HTHPCC Platform
```

例：`llama.cpp on Mars HTHPCC Platform`、`PyTorch on Mars HTHPCC Platform`。

- **不含 GPU 型号**：旧模板尾部 `, supports X201 and X203 GPUs` 已废除（SKILL.md §0.6/§4.2）；
  项目仓库及其元数据（含 About、Projects 条目）一律不出现 X 系型号，泛称 Mars GPU。
- 无厂商标识、无运维信息（SKILL.md §0.1/§0.4）。
- 设置：`PATCH /repos/mzyuan-metax/{repo} {"description": "..."}`，设置后回读核验。
