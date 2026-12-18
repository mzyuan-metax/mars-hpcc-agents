# 02 · 设备管理

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「设备管理」
> 本模块函数数：27

## 模块描述

本章节介绍 HTHPCC 运行时 API 的设备管理函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcChooseDevice`](#hcchoosedevice) | 选择最符合条件的设备。 |
| [`hcDeviceGet`](#hcdeviceget) | 返回计算设备的句柄。 |
| [`hcDeviceGetAttribute`](#hcdevicegetattribute) | 查询特定的设备属性。 |
| [`hcDeviceGetDefaultMemPool`](#hcdevicegetdefaultmempool) | 返回设备的默认内存池。 |
| [`hcDeviceGetLimit`](#hcdevicegetlimit) | 获取当前设备的资源限制。 |
| [`hcDeviceGetLuid`](#hcdevicegetluid) | 返回设备的 LUID 和设备节点掩码。 |
| [`hcDeviceGetMemPool`](#hcdevicegetmempool) | 获取设备的当前内存池。 |
| [`hcDeviceGetName`](#hcdevicegetname) | 返回设备指定的 GPU 设备的产品名称。 |
| [`hcDeviceGetP2PAttribute`](#hcdevicegetp2pattribute) | 查询两个设备之间链接的属性。 |
| [`hcDeviceGetPCIBusId`](#hcdevicegetpcibusid) | 返回设备的 PCI 总线 ID 字符串。 |
| [`hcDeviceGetSharedMemConfig`](#hcdevicegetsharedmemconfig) | 返回当前设备的共享内存配置。 |
| [`hcDeviceGetStreamPriorityRange`](#hcdevicegetstreampriorityrange) | 返回优先级范围。 |
| [`hcDeviceGetUuid`](#hcdevicegetuuid) | 返回设备的 UUID。 |
| [`hcDeviceReset`](#hcdevicereset) | 复位当前设备到默认状态。 |
| [`hcDeviceSetCacheConfig`](#hcdevicesetcacheconfig) | 设置当前设备的首选缓存配置。 |
| [`hcDeviceSetLimit`](#hcdevicesetlimit) | 设置当前设备的资源限制。 |
| [`hcDeviceSetMemPool`](#hcdevicesetmempool) | 设置设备的当前内存池。 |
| [`hcDeviceSetSharedMemConfig`](#hcdevicesetsharedmemconfig) | 设置当前设备的共享内存配置。 |
| [`hcDeviceSynchronize`](#hcdevicesynchronize) | 等待当前设备上的所有活跃流完成。 |
| [`hcDeviceTotalMem`](#hcdevicetotalmem) | 返回设备上的内存总量。 |
| [`hcGetDevice`](#hcgetdevice) | 返回当前正在使用的设备 ID。 / out / deviceId / 当前正在使用的设备 ID / /---/---/---/ |
| [`hcGetDeviceCount`](#hcgetdevicecount) | 返回具有计算能力的设备的数量。 |
| [`hcGetDeviceFlags`](#hcgetdeviceflags) | 获取为当前设备设置的标志。 |
| [`hcGetDeviceProperties`](#hcgetdeviceproperties) | 返回计算设备的设备属性。 / out / prop / 设备的属性 / /---/---/---/ / in / deviceId / 要查询信息的设备 ID / |
| [`hcSetDevice`](#hcsetdevice) | 将默认设备设置为用于此线程的后续 HC API 调用。 |
| [`hcSetDeviceFlags`](#hcsetdeviceflags) | 当前设备行为根据传递的标志进行变更。 / in / flags / 设置当前设备行为的标志 / /---/---/---/ |
| [`hcSetValidDevices`](#hcsetvaliddevices) | 从指定的设备列表中选择一个有效设备作为当前设备。 |

## 函数详情

### hcChooseDevice

```c
hcError_t hcChooseDevice (int * deviceId, const hcDeviceProp_t * prop)
```

选择最符合条件的设备。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `deviceId` | 设备 ID： 0, 1, 2 |
| in | `prop` | 设备属性指针 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

返回与 deviceID 匹配的设备的详细属性信息，属性详细信息项包括： totalGlobalMem, sharedMemPerBlock, regsPerBlock, warpSize, maxThreadsPerBlock, totalConstMem, multiProcessorCount, l2CacheSize, maxThreadsPerMultiProcessor, memoryClockRate, memoryBusWidth

---

### hcDeviceGet

```c
hcError_t hcDeviceGet (hcDevice_t * device, int ordinal)
```

返回计算设备的句柄。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `device` | 设备句柄 |
| in | `ordinal` | 设备 ID，范围为：0...hcGetDeviceCount() |

**返回值**

`hcSuccess, #hcErrorInavlidDevice`

**说明 / 约束**

在*device 中返回一个设备句柄，由范围[0, hcGetDeviceCount()-1]内的序号给定。

---

### hcDeviceGetAttribute

```c
hcError_t hcDeviceGetAttribute (int * value, enum hcDeviceAttribute_t attr, int deviceId)
```

查询特定的设备属性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `value` | 指向要返回的值的指针 |
| in | `attr` | 要查询的属性 |
| in | `deviceId` | 要查询信息的设备 ID |

**返回值**

`hcSuccess, hcErrorInvalidDevice, hcErrorInvalidValue`

**说明 / 约束**

在*value中返回设备device 上属性attr 的整数值。支持的属性在hcDeviceAttribute_t 中指定： ::hcDevAttrMaxThreadsPerBlock: 每个块的最大线程数 ::hcDevAttrMaxBlockDimX: 块的最大 x 维度 ::hcDevAttrMaxBlockDimY: 块的最大 y 维度 ::hcDevAttrMaxBlockDimZ: 块的最大 z 维度 ::hcDevAttrMaxGridDimX: 网格的最大 x 维度 ::hcDevAttrMaxGridDimY: 网格的最大 y 维度 ::hcDevAttrMaxGridDimZ: 网格的最大 z 维度 ::hcDevAttrMaxSharedMemoryPerBlock: 线程块可用的最大共享内存容量，以字节（byte）为单位 ::hcDevAttrTotalConstantMemory: 设备上可用于 HC C 内核中 constant 变量的内存，以字节为单位 ::hcDevAttrWarpSize: 线程中的扭曲大小 ::hcDevAttrMaxPitch: 内存复制函数允许的最大间距（pitch），以字节为单位，这些函数涉及通过hcMallocPitch()分配的内存区域 ::hcDevAttrMaxTexture1DWidth: 最大一维（1D）纹理宽度 ::hcDevAttrMaxTexture1DLinearWidth: 绑定到线性存储器的一维纹理的最大宽度 ::hcDevAttrMaxTexture1DMipmappedWidth: 最大mipmapped 一维纹理宽度 ::hcDevAttrMaxTexture2DWidth: 最大二维（2D）纹理宽度 ::hcDevAttrMaxTexture2DHeight: 最大二维纹理高度 ::hcDevAttrMaxTexture2DLinearWidth: 绑定到线性存储器的二维纹理的最大宽度 ::hcDevAttrMaxTexture2DLinearHeight: 绑定到线性存储器的二维纹理的最大高度 ::hcDevAttrMaxTexture2DLinearPitch: 绑定到线性存储器的二维纹理的最大间距，以字节为单位 ::hcDevAttrMaxTexture2DMipmappedWidth: 最大mipmapped 二维纹理宽度 ::hcDevAttrMaxTexture2DMipmappedHeight: 最大mipmapped 二维纹理高度 ::hcDevAttrMaxTexture3DWidth: 最大三维（3D）纹理宽度 ::hcDevAttrMaxTexture3DHeight: 最大三维纹理高度 ::hcDevAttrMaxTexture3DDepth: 最大三维纹理深度 ::hcDevAttrMaxTexture3DWidthAlt: 备用最大三维纹理宽度，如果不支持备用最大三维理尺寸，则为 0 ::hcDevAttrMaxTexture3DHeightAlt: 备用最大三维纹理高度，如果不支持备用最大三维理尺寸，则为 0 ::hcDevAttrMaxTexture3DDepthAlt: 备用最大三维纹理深度，如果不支持备用最大三维理尺寸，则为 0 ::hcDevAttrMaxTextureCubemapWidth: 最大立方体贴图（cubemap）纹理宽度或高度 ::hcDevAttrMaxTexture1DLayeredWidth: 最大一维分层纹理宽度 ::hcDevAttrMaxTexture1DLayeredLayers: 一维分层纹理中的最大层数 ::hcDevAttrMaxTexture2DLayeredWidth: 最大二维分层纹理宽度 ::hcDevAttrMaxTexture2DLayeredHeight: 最大二维分层纹理高度 ::hcDevAttrMaxTexture2DLayeredLayers: 二维分层纹理中的最大层数 ::hcDevAttrMaxTextureCubemapLayeredWidth: 最大立方体贴图分层纹理宽度或高度 ::hcDevAttrMaxTextureCubemapLayeredLayers: 立方体贴图分层纹理中的最大层数 ::hcDevAttrMaxSurface1DWidth: 最大一维表面宽度 ::hcDevAttrMaxSurface2DWidth: 最大二维表面宽度 ::hcDevAttrMaxSurface2DHeight: 最大二维表面高度 ::hcDevAttrMaxSurface3DWidth: 最大三维表面宽度 ::hcDevAttrMaxSurface3DHeight: 最大三维表面高度 ::hcDevAttrMaxSurface3DDepth: 最大三维表面深度 ::hcDevAttrMaxSurface1DLayeredWidth: 最大一维分层表面宽度 ::hcDevAttrMaxSurface1DLayeredLayers: 一维分层表面中的最大层数 ::hcDevAttrMaxSurface2DLayeredWidth: 最大二维分层表面宽度 ::hcDevAttrMaxSurface2DLayeredHeight: 最大二维分层表面高度 ::hcDevAttrMaxSurface2DLayeredLayers: 二维分层表面中的最大层数 ::hcDevAttrMaxSurfaceCubemapWidth: 最大立方体贴图表面宽度 ::hcDevAttrMaxSurfaceCubemapLayeredWidth: 最大立方体贴图分层表面宽度 ::hcDevAttrMaxSurfaceCubemapLayeredLayers: 立方体贴图分层表面中的最大层数 ::hcDevAttrMaxRegistersPerBlock: 线程块可用的 32 位寄存器的最大数量 ::hcDevAttrClockRate: 峰值时钟频率，以千赫兹（kilohertz）为单位 ::hcDevAttrTextureAlignment: 对齐要求，与::textureAlign 字节对齐的纹理基址不需要应用于纹理提取的偏移量（offset） ::hcDevAttrTexturePitchAlignment: 对绑定到 pitched 内存的二维纹理引用的间距对齐要求 ::hcDevAttrGpuOverlap: 如果设备可以在执行内核时在主机和设备之间并发复制内存，则为 1；如果不能，则为 0 ::hcDevAttrMultiProcessorCount: 设备上的多处理器数量 ::hcDevAttrKernelExecTimeout: 如果在设备上执行的内核有运行时间限制，则为 1；如果没有，则为 0 ::hcDevAttrIntegrated: 如果设备与内存子系统集成，则为 1；如果没有，则为 0 ::hcDevAttrCanMapHostMemory: 如果设备可以将主机内存映射到 HC 地址空间，则为 1；如果不能，则为 0 ::hcDevAttrComputeMode: 设备当前所处的计算模式。可用模式如下： hcComputeModeDefault: 默认（default）模式，设备不受限制，多个线程可以对此设备使用 hcSetDevice() hcComputeModeExclusive: 计算独占（compute-exclusive）模式，只有一个线程能够对此设备使用 hcSetDevice() hcComputeModeProhibited: 禁止计算（compute-prohibited）模式，任何线程都不能对此设备使用 hcSetDevice() hcComputeModeExclusiveProcess: 计算独占进程（compute-exclusive-process）模式，一个进程中的众多线程能够对此设备使用 hcSetDevice() ::hcDevAttrConcurrentKernels: 如果设备支持在同一个上下文中同时执行多个内核，则为 1；如果不能，则为 0。不保证多个内核将同时驻留在设备上，因此不应依赖此功能来确保正确性 ::hcDevAttrEccEnabled: 如果在设备上启用了纠错，则为 1；如果设备禁用或不支持纠错，则为 0 ::hcDevAttrPciBusId: 设备的 PCI 总线标识符 ::hcDevAttrPciDeviceId: 设备的 PCI 设备（也称为插槽）标识符 ::hcDevAttrMemoryClockRate: 峰值内存时钟频率，以千赫兹为单位 ::hcDevAttrGlobalMemoryBusWidth: 全局内存总线宽度，以位（bit）为单位 ::hcDevAttrL2CacheSize: L2 缓存的大小，以字节为单位。如果设备没有 L2 缓存，则为 0 ::hcDevAttrMaxThreadsPerMultiProcessor: 每个多处理器的最大线程数 ::hcDevAttrUnifiedAddressing: 如果设备与主机共享统一地址空间，则为 1；如果不是，则为 0 ::hcDevAttrComputeCapabilityMajor: 计算能力主版本号 ::hcDevAttrComputeCapabilityMinor: 计算能力次版本号 ::hcDevAttrStreamPrioritiesSupported: 如果设备支持流优先级，则为 1；如果不支持，则为 0 ::hcDevAttrGlobalL1CacheSupported: 如果设备支持在 L1 缓存中缓存全局变量，则为 1；如果不支持，则为 0 ::hcDevAttrLocalL1CacheSupported: 如果设备支持在 L1 缓存中缓存本地变量，则为 1；如果不支持，则为 0 ::hcDevAttrMaxSharedMemoryPerMultiprocessor: 多处理器可用的最大共享内存容量，以字节为单位。此数量由所有驻留在多处理器上的线程块同时共享 ::hcDevAttrMaxRegistersPerMultiprocessor: 多处理器可用的 32 位寄存器的最大数量。此数量由所有驻留在多处理器上的线程块同时共享 ::hcDevAttrManagedMemory: 如果设备支持分配托管内存（managed memory），则为 1；如果不支持，则为 0 ::hcDevAttrIsMultiGpuBoard: 如果设备位于多 GPU 板上，则为 1；如果不是，则为 0 ::hcDevAttrMultiGpuBoardGroupID: 同一个多 GPU 板上一组设备的唯一标识符 ::hcDevAttrHostNativeAtomicSupported: 如果设备和主机之间的链接支持本机原子操作 （atomic operation），则为 1 ::hcDevAttrSingleToDoublePrecisionPerfRatio: 单精度性能（每秒浮点运算）与双精度性能的比例 ::hcDevAttrPageableMemoryAccess: 如果设备无需在其上调用 hcHostRegister 就支持连贯访问分页内存，则为 1；否则为 0 ::hcDevAttrConcurrentManagedAccess: 如果设备可以与 CPU 同时连贯访问托管内存，则为 1；否则为 0 ::hcDevAttrComputePreemptionSupported: 如果设备支 持计 算抢占（ Compute Preemption），则为 1；如果不支持，则为 0 ::hcDevAttrCanUseHostPointerForRegisteredMem: 如果设备可以访问与 CPU 位于相同虚拟地址的主机注册内存，则为 1；否则为 0 ::hcDevAttrCooperativeLaunch: 如果设备支持通过 hcLaunchCooperativeKernel 启动合作内核，则为 1；否则为 0 ::hcDevAttrCooperativeMultiDeviceLaunch: 如 果 设 备 支 持 通 过 hcLaunchCooperativeKernelMultiDevice 启动合作内核，则为 1；否则为 0 ::hcDevAttrCanFlushRemoteWrites: 如果设备支持刷新未完成的远程写入，则为 1；否则为 0 ::hcDevAttrHostRegisterSupported: 如果设备支持通过 hcHostRegister 进行主机内存注册，则为 1；否则为 0 ::hcDevAttrPageableMemoryAccessUsesHostPageTables: 如果设备通过主机的页表访问分页内存，则为 1；否则为 0 ::hcDevAttrDirectManagedMemAccessFromHost: 如果主机无需迁移就可直接访问设备上的托管内存，则为 1；否则为 0 ::hcDevAttrMaxSharedMemoryPerBlockOptin: 设备上每个块共享内存的最大容量。使用 hcFuncSetAttribute 时可以选择此值 ::hcDevAttrMaxBlocksPerMultiprocessor: 多处理器上可存在的线程块的最大数量 ::hcDevAttrMaxPersistingL2CacheSize: 最大 L2 持久性线路容量设置，以字节为单位 ::hcDevAttrMaxAccessPolicyWindowSize: hcAccessPolicyWindow::num_bytes 的最大值 ::hcDevAttrReservedSharedMemoryPerBlock: HC 驱动为每个块预留的共享内存，以字节为单位 ::hcDevAttrSparseHcArraySupported: 如果设备支持稀疏 HC 数组和稀疏 HC mipmapped 数组，则为 1 ::hcDevAttrHostRegisterReadOnlySupported: 设备支持使用 hcHostRegister 标志 hcHostRegisterReadOnly 来注册内存，此内存必须以只读方式映射到 GPU ::hcDevAttrMemoryPoolsSupported: 如果设备支持使用 hcMallocAsync 和 hcMemPool 系列 API，则为 1；否则为 0 ::hcDevAttrGPUDirectRDMASupported: 如果设备支持GPUDirect RDMA API，则为 1；否则为 0 ::hcDevAttrGPUDirectRDMAFlushWritesOptions: 要根据 hcFlushGPUDirectRDMAWritesOptions 枚举进行解释的位掩码 ::hcDevAttrGPUDirectRDMAWritesOrdering: 有关数值，请参见 hcGPUDirectRDMAWritesOrdering 枚举 ::hcDevAttrMemoryPoolSupportedHandleTypes: 基内存池的 IPC 支持的句柄类型的位掩码 ::hcDevAttrDeferredMappingHcArraySupported: 如果设备支持延迟映射 HC 数组和 HC mipmapped 数组，则为 1

---

### hcDeviceGetDefaultMemPool

```c
hcError_t hcDeviceGetDefaultMemPool (hcMemPool_t * memPool, hcDevice_t deivce)
```

返回设备的默认内存池。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `memPool` | 返回的默认内存池 |
| in | `device` | 设备句柄 |
|  | `deivce` |  |

**返回值**

`hcSuccess, #hcErrorInavlidDevice, #hcErrorInavlidValue, hcErrorNotSupported`

**说明 / 约束**

设备的默认内存池包含该设备的设备内存。

---

### hcDeviceGetLimit

```c
hcError_t hcDeviceGetLimit (size_t * pValue, enum hcLimit_t limit)
```

获取当前设备的资源限制。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `pValue` | 返回查询待限制类型的当前大小 |
| in | `limit` | 要查询的限制类型 |

**返回值**

`hcSuccess, hcErrorUnsupportedLimit, hcErrorInvalidValue`

**说明 / 约束**

在*pValue 中返回限制的当前大小。支持的::hcLimit_t 值为： hcLimitStackSize：每个 GPU 线程的堆栈大小，以字节为单位 hcLimitPrintfFifoSize：::printf()设备系统调用使用的共享 FIFO 的大小，以字节为单位 hcLimitMallocHeapSize：::malloc()和::free()设备系统调用使用的堆的大小，以字节为单位 hcLimitDevRuntimeSyncDepth：线程可以调用设备运行时 hcDeviceSynchronize()以等待子网格启动完成的最大网格深度 hcLimitDevRuntimePendingLaunchCount：未完成的设备运行时启动的最大数量 hcLimitMaxL2FetchGranularity: L2 缓存获取粒度（fetch granularity） hcLimitPersistingL2CacheSize: 持久性 L2 缓存大小，以字节为单位

---

### hcDeviceGetLuid

```c
hcError_t hcDeviceGetLuid (char * luid, unsigned int * deviceNodeMask, hcDevice_t dev)
```

返回设备的 LUID 和设备节点掩码。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `luid` |  |
|  | `deviceNodeMask` |  |
|  | `dev` |  |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidDevice`

**说明 / 约束**

返回标识信息（luid 和deviceNodeMask），以允许匹配设备与图形 API。

> **3.10.2.6 真机校准（重要）**：该函数有头文件声明、CN_V02 有条目，但 `libhcruntime.so` **未导出**，真机链接报 `undefined reference to 'hcDeviceGetLuid'`，**3.10.2.6 不可用**。需要设备唯一标识请改用 `hcGetDeviceProperties()` 的 `uuid` 字段（`hcDeviceProp_t.uuid`）。

---

### hcDeviceGetMemPool

```c
hcError_t hcDeviceGetMemPool (hcMemPool_t * memPool, hcDevice_t deivce)
```

获取设备的当前内存池。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `memPool` | 返回的内存池 |
| in | `device` | 设备句柄 |
|  | `deivce` |  |

**返回值**

`hcSuccess, #hcErrorInavlidValue, hcErrorNotSupported`

**说明 / 约束**

返回为该设备提供给 hcDeviceSetMemPool 的最后一个池；如果从未调用过 hcDeviceSetMemPool，则返回设备的默认内存池。 默认情况下，当前内存池是设备的默认内存池， 否则必须使用 hcDeviceSetMemPool 设置返回的池。

---

### hcDeviceGetName

```c
hcError_t hcDeviceGetName (char * name, int len, hcDevice_t device)
```

返回设备指定的 GPU 设备的产品名称。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `name` | 设备的产品名称 |
| in | `len` | 设备的产品名称长度 |
| in | `device` | 设备 ID，范围为：0...hcGetDeviceCount() |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorInavlidDevice`

**说明 / 约束**

返回一个 ASCII 字符串，该字符串在 name 指向的以'\0'结尾的字符串中标识设备 dev。len 指定返回字符串的最大长度。

---

### hcDeviceGetP2PAttribute

```c
hcError_t hcDeviceGetP2PAttribute (int * value, enum hcDeviceP2PAttr attr, int srcDevice, int dstDevice)
```

查询两个设备之间链接的属性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `value` | 请求属性的返回值 |
| in | `attrib` | srcDevice 和 dstDevice 之间链接的请求属性 |
| in | `srcDevice` | 目标链接的源设备 |
| in | `dstDevice` | 目标链接的目标设备 |
|  | `attr` |  |

**返回值**

`hcSuccess, #hcErrorInavlidDevice, hcErrorInvalidValue`

**说明 / 约束**

在*value 中返回 srcDevice 和 dstDevice 之间链接的请求属性 attrib 的值。支持的属性如下： hcDevP2PAttrPerformanceRank: 指示两个设备之间链路性能的相对值。值越低，表示性能越好。0 表示性能最高的链接。 hcDevP2PAttrAccessSupported: 如果启用了端对端访问，则为 1。 hcDevP2PAttrNativeAtomicSupported: 如果支持通过链路执行本机原子操作，则为 1。 hcDevP2PAttrHcArrayAccessSupported: 如果支持通过链接访问 HC 数组，则为 1。 返回值如下： 如果 srcDevice 或 dstDevice 无效，或者它们表示相同的设备，返回hcErrorInvalidDevice。 如果attr 无效，或者 value 为空指针，返回 hcErrorInvalidValue。 如果成功获取 attr 信息，返回 hcSuccess。

---

### hcDeviceGetPCIBusId

```c
hcError_t hcDeviceGetPCIBusId (char * pciBusId, int len, int device)
```

返回设备的 PCI 总线 ID 字符串。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `pciBusId` | 返回的设备的标识符字符串，格式如下： [domain]:[bus]:[device].[function]，其中 domain、bus、device 和 function 都是十六进制值。pciBusId 应该足够大以存储 13 个字符，包括 NULL 终止符。 |
| in | `len` | 要存储在名称中的字符串的最大长度 |
| in | `device` | 要获取标识符字符串的设备 |

**返回值**

`hcSuccess, #hcErrorInavlidDevice, #hcErrorInavlidValue`

**说明 / 约束**

返回一个 ASCII 字符串，该字符串在 pciBusId 指向的以'\0'结尾的字符串中标识设备 dev。len 指定返回字符串的最大长度。

---

### hcDeviceGetSharedMemConfig

```c
hcError_t hcDeviceGetSharedMemConfig (enum hcSharedMemConfig * pConfig)
```

返回当前设备的共享内存配置。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `pConfig` | 返回的缓存配置 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

此函数将在 pConfig 中返回当前设备上共享内存存储体（bank）的当前大小。返回的存储体配置可以是： hcSharedMemBankSizeFourByte：共享内存存储体宽为 4 个字节 hcSharedMemBankSizeEightByte：共享内存存储体宽度为 8 字节

---

### hcDeviceGetStreamPriorityRange

```c
hcError_t hcDeviceGetStreamPriorityRange (int * leastPriority, int * greatestPriority)
```

返回优先级范围。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in,out | `leastPriority` | 返回指向与最低优先级相对应的值的指针 |
| in,out | `greatestPriority` | 返回指向与最高优先级相对应的值的指针 |

**返回值**

`hcSuccess`

**说明 / 约束**

在*leastPriority 和*greatestPriority 中返回分别对应于最低和最高流优先级的数值。流优先级遵循约定：数字越低，优先级越高。 有意义的流优先级范围由[*greatestPriority, *leastPriority]给出。如果用户尝试创建优先级值超出由此 API 指定的有意义范围的流，优先级会自动降低或提高到*leastPriority 或*greatestPriority。有关创建优先级流的详情，参见 hcStreamCreateWithPriority。如果不需要该值，则可以将 NULL 传入 *leastPriority 或*greatestPriority。 如果当前上下文的设备不支持流优先级，则此函数将在*leastPriority 和*greatestPriority 中返回 0，详情参见 hcDeviceGetAttribute。

---

### hcDeviceGetUuid

```c
hcError_t hcDeviceGetUuid (hcUuid_t * uuid, hcDevice_t device)
```

返回设备的 UUID。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `uuid` | 返回的 UUID |
| in | `device` | 要获取标识符字符串的设备 |

**返回值**

`hcSuccess, #hcErrorInavlidValue, #hcErrorInavlidDevice`

**说明 / 约束**

返回 16 个八位字节（16-octets），用于标识结构中 UUID 指向的设备。如果设备处于 MIG 模式，则返回 其唯一标识订阅的MIG 计算实例的 MIG UUID。

---

### hcDeviceReset

```c
hcError_t hcDeviceReset (void)
```

复位当前设备到默认状态。

**返回值**

`hcSuccess`

**说明 / 约束**

显式销毁和清理当前进程中与当前设备关联的所有资源。调用方有责任确保在后续API 调用中不会访问或传递资源，这样做会导致未定义的行为。这些资源包括HTHPCC 类型，例如： ::hcStream_t, hcEvent_t, hcArray_t, hcMipmappedArray_t, ::hcTextureObject_t, ::hcSurfaceObject_t, ::textureRefer ence, ::surfaceReference, hcExternalMemory_t, hcExternalSemaphore_t 和 hcGraphicsResource_t。 对该设备的任何后续 API 调用都将重新初始化该设备。

---

### hcDeviceSetCacheConfig

```c
hcError_t hcDeviceSetCacheConfig (enum hcFuncCache_t cacheConfig)
```

设置当前设备的首选缓存配置。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `cacheConfig` | 请求的缓存配置 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

在 L1 缓存和共享内存使用相同硬件资源的设备上，将通过 cacheConfig 设置当前设备的首选缓存配置。这只是一种偏好。如果可能，运行时将使用请求的配置，但如果需要执行函数，可以自由选择不同的配 置。 在 L1 缓存和共享内存大小固定的设备上，此设置不起任何作用。

---

### hcDeviceSetLimit

```c
hcError_t hcDeviceSetLimit (enum hcLimit_t limit, size_t value)
```

设置当前设备的资源限制。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `limit` | 要设置的限制类型 |
| in | `value` | 限制类型的目标设置值 |

**返回值**

`hcSuccess, hcErrorUnsupportedLimit, hcErrorInvalidValue, hcErrorMemoryAllocation`

**说明 / 约束**

将 limit 设置为 value 是应用程序更新设备维护的当前限制的请求。驱动可以自由修改请求的值以满足硬件（h/w）要求：固定到最小值或最大值、四舍五入到最接近的元素大小等。应用程序可以使用 hcDeviceGetLimit()来确定限制的确切设置。 设置每个::hcLimit 都有自己的特定限制，详情如下： hcLimitStackSize：控制每个 GPU 线程的堆栈大小，以字节为单位。 hcLimitPrintfFifoSize：控制::printf()设备系统调用使用的共享 FIFO 的大小，以字节为单位。在启动任何使用::printf()设备系统调用的内核后，都不得设置 hcLimitPrintfFifoSize。在这种情况下，会返回 hcErrorInvalidValue。 ::hcimitMallocHeapSize：控制::malloc()和::free()设备系统调用使用的堆的大小，以字节为单位。在启动任何使用::malloc() 或::free() 设备系统调用的内核后，都不得设置 hcLimitMallocHeapSize。在这种情况下，会返回 hcErrorInvalidValue。 hcLimitDevRuntimeSyncDepth：控制线程可以安全调用 hcDeviceSynchronize()的网格的最 大嵌 套 深度 在 启动 使 用设 备 运行 时并 在 两级 网格 的默 认 同步 深 度以 上调 用 hcDeviceSynchronize() 的 内核 之前 ，必须 设置 此限 制。 如果 违反 限制 ，对 hcDeviceSynchronize()的调用将失败，错误码为 hcErrorSyncDepthExceeded。此限制可以设置为小于默认值或最大发射深度 24。设置此限制时，请记住，额外级别的同步深度需要运行时预留大量设备内存，这些内存无法再用于用户分配。如果这些设备内存预留失败，hcDeviceSetLimit 会返回 hcErrorMemoryAllocation，并且可以将限制重置为较低的值。此限制仅适用于计算能力为 3.5或更高的 设备。 试图 在计算能 力低 于 3.5 的设备 上设 置此 限制将导 致返回 错误 hcErrorUnsupportedLimit。 hcLimitDevRuntimePendingLaunchCount：控制可以从当前设备进行的未完成设备运行时启动的最大数量。从启动那一刻到已知网格已完成，网格都是未完成的。启动后调用 hcGetLastError() ， 违 反 此 限 制 的 设 备 运 行 时 启 动 失 败 并 返 回 hcErrorLaunchPendingCountExceeded。如果使用设备运行时的模块需要比默认值（2048 次启动）更多的挂起启动，则可以增加此限制。请记住，要想维持额外的挂起启动，需要运行时预留大量的 设备内存，这些内存无法再用于分配。如果这些预留失败时， hcDeviceSetLimit 会返回 hcErrorMemoryAllocation，并且可以将限制重置为较低的值。此限制仅适用于计算能力为 3.5 或更 高的设备。试图在计算能力低于 3.5 的设备上设置此限制将导致返回错误 hcErrorUnsupportedLimit。 hcLimitMaxL2FetchGranularity：控制 L2 缓存获取粒度。值的范围从 0B 到 128B。这纯粹是一个性能提示，可以根据平台忽略或固定。 hcLimitPersistingL2CacheSize：控制可用于持久性 L2 缓存的大小，以字节为单位。这纯粹是一个性能提示，可以根据平台忽略或固定。

---

### hcDeviceSetMemPool

```c
hcError_t hcDeviceSetMemPool (hcDevice_t dev, hcMemPool_t pool)
```

设置设备的当前内存池。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `dev` |  |
|  | `pool` |  |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

内存池必须是指定设备的本地内存池。hcMemAllocAsync 从提供的流设备的当前内存池中分配。默认情况下，设备的当前内存池是其默认内存池。

---

### hcDeviceSetSharedMemConfig

```c
hcError_t hcDeviceSetSharedMemConfig (enum hcSharedMemConfig config)
```

设置当前设备的共享内存配置。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `config` | 要设置的共享内存配置 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

在具有可配置共享内存存储体的设备上，此函数将设置用于所有后续内核启动的共享内存存储体大小。支持的存储体配置为： hcSharedMemBankSizeDefault：将存储体宽度设置为默认的初始设置（当前为 4 个字节） hcSharedMemBankSizeFourByte：将共享内存存储体宽度设置为本机 4 个字节 hcSharedMemBankSizeEightByte：将共享内存存储体宽度设置为本机 8 个字节。此函数在具有固定共享内存存储体大小的设备上不执行任何操作。

---

### hcDeviceSynchronize

```c
hcError_t hcDeviceSynchronize (void)
```

等待当前设备上的所有活跃流完成。

**返回值**

`hcSuccess, hcErrorMemoryAllocation`

**说明 / 约束**

阻塞，直到设备完成所有先前请求的任务。如果先前的某个任务失败，hcDeviceSynchronize()会返回错误。如果为该设备设置了 hcDeviceScheduleBlockingSync 标志，则主机线程直到设备完成其工作都将阻塞。

---

### hcDeviceTotalMem

```c
hcError_t hcDeviceTotalMem (size_t * totmem, hcDevice_t deivce)
```

返回设备上的内存总量。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `totmem` | 返回的设备上可用的内存大小，以字节为单位 |
| in | `device` | 设备句柄 |
|  | `deivce` |  |

**返回值**

`hcSuccess, #hcErrorInavlidDevice, hcErrorInvalidValue`

---

### hcGetDevice

```c
hcError_t hcGetDevice (int * deviceId)
```

返回当前正在使用的设备 ID。 / out / deviceId / 当前正在使用的设备 ID / /---/---/---/

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `deviceId` |  |

**返回值**

`hcSuccess, hcErrorInvalidDevice, hcErrorInvalidValue`

**说明 / 约束**

使用线程局部存储（thread-local-storage）为每个线程维护一个默认设备。此设备隐式用于此线程调用的 HTHPCC 运行时 API。hcGetDevice 在*device 中返回调用主机线程的默认设备。

---

### hcGetDeviceCount

```c
hcError_t hcGetDeviceCount (int * count)
```

返回具有计算能力的设备的数量。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `count` | 返回的具有计算能力的设备的数量 |

**返回值**

`hcSuccess`

**说明 / 约束**

在*count 中返回能够运行计算命令的设备的数量。

---

### hcGetDeviceFlags

```c
hcError_t hcGetDeviceFlags (unsigned int * flags)
```

获取为当前设备设置的标志。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `flags` | 用于存储设备标志的指针 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

---

### hcGetDeviceProperties

```c
hcError_t hcGetDeviceProperties (hcDeviceProp_t * prop, int deviceId)
```

返回计算设备的设备属性。 / out / prop / 设备的属性 / /---/---/---/ / in / deviceId / 要查询信息的设备 ID /

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `prop` |  |
|  | `deviceId` |  |

**返回值**

`hcSuccess, hcErrorInvalidDevice`

**说明 / 约束**

在*prop 中返回设备 dev 的属性。使用 deviceId 指定的设备属性信息填充*prop。

---

### hcSetDevice

```c
hcError_t hcSetDevice (int deviceId)
```

将默认设备设置为用于此线程的后续 HC API 调用。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `deviceId` | 范围 0...hcGetDeviceCount()内的有效设备 |

**返回值**

`hcSuccess, hcErrorInvalidDevice, hcErrorDeviceAlreadyInUse`

**说明 / 约束**

将 device 设置为调用主机线程的默认设备。有效设备 ID 为：0...(hcGetDeviceCount()-1)。众多HC API 隐式使用默认设备： 后续从此主机线程（使用 HCMalloc）分配的任何设备内存都将在 device 上进行分配。 从此主机线程创建的任何流或事件都将与 device 关联。 从该主机线程启动的任何内核都将在 device 上执行，除非指定了特定的流，在这种情况下，将使用与该流关联的设备。 此函数可以从任何主机线程调用。多个主机线程可以使用同一设备。此函数不与旧设备或新设备同步，并且运行时消耗非常小。在进行使用默认设备的 HTHPCC 运行时调用之前，应用程序可以使用 hcSetDevice 快速切换默认设备。 默认设备存储在每个线程的线程局部存储中。线程池实现可以继承上一个线程的默认设备。好的做法是始终在 HC 编码序列开始时调用 hcSetDevice，以建立已知的标准设备

---

### hcSetDeviceFlags

```c
hcError_t hcSetDeviceFlags (unsigned int flag)
```

当前设备行为根据传递的标志进行变更。 / in / flags / 设置当前设备行为的标志 / /---/---/---/

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `flag` |  |

**返回值**

`hcSuccess, hcErrorInvalidDevice, hcErrorSetOnActiveProcess`

**说明 / 约束**

调度标志（schedule flag）会影响HTHPCC 等待设备上运行的命令完成的方式。 hcDeviceScheduleSpin：HTHPCC 运行时将在提交工作的线程中主动自旋（spin），直到命令完成。提供了最低的延迟，但会消耗CPU 核心，并可能增加功率。 hcDeviceScheduleYield：HTHPCC 运行时将 CPU 让给系统，以便其他任务可以使用 CPU。这可能会增加检测完成的延迟，但会消耗更少的功率，并且对系统中的其他任务更友好。 hcDeviceScheduleBlockingSync：在 HTHPCC 平台上，这是 hcDeviceScheduleYield 的同义词。 hcDeviceScheduleAuto：使用启发式方法在 Spin 和 Yield 模式之间进行选择。如果 HTHPCC 上下文的数量大于系统中的逻辑处理器数量，请使用 Spin 进行调度。否则使用 Yield 进行调度。 hcDeviceMapHost：允许映射主机内存。在 HTHPCC 上，这始终是允许的，并且会忽略该标志。 hcDeviceLmemResizeToMax：HTHPCC 会默默忽略该标志。

---

### hcSetValidDevices

```c
hcError_t hcSetValidDevices (int * deviceArray, int len)
```

从指定的设备列表中选择一个有效设备作为当前设备。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `deviceArray` | 尝试的设备列表 |
| in | `len` | 指定列表中的设备数量 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidDevice`

**说明 / 约束**

使用deviceArray 按优先级顺序为 HTHPCC 执行设置设备列表。参数 len 指定列表中的元素数。HTHPCC将按顺序尝试列表中的设备，直到找到有效的设备。 如果未调用此函数，或者如果调用该函数的len 为 0，则HTHPCC 将返回到其默认行为，即从包含系统中所有可用HTHPCC 设备的默认列表中按顺序尝试设备。 如果列表中指定的设备 ID 不存在，此函数会返回 hcErrorInvalidDevice。 如果 len 不为 0 且 deviceArray 为空（ NULL ）， 或者 len 超过系统中的设备数， 则返回 hcErrorInvalidValue。

---
