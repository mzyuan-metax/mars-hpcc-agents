---
name: mars-hpcc-lmcache
description: 维护 lmcache-mars 仓库（LMCache LLM 推理 KV cache 管理层 0.5.4 → Mars HTHPCC）：中立 Python 源码零命名迁移、C++/CUDA 面经 cu-bridge、仅 2 处守护性适配（死代码/不可移植 PTX）、torch.cuda 可用即自动选 cuda 后端。触发词：lmcache-mars 维护、LMCache Mars、KV cache 管理移植、v1 缓存引擎、平台抽象层 DeviceSpec。
---

# mars-hpcc-lmcache —— lmcache-mars 仓库维护

> 维护 `mzyuan-metax/lmcache-mars`（tag v0.5.4）——LMCache（LLM 推理 KV cache 管理层，
> 降 TTFT 提吞吐；GPU/CPU/disk/S3 多级缓存，集成 vLLM/SGLang）0.5.4 移植。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/lmcache-mars（main 基线 + 0.5.4 版本分支；孤儿单提交，tag v0.5.4） |
| 上游 | LMCache tag v0.5.4（2026-08）；wheel 版本由 SETUPTOOLS_SCM_PRETEND_VERSION 承载 |
| Mars 版本标识 | `lmcache0.5.4-hpcc3.10.2.6`（PEP 440 文件名 `+lmcache0.5.4.hpcc3.10.2.6`，pip 显示回连字符形态，二者同义） |
| 目标栈 | htcore1000/1500；torch 基线 **2.13.1（H2D 修复版）**、triton 3.6、Python 3.12 |
| 工作树 | dsh-space `lmcache-mars-work/lmcache-mars/` |

## 依赖关系

**运行依赖**：Mars 版 torch（2.13.1 H2D 修复版）、triton、hcPyTorch（torch.cuda 命名空间）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机构建 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **无命名空间迁移需求**：上游为中立 Python 源码 + 标准 CUDA/C++ 扩展——
   Python 面**零改动**直接对齐；`mars-hpcc-convert` 本包未用到。
2. **C++/CUDA 面经 cu-bridge**（nvcc→cucc→htcc）构建。
3. **源码适配仅 2 处**（AGENTS.md §5.1/§5.2）：均为**死代码/不可移植 PTX 的守护性处理**。
4. **平台检测零改动**：目标栈 `torch.cuda` 可用 → 上游平台抽象层（DeviceSpec 注册表 +
   cuda/cpu 后端 + torch_ops 纯 torch 回退）自动选择 cuda 后端。

## 编译

Python 面 pip 安装 + C++/CUDA 扩展经 cu-bridge 构建；口径见工作树 AGENTS.md §4-5。

## 测试与验证

- 真机验证（缓存引擎/存储后端/集成层）；数据见工作树 AGENTS.md §6。

## SDK 兼容

torch 基线钉在 2.13.1（H2D 修复版）——torch 升级需先确认 H2D 修复是否上游化；
cu-bridge PTX 守护面（§5 两处）随 SDK 升级复核。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
