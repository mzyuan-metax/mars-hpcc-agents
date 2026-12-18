# 《X 系列通用计算 GPU 运行时 API 编程指南》CN_V08 要点

> 对照原文：`D:\WorkSpace\mars-user-books\X系列_通用计算GPU_运行时API编程指南_CN_V08.docx`（已提取为 `...\extracted\...CN_V08.md`）。
> 单个 API 的精确签名见 `modules/*.md`；本文件讲"怎么用、怎么配、有哪些坑"。

## 1. 编程模型

### 1.1 程序结构
- HTHPCC 程序 = 一个定义了上下文的宿主机程序；每个上下文含一个 CPU 设备与一个 GPU 设备，各自有命令队列（CPU 乱序队列、GPU 有序队列）。
- 经典范式：
  1. 数据从 CPU 内存拷贝到 GPU 内存；
  2. 调用核函数处理 GPU 内存数据；
  3. 结果从 GPU 内存拷回 CPU 内存。
- 主机代码按标准 C/C++ 写，设备代码用 HTHPCC C/C++ 写，`htcc` 为两者生成目标代码。

### 1.2 执行模型（术语对应）
| HTHPCC / Mars 术语 | 等价 CUDA 概念 | 说明 |
|---|---|---|
| work-item（工作项） | thread | GPU 线程，由全局 ID 唯一标识 |
| work-group（工作组） | thread block | 一组执行同一内核的工作项 |
| thread grid（线程网格） | grid | 1D/2D/3D 索引空间，包含多个工作组 |
| **wave（线程束）** | warp | **waveSize = 64**（不是 32！），SIMT 调度粒度 |

- SIMT 三特征：每线程独立指令地址计数器、独立寄存器状态、可走独立执行路径。
- **块大小尽量按 64（waveSize）的倍数设计**，对齐 wave 边界以提升利用率。
- 线程定位内置变量：`threadIdx`、`blockIdx`、`blockDim`、`gridDim`、`warpSize`。

### 1.3 内存层次
| 存储 | 作用域 | 说明 |
|---|---|---|
| 私有内存 private | 单线程 | 寄存器/本地内存 |
| 工作组共享内存 WSM（`__shared__` / 动态共享内存） | 线程块内 | 块内线程可见 |
| 全局内存 | 网格内所有线程 | `__device__` 变量、`hcMalloc` 分配的（SVM，CPU/GPU 均可访问） |
| 常量内存 | 全局只读 | `__constant__`，只读且所有线程可见 |

- 可编程存储单元：全局、常量、共享、本地、寄存器；不可编程：L1/L2 cache。
- 内存申请/释放：
  - 系统内存：`hcMallocHost()` / `hcFreeHost()`
  - 设备内存：`hcSetDevice(id)` 后 `hcMalloc(&ptr, sizeBytes)` / `hcFree(ptr)`；**`hcMalloc` 返回 SVM 内存（设备与 CPU 均可访问）**
  - 异步流序分配：`hcMallocAsync` / `hcFreeAsync`
- 拷贝分阻塞（`hcMemcpy`）与异步（`hcMemcpyAsync`）；异步拷贝依赖流机制查询完成状态。

### 1.4 核函数
```
kernel_name <<< grid, block >>> (argument_list);
```
`<<<>>>` 内为执行配置：`grid`=线程网格维度（块数），`block`=线程块维度；编译器把 `<<<>>>` 替换为 `hcLaunchKernel`。

### 1.5 动态并行 / 图编程 / MPS（概述）
- 动态并行：kernel 内直接启动子网格（`<<<>>>` 或 `hcLaunchDevice*`），减少主机-设备往返；子网格与父网格隐式同步。详见 `dynamic-parallelism.md`。
- 图编程：把一串异步 API（含 kernel 启动）定义为任务图，一次提交，降低大量短 kernel 的启动开销。详见 `graph-programming.md`。
- MPS：多进程共享同一 GPU 的提交队列。详见 `mps-and-multigpu.md`。

## 2. 设备管理

- `hcGetDeviceCount()`：查询可用 GPU 数。
- `hcGetDeviceProperties(&prop, deviceId)` / `hcDeviceGetAttribute(&val, attrs, id)`：查询设备属性。
- `hcSetDevice(deviceId)`：设置当前设备；未调用时默认 device 0。设置后：分配的设备内存、创建的流/事件、启动的内核都归属该设备。
- 不需要显式初始化：首次调用运行时 API 时驱动隐式初始化，为每个设备创建**主上下文（Primary Context）**，并在所有主机线程间共享。
- `hcDeviceReset()`：销毁当前设备的主上下文；下次调用重新创建。
- 多线程注意：**只有流所属设备是当前设备时，才能在该流中启动内核或记录事件**；任何流上的内存拷贝不要求当前设备匹配；查询/同步事件不要求设备匹配。

## 3. 流和事件

### 3.1 流
- 流 = Host 发起、在设备上按顺序执行的操作序列；**同一流内先发起先执行**；不同流在硬件资源足够时可并发（资源不足可能落到同一硬件队列串行）。
- 默认流 vs 用户自定义流；未显式指定流的操作（memcpy/memset/kernel）进入默认流。
- 可并发执行的基本操作类型：主机计算、设备计算、H2D 传输、D2H 传输、同一设备内传输、设备间传输。
- 流管理函数（指南表 3-1）：
  - 创建/销毁：`hcStreamCreate`、`hcStreamCreateWithFlags`、`hcStreamCreateWithPriority`、`hcStreamDestroy`
  - 流上启动内核：`hcLaunchKernel`
  - 查询与同步：`hcStreamQuery`、`hcStreamSynchronize`、`hcStreamWaitEvent`
  - 属性：`hcStreamGetFlags`、`hcStreamGetPriority`、`hcStreamSetAttribute`、`hcStreamGetAttribute`、`hcStreamCopyAttributes`
  - 主机回调：`hcStreamAddCallback`
- 流间依赖：`hcStreamWaitEvent(stream, event, flags)` —— 在 stream 中插入对另一流同步点（事件）的依赖，**不阻塞调用线程**。

### 3.2 事件
- 用途：流同步、监控流中操作进度、计时。
- 事件函数（指南表 3-2）：`hcEventCreate`、`hcEventCreateWithFlags`、`hcEventDestroy`、`hcEventRecord`、`hcEventRecordWithFlags`、`hcEventQuery`、`hcEventSynchronize`、`hcStreamWaitEvent`、`hcEventElapsedTime`。
- 计时示例流程：`hcEventCreate(&start)`/`(&stop)` → `hcEventRecord(start, stream)` → 启动 kernel → `hcEventRecord(stop, stream)` → `hcEventSynchronize(stop)` → `hcEventElapsedTime(&ms, start, stop)`。

### 3.3 流回调
- `hcStreamAddCallback(stream, cb, userData, flags)`：流上之前排队的操作全部完成后，在主机上调用一次 `cb`（见 `behavior-and-sync.md` 的回调约束）。

## 4. 同步

### 4.1 系统级（CPU↔GPU）
`hcDeviceSynchronize()`、`hcStreamSynchronize(stream)`、`hcEventSynchronize(event)`、`hcEventQuery(event)`、`hcStreamQuery(stream)`。

### 4.2 线程块级 / 线程束级
- 设备端内置：`__syncthreads()` 级别对应 `sync_threads()`；wave 级 `sync_wave(unsigned mask = 0xffffffff)`（文档写法：`void sync_threads(); void sync_wave(unsigned mask=0xffffffff)`）。
- 块内共享内存可见性与同步需配对使用。

### 4.3 协作组（Cooperative Groups）
- 概念：显式/隐式线程组，组内可同步与做集体操作。
- 组成元素：组数据类型、获取/划分组的操作、集体操作（如 `memcpy_async`、reduce、scan）、同步操作、组属性查询、硬件加速原语。
- 头文件与命名空间：`cooperative_groups`；常用别名 `namespace cg = cooperative_groups;`。
- 基本接口：`thread_group`；`g.size()`、`g.thread_rank()`、`g.is_valid()`、`g.sync()`；`this_thread_block()` 获取 `thread_block`（等价于 `__syncthreads` 的同步粒度）；`cooperative_groups::sync(group)`。
- 网格级同步用 `this_grid().sync()`、多设备用 `this_multi_grid().sync()`（需要协作启动 `hcLaunchCooperativeKernel`，见 C++ 编程指南）。
- `reduce_sum` 等集体函数演示见指南 3.4.2 示例。

## 5. 流序内存分配（Stream-Ordered Allocation）

- 基本接口：`hcMallocAsync` / `hcFreeAsync`，按流排序：分配在流中何时可用由此流决定。
  - `hcMallocAsync` **忽略当前设备/上下文**，按指定内存池或流的设备决定分配位置。
- 内存池：封装虚拟地址与物理内存资源，按属性（Attribute）与属性（Property）管理。
  - 默认池：`hcDeviceGetDefaultMemPool`（隐式池，分配不可迁移、常驻设备，不支持 IPC）。
  - 显式池：`hcMemPoolCreate`（目前只能分配设备内存，需在属性中指定所在设备；主要用途是 IPC）。
  - 设定/查询设备当前池：`hcDeviceSetMemPool` / `hcDeviceGetMemPool`（默认是默认池）。
  - 指定池分配：`hcMallocFromPoolAsync`（或用 C++ 重载），无需先设为当前池。
- 物理页缓存行为：`hcMemPoolAttrReleaseThreshold`（池在归还 OS 前保留的内存量，默认 0）。
  - 超过阈值时，分配器在下次流/事件/设备同步时尝试归还 OS；设为 `UINT64_MAX` 可禁止收缩。
  - `hcMemPoolTrimTo(memPool, minBytesToKeep)` 主动收缩并保留指定量。
- 多 GPU 可访问性：不受 `hcDeviceEnablePeerAccess` 影响，用 `hcMemPoolSetAccess` / `hcMemPoolGetAccess`；默认仅池所在设备可访问且不可撤销；开启其他设备访问前需检查 `hcDeviceCanAccessPeer`。
- IPC 池：
  - 导出进程：`hcMemPoolCreate` 时在属性里设置 `handleTypes`（如 `hcMemHandleTypePosixFileDescriptor`；设备属性查询用 `hcDeviceAttributeHandleTypePosixFileDescriptorSupported`）→ `hcMemPoolExportToShareableHandle` 取 OS 原生句柄 → 传给导入进程。
  - 导入进程：`hcMemPoolImportFromShareableHandle` → `hcMemPoolSetAccess` 开放访问 → 用池。
  - 共享某次分配：`hcMallocAsync` + `hcMemPoolExportPointer`/`hcMemPoolImportPointer`；用 IPC event（`hcEventInterprocess`）或流同步保证就绪后再访问。
  - 释放顺序：导入进程先 `hcFreeAsync`，导出进程后 `hcFreeAsync`。
  - 限制：IPC 导出池不支持把物理块归还 OS（`hcMemPoolTrimTo` 空操作、`hcMemPoolAttrReleaseThreshold` 不生效）；导入池不能作为当前池/不能用于 `hcMallocFromPoolAsync`。

## 6. 多设备系统编程

- `hcSetDevice(id)` 选当前设备；单主机线程可切换管理多设备（多线程/多进程/多节点皆可）。
- 点对点（P2P）：
  - 查询：`hcDeviceCanAccessPeer(&canAccessPeer, dev, peerDev)`。
  - 启用：`hcDeviceEnablePeerAccess(peerDev, 0)`（**单向授权**，反向需另一次调用）；禁用：`hcDeviceDisablePeerAccess(peerDev)`。
  - 拷贝：`hcMemcpyPeer` / `hcMemcpyPeerAsync`；若两卡同一 PCIe 根节点或有 MarsLink，则走最短路径、不经主机内存。
- 多 GPU 应用典型流程：选设备集 → 每设备创建流/事件 → 分配设备资源 → 通过流启动任务 → 查询/等待完成 → 清理。
- 所有设备/多设备（含 MarsLink）细节见 `mps-and-multigpu.md`。

## 7. 编译与调试

### 7.1 离线编译
- Makefile / CMake 工程需设置 `HPCC_PATH=/opt/hpcc`、`PATH` 含 `/opt/hpcc/htgpu_llvm/bin:/opt/hpcc/bin`、编译器 `htcc`。
- `htcc` 支持 `-x hpcc`（把输入按 HTHPCC 源文件处理）等选项，详见 `mars-hpcc-dev-overview` skill（htcc 编译器手册）。

### 7.2 运行时编译（JIT）与动态加载
- 头文件 `hcrtc.h`；流程：`hcrtcCreateProgram` → `hcrtcCompileProgram(prog, numOptions, opts)`（`opts` 如 `{"-xhpcc"}`）→ `hcrtcGetCodeSize` / `hcrtcGetCode` → `hcModuleLoadData` → `hcModuleGetFunction` → `hcModuleLaunchKernel`。
- 适合 device 代码放独立文件、运行时再编译加载（源码级 JIT）。

### 7.3 Binary Cache
- 默认开启；默认目录 `<user home>/.mars/shadercache/`。
- `HPCC_CACHE_DISABLE=1` 关闭；`HPCC_CACHE_PATH` 自定义路径；`HPCC_CACHE_MAXSIZE` 单文件上限（默认 256MB，最大 4GB）。

### 7.4 调试
- **主机日志**：环境变量 `HTLOG_LEVEL`（off/error/warning/info/debug）；`htlog.h` 提供 hcLog API：`LOGE/LOGW/LOGI/LOGD/LOGV`，链接 `-lhcanalyzer`。
- **设备 printf**：kernel 内可直接 `printf`；同 wave 内 64 线程按序打印，wave 之间顺序不保证。
- **Trap Handler**：硬件把 Shader 异常写入 `TRAP_STATUS` 并插入 trap 指令；`HPCC_TRAP_HANDLER` 控制上报级别（0 关，1 仅 Fatal，2 Fatal+Numeric，默认 1）。典型报错 `[HCR][E]ht_device.cpp: ... Memory violation exception happened in the shader`：检查越界/偏移为负/对齐（如 64-bit atomic 需 8 字节对齐）。

### 7.5 环境变量（编程指南表 4-1）
见 `environment-variables.md`（含全部变量、取值与含义）。

## 8. 能力/限制提醒（来自指南）

- `hcMallocAsync` 位置由池/流决定，不接受"当前设备"语义，跨设备时注意。
- 默认流 legacy 语义会隐式串行；per-thread 后默认流不再与其它流同步。
- MPS 仅 Linux+UVA；内核缺 `CONFIG_DRM_SCHED` 时强制独占模式；DRM_SCHED 相关 `unknown symbol drm_sched_xxx` 需装 `linux-modules-extra`（已知不支持内核：ucloud RHEL7 5.10.0-19-el7.ucloud、alios7 4.19.91-007.ali4000）。
- 图启动模式/图更新限制见 `graph-programming.md`；动态并行限制见 `dynamic-parallelism.md`。
