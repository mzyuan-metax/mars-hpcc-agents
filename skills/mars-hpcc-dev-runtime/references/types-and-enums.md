# 运行时数据类型、枚举与错误码索引

> 来源：《HTHPCC 运行时 API 参考》CN_V02 与《运行时 API 编程指南》CN_V08 正文中出现的枚举常量/错误码。
> 精确的结构体定义以 `/opt/hpcc/include/hc_runtime.h`（及对应头文件）为准。
>
> **真机校准（3.10.2.6）**：本文枚举/错误码名称已与 `/opt/hpcc/include/hcr/hc_runtime_types.h` 核对：`hcErrorInavlidDevice`/`hcErrorInavlidValue` 与正确拼写 `hcErrorInvalidDevice`/`hcErrorInvalidValue` 在头文件中都存在；设备属性枚举的 C 类型名为 `enum hcDeviceAttribute_t`（`hcDeviceGetAttribute` 第二参数），在 C++ 中请写 `enum hcDeviceAttribute_t` 而非不存在的 `hcDeviceAttr_t`；文档中的 `hcDevAttrHandleTypePosixFileDescriptor` 在 3.10.2.6 头文件中不存在，句柄类型见 `hcMemHandleTypePosixFileDescriptor`（`hcMemAllocationHandleType`），设备属性查询用 `hcDeviceAttributeHandleTypePosixFileDescriptorSupported`。

## 错误码（hcError_t）

| 常量 | 说明（文档内摘录） |
|---|---|
| `hcErrorInvalidValue` |  |
| `hcSuccess` |  |
| `hcErrorInavlidDevice` |  |
| `hcErrorInvalidDevice` |  |
| `hcErrorInavlidValue` |  |
| `hcErrorNotSupported` |  |
| `hcErrorUnsupportedLimit` |  |
| `hcErrorMemoryAllocation` |  |
| `hcErrorSyncDepthExceeded` |  |
| `hcErrorLaunchPendingCountExceeded` |  |
| `hcErrorDeviceAlreadyInUse` |  |
| `hcErrorSetOnActiveProcess` |  |
| `hcErrorInvalidResourceHandle` |  |
| `hcErrorNotPermitted` |  |
| `hcErrorStreamCaptureWrongThread` |  |
| `hcErrorStreamCaptureImplicit` |  |
| `hcErrorStreamCaptureUnjoined` |  |
| `hcErrorNotReady` |  |
| `hcErrorIllegalState` |  |
| `hcErrorInitializationError` |  |
| `hcErrorCooperativeLaunchTooLarge` |  |
| `hcErrorInvalidDeviceFunction` |  |
| `hcErrorNotInitialized` |  |
| `hcErrorLaunchFailure` |  |
| `hcErrorOutOfMemory` |  |
| `hcErrorInvalidHandle` |  |
| `hcErrorInvalidDeviceFuntion` |  |
| `hcErrorInvalidSymbol` |  |
| `hcErrorNoKernelImageForDevice` |  |
| `hcErrorInvalidPitchValue` |  |
| `hcErrorInvalidDevicePointer` |  |
| `hcErrorInvalidMemcpyDirection` |  |
| `hcErrorUnknown` |  |
| `hcErrorDeinitialized` |  |
| `hcErrorDeviceUninitialized` |  |
| `hcErrorMemoryFree` |  |
| `hcErrorSymbolNotFound` |  |
| `hcErrorInvalidImage` |  |
| `hcErrorNoBinaryForGpu` |  |
| `hcErrorJitCompilerNotFound` |  |
| `hcErrorNotFound` |  |
| `hcErrorDuplicateLoadModule` |  |
| `hcErrorFileNotFound` |  |
| `hcErrorInvalidKernelFile` |  |
| `hcErrorAlreadyMapped` |  |

## 设备属性（hcDeviceAttribute_t / hcDevAttr*）

| 常量 | 说明（文档内摘录） |
|---|---|
| `hcDevAttrMaxThreadsPerBlock` | 每个块的最大线程数 |
| `hcDevAttrMaxBlockDimX` | 块的最大 x 维度 |
| `hcDevAttrMaxBlockDimY` | 块的最大 y 维度 |
| `hcDevAttrMaxBlockDimZ` | 块的最大 z 维度 |
| `hcDevAttrMaxGridDimX` | 网格的最大 x 维度 |
| `hcDevAttrMaxGridDimY` | 网格的最大 y 维度 |
| `hcDevAttrMaxGridDimZ` | 网格的最大 z 维度 |
| `hcDevAttrMaxSharedMemoryPerBlock` | 线程块可用的最大共享内存容量，以字节（byte）为单位 |
| `hcDevAttrTotalConstantMemory` | 设备上可用于 HC C 内核中 constant 变量的内存，以字节为单位 |
| `hcDevAttrWarpSize` | 线程中的扭曲大小 |
| `hcDevAttrMaxPitch` | 内存复制函数允许的最大间距（pitch），以字节为单位，这些函数涉及通过hcMallocPitch()分配的内存区域 |
| `hcDevAttrMaxTexture1DWidth` | 最大一维（1D）纹理宽度 |
| `hcDevAttrMaxTexture1DLinearWidth` | 绑定到线性存储器的一维纹理的最大宽度 |
| `hcDevAttrMaxTexture1DMipmappedWidth` | 最大mipmapped 一维纹理宽度 |
| `hcDevAttrMaxTexture2DWidth` | 最大二维（2D）纹理宽度 |
| `hcDevAttrMaxTexture2DHeight` | 最大二维纹理高度 |
| `hcDevAttrMaxTexture2DLinearWidth` | 绑定到线性存储器的二维纹理的最大宽度 |
| `hcDevAttrMaxTexture2DLinearHeight` | 绑定到线性存储器的二维纹理的最大高度 |
| `hcDevAttrMaxTexture2DLinearPitch` | 绑定到线性存储器的二维纹理的最大间距，以字节为单位 |
| `hcDevAttrMaxTexture2DMipmappedWidth` | 最大mipmapped 二维纹理宽度 |
| `hcDevAttrMaxTexture2DMipmappedHeight` | 最大mipmapped 二维纹理高度 |
| `hcDevAttrMaxTexture3DWidth` | 最大三维（3D）纹理宽度 |
| `hcDevAttrMaxTexture3DHeight` | 最大三维纹理高度 |
| `hcDevAttrMaxTexture3DDepth` | 最大三维纹理深度 |
| `hcDevAttrMaxTexture3DWidthAlt` | 备用最大三维纹理宽度，如果不支持备用最大三维理尺寸，则为 0 |
| `hcDevAttrMaxTexture3DHeightAlt` | 备用最大三维纹理高度，如果不支持备用最大三维理尺寸，则为 0 |
| `hcDevAttrMaxTexture3DDepthAlt` | 备用最大三维纹理深度，如果不支持备用最大三维理尺寸，则为 0 |
| `hcDevAttrMaxTextureCubemapWidth` | 最大立方体贴图（cubemap）纹理宽度或高度 |
| `hcDevAttrMaxTexture1DLayeredWidth` | 最大一维分层纹理宽度 |
| `hcDevAttrMaxTexture1DLayeredLayers` | 一维分层纹理中的最大层数 |
| `hcDevAttrMaxTexture2DLayeredWidth` | 最大二维分层纹理宽度 |
| `hcDevAttrMaxTexture2DLayeredHeight` | 最大二维分层纹理高度 |
| `hcDevAttrMaxTexture2DLayeredLayers` | 二维分层纹理中的最大层数 |
| `hcDevAttrMaxTextureCubemapLayeredWidth` | 最大立方体贴图分层纹理宽度或高度 |
| `hcDevAttrMaxTextureCubemapLayeredLayers` | 立方体贴图分层纹理中的最大层数 |
| `hcDevAttrMaxSurface1DWidth` | 最大一维表面宽度 |
| `hcDevAttrMaxSurface2DWidth` | 最大二维表面宽度 |
| `hcDevAttrMaxSurface2DHeight` | 最大二维表面高度 |
| `hcDevAttrMaxSurface3DWidth` | 最大三维表面宽度 |
| `hcDevAttrMaxSurface3DHeight` | 最大三维表面高度 |
| `hcDevAttrMaxSurface3DDepth` | 最大三维表面深度 |
| `hcDevAttrMaxSurface1DLayeredWidth` | 最大一维分层表面宽度 |
| `hcDevAttrMaxSurface1DLayeredLayers` | 一维分层表面中的最大层数 |
| `hcDevAttrMaxSurface2DLayeredWidth` | 最大二维分层表面宽度 |
| `hcDevAttrMaxSurface2DLayeredHeight` | 最大二维分层表面高度 |
| `hcDevAttrMaxSurface2DLayeredLayers` | 二维分层表面中的最大层数 |
| `hcDevAttrMaxSurfaceCubemapWidth` | 最大立方体贴图表面宽度 |
| `hcDevAttrMaxSurfaceCubemapLayeredWidth` | 最大立方体贴图分层表面宽度 |
| `hcDevAttrMaxSurfaceCubemapLayeredLayers` | 立方体贴图分层表面中的最大层数 |
| `hcDevAttrMaxRegistersPerBlock` | 线程块可用的 32 位寄存器的最大数量 |
| `hcDevAttrClockRate` | 峰值时钟频率，以千赫兹（kilohertz）为单位 |
| `hcDevAttrTextureAlignment` | 对齐要求，与::textureAlign 字节对齐的纹理基址不需要应用于纹理提取的偏移量（offset） |
| `hcDevAttrTexturePitchAlignment` | 对绑定到 pitched 内存的二维纹理引用的间距对齐要求 |
| `hcDevAttrGpuOverlap` | 如果设备可以在执行内核时在主机和设备之间并发复制内存，则为 1；如果不能，则为 0 |
| `hcDevAttrMultiProcessorCount` | 设备上的多处理器数量 |
| `hcDevAttrKernelExecTimeout` | 如果在设备上执行的内核有运行时间限制，则为 1；如果没有，则为 0 |
| `hcDevAttrIntegrated` | 如果设备与内存子系统集成，则为 1；如果没有，则为 0 |
| `hcDevAttrCanMapHostMemory` | 如果设备可以将主机内存映射到 HC 地址空间，则为 1；如果不能，则为 0 |
| `hcDevAttrComputeMode` | 设备当前所处的计算模式。可用模式如下： |
| `hcDevAttrConcurrentKernels` | 如果设备支持在同一个上下文中同时执行多个内核，则为 1；如果不能，则为 0。不保证多个内核将同时驻留在设备上，因此不应依赖此功能来确保正确性 |
| `hcDevAttrEccEnabled` | 如果在设备上启用了纠错，则为 1；如果设备禁用或不支持纠错，则为 0 |
| `hcDevAttrPciBusId` | 设备的 PCI 总线标识符 |
| `hcDevAttrPciDeviceId` | 设备的 PCI 设备（也称为插槽）标识符 |
| `hcDevAttrMemoryClockRate` | 峰值内存时钟频率，以千赫兹为单位 |
| `hcDevAttrGlobalMemoryBusWidth` | 全局内存总线宽度，以位（bit）为单位 |
| `hcDevAttrL2CacheSize` | L2 缓存的大小，以字节为单位。如果设备没有 L2 缓存，则为 0 |
| `hcDevAttrMaxThreadsPerMultiProcessor` | 每个多处理器的最大线程数 |
| `hcDevAttrUnifiedAddressing` | 如果设备与主机共享统一地址空间，则为 1；如果不是，则为 0 |
| `hcDevAttrComputeCapabilityMajor` | 计算能力主版本号 |
| `hcDevAttrComputeCapabilityMinor` | 计算能力次版本号 |
| `hcDevAttrStreamPrioritiesSupported` | 如果设备支持流优先级，则为 1；如果不支持，则为 0 |
| `hcDevAttrGlobalL1CacheSupported` | 如果设备支持在 L1 缓存中缓存全局变量，则为 1；如果不支持，则为 0 |
| `hcDevAttrLocalL1CacheSupported` | 如果设备支持在 L1 缓存中缓存本地变量，则为 1；如果不支持，则为 0 |
| `hcDevAttrMaxSharedMemoryPerMultiprocessor` | 多处理器可用的最大共享内存容量，以字节为单位。此数量由所有驻留在多处理器上的线程块同时共享 |
| `hcDevAttrMaxRegistersPerMultiprocessor` | 多处理器可用的 32 位寄存器的最大数量。此数量由所有驻留在多处理器上的线程块同时共享 |
| `hcDevAttrManagedMemory` | 如果设备支持分配托管内存（managed memory），则为 1；如果不支持，则为 0 |
| `hcDevAttrIsMultiGpuBoard` | 如果设备位于多 GPU 板上，则为 1；如果不是，则为 0 |
| `hcDevAttrMultiGpuBoardGroupID` | 同一个多 GPU 板上一组设备的唯一标识符 |
| `hcDevAttrHostNativeAtomicSupported` | 如果设备和主机之间的链接支持本机原子操作 |
| `hcDevAttrSingleToDoublePrecisionPerfRatio` | 单精度性能（每秒浮点运算）与双精度性能的比例 |
| `hcDevAttrPageableMemoryAccess` | 如果设备无需在其上调用 hcHostRegister 就支持连贯访问分页内存，则为 1；否则为 0 |
| `hcDevAttrConcurrentManagedAccess` | 如果设备可以与 CPU 同时连贯访问托管内存，则为 1；否则为 0 |
| `hcDevAttrComputePreemptionSupported` | 如果设备支 持计 算抢占（ Compute Preemption），则为 1；如果不支持，则为 0 |
| `hcDevAttrCanUseHostPointerForRegisteredMem` | 如果设备可以访问与 CPU 位于相同虚拟地址的主机注册内存，则为 1；否则为 0 |
| `hcDevAttrCooperativeLaunch` | 如果设备支持通过 hcLaunchCooperativeKernel 启动合作内核，则为 1；否则为 0 |
| `hcDevAttrCooperativeMultiDeviceLaunch` | 如 果 设 备 支 持 通 过 hcLaunchCooperativeKernelMultiDevice 启动合作内核，则为 1；否则为 0 |
| `hcDevAttrCanFlushRemoteWrites` | 如果设备支持刷新未完成的远程写入，则为 1；否则为 0 |
| `hcDevAttrHostRegisterSupported` | 如果设备支持通过 hcHostRegister 进行主机内存注册，则为 1；否则为 0 |
| `hcDevAttrPageableMemoryAccessUsesHostPageTables` | 如果设备通过主机的页表访问分页内存，则为 1；否则为 0 |
| `hcDevAttrDirectManagedMemAccessFromHost` | 如果主机无需迁移就可直接访问设备上的托管内存，则为 1；否则为 0 |
| `hcDevAttrMaxSharedMemoryPerBlockOptin` | 设备上每个块共享内存的最大容量。使用 |
| `hcDevAttrMaxBlocksPerMultiprocessor` | 多处理器上可存在的线程块的最大数量 |
| `hcDevAttrMaxPersistingL2CacheSize` | 最大 L2 持久性线路容量设置，以字节为单位 |
| `hcDevAttrMaxAccessPolicyWindowSize` | hcAccessPolicyWindow::num_bytes 的最大值 |
| `hcDevAttrReservedSharedMemoryPerBlock` | HC 驱动为每个块预留的共享内存，以字节为单位 |
| `hcDevAttrSparseHcArraySupported` | 如果设备支持稀疏 HC 数组和稀疏 HC mipmapped 数组，则为 1 |
| `hcDevAttrHostRegisterReadOnlySupported` | 设备支持使用 hcHostRegister 标志 |
| `hcDevAttrMemoryPoolsSupported` | 如果设备支持使用 hcMallocAsync 和 hcMemPool 系列 API，则为 1；否则为 0 |
| `hcDevAttrGPUDirectRDMASupported` | 如果设备支持GPUDirect RDMA API，则为 1；否则为 0 |
| `hcDevAttrGPUDirectRDMAFlushWritesOptions` | 要根据 |
| `hcDevAttrGPUDirectRDMAWritesOrdering` | 有关数值，请参见 |
| `hcDevAttrMemoryPoolSupportedHandleTypes` | 基内存池的 IPC 支持的句柄类型的位掩码 |
| `hcDevAttrDeferredMappingHcArraySupported` | 如果设备支持延迟映射 HC 数组和 HC mipmapped 数组，则为 1 |
| `hcDeviceAttributeMaxSharedMemoryPerBlock` |  |
| `hcDevAttrHandleTypePosixFileDescriptor` | ⚠️ 3.10.2.6 头文件中**无此标识符**；正确用法见 `hcMemHandleTypePosixFileDescriptor` / `hcDeviceAttributeHandleTypePosixFileDescriptorSupported` |

## 设备限制（hcLimit_t）

| 常量 | 说明（文档内摘录） |
|---|---|
| `hcLimitStackSize` | 每个 GPU 线程的堆栈大小，以字节为单位 |
| `hcLimitPrintfFifoSize` | ::printf()设备系统调用使用的共享 FIFO 的大小，以字节为单位 |
| `hcLimitMallocHeapSize` | ::malloc()和::free()设备系统调用使用的堆的大小，以字节为单位 |
| `hcLimitDevRuntimeSyncDepth` | 线程可以调用设备运行时 hcDeviceSynchronize()以等待子网格启动完成的最大网格深度 |
| `hcLimitDevRuntimePendingLaunchCount` | 未完成的设备运行时启动的最大数量 |
| `hcLimitMaxL2FetchGranularity` | L2 缓存获取粒度（fetch granularity） |
| `hcLimitPersistingL2CacheSize` | 持久性 L2 缓存大小，以字节为单位 |

## 流相关标志/枚举

| 常量 | 说明（文档内摘录） |
|---|---|
| `hcStreamLegacy` |  |
| `hcStreamPerThread` |  |
| `hcStreamAttrID` |  |
| `hcStreamAttrValue` |  |
| `hcStreamCallback_t` |  |
| `hcStreamCaptureMode` |  |
| `hcStreamCaptureStatus` |  |
| `hcStreamCaptureModeRelaxed` | 不禁止本地线程进行可能不安全的 API 调用。请注意，仍然禁止线程进行必然与流捕获冲突的 API 调用，例如，尝试对捕获序列中最后记录的事件执行 hcEventQuery。 |
| `hcStreamDefault` | 默认流创建标志。 |
| `hcStreamNonBlocking` | 指定在创建的流中运行的工作可以与流 0（空流）中的工作同时运行，并且创建的流不应与流 0 执行隐式同步。 |
| `hcStreamAllThread` |  |
| `hcStreamCaptureStatusActive` | 流正在进行捕获。 |
| `hcStreamCaptureStatusNone` | 流未进行捕获。 |
| `hcStreamCaptureStatusInvalidated` | 流正在进行捕获，但错误使捕获序列无效。必须在启动捕获序列的流上使用 hcStreamEndCapture 终止它，才能继续使用流。 |
| `hcStreamCaptureModeGlobal` | 这 是 默 认 模 式 。 如 果 本 地 线 程 具 有 未 在 cuStreamBeginCapture 使用 hcStreamCaptureModeRelaxed 启动的持续… |
| `hcStreamCaptureModeThreadLocal` | 如 果 本 地 线 程 具 有 未 使 用 hcStreamCaptureModeRelaxed 启动的持续捕获序列，则禁止其进行可能不安全的 API 调用。忽略其他线程中的并发捕… |

## 事件相关标志/枚举

| 常量 | 说明（文档内摘录） |
|---|---|
| `hcEventRecord` |  |
| `hcEventWaitDefault` | 默认事件创建标志。 |
| `hcEventWaitExternal` | 在执行流捕获时，事件在图中被捕获为外部事件节点。 |
| `hcEventRecordWithFlags` |  |
| `hcEventBlockingSync` | 该事件将使用阻塞同步。如果对此事件调用 hcEventSynchronize，在事件完成之前，线程都将阻塞。这会增加同步的延迟，但会导致其他CPU 线程的功耗更低，资源更多。 |
| `hcEventDisableTiming` | 禁用定时信息的记录。使用此标志创建的事件不会记录分析数据，且如果用于同步，则会提供最佳性能。 |
| `hcEventInterprocess` |  |
| `hcEventDefault` | 默认标志。该事件将使用主动同步（active synchronization）并支持计时。阻塞同步提供了尽可能低的延迟，但代价是花费一个CPU 对事件进行轮询（poll）。 |
| `hcEventRecordDefault` | 默认事件记录标志。 |
| `hcEventRecordExternal` | 在执行流捕获时，事件在图中被捕获为外部事件节点。 |

## 内存相关标志/枚举（hcMem*）

| 常量 | 说明（文档内摘录） |
|---|---|
| `hcMemAttachSingle` |  |
| `hcMemAttachGlobal` |  |
| `hcMemAttachHost` |  |
| `hcMemcpy` |  |
| `hcMemcpyKind` |  |
| `hcMemcpyAsync` |  |
| `hcMemcpyWithStream` |  |
| `hcMemcpyPeer` |  |
| `hcMemcpyPeerAsync` |  |
| `hcMemcpyParam2D` |  |
| `hcMemcpyParam2DAsync` |  |
| `hcMemcpy2D` |  |
| `hcMemcpy2DAsync` |  |
| `hcMemcpyFromSymbol` |  |
| `hcMemcpyDefault` |  |
| `hcMemcpyFromSymbolAsync` |  |
| `hcMemcpyToSymbol` |  |
| `hcMemcpyToSymbolAsync` |  |
| `hcMemcpy2DUnaligned` |  |
| `hcMemcpy3D` |  |
| `hcMemcpy3DParms` |  |
| `hcMemcpy3DAsync` |  |
| `hcMemcpy3DPeer` |  |
| `hcMemcpy3DPeerAsync` |  |
| `hcMemcpyDtoD` |  |
| `hcMemcpyDtoDAsync` |  |
| `hcMemcpyDtoH` |  |
| `hcMemcpyDtoHAsync` |  |
| `hcMemcpyHtoD` |  |
| `hcMemcpyHtoDAsync` |  |
| `hcMemcpyHostToHost` |  |
| `hcMemcpyHostToDevice` |  |
| `hcMemcpyDeviceToHost` |  |
| `hcMemcpyDeviceToDevice` |  |
| `hcMemcpyToArray` |  |
| `hcMemcpy2DToArray` |  |
| `hcMemcpyFromArray` |  |
| `hcMemAddressReserve` |  |
| `hcMemAddressFree` |  |
| `hcMemAllocationProp` |  |
| `hcMemSetAccess` |  |
| `hcMemAccessDesc` |  |
| `hcMemLocation` |  |
| `hcMemAllocationGranularity_flags` |  |
| `hcMemAllocationHandleType` |  |
| `hcMemPoolProps` |  |
| `hcMemAccessFlags` |  |
| `hcMemPoolAttr` |  |
| `hcMemPoolAttrReleaseThreshold` |  |
| `hcMemAllocationTypePinned` |  |
| `hcMemLocationTypeDevice` |  |

## 函数/共享内存/缓存配置

| 常量 | 说明（文档内摘录） |
|---|---|
| `hcSharedMemConfig` |  |
| `hcFuncCache_t` |  |
| `hcSharedMemBankSizeFourByte` | 共享内存存储体宽为 4 个字节 |
| `hcSharedMemBankSizeEightByte` | 共享内存存储体宽度为 8 字节 |
| `hcSharedMemBankSizeDefault` | 将存储体宽度设置为默认的初始设置（当前为 4 个字节） |
| `hcDeviceScheduleBlockingSync` | 在 HTHPCC 平台上，这是 hcDeviceScheduleYield 的同义词。 |
| `hcDeviceScheduleSpin` | HTHPCC 运行时将在提交工作的线程中主动自旋（spin），直到命令完成。提供了最低的延迟，但会消耗CPU 核心，并可能增加功率。 |
| `hcDeviceScheduleYield` | HTHPCC 运行时将 CPU 让给系统，以便其他任务可以使用 CPU。这可能会增加检测完成的延迟，但会消耗更少的功率，并且对系统中的其他任务更友好。 |
| `hcDeviceScheduleAuto` | 使用启发式方法在 Spin 和 Yield 模式之间进行选择。如果 HTHPCC 上下文的数量大于系统中的逻辑处理器数量，请使用 Spin 进行调度。否则使用 Yield 进行调度… |
| `hcDeviceMapHost` | 允许映射主机内存。在 HTHPCC 上，这始终是允许的，并且会忽略该标志。 |
| `hcFuncAttributes` |  |
| `hcFuncAttribute` |  |
| `hcFuncAttributeMaxDynamicSharedMemorySize` | 请求的动态分配共享内存的最大大小，以字节为 单 位 。 此 值 与 函 数 属 性 sharedSizeBytes 之 和 不 能 超 过 设 备 属 性 hcDeviceAttr… |
| `hcFuncAttributePreferredSharedMemoryCarveout` | 在 L1 缓存和共享内存使用相同硬件资源的设备上，这将设置共享内存划分首选项，占总共享内存的百分比。这只是一个提示，如果需要执行此函数，驱动可以选择不同的比例。 |
