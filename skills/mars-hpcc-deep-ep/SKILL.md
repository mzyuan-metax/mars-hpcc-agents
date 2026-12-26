---
name: mars-hpcc-deep-ep
description: 维护 deep-ep-mars 仓库（DeepEP 1.0.0 MoE 专家并行通信库 → Mars HTHPCC）：设备侧 IPC 队列在本硬件实证死锁（运行时语义约束）→ 交付 torch.distributed/HCCL 编排式等价实现（all_to_all_single uint8 payload）、布局契约对齐上游 intranode、wheel 包名保持 deep_ep、功能测试闭环（run_all.sh 分支自适应 runner + 四态清单 + 双卡门禁口径）。触发词：deep-ep-mars 维护、DeepEP Mars、dispatch combine 移植、MoE 专家并行通信、HCCL 编排式实现。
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

功能测试闭环（2026-12-25，§5A 五类覆盖，本项目涉及**算子 + 函数 API** 两类）：

- **一键 runner**：`bash mars/tests/run_all.sh`（GPU1 + flock + HPCC_PATH 自动
  export + 仓库结构自检；**分支自适应**：v1.1 套件按模块存在性运行，1.0.0 树
  对应套件 SKIP 注明；`--with-dual` 追加双卡 intranode 门禁）。
- **GPU-free 套件**（两分支树可跑）：API 契约（set_num_sms 偶数断言 /
  dispatch+combine config / RDMA fail-fast 守卫 / size hint 纯计算）+
  transport registry + fingerprint + timeout diag + gloo 双进程集成——全 PASS。
- **单卡冒烟**（GPU1）：Buffer/IPC 句柄/布局内核 vs 纯 torch 参考/异步路径——全 PASS。
- **双卡 intranode 门禁**：16/16 组合（bf16/fp32 × top-k × async/sync ×
  event/无；往返恒等式 calc_diff < 5e-6、加权归约 < 1e-6）——12-20（v1.0 树）/
  12-22（v1.1 树）各一轮；单卡窗口下 runner 默认 SKIP 注明（诚实口径）。
- **四态清单**：算子 3/6=50.0%、函数 API 17/22=77.3%（1.0.0 口径 13/18=72.2%；
  ❌ 均为 NVSHMEM/RDMA 谱系 + FP8/FP4 硬件门控，非移植缺陷）；摘要
  `mars/reports/`、逐项 `mars/docs/`。
- **验证轨道**：厂商预编译 wheel 不可得（三查均无）→ 移植产物 vs 纯 torch
  参考（厂商 oracle 轨不可用，如实标注）。
- 测试记录入 mars-hpcc-ops 仓库。

## SDK 兼容

htcore 架构（X201=htcore1000 / X203=htcore1500），编译目标 `-offload-arch native`；
换 SDK 复核 HCCL 符号面与 cu-bridge 链接；重跑全链验证。

## 性能优化波次（2026-12-26 轮 #33 闭环）

- **mars/PERF.md 在位**：HCCL 编排式 dispatch **0.464 ms** / combine **0.132 ms**
  （world=1 回环口径；双卡真实 all_to_all 面待补）。
- **契约流入档**：get_dispatch_layout 5 元组 → dispatch 关键字三件（topk_idx/
  topk_weights/num_tokens_per_rank/is_token_in_rank/num_tokens_per_expert）→
  handle = ret[4] → combine(handle=)；此前 arity"不一致"判 = API 误用记录更正。

## 待验证 / 已知缺口

- [x] **功能测试闭环（2026-12-25）**：runner 分支自适应范式（v1.1 套件按模块
  存在性运行 + 1.0.0 树 SKIP 注明）+ 四态清单 + GPU-free/单卡全 PASS；双卡门禁
  单卡窗口 SKIP 的诚实口径确立。
- [x] **指纹测试 GPU pin 交互（KI-DEEP-EP-05）**：单卡 pin 下 device_count=1 <
  world_size=2 触发多节点快速路径误判——测试块 device_count patch 隔离（已修复）。
- [ ] 双卡 intranode 门禁复跑：待双卡空闲窗口（`run_all.sh --with-dual`）；
  GPU0 外部负载期间不可得。
- [ ] **跨项目晋升候选（计数观察）**：「runner 分支自适应（按模块存在性运行
  套件 + SKIP 注明）」范式——flagtree/cupy 等多版本线仓可复用；≥2 项目复现后
  晋升 mars-hpcc-github §5A runner 规范附则。
- [ ] 1.0.0 分支 README/AGENTS v2 口径回填决策（当前 §10 存量不回填）。
