---
name: mars-hpcc-mooncake
description: 维护 mooncake-mars 仓库（Mooncake Transfer Engine KVCache 解耦架构数据传输库 v0.3.12 → Mars HTHPCC）：上游源码直移+构建系统适配（非符号重写）、主机侧 C++ g++ 直编、GPU 内存语义经 cu-bridge CUDA 兼容运行时、厂商专用传输后端移除、EP/PG 组件排除。触发词：mooncake-mars 维护、Mooncake Transfer Engine Mars、KVCache 传输引擎移植、stage 间传输后端。
---

# mars-hpcc-mooncake —— mooncake-mars 仓库维护

> 维护 `mzyuan-metax/mooncake-mars`（tag v0.3.12）——kvcache-ai/Mooncake（Apache-2.0）
> 的 **transfer engine 组件**面向 Mars HTHPCC 的源码移植（KVCache 中心化解耦架构数据传输库）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/mooncake-mars（main 基线 + v0.3.12 版本分支，与上游 tag 同名） |
| 上游 | kvcache-ai/Mooncake v0.3.12；wheel 包 `mooncake-transfer-engine` 0.3.12 |
| Mars 版本标识 | `mooncake-transfer-engine0.3.12-hpcc3.10.2.6`（PEP 440 实测 `+mooncake.transfer.engine0.3.12.hpcc3.10.2.6`，pip install/show 回读一致） |
| 目标栈 | htcore（X201=htcore1000 / X203=htcore1500） |
| 工作树 | dsh-space `mooncake-mars-work/mooncake-mars/` |

## 依赖关系

**运行依赖**：主机侧 C++ 运行时；GPU 内存语义经 **cu-bridge 的 CUDA 兼容运行时路径**。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机构建 |
| `mars-hpcc-sglang-omni` | 下游消费方（sglang-omni relay 的 mooncake 传输后端——当前休眠可选） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **上游源码直移 + 构建系统适配**（依赖前缀、选项门控），**非符号重写**。
2. **厂商专用后端移除**：上游可选的第三方 GPU 厂商专用传输/分配器后端（与该厂商 SDK
   绑定、Mars 平台不适用）已移除；Mars 移植走 CUDA 兼容运行时路径（cu-bridge）。
3. **EP/PG 组件排除**（独立组件，不在本移植范围）。
4. **核心为主机侧 C++**（g++ 直编）——设备编译面薄。
5. 路线决策与已知限制详见工作树 AGENTS.md §2/§7。

## 编译

CMake + g++ 直编（主机侧）+ cu-bridge CUDA 兼容路径；口径见工作树 AGENTS.md。

## 测试与验证

- 真机传输引擎验证（数据见工作树 AGENTS.md）；作为 sglang-omni relay 后端时走其 e2e。

## SDK 兼容

cu-bridge CUDA 兼容面随 SDK 升级复核；换 SDK 重跑传输验证。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
