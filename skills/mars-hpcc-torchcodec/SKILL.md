---
name: mars-hpcc-torchcodec
description: 维护 torchcodec-mars 仓库（pytorch/torchcodec 0.6.0 视频/音频解码库 → Mars HTHPCC）：native 层纯 C++ FFmpeg 绑定（g++ 直编无 .cu 无需 cu-bridge）、链接 SDK FFmpeg（libavcodec 58 → 库名后缀 4 三件套）、USE_HPCC 门控 2 文件适配、厂商参照 wheel 取证范围对齐。触发词：torchcodec-mars 维护、torchcodec Mars、FFmpeg 解码移植、libtorchcodec_core4、视频解码 Mars。
---

# mars-hpcc-torchcodec —— torchcodec-mars 仓库维护

> 维护 `mzyuan-metax/torchcodec-mars`（tag v0.6.0）——pytorch/torchcodec（视频/音频解码库）
> v0.6.0 源码级移植（非重写）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/torchcodec-mars（main 基线 + 0.6.0 版本分支） |
| Mars 版本标识 | `torchcodec0.6.0-hpcc3.10.2.6`；wheel 元数据经 PEP 440 规范化 `0.6.0+torchcodec0.6.0.hpcc3.10.2.6`（本地段 `-`→`.`）；`torchcodec.__version__` 保留 BUILD_VERSION 原样（连字符形态） |
| 目标栈 | htcore1000（X201）/ htcore1500（X203） |
| 测试记录 | mars-hpcc-ops 仓库 torchcodec 目录 |

## 依赖关系

**运行依赖**：Mars 版 torch；**SDK FFmpeg（n4.4.3，libavcodec 58）**。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 厂商 wheel 取证四件套 + 路线决策树 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **native 层纯 C++ FFmpeg 绑定**：g++ 直编，**无 .cu 源码、无需 cu-bridge 编译**；
   链接 SDK FFmpeg——库名后缀随 libavcodec 大版本（58 → `4`）：`libtorchcodec_core4.so`
   等三件套（与上游命名机制一致）。
2. **适配集中在 2 个文件**（`USE_HPCC` 门控）——无符号级转换（上游源码即目标栈口径，
   无 rules.json 条目）。
3. **厂商参照 wheel 取证结论（范围对齐依据）**：纯 CPU FFmpeg 软解 + NVDEC/NPP 路径
   编译保留但断言关闭、无 VPU 集成、显式链接 libruntime_cu/libhcruntime——本移植与之一一对应。

## 编译

g++ 直编 native 三件套 + Python 包（无 cu-bridge）；构建口径见工作树 AGENTS.md §4。

## 测试与验证

- 解码功能验证（视频/音频路径）；测试记录入 mars-hpcc-ops 仓库。

## SDK 兼容

换 SDK 复核：FFmpeg 版本（libavcodec 大版本 → 库名后缀机制）、libruntime_cu/libhcruntime
链接面；重跑解码验证。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
