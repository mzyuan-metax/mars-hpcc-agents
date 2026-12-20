---
name: mars-hpcc-hstu-attn
description: 维护 hstu-attn-mars（HSTU 层次序列转换注意力算子 1.0 → Mars HTHPCC，在建未发布）：参考包为预编译 native wheel 内核源不可得 → 保留 Python API 契约、内核以 hcTriton 重写 varlen 前向/后向（纯 Python py3-none-any）、厂商 wheel 实证反推语义 + 双轨验证。触发词：hstu-attn-mars、HSTU Mars、HSTU 注意力移植、hcTriton 重写内核、生成式推荐算子。
---

# mars-hpcc-hstu-attn —— hstu-attn-mars（在建）

> HSTU（Hierarchical Sequential Transduction Unit）注意力算子 1.0 → Mars HTHPCC。
> **状态：移植树完成（AGENTS.md 齐），GitHub 仓库未建**——建仓发布时按本技能执行。

## 仓库与发布约定（建仓时生效）

| 项 | 约定 |
|---|---|
| 仓库（待建） | mzyuan-metax/hstu-attn-mars（main + 1.0 版本分支） |
| Mars 版本标识 | `hstu_attn1.0-hpcc3.10.2.6`（setuptools 规范化后以 pip install 实测为准） |
| 目标栈 | htcore1000（X201） |
| 工作树 | dsh-space `hstu-port/hstu-attn-mars/` |

## 依赖关系

**运行依赖**：Mars 版 torch + hcTriton（内核运行时编译）——**纯 Python 包**
（py3-none-any），无 native extension、无 cu-bridge 依赖。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-dev-frameworks` | hcTriton 知识 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **参考包取证**：参考 HSTU attention 包为**预编译 native wheel**（CUDA 风格内核，厂商构建），
   **内核源不可得**——语义经厂商参考 wheel 实证反推（AGENTS.md §5 取证结论）。
2. **移植策略**：保留其 **Python API 契约**（函数签名、参数校验、错误文案、autograd 形态），
   内核以 **hcTriton 重写**为 varlen 前向/后向 Triton kernel。
3. **双轨验证**：vs fp32 torch 参考 + vs 厂商参考 oracle。

## 编译

纯 Python 构建（无设备编译链）。

## 测试与验证

- varlen 前向/后向真机验证（双轨判据）；数据见工作树 AGENTS.md。

## 待办（建仓发布时）

- [ ] 建 GitHub 仓库 + 孤儿单提交 + tag + Release（按 mars-hpcc-github 规范）
- [ ] 红线审计（厂商 wheel 取证内容不入仓）

## 关联

厂商 wheel 库在列 hstu_attn-1.0（S2 全系）——binary_only 备选路径存在；
本移植为源码轨（hcTriton 重写）。