---
name: mars-hpcc-mooncake
description: 维护 mooncake-mars 仓库（Mooncake Transfer Engine KVCache 解耦架构数据传输库 v0.3.12 → Mars HTHPCC）：上游源码直移+构建系统适配（非符号重写）、主机侧 C++ g++ 直编、GPU 内存语义经 cu-bridge CUDA 兼容运行时、厂商专用传输后端移除、EP/PG 组件排除；功能测试闭环（run_all.sh 六类 43 项、四态清单 API 31/34 + CLI 2/6、TCP 回环字节级一致）。触发词：mooncake-mars 维护、Mooncake Transfer Engine Mars、KVCache 传输引擎移植、stage 间传输后端。
---

# mars-hpcc-mooncake —— mooncake-mars 仓库维护

> 维护 `mzyuan-metax/mooncake-mars`（main 基线 + `0.3.12` 版本分支，与上游 tag
> `v0.3.12` 对应）——kvcache-ai/Mooncake（Apache-2.0）的 **transfer engine 组件**
> 面向 Mars HTHPCC 的源码移植（KVCache 中心化解耦架构数据传输库）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/mooncake-mars（main 基线 + 0.3.12 版本分支；两分支树等价、同提交，0.3.12 由 main 测试覆盖） |
| 上游 | kvcache-ai/Mooncake v0.3.12；wheel 包 `mooncake-transfer-engine` 0.3.12 |
| Mars 版本标识 | `mooncake-transfer-engine0.3.12-hpcc3.10.2.6`（PEP 440 实测 `+mooncake.transfer.engine0.3.12.hpcc3.10.2.6`，pip install/show 回读一致） |
| 目标栈 | htcore（Mars GPU） |
| 工作树 | dsh-space `mooncake-mars-work/mooncake-mars/` |

## 依赖关系

**运行依赖**：主机侧 C++ 运行时；GPU 内存语义经 **cu-bridge 的 CUDA 兼容运行时路径**。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机构建 + 主机侧 C++ USE_CUDA 构建面经验（libsymbol_cu 链接面/适配三件套/可配置≠可构建） |
| `mars-hpcc-sglang-omni` | 下游消费方（sglang-omni relay 的 mooncake 传输后端——当前休眠可选） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **上游源码直移 + 构建系统适配**（依赖前缀、选项门控），**非符号重写**。
2. **厂商专用后端移除**：上游可选的第三方 GPU 厂商专用传输/分配器后端（与该厂商 SDK
   绑定、Mars 平台不适用）已移除；Mars 移植走 CUDA 兼容运行时路径（cu-bridge）。
3. **EP/PG 组件排除**（独立组件，不在本移植范围；含其 Python 模块）。
4. **核心为主机侧 C++**（g++ 直编）——设备编译面薄；上游 .cu kernel 仅在排除组件内。
5. **厂商参考 wheel 不可得时的三查取证**：指定 wheel 目录全列表 → 真机全盘 find →
   厂商运行时镜像内 pip list/import 探测；三查皆无 → 以厂商栈**集成代码**（连接器配置
   形态）为替代契约蓝图，结论如实记录（mooncake 在厂商栈处于休眠状态=集成代码在、包未装）。
6. **离线依赖前缀**（系统级缺失库源码/deb 备料）：gflags/glog/jsoncpp/yaml-cpp 源码
   cmake（CMake 4.x 需 `-DCMAKE_POLICY_VERSION_MINIMUM=3.5`）；libnuma 手工 gcc
   （离线无 autoconf：单文件集 + versions.ldscript）；ibverbs/libnl 走 jammy deb 解包
   （dpkg-deb -x 免 root + 补 `libibverbs.so`→`.so.1` 链接符号）；裸名链接库需全局
   `-I/-L$PREFIX`（无 include 目录传播）。
7. **元数据面**：交付构建仅 P2PHANDSHAKE 可用（USE_HTTP/etcd/redis 离线门控关闭）；
   未知元数据串触发 LOG(FATAL) 进程中止（非干净错误码）——调用方配置校验先行。
8. 路线决策与已知限制详见工作树 AGENTS.md §2/§7。

## 编译

CMake + g++ 直编（主机侧）+ cu-bridge CUDA 兼容路径；口径见工作树 AGENTS.md §4 与
`mars/QUICK_START.md`。wheel 打包=engine.so + libasio.so 置入 mooncake/ + pyproject
mars 本地版本段 + `pip wheel --no-deps --no-build-isolation`。

## 测试与验证（功能测试闭环，2026-12-24 真机）

- **一键入口**：`bash mars/tests/run_all.sh`（六类：api/loopback/backend/pkg/cli/gpu；
  判定=结尾 `FUNCTIONAL_TESTS_PASS`；环境注入 env_common.sh：验证 venv + 依赖前缀
  LD_LIBRARY_PATH + 离线守护）。
- **结果**：43 项 0 失败（34 PASS + 9 INFO 探针），提交前复跑核验可复现；
  TCP 回环双引擎（P2PHANDSHAKE 元数据）字节级一致：随机 200 轮/批量 64/1+8 MiB/
  双向并发/异步完成/开关循环 20 次。
- **四态清单**（`mars/reports/`）：函数 API 31/34 支持（91.2%；不支持 3 项=store/EP-PG
  组件排除面，原因具体）；CLI 2/6 支持（33.3%；4 项=3 上游 C++ 二进制未打包 + 1 store
  排除）；初判不支持 3 项（`*_on_cuda` GPU 内存语义，KI-5 已定界，不计分母）。
- **吞吐观测**：TCP 回环 1/8 MiB 写 3.8–12.8 Gbps（`mars/PERF.md` + `mars/benchmarks/`）。
- 作为 sglang-omni relay 后端时走其 e2e。

## 已知坑（真机实测）

1. **托管缓冲自动注册**：`allocate_managed_buffer` 地址再 `register_memory` 报 rc=-7
   「overlapped memory region」——契约行为，托管缓冲勿手动注册。
2. **未知元数据串 → 进程 abort**（SIGABRT，非错误码）：元数据串必须为已编译插件类型
   （交付=P2PHANDSHAKE）。
3. **批量传输未注册源缓冲行为非确定**：受支持契约=注册缓冲（托管/手动注册，与上游测试
   同款）；未注册源偶发不落位（隔离复测正常，探针持续记录）。
4. **USE_HTTP 离线不可行**（无 curl 开发头）→ USE_HTTP=OFF；Python 侧
   `http_metadata_server`（aiohttp）独立可用。
5. **`*_on_cuda` GPU 流式 API 初判不支持（定界）**：交付构建 USE_CUDA off 不暴露；
   USE_CUDA=ON 经 cu-bridge 可配置（libsymbol_cu.so 291 个 cuda* 符号）但编译止步于
   构建携带的设备传输组件（driver API 命名面与 cu-bridge 头不一致，该组件架构性排除且
   上游无门控可剔除）——支持方向=构建侧门控/裁剪 + 命名适配（KI-5）。
6. **无 RDMA 设备环境**：内核 irdma 为 Ethernet 非 RoCE + 用户态 provider 栈不在位 →
   topology 0 HCA；rdma 协议参数不强制（自动回退 TCP）——验证面走 TCP。
7. **引擎并发测试端口段**：多进程同端口基数有跨进程冲突风险 → `MC_TEST_PORT_BASE`
   错开 + run_all.sh 默认串行。
8. **CLI 包装层在位、二进制缺失**：master/client/bench 入口 rc=1 发生在子进程二进制
   执行层（打包面缺口，非包装层缺陷）——清单以实际交付面为准。

## SDK 兼容

cu-bridge CUDA 兼容面随 SDK 升级复核；换 SDK 重跑传输验证。

## 待验证 / 已知缺口

- [ ] `*_on_cuda` 转支持候选：构建侧门控/裁剪设备传输组件 + cu-bridge driver API
  命名适配落地后，GPU 回环实测通过则按 §5A 登记转支持（KI-5 定界已明确方向）。
- [ ] RDMA 后端复测：需具备可用 RDMA NIC + 用户态 provider 栈的环境（当前环境无）。
- [x] 主机侧 C++ USE_CUDA 构建面经验 → 已晋升平台技能 `mars-hpcc-offline-build`
  （2026-12-24，libsymbol_cu 链接面 + 适配三件套 + 可配置≠可构建）。
