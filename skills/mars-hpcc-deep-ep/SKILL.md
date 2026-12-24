---
name: mars-hpcc-deep-ep
description: 维护 deep-ep-mars 仓库（DeepEP 1.0.0 MoE 专家并行通信库 → Mars HTHPCC）：设备侧 IPC 队列在本硬件实证死锁（运行时语义约束）→ 交付 torch.distributed/HCCL 编排式等价实现（all_to_all_single uint8 payload）、布局契约对齐上游 intranode、wheel 包名保持 deep_ep。触发词：deep-ep-mars 维护、DeepEP Mars、dispatch combine 移植、MoE 专家并行通信、HCCL 编排式实现。
---

# mars-hpcc-deep-ep —— deep-ep-mars 仓库维护

> 维护 `mzyuan-metax/deep-ep-mars`（tag v1.0.0）——DeepEP 1.0.0（MoE 专家并行通信库：
> dispatch/combine all-to-all）→ Mars HTHPCC 源码移植。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/deep-ep-mars（main 基线 + 1.0.0 版本分支；孤儿单提交，tag v1.0.0） |
| wheel 包名 | 保持上游 `deep_ep` 不变 |
| Mars 版本标识 | `deep_ep1.0.0-hpcc3.10.2.6`（PEP 427 规范化呈现 `deep.ep1.0.0.hpcc3.10.2.6`，pip install 实测可解析） |
| 测试记录 | mars-hpcc-ops 仓库 deep-ep 目录 |

## 依赖关系

**运行依赖**：Mars 版 torch；HCCL（`/opt/hpcc/include/hccl.h` + `libhccl.so`，经 cu-bridge 生态链接）。
**上游谱系**：1.0.0（初始，2025-02）→ 1.1.0（Ampere）→ 1.2.x → 2.x（EPv2 NCCL 化）；
**本仓移植 1.0.0 线**，蓝图 = GPU 厂商公开发布的 DeepEP fork（基于上游初始提交，仅文档更新
+ 3 行 NVSHMEM 环境变量调整，**无平台专有符号**）；上游 1.0.0 线末提交（2025-06）作语义参照。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机构建方法论 |
| `mars-hpcc-gpu-specs` | 平台能力边界（warp-64/无 PTX 级翻译） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（核心架构决策）

1. **设备侧 IPC 队列通信在本硬件实证不可行**：设备侧自旋信令在 Mars HTHPCC 上**死锁**
   ——属运行时语义约束而非移植缺陷（证据全量保留在工作树 AGENTS.md §5.0）。
2. **交付架构：torch.distributed（HCCL 后端）编排式等价实现**：
   - `get_dispatch_layout` 保留设备内核（本地计算，已验证）；
   - dispatch/combine 跨卡通信在 **Python 层**（`deep_ep/buffer.py` 的
     `_orchestrated_dispatch`/`_orchestrated_combine`）经 torch.distributed 编排——
     尺寸交换 `all_gather_object`，payload `all_to_all_single`（uint8 字节流），
     打包/解包/归约用 torch 算子。
3. **布局契约对齐上游 intranode**：按源 rank 分组、组内 token 升序、
   rank_prefix_matrix 为 [src][dst] 包含前缀矩阵。
4. **命名转换不适用**：厂商 fork 与上游源码均无平台前缀符号（grep 全树零命中）——
   移植性质是「CUDA/NVSHMEM → Mars HTHPCC 能力适配」而非命名换皮；
   `mars-hpcc-convert` 未使用。
5. **评估产物处置**：设备侧队列内核（intranode.cu/runtime.cu）的 warp-64 移植版曾完整
   构建并用于平台发现验证，评估后移出交付树；hccl* C++ 传输层直连尝试因工具链原因放弃
   （AGENTS.md §5.1 第 10 条）。设备 IPC 句柄（hcIpcGetMemHandle/hcIpcOpenMemHandle）
   保留用于缓冲共享基础设施（HCCL 路径不依赖其做信令）。

## 编译

Python 包为主 + 设备内核（get_dispatch_layout 路径）经 cu-bridge 链；
构建方法论见 `mars-hpcc-offline-build`；工作树 AGENTS.md §3-4 为权威构建口径。

## 测试与验证

- 设备内核（布局计算）+ 编排式 dispatch/combine 全链验证；真机数据见工作树 AGENTS.md §6。
- 测试记录入 mars-hpcc-ops 仓库。

## SDK 兼容

htcore 架构（X201=htcore1000 / X203=htcore1500），编译目标 `-offload-arch native`；
换 SDK 复核 HCCL 符号面与 cu-bridge 链接；重跑全链验证。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
