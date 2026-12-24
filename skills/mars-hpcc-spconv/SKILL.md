---
name: mars-hpcc-spconv
description: 维护 spconv-mars 仓库（SpConv 2.1.0 空间稀疏卷积库 → Mars HTHPCC）：pccm/cumm 代码生成架构与目标栈不兼容（直接构建否决）→ 纯 PyTorch 原语后端重写 backend.py、行为契约取证（oracle 对拍）、Python API 层零改动。触发词：spconv-mars 维护、SpConv Mars、稀疏卷积移植、backend.py 重写、SECOND VoxelNet CenterPoint。
---

# mars-hpcc-spconv —— spconv-mars 仓库维护

> 维护 `mzyuan-metax/spconv-mars`（tag v2.1.0）——traveller59/spconv 空间稀疏卷积库
> （3D 检测域：SECOND/VoxelNet/CenterPoint 模型族的稀疏算子面，Apache 2.0）→ Mars HTHPCC。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/spconv-mars（main 基线 + 2.1.0 版本分支；孤儿单提交，tag v2.1.0） |
| Mars 版本标识 | `spconv2.1.0-hpcc3.10.2.6`（README 版本线 / wheel 本地版本段 / AGENTS 三处一致） |
| 移植形态 | **纯 PyTorch 原语后端**（spconv/backend.py 替换编译扩展）——无编译扩展、无 JIT、无架构相关内核 |
| 测试记录 | mars-hpcc-ops 仓库 spconv 目录 |

## 依赖关系

**运行依赖**：Mars 版 torch（纯 PyTorch 原语后端——无需设备编译链）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | §7.2 厂商 wheel 取证四件套 + 路线决策树方法论 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（路线决策）

**不是符号盲替换型迁移**：上游 2.1.0 的 pccm/cumm 代码生成架构与目标栈编译链不兼容，
**直接构建路线已否决**。实际方法：

1. **行为契约取证**：对目标 wheel 解包，勘察模块清单、native 扩展符号面、Python API 面、
   kernel map 数据结构（out_in_map 形状/方向/填充约定），以同输入 oracle 对拍确定语义
   （gather-GEMM 配对、权重展开序、转置映射）。
2. **纯 PyTorch 后端重写**：按契约实现 `spconv/backend.py` 全部函数签名——kmap 构建 /
   implicit-GEMM 前向与反向 / 池化 / 体素化 / 稠密化 / 哈希工具 / CPU 参考路径——
   **保持调用方（Python API 层）零改动**。
3. **双轨验证**：vs 独立稠密卷积参考 + vs 行为契约参考实现；fp32 严格路径与 fp16 路径
   分别对拍。

## 编译

纯 Python 包（无编译扩展）——pip 安装即用；Python API 层上游原样。

## 测试与验证

- 双轨对拍（稠密参考 + 行为契约参考）；数据见工作树 AGENTS.md §6。
- 测试记录入 mars-hpcc-ops 仓库。

## SDK 兼容

纯 PyTorch 后端随 torch 走，无 SDK 编译面；换 torch 版本重跑双轨对拍即可。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
