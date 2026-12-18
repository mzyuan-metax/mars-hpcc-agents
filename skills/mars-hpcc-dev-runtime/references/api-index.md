# HTHPCC 运行时 API 全量索引（181 个）

> 模块数 15 / 函数 181，全部来自《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02。
> 每个函数的完整签名、参数、返回值与约束见 `modules/` 下对应文件。
>
> **真机校准（2026-12-17，SDK 3.10.2.6 / 2×Mars X201）**：181 个函数在 `/opt/hpcc/include/hcr/hc_runtime_api.h` 中**全部有声明**，其中 180 个由 `libhcruntime.so` 导出；**`hcDeviceGetLuid` 未导出（链接失败，不可用）**；`hcMemcpy3DPeer` / `hcMemcpy3DPeerAsync` 第一参数类型已按真机头文件应为 `const hcMemcpy3DPeerParms *`（已在 `modules/10-memory-copy.md` 更正）。文档未收录的 274 个新增/扩展 API 见 [`api-3.10.2.6-not-in-doc.md`](api-3.10.2.6-not-in-doc.md)，完整校准报告见 [`version-calibration-3.10.2.6.md`](version-calibration-3.10.2.6.md)。

## 模块导航

| 编号 | 模块 | 函数数 | 参考文件 |
|---|---|---|---|
| 01 | 初始化 | 1 | [01-init.md](modules/01-init.md) |
| 02 | 设备管理 | 27 | [02-device-management.md](modules/02-device-management.md) |
| 03 | 流管理 | 21 | [03-stream-management.md](modules/03-stream-management.md) |
| 04 | 执行控制 | 8 | [04-execution-control.md](modules/04-execution-control.md) |
| 05 | 事件管理 | 9 | [05-event-management.md](modules/05-event-management.md) |
| 06 | 占用（Occupancy） | 5 | [06-occupancy.md](modules/06-occupancy.md) |
| 07 | 版本管理 | 2 | [07-version-management.md](modules/07-version-management.md) |
| 08 | 错误处理 | 4 | [08-error-handling.md](modules/08-error-handling.md) |
| 09 | 内存分配（Memory Malloc） | 11 | [09-memory-malloc.md](modules/09-memory-malloc.md) |
| 10 | 内存复制 | 26 | [10-memory-copy.md](modules/10-memory-copy.md) |
| 11 | 内存设置 | 18 | [11-memory-set.md](modules/11-memory-set.md) |
| 12 | 模块管理 | 15 | [12-module-management.md](modules/12-module-management.md) |
| 13 | 虚拟内存管理 | 13 | [13-virtual-memory-management.md](modules/13-virtual-memory-management.md) |
| 14 | 流序内存分配器 | 17 | [14-stream-ordered-allocator.md](modules/14-stream-ordered-allocator.md) |
| 15 | 流内存操作 | 4 | [15-stream-memory-ops.md](modules/15-stream-memory-ops.md) |

## 函数总表


### 初始化

| 函数 | 说明 |
|---|---|
| [`hcInit`](modules/01-init.md#hcinit) | 显式初始化 HC 运行时。 |

### 设备管理

| 函数 | 说明 |
|---|---|
| [`hcChooseDevice`](modules/02-device-management.md#hcchoosedevice) | 选择最符合条件的设备。 |
| [`hcDeviceGet`](modules/02-device-management.md#hcdeviceget) | 返回计算设备的句柄。 |
| [`hcDeviceGetAttribute`](modules/02-device-management.md#hcdevicegetattribute) | 查询特定的设备属性。 |
| [`hcDeviceGetDefaultMemPool`](modules/02-device-management.md#hcdevicegetdefaultmempool) | 返回设备的默认内存池。 |
| [`hcDeviceGetLimit`](modules/02-device-management.md#hcdevicegetlimit) | 获取当前设备的资源限制。 |
| [`hcDeviceGetLuid`](modules/02-device-management.md#hcdevicegetluid) | 返回设备的 LUID 和设备节点掩码。**⚠️ 3.10.2.6 未导出，链接失败，不可用** |
| [`hcDeviceGetMemPool`](modules/02-device-management.md#hcdevicegetmempool) | 获取设备的当前内存池。 |
| [`hcDeviceGetName`](modules/02-device-management.md#hcdevicegetname) | 返回设备指定的 GPU 设备的产品名称。 |
| [`hcDeviceGetP2PAttribute`](modules/02-device-management.md#hcdevicegetp2pattribute) | 查询两个设备之间链接的属性。 |
| [`hcDeviceGetPCIBusId`](modules/02-device-management.md#hcdevicegetpcibusid) | 返回设备的 PCI 总线 ID 字符串。 |
| [`hcDeviceGetSharedMemConfig`](modules/02-device-management.md#hcdevicegetsharedmemconfig) | 返回当前设备的共享内存配置。 |
| [`hcDeviceGetStreamPriorityRange`](modules/02-device-management.md#hcdevicegetstreampriorityrange) | 返回优先级范围。 |
| [`hcDeviceGetUuid`](modules/02-device-management.md#hcdevicegetuuid) | 返回设备的 UUID。 |
| [`hcDeviceReset`](modules/02-device-management.md#hcdevicereset) | 复位当前设备到默认状态。 |
| [`hcDeviceSetCacheConfig`](modules/02-device-management.md#hcdevicesetcacheconfig) | 设置当前设备的首选缓存配置。 |
| [`hcDeviceSetLimit`](modules/02-device-management.md#hcdevicesetlimit) | 设置当前设备的资源限制。 |
| [`hcDeviceSetMemPool`](modules/02-device-management.md#hcdevicesetmempool) | 设置设备的当前内存池。 |
| [`hcDeviceSetSharedMemConfig`](modules/02-device-management.md#hcdevicesetsharedmemconfig) | 设置当前设备的共享内存配置。 |
| [`hcDeviceSynchronize`](modules/02-device-management.md#hcdevicesynchronize) | 等待当前设备上的所有活跃流完成。 |
| [`hcDeviceTotalMem`](modules/02-device-management.md#hcdevicetotalmem) | 返回设备上的内存总量。 |
| [`hcGetDevice`](modules/02-device-management.md#hcgetdevice) | 返回当前正在使用的设备 ID。 / out / deviceId / 当前正在使用的设备 ID / /---/---/---/ |
| [`hcGetDeviceCount`](modules/02-device-management.md#hcgetdevicecount) | 返回具有计算能力的设备的数量。 |
| [`hcGetDeviceFlags`](modules/02-device-management.md#hcgetdeviceflags) | 获取为当前设备设置的标志。 |
| [`hcGetDeviceProperties`](modules/02-device-management.md#hcgetdeviceproperties) | 返回计算设备的设备属性。 / out / prop / 设备的属性 / /---/---/---/ / in / deviceId / 要查询信息的设备 ID / |
| [`hcSetDevice`](modules/02-device-management.md#hcsetdevice) | 将默认设备设置为用于此线程的后续 HC API 调用。 |
| [`hcSetDeviceFlags`](modules/02-device-management.md#hcsetdeviceflags) | 当前设备行为根据传递的标志进行变更。 / in / flags / 设置当前设备行为的标志 / /---/---/---/ |
| [`hcSetValidDevices`](modules/02-device-management.md#hcsetvaliddevices) | 从指定的设备列表中选择一个有效设备作为当前设备。 |

### 流管理

| 函数 | 说明 |
|---|---|
| [`hcStreamAddCallback`](modules/03-stream-management.md#hcstreamaddcallback) | 向计算流添加回调。 |
| [`hcStreamAttachMemAsync`](modules/03-stream-management.md#hcstreamattachmemasync) | 将内存异步附加到流。 |
| [`hcStreamBeginCapture`](modules/03-stream-management.md#hcstreambegincapture) | 开始对流进行图形捕获。 开始对流进行图形捕获。当流处于捕获模式时，推送到流中的所有操作都不会执行，而是会被捕获到一个图形中，该图形将通过hcStreamEndCapture 返回。如果流是::hcStreamLegacy，则可能不会启动捕获。必须在启动捕获的同一流上结束它，并且只有当该流尚未处于捕获模式时才可以发起捕获。可以通过hcStreamIsCapturing 查询捕获模式。可以通过hcStreamGetCaptureInfo 查询表示捕获序列的唯一 id。 如果mode 不是 hcStreamCaptureModeRelaxed，则必须从同一线程对此流调用 hcStreamEndCapture。 |
| [`hcStreamCopyAttributes`](modules/03-stream-management.md#hcstreamcopyattributes) | 将属性从源流复制到目标流。 |
| [`hcStreamCreate`](modules/03-stream-management.md#hcstreamcreate) | 创建异步流。 |
| [`hcStreamCreateWithFlags`](modules/03-stream-management.md#hcstreamcreatewithflags) | 创建异步流。 |
| [`hcStreamCreateWithPriority`](modules/03-stream-management.md#hcstreamcreatewithpriority) | 创建具有指定优先级的异步流。 |
| [`hcStreamDestroy`](modules/03-stream-management.md#hcstreamdestroy) | 销毁和清理异步流。 |
| [`hcStreamEndCapture`](modules/03-stream-management.md#hcstreamendcapture) | 结束对流的捕获，返回捕获的图形。 结束对流的捕获，通过 pGraph 返回捕获的图形。必须通过调用 hcStreamBeginCapture 在流中启动捕获。如果由于违反流捕获规则而导致捕获无效，则会返回 NULL 图形。 如果 hcStreamBeginCapture 的 mode 参数不是::hcstreamCaptureModeRelaxed，则此调用必须与::hcstreamBeginCapture 来自相同的线程。 |
| [`hcStreamGetAttribute`](modules/03-stream-management.md#hcstreamgetattribute) | 查询流属性。 |
| [`hcStreamGetCaptureInfo`](modules/03-stream-management.md#hcstreamgetcaptureinfo) | 查询流的捕获状态。 查询与流捕获相关的流状态。 如果在对未使用 hcStreamNonBlocking 创建的流进行捕获时在::hcStreamAllThread（空流）上调用此函数，则返回 hcErrorStreamCaptureImplicit。 只有当以下两项均为真时，才会返回有效数据（捕获状态除外）： 调用返回 hcSuccess 返回的捕获状态为 hcStreamCaptureStatusActive |
| [`hcStreamGetCtx`](modules/03-stream-management.md#hcstreamgetctx) | 查询与流相关联的上下文。 |
| [`hcStreamGetFlags`](modules/03-stream-management.md#hcstreamgetflags) | 查询流的标志。 |
| [`hcStreamGetPriority`](modules/03-stream-management.md#hcstreamgetpriority) | 查询流的优先级。 |
| [`hcStreamIsCapturing`](modules/03-stream-management.md#hcstreamiscapturing) | 返回流的捕获状态。 通过pCaptureStatus 返回流的捕获状态。成功调用后，*pCaptureStatus 将包含以下内容之一： hcStreamCaptureStatusNone：流未进行捕获。 hcStreamCaptureStatusActive：流正在进行捕获。 hcStreamCaptureStatusInvalidated：流正在进行捕获，但错误使捕获序列无效。必须在启动捕获序列的流上使用 hcStreamEndCapture 终止它，才能继续使用流。 请注意，如果在对同一设备上的阻塞流进行捕获时在::hcStreamLegacy（空流）上调用此函数，它会返 回 hcErrorStreamCaptureImplicit，并且在调用后未指定*pCaptureStatus。阻塞流的捕获不会失效。 对阻塞流进行捕获时，legacy 流将处于不可用状态，直到阻塞流的捕获终止。不支持对 legacy 流进行捕获，且尝试操作会对正在进行捕获的流产生隐式依赖。 |
| [`hcStreamQuery`](modules/03-stream-management.md#hcstreamquery) | 查询异步流的完成状态。 |
| [`hcStreamSetAttribute`](modules/03-stream-management.md#hcstreamsetattribute) | 设置流属性。 |
| [`hcStreamSynchronize`](modules/03-stream-management.md#hcstreamsynchronize) | 等待流任务完成。 |
| [`hcStreamUpdateCaptureDependencies`](modules/03-stream-management.md#hcstreamupdatecapturedependencies) | 更新正在进行捕获的流中的依赖集合。 修改正在进行捕获的流的依赖集合。依赖集合是流中下一个捕获的节点将依赖的节点集合。 有效的标志是 hcStreamAddCaptureDependencies 和 hcStreamSetCaptureDependencies。这些控制是将传递 给 API 的集合添加 到现有集合或替换 现有集合。标志 值 0 默认 为 hcStreamAddCaptureDependencies。 如果无法从 hcStreamEndCapture 的流访问通过此 API 从依赖集合中删除的节点， 则不会导致 hcErrorStreamCaptureUnjoined。 |
| [`hcStreamWaitEvent`](modules/03-stream-management.md#hcstreamwaitevent) | 使计算流等待事件。 |
| [`hcThreadExchangeStreamCaptureMode`](modules/03-stream-management.md#hcthreadexchangestreamcapturemode) | 交换线程的流捕获交互模式。 将调用线程的流捕获交互模式设置为*mode 中包含的值，并用线程的上一个模式覆盖*mode。为了促进跨函数或模块边界的确定性行为，鼓励调用方以推送方式使用此 API： 在流捕获期间（参见 hcStreamBeginCapture），某些操作，例如对 hcMalloc 的调用，可能不安全。对于 hcMalloc ，操作不会异步排队到流，也不会被流捕获观察到。因此，如果通 过 hcStreamBeginCapture 捕获的操作序列取决于每当启动图形时重演的分配，则捕获的图形将无效。 因此，流捕获对可以在 hcStreamBeginCapture-hcStreamEndCapture 序列内或同时进行的 API 调用进行了限制。此行为可以通过此 API 和 hcStreamBeginCapture 的标志进行控制。 线程的模式有： hcStreamCaptureModeGlobal ： 这 是 默 认 模 式 。 如 果 本 地 线 程 具 有 未 在 cuStreamBeginCapture 使用 hcStreamCaptureModeRelaxed 启动的持续捕获序列，或者如果任何其他线程具有使用 hcStreamCaptureModeGlobal 启动的并发捕获序列，则禁止此线程进行可能不安全的 API 调用。 hcStreamCaptureModeThreadLocal ： 如 果 本 地 线 程 具 有 未 使 用 hcStreamCaptureModeRelaxed 启动的持续捕获序列，则禁止其进行可能不安全的 API 调用。忽略其他线程中的并发捕获序列。 hcStreamCaptureModeRelaxed：不禁止本地线程进行可能不安全的 API 调用。请注意，仍然禁止线程进行必然与流捕获冲突的 API 调用，例如，尝试对捕获序列中最后记录的事件执行 hcEventQuery。 |

### 执行控制

| 函数 | 说明 |
|---|---|
| [`hcLaunchKernel`](modules/04-execution-control.md#hclaunchkernel) | 启动设备功能。 |
| [`hcModuleLaunchKernel`](modules/04-execution-control.md#hcmodulelaunchkernel) | 使用启动参数和流上的共享内存启动内核 f，参数传递给 kernelparams 或extra。 |
| [`hcLaunchHostFunc`](modules/04-execution-control.md#hclaunchhostfunc) | 将主机函数调用加入流中的队列。 |
| [`hcLaunchCooperativeKernel`](modules/04-execution-control.md#hclaunchcooperativekernel) | 使用启动参数和流上的共享内存启动内核f，参数传递给 kernelparams 或extra，线程块可以在执行时进行协作和同步。 |
| [`hcLaunchCooperativeKernelMultiDevice`](modules/04-execution-control.md#hclaunchcooperativekernelmultidevice) | 在多个设备上启动内核，线程块可以在执行时进行协作和同步。 |
| [`hcExtLaunchMultiKernelMultiDevice`](modules/04-execution-control.md#hcextlaunchmultikernelmultidevice) | 在多个设备上启动内核，并确保在从其他线程对指定流上的其他工作进行排队之前，所有指定的内核都在各自的流上调度。 |
| [`hcFuncGetAttributes`](modules/04-execution-control.md#hcfuncgetattributes) | 找出给定函数的属性。 |
| [`hcFuncSetAttribute`](modules/04-execution-control.md#hcfuncsetattribute) | 设置特定函数的属性。 |

### 事件管理

| 函数 | 说明 |
|---|---|
| [`hcEventCreate`](modules/05-event-management.md#hceventcreate) | 创建事件。 |
| [`hcEventCreateWithFlags`](modules/05-event-management.md#hceventcreatewithflags) | 创建具有指定标志的事件。 |
| [`hcEventDestroy`](modules/05-event-management.md#hceventdestroy) | 销毁指定事件。 |
| [`hcEventElapsedTime`](modules/05-event-management.md#hceventelapsedtime) | 返回两个事件运行的持续时间。 |
| [`hcEventElapsedTimeWithFlags`](modules/05-event-management.md#hceventelapsedtimewithflags) | 返回两个事件运行的持续时间。 |
| [`hcEventQuery`](modules/05-event-management.md#hceventquery) | 查询事件状态。 |
| [`hcEventRecord`](modules/05-event-management.md#hceventrecord) | 在指定流中记录事件。 |
| [`hcEventRecordWithFlags`](modules/05-event-management.md#hceventrecordwithflags) | 在指定流中记录事件。 |
| [`hcEventSynchronize`](modules/05-event-management.md#hceventsynchronize) | 等待事件完成。 此函数将阻塞，直到事件准备就绪，等待在使用 hcEventRecord()记录事件时指定的流中先前所有的工作。 如果尚未对事件调用 hcEventRecord()，此函数将立即返回。 |

### 占用（Occupancy）

| 函数 | 说明 |
|---|---|
| [`hcModuleOccupancyMaxActiveBlocksPerMultiprocessor`](modules/06-occupancy.md#hcmoduleoccupancymaxactiveblockspermultiprocessor) | 在*numBlocks 中返回设备函数句柄的每个流式多处理器的最大活跃块数。 |
| [`hcOccupancyAvailableDynamicSMemPerBlock`](modules/06-occupancy.md#hcoccupancyavailabledynamicsmemperblock) | 在 SM 上启动 numBlocks 块时，返回每个块可用的动态共享内存。 |
| [`hcOccupancyMaxActiveBlocksPerMultiprocessorWithFlags`](modules/06-occupancy.md#hcoccupancymaxactiveblockspermultiprocessorwithflags) | 返回具有指定标志的设备函数的占用率。 |
| [`hcOccupancyMaxPotentialBlockSize`](modules/06-occupancy.md#hcoccupancymaxpotentialblocksize) | 确定网格和块大小以实现内核的最大占用率。 |
| [`hcOccupancyMaxPotentialBlockSizeWithFlags`](modules/06-occupancy.md#hcoccupancymaxpotentialblocksizewithflags) | 返回具有指定标志的设备函数达到最大潜在占用率的网格和块大小。 |

### 版本管理

| 函数 | 说明 |
|---|---|
| [`hcDriverGetVersion`](modules/07-version-management.md#hcdrivergetversion) | 返回HTHPCC 驱动版本。 |
| [`hcRuntimeGetVersion`](modules/07-version-management.md#hcruntimegetversion) | 返回HTHPCC 运行时版本。 |

### 错误处理

| 函数 | 说明 |
|---|---|
| [`hcGetErrorName`](modules/08-error-handling.md#hcgeterrorname) | 以文本形式返回指定错误码的名称。 |
| [`hcGetErrorString`](modules/08-error-handling.md#hcgeterrorstring) | 返回易用的文本字符串消息来解释错误。 |
| [`hcGetLastError`](modules/08-error-handling.md#hcgetlasterror) | 返回HTHPCC 运行时 API 调用返回的最后一个错误。 |
| [`hcPeekAtLastError`](modules/08-error-handling.md#hcpeekatlasterror) | 返回HTHPCC 运行时 API 调用返回的最后一个错误。 |

### 内存分配（Memory Malloc）

| 函数 | 说明 |
|---|---|
| [`hcExtMallocWithFlags`](modules/09-memory-malloc.md#hcextmallocwithflags) | 分配默认加速器上的内存。 |
| [`hcFree`](modules/09-memory-malloc.md#hcfree) | 释放设备或主机上的内存。 |
| [`hcFreeHost`](modules/09-memory-malloc.md#hcfreehost) | 释放主机上的内存。 |
| [`hcHostGetDevicePointer`](modules/09-memory-malloc.md#hchostgetdevicepointer) | 获取通过 hcHostMalloc 分配或由 hcHostRegister 注册的内存的设备指针。 |
| [`hcHostGetFlags`](modules/09-memory-malloc.md#hchostgetflags) | 传回用于分配由 hcMallocHost 分配或由 hcHostRegister 注册的固页主机内存的标志。 |
| [`hcHostRegister`](modules/09-memory-malloc.md#hchostregister) | 将主机内存注册为页面锁定内存，以便可以从当前设备访问。 |
| [`hcHostUnregister`](modules/09-memory-malloc.md#hchostunregister) | 注销已用 hcHostRegister 注册的内存范围。 |
| [`hcMalloc`](modules/09-memory-malloc.md#hcmalloc) | 分配设备上的内存。 |
| [`hcMalloc3D`](modules/09-memory-malloc.md#hcmalloc3d) | 分配设备上的逻辑三维内存对象设。分配设备上最小宽*高*深字节的线性内存，并返回 hcPitchedPtr，其中 ptr 是指向已分配内存的指针。此函数可以填充分配，以确保满足硬件对齐要求。pitchedDevPtr 的 pitch 字段中返回的间距是分配宽度，以字节为单位。 |
| [`hcMallocHost`](modules/09-memory-malloc.md#hcmallochost) | 分配设备可访问的、页面锁定的主机内存。 |
| [`hcMallocPitch`](modules/09-memory-malloc.md#hcmallocpitch) | 分配设备上的 pitched 内存。 |

### 内存复制

| 函数 | 说明 |
|---|---|
| [`hcGetSymbolAddress`](modules/10-memory-copy.md#hcgetsymboladdress) | 查找与 HTHPCC 符号关联的地址。 |
| [`hcGetSymbolSize`](modules/10-memory-copy.md#hcgetsymbolsize) | 查找与 HTHPCC 符号关联的对象的大小。 |
| [`hcMemcpy`](modules/10-memory-copy.md#hcmemcpy) | 将数据从src 复制到 dst。src 和 dst 不能重叠。 |
| [`hcMemcpy2D`](modules/10-memory-copy.md#hcmemcpy2d) | 在主机和设备之间复制数据。 |
| [`hcMemcpy2DAsync`](modules/10-memory-copy.md#hcmemcpy2dasync) | 将数据从src 复制到 dst。src 和 dst 不能重叠。 |
| [`hcMemcpy2DUnaligned`](modules/10-memory-copy.md#hcmemcpy2dunaligned) | 复制二维数组的内存。 |
| [`hcMemcpy3D`](modules/10-memory-copy.md#hcmemcpy3d) | 复制二维数组的内存。此函数根据指针值推断传输类型：主机到主机、主机到设备、设备到设备、设备到主机。 |
| [`hcMemcpy3DAsync`](modules/10-memory-copy.md#hcmemcpy3dasync) | 异步复制二维数组的内存。此函数根据指针值推断传输类型：主机到主机、主机到设备、设备到设备、设备到主机。 |
| [`hcMemcpy3DPeer`](modules/10-memory-copy.md#hcmemcpy3dpeer) | 在上下文之间异步复制内存。 |
| [`hcMemcpy3DPeerAsync`](modules/10-memory-copy.md#hcmemcpy3dpeerasync) | 在上下文之间复制内存。 |
| [`hcMemcpyAsync`](modules/10-memory-copy.md#hcmemcpyasync) | 将数据从src 复制到 dst。src 和 dst 不能重叠。 |
| [`hcMemcpyDtoD`](modules/10-memory-copy.md#hcmemcpydtod) | 在设备之间复制内存。 |
| [`hcMemcpyDtoDAsync`](modules/10-memory-copy.md#hcmemcpydtodasync) | 在设备之间异步复制内存。 |
| [`hcMemcpyDtoH`](modules/10-memory-copy.md#hcmemcpydtoh) | 在主机和设备之间复制数据。 |
| [`hcMemcpyDtoHAsync`](modules/10-memory-copy.md#hcmemcpydtohasync) | 在主机和设备之间异步复制数据。 |
| [`hcMemcpyFromSymbol`](modules/10-memory-copy.md#hcmemcpyfromsymbol) | 从设备上的给定符号指针复制数据。 |
| [`hcMemcpyFromSymbolAsync`](modules/10-memory-copy.md#hcmemcpyfromsymbolasync) | 异步复制设备上给定符号的数据。 |
| [`hcMemcpyHtoD`](modules/10-memory-copy.md#hcmemcpyhtod) | 将内存从主机复制到设备。 |
| [`hcMemcpyHtoDAsync`](modules/10-memory-copy.md#hcmemcpyhtodasync) | 将内存从主机异步复制到设备。 |
| [`hcMemcpyParam2D`](modules/10-memory-copy.md#hcmemcpyparam2d) | 复制二维数组的内存。 |
| [`hcMemcpyParam2DAsync`](modules/10-memory-copy.md#hcmemcpyparam2dasync) | 复制二维数组的内存。 |
| [`hcMemcpyPeer`](modules/10-memory-copy.md#hcmemcpypeer) | Copy memory from one device to memory on another device. |
| [`hcMemcpyPeerAsync`](modules/10-memory-copy.md#hcmemcpypeerasync) | 在两个设备之间异步复制内存。 |
| [`hcMemcpyToSymbol`](modules/10-memory-copy.md#hcmemcpytosymbol) | 将数据复制到设备上的给定符号。 |
| [`hcMemcpyToSymbolAsync`](modules/10-memory-copy.md#hcmemcpytosymbolasync) | 将数据异步复制到设备上的给定符号。 |
| [`hcMemcpyWithStream`](modules/10-memory-copy.md#hcmemcpywithstream) | 使用Stream 异步地将数据从 src 复制到 dst。 ##### 说明 如果未固定主机或目标，则将同步执行内存复制。为了获得最佳性能，请使用 hcMallocHost 来分配异步传输的主机内存。 在 HCC 上，hcMemcpyWithStream 不支持重叠的 H2D 和 D2H 副本。对于 hcMemcpy，始终由与指定流关联的设备执行复制。 对于多 GPU 或端对端配置，建议使用附加在 src 数据物理位于其中的设备上的流。对于最优的端对端复制，复制设备必须能够访问 src 和 dst 指针（通过调用 hcDeviceEnablePeerAccess，将复制代理作为当前设备，将 src/dest 作为 peerDevice 参数）。如果不这样做，hcMemcpy 仍然可以工作，但会使用主机上的暂存缓冲区执行复制。 |

### 内存设置

| 函数 | 说明 |
|---|---|
| [`hcMemset`](modules/11-memory-set.md#hcmemset) | 将设备内存初始化或设置为某个值。 |
| [`hcMemset2D`](modules/11-memory-set.md#hcmemset2d) | 用常数值填充 dst 指向的内存区域。 |
| [`hcMemset2DAsync`](modules/11-memory-set.md#hcmemset2dasync) | 用常数值异步填充 dst 指向的内存区域。 |
| [`hcMemset3D`](modules/11-memory-set.md#hcmemset3d) | 用常量值同步填充 pitchedDevPtr 指向的内存区域。 |
| [`hcMemset3DAsync`](modules/11-memory-set.md#hcmemset3dasync) | 用常量值异步填充 pitchedDevPtr 指向的内存区域。 |
| [`hcMemsetAsync`](modules/11-memory-set.md#hcmemsetasync) | 将设备内存初始化或设置为某个值。 |
| [`hcMemsetD16`](modules/11-memory-set.md#hcmemsetd16) | 初始化设备内存。 |
| [`hcMemsetD16Async`](modules/11-memory-set.md#hcmemsetd16async) | 异步设置设备内存。 |
| [`hcMemsetD2D16`](modules/11-memory-set.md#hcmemsetd2d16) | 初始化设备内存。 |
| [`hcMemsetD2D16Async`](modules/11-memory-set.md#hcmemsetd2d16async) | 异步初始化设备内存。 |
| [`hcMemsetD2D32`](modules/11-memory-set.md#hcmemsetd2d32) | 初始化设备内存。 |
| [`hcMemsetD2D32Async`](modules/11-memory-set.md#hcmemsetd2d32async) | 异步初始化设备内存。 |
| [`hcMemsetD2D8`](modules/11-memory-set.md#hcmemsetd2d8) | 初始化设备内存。 |
| [`hcMemsetD2D8Async`](modules/11-memory-set.md#hcmemsetd2d8async) | 异步初始化设备内存。 |
| [`hcMemsetD32`](modules/11-memory-set.md#hcmemsetd32) | 初始化设备内存。 |
| [`hcMemsetD32Async`](modules/11-memory-set.md#hcmemsetd32async) | 异步初始化设备内存。 |
| [`hcMemsetD8`](modules/11-memory-set.md#hcmemsetd8) | 初始化设备内存。 |
| [`hcMemsetD8Async`](modules/11-memory-set.md#hcmemsetd8async) | 异步初始化设备内存。 |

### 模块管理

| 函数 | 说明 |
|---|---|
| [`hcFuncGetAttribute`](modules/12-module-management.md#hcfuncgetattribute) | 找出给定函数的特定属性。 |
| [`hcFuncGetModule`](modules/12-module-management.md#hcfuncgetmodule) | 返回模块句柄。 |
| [`hcGetFuncBySymbol`](modules/12-module-management.md#hcgetfuncbysymbol) | 获取指向与入口函数 symbolPtr 匹配的设备入口函数的指针。 |
| [`hcLinkAddData`](modules/12-module-management.md#hclinkadddata) | 向挂起的链接器调用添加输入。 |
| [`hcLinkAddFile`](modules/12-module-management.md#hclinkaddfile) | 向挂起的链接器调用添加文件输入。 |
| [`hcLinkComplete`](modules/12-module-management.md#hclinkcomplete) | 完成挂起的链接器调用。 |
| [`hcLinkCreate`](modules/12-module-management.md#hclinkcreate) | 创建挂起的 JIT 链接器调用。 |
| [`hcLinkDestroy`](modules/12-module-management.md#hclinkdestroy) | 销毁JIT 链接器调用的状态。 |
| [`hcModuleGetFunction`](modules/12-module-management.md#hcmodulegetfunction) | 如果模块中存在 kname 函数，将提取该函数。 |
| [`hcModuleGetGlobal`](modules/12-module-management.md#hcmodulegetglobal) | 从模块返回全局指针。 |
| [`hcModuleLoad`](modules/12-module-management.md#hcmoduleload) | 将代码对象从文件加载到模块中。 |
| [`hcModuleLoadData`](modules/12-module-management.md#hcmoduleloaddata) | 从驻留在主机内存中的代码对象构建模块。镜像（image）是指向该位置的指针。 |
| [`hcModuleLoadDataEx`](modules/12-module-management.md#hcmoduleloaddataex) | 从驻留在主机内存中的代码对象构建模块。 图像是指向该位置的指针。未使用选项。 调用 hcDrvModuleLoadData。 |
| [`hcModuleLoadFatBinary`](modules/12-module-management.md#hcmoduleloadfatbinary) | 从驻留在主机内存中的 fatbin 构建模块。fatbin 是指向那个位置的指针。 |
| [`hcModuleUnload`](modules/12-module-management.md#hcmoduleunload) | 释放模块。 |

### 虚拟内存管理

| 函数 | 说明 |
|---|---|
| [`hcMemAddressFree`](modules/13-virtual-memory-management.md#hcmemaddressfree) | 释放虚拟地址范围。 |
| [`hcMemAddressReserve`](modules/13-virtual-memory-management.md#hcmemaddressreserve) | 分配虚拟地址范围预留。 |
| [`hcMemCreate`](modules/13-virtual-memory-management.md#hcmemcreate) | 创建一个HTHPCC 内存句柄，表示由给定属性描述的给定大小的内存分配。 |
| [`hcMemExportToShareableHandle`](modules/13-virtual-memory-management.md#hcmemexporttoshareablehandle) | 将分配导出到请求的可共享句柄类型。 |
| [`hcMemGetAccess`](modules/13-virtual-memory-management.md#hcmemgetaccess) | 获取为给定位置和 ptr 设置的访问标志。 |
| [`hcMemGetAllocationGranularity`](modules/13-virtual-memory-management.md#hcmemgetallocationgranularity) | 计算最小粒度或推荐粒度。 |
| [`hcMemGetAllocationPropertiesFromHandle`](modules/13-virtual-memory-management.md#hcmemgetallocationpropertiesfromhandle) | 检索定义此句柄属性的属性结构的内容。 |
| [`hcMemImportFromShareableHandle`](modules/13-virtual-memory-management.md#hcmemimportfromshareablehandle) | 从请求的可共享句柄类型导入分配。 |
| [`hcMemMap`](modules/13-virtual-memory-management.md#hcmemmap) | 将分配句柄映射到预留的虚拟地址范围。 |
| [`hcMemRelease`](modules/13-virtual-memory-management.md#hcmemrelease) | 释放一个内存句柄，表示先前通过 hcMemCreate 分配的内存分配。 |
| [`hcMemRetainAllocationHandle`](modules/13-virtual-memory-management.md#hcmemretainallocationhandle) | 给定一个地址，返回后备内存分配的分配句柄。 |
| [`hcMemSetAccess`](modules/13-virtual-memory-management.md#hcmemsetaccess) | 为给定虚拟地址范围的 desc 中指定的每个位置设置访问标志。 |
| [`hcMemUnmap`](modules/13-virtual-memory-management.md#hcmemunmap) | 取消映射给定地址范围的后备内存。 |

### 流序内存分配器

| 函数 | 说明 |
|---|---|
| [`hcFreeAsync`](modules/14-stream-ordered-allocator.md#hcfreeasync) | 使用流序语义释放内存。 |
| [`hcMallocAsync`](modules/14-stream-ordered-allocator.md#hcmallocasync) | 使用流序语义分配内存。 |
| [`hcMallocFromPoolAsync`](modules/14-stream-ordered-allocator.md#hcmallocfrompoolasync) | 从具有流序语义的指定池中分配内存。 |
| [`hcMemAllocAsync`](modules/14-stream-ordered-allocator.md#hcmemallocasync) | 使用流序语义分配内存。 |
| [`hcMemAllocFromPoolAsync`](modules/14-stream-ordered-allocator.md#hcmemallocfrompoolasync) | 从具有流序语义的指定池中分配内存。 |
| [`hcMemFreeAsync`](modules/14-stream-ordered-allocator.md#hcmemfreeasync) | 使用流序语义释放内存。 |
| [`hcMemPoolCreate`](modules/14-stream-ordered-allocator.md#hcmempoolcreate) | 创建内存池。 |
| [`hcMemPoolDestroy`](modules/14-stream-ordered-allocator.md#hcmempooldestroy) | 销毁指定的内存池。 |
| [`hcMemPoolExportPointer`](modules/14-stream-ordered-allocator.md#hcmempoolexportpointer) | 导出数据以在进程之间共享内存池分配。 |
| [`hcMemPoolExportToShareableHandle`](modules/14-stream-ordered-allocator.md#hcmempoolexporttoshareablehandle) | 将内存池导出为请求的句柄类型。 |
| [`hcMemPoolGetAccess`](modules/14-stream-ordered-allocator.md#hcmempoolgetaccess) | 从设备返回内存池的可访问性。 |
| [`hcMemPoolGetAttribute`](modules/14-stream-ordered-allocator.md#hcmempoolgetattribute) | 获取内存池的属性。 |
| [`hcMemPoolImportFromShareableHandle`](modules/14-stream-ordered-allocator.md#hcmempoolimportfromshareablehandle) | imports a memory pool from a shared handle. |
| [`hcMemPoolImportPointer`](modules/14-stream-ordered-allocator.md#hcmempoolimportpointer) | 从另一个进程导入内存池分配。 |
| [`hcMemPoolSetAccess`](modules/14-stream-ordered-allocator.md#hcmempoolsetaccess) | 控制设备之间池的可见性。 |
| [`hcMemPoolSetAttribute`](modules/14-stream-ordered-allocator.md#hcmempoolsetattribute) | 设置内存池的属性。 |
| [`hcMemPoolTrimTo`](modules/14-stream-ordered-allocator.md#hcmempooltrimto) | 尝试将内存释放回操作系统。 |

### 流内存操作

| 函数 | 说明 |
|---|---|
| [`hcStreamWaitValue32`](modules/15-stream-memory-ops.md#hcstreamwaitvalue32) | 在指定流中等待 ptr 指向的 32 位内存值满足条件（由 flags 指定比较方式），常用于跨流/跨设备同步。 |
| [`hcStreamWaitValue64`](modules/15-stream-memory-ops.md#hcstreamwaitvalue64) | 在指定流中等待 ptr 指向的 64 位内存值满足条件（由 flags 指定比较方式）。 |
| [`hcStreamWriteValue32`](modules/15-stream-memory-ops.md#hcstreamwritevalue32) | 在指定流中向 ptr 指向的 32 位内存写入 value，写入操作按流顺序执行。 |
| [`hcStreamWriteValue64`](modules/15-stream-memory-ops.md#hcstreamwritevalue64) | 在指定流中向 ptr 指向的 64 位内存写入 value，写入操作按流顺序执行。 |
