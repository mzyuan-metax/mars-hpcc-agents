# MPS 多进程服务 与 多 GPU 点对点

> 源：《运行时 API 编程指南》CN_V08 3.5「多设备系统编程」、3.9「MPS 多进程服务」；《运行时 API 参考》CN_V02 多 GPU/IPC 相关函数条目。

## 一、MPS（Multi-Process Service）

让多个进程通过受控的计算任务队列策略，在同一张 GPU 上并发提交/执行任务。

### 控制：环境变量 `HPCC_MPS_MODE`
| 值 | 模式 | 行为 |
|---|---|---|
| `0`（默认） | EXCLUSIVE 独占 | 一个进程独占申请到的 GPU 硬件 queue；其他进程可通过其他可用队列向 GPU 提交 |
| `1` | SHARED 共享 | 多个进程同时使用共享的 GPU 硬件 queue 提交工作 |

### 行为特性（两种模式都具备）
- **显存保护**：每个 MPS 用户进程获得隔离的 GPU 地址空间；越界写不影响其他进程、不报错；越界读不能读到其他进程显存；`hcMemcpy` 等 API 也不会越界访问其他进程显存。
- **有限的错误隔离**：某进程触发致命 GPU 异常（如 trap）可能影响共享同一 GPU 硬件资源的其他进程；不共享硬件资源的进程不受影响。
- **提前终止**：Ctrl+C 或信号可终止 MPS 进程，可能暂时影响共享硬件资源的进程。
- MPS 目前仅支持 HTHPCC 驱动的默认 QoS 算法。
- 流优先级调度差异：
  - 独占模式：进程内不同优先级流**严格按优先级**（高优先级流没完，低优先级不执行）；
  - 共享模式：进程内按**软件权重**区分，高优先级流繁忙时低优先级仍有机会被服务。

### 使用限制
- 仅支持 **Linux**，需要系统支持 UVA（X 系列 GPU 默认开启）。
- 内核未启用 `CONFIG_DRM_SCHED` → `HPCC_MPS_MODE=1` 也会被驱动按独占模式处理。
- 内核支持 DRM_SCHED 但 `mars.ko` 加载时报 `unknown symbol drm_sched_xxx` → 缺组件，安装 `linux-modules-extra`。
- 已知不支持 DRM_SCHED 的内核：`ucloud RHEL7 5.10.0-19.el7.ucloud.x86_64`、`alios7 4.19.91-007.ali4000.alios7.x86_64`。

## 二、多 GPU 点对点（P2P）

### 1. 选择与查询
- `hcGetDeviceCount(&n)` 获取 GPU 数；`hcSetDevice(id)` 设置当前设备（有效范围 `0..n-1`，未设置默认 0）。
- `hcDeviceCanAccessPeer(&canAccess, dev, peerDev)`：1 表示可直接访问。
- `hcDeviceGetP2PAttribute(&val, attr, srcDev, dstDev)`：查询链接属性（如性能等级；属性枚举 `hcDeviceP2PAttr`，见 `types-and-enums.md`）。

### 2. 启用/禁用
- `hcDeviceEnablePeerAccess(peerDev, flags)`：**单向**授权，flags 目前必须 0；成功立即生效。
- 反向访问需对 peer 再调用一次（在 peer 为当前设备时）。
- `hcDeviceDisablePeerAccess(peerDev)` 关闭。

### 3. 点对点拷贝
- `hcMemcpyPeer(void* dst, int dstDev, const void* src, int srcDev, size_t count)`
- `hcMemcpyPeerAsync(..., hcStream_t stream)`
- 若两卡共享同一 PCIe 根节点或有 **MarsLink** 链路，拷贝走最短路径，不经主机内存中转；对主机和其他设备异步。
- 另见 3D 版本：`hcMemcpy3DPeer` / `hcMemcpy3DPeerAsync`（`hcMemcpy3DParms`，指针中带设备信息）。

### 4. 多 GPU 编程要点
- 多 GPU 应用典型流程：
  1. 选定设备集合；
  2. 为每个设备创建流与事件；
  3. 为每个设备分配内存；
  4. 通过各设备流提交传输/内核；
  5. 用流/事件查询与等待；
  6. 清理资源。
- 规则：
  - **流所属设备必须是当前设备**，才能在该流中启动内核或记录事件；
  - 任何流中都可以做内存拷贝（不要求流设备=当前设备）；
  - 即使流/事件与当前设备无关，也可以查询或同步它们；
  - 在单进程单线程内可循环切换 `hcSetDevice` 遍历设备；也可多线程/多进程/多节点。
- IPC（跨进程共享）：
  - 事件：`hcIpcGetEventHandle`、`hcIpcOpenEventHandle`（配合 `hcEventInterprocess`）；
  - 内存池：`hcMemPoolExportToShareableHandle` / `hcMemPoolImportFromShareableHandle`、`hcMemPoolExportPointer` / `hcMemPoolImportPointer`（见 `programming-guide.md` 第 5 节）。

### 5. 与 MPS 的交互
- MPS 显存保护下每个进程是隔离地址空间，跨进程指针访问不可行；跨进程共享应走 IPC（事件/内存池/可共享句柄），不要假设 MPS 下 P2P 直传。
- P2P 的 `hcDeviceEnablePeerAccess` 不控制内存池可访问性；流序分配器需 `hcMemPoolSetAccess`。

## 三、速查

| 需求 | API |
|---|---|
| 共享/独占队列 | `HPCC_MPS_MODE=0/1`（环境变量） |
| P2P 能力 | `hcDeviceCanAccessPeer`、`hcDeviceGetP2PAttribute` |
| 启用/关闭 P2P | `hcDeviceEnablePeerAccess`、`hcDeviceDisablePeerAccess` |
| P2P 拷贝 | `hcMemcpyPeer`、`hcMemcpyPeerAsync`、`hcMemcpy3DPeer`、`hcMemcpy3DPeerAsync` |
| 跨进程事件 | `hcIpcGetEventHandle`、`hcIpcOpenEventHandle` |
| 跨进程内存池 | `hcMemPoolExport/ImportToShareableHandle`、`hcMemPoolExportPointer`/`ImportPointer` |
| 多设备同步 | 各设备流/事件；设备级 `hcDeviceSynchronize` 只作用于当前设备 |
