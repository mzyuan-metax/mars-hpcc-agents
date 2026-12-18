# 09 · 内存分配（Memory Malloc）

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「内存分配（Memory Malloc）」
> 本模块函数数：11

## 模块描述

本章节介绍 HTHPCC 运行时 API 的内存分配函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcExtMallocWithFlags`](#hcextmallocwithflags) | 分配默认加速器上的内存。 |
| [`hcFree`](#hcfree) | 释放设备或主机上的内存。 |
| [`hcFreeHost`](#hcfreehost) | 释放主机上的内存。 |
| [`hcHostGetDevicePointer`](#hchostgetdevicepointer) | 获取通过 hcHostMalloc 分配或由 hcHostRegister 注册的内存的设备指针。 |
| [`hcHostGetFlags`](#hchostgetflags) | 传回用于分配由 hcMallocHost 分配或由 hcHostRegister 注册的固页主机内存的标志。 |
| [`hcHostRegister`](#hchostregister) | 将主机内存注册为页面锁定内存，以便可以从当前设备访问。 |
| [`hcHostUnregister`](#hchostunregister) | 注销已用 hcHostRegister 注册的内存范围。 |
| [`hcMalloc`](#hcmalloc) | 分配设备上的内存。 |
| [`hcMalloc3D`](#hcmalloc3d) | 分配设备上的逻辑三维内存对象设。分配设备上最小宽*高*深字节的线性内存，并返回 hcPitchedPtr，其中 ptr 是指向已分配内存的指针。此函数可以填充分配，以确保满足硬件对齐要求。pitchedDevPtr 的 pitch 字段中返回的间距是分配宽度，以字节为单位。 |
| [`hcMallocHost`](#hcmallochost) | 分配设备可访问的、页面锁定的主机内存。 |
| [`hcMallocPitch`](#hcmallocpitch) | 分配设备上的 pitched 内存。 |

## 函数详情

### hcExtMallocWithFlags

```c
hcError_t hcExtMallocWithFlags (void ** ptr, size_t sizeBytes, unsigned int flags)
```

分配默认加速器上的内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `ptr` | 指向已分配内存的指针 |
| in | `size` | 请求的内存大小 |
| in | `flags` | 内存分配的类型 |
|  | `sizeBytes` |  |

**返回值**

`hcSuccess, #hcErrorOutOfMemory, hcErrorInvalidValue (bad context, null *ptr)`

---

### hcFree

```c
hcError_t hcFree (void * ptr)
```

释放设备或主机上的内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `ptr` | 指向待释放的内存的指针 |

**返回值**

`hcSuccess, hcErrorInvalidValue (pointer is invalid)`

**说明 / 约束**

释放 ptr 指向的内存空间，该内存空间必须由之前对 hcMalloc()、hcMallocPitch()、hcMallocHost()等的调用返回。另外，如果之前已经调用过hcFree(ptr)，则会返回错误。如果 ptr 为 0，则不执行任何操作。hcFree()失败时，返回 hcErrorInvalidValue。

---

### hcFreeHost

```c
hcError_t hcFreeHost (void * ptr)
```

释放主机上的内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `ptr` | 指向待释放的内存的指针 |

**返回值**

`hcSuccess, hcErrorInvalidValue (pointer is invalid)`

**说明 / 约束**

释放 ptr 指向的内存空间，该内存空间必须由之前对 hcMallocHost()的调用返回。另外，如果之前已经调用过 hcFreeHost(ptr)，则会返回错误。如果 ptr 为 0，则不执行任何操作。hcFreeHost()失败时，返回 hcErrorInvalidValue。

---

### hcHostGetDevicePointer

```c
hcError_t hcHostGetDevicePointer (void ** devPtr, void * hostPtr, unsigned int flags = 0)
```

获取通过 hcHostMalloc 分配或由 hcHostRegister 注册的内存的设备指针。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `devPtr` | 指向内存的设备指针 |
| in | `hostPtr` | 指向内存的主机指针 |
| in | `flags` | 扩展的标志，目前默认为 0 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

对于设备属性 hcDevAttrCanUseHostPointerForRegisteredMem 具有非零值的设备，也可以使用主机指针 devPtr 从设备访问内存。hcHostGetDevicePointer()返回的设备指针可能与原始主机指针 devPtr匹配或不匹配，取决于应用程序可见的设备。 如果应用程序可见的所有设备的设备属性都为非零值，则 hcHostGetDevicePointer()返回的设备指针将与原始指针 devPtr 匹配。 如果应用程序可见的任意设备的设备属性为零值，则 hcHostGetDevicePointer()返回的设备指针将与原始主机指针 devPtr 不匹配，但只要启用了统一虚拟寻址（UVA, Unified Virtual Addressing），它将适用于所有设备。在这样的系统中，使用设备属性具有非零值的设备上的任一指针来访问存储器是有效的。然而，请注意，这样的设备应该仅使用两个指针中的一个来访问存储器，而不是同时使用这两个指针。

---

### hcHostGetFlags

```c
hcError_t hcHostGetFlags (unsigned int * flagsPtr, void * hostPtr)
```

传回用于分配由 hcMallocHost 分配或由 hcHostRegister 注册的固页主机内存的标志。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hostPtr` | 指向内存的主机指针 |
| out | `flagsPtr` | 主机内存的标志 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

如 果输入指 针不在由 hcMallocHost() 分配 或由 hcHostRegister() 注 册的地址 范围内， 则 hcHostGetFlags()将失败。

---

### hcHostRegister

```c
hcError_t hcHostRegister (void * hostPtr, size_t sizeBytes, unsigned int flags = hcHostRegisterDefault)
```

将主机内存注册为页面锁定内存，以便可以从当前设备访问。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hostPtr` | 指向内存的主机指针 |
| in | `sizeBytes` | 将要注册的内存字节数 |
| in | `flags` | 扩展的标志，目前默认为 0 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorMemoryAllocation`

**说明 / 约束**

页面锁定由 hostPtr 和 sizeBytes 指定的内存范围，并将其映射到由 flags 指定的设备。这个内存范围也被添加到与 hcMalllocHost()相同的跟踪机制中，以自动加速对 hcMemcpy*()等函数的调用。由于可以从设备直接访问此内存，因此可以使用比未注册的分页内存高得多的带宽来读取或写入此内存。页面锁定过多的内存可能会降低系统性能，因为这会减少系统可用于分页的内存容量。因此，最好谨慎地使用此函数来注册用于主机和设备之间数据交换的交换区（ staging area ）。 只有设备属性 hcDevAttrHostRegisterSupported 具有非零值的设备才支持 hcHostRegister。 flags 参数允许指定影响分配的不同选项，如下所示。 hcHostRegisterDefault：内存是映射的，且可移植的。 hcHostRegisterPortable：所有上下文都认为内存是已注册的。 hcHostRegisterMapped ： 将 分 配 映 射 到 当 前 设 备 的 地 址 空 间 中 。 可 以 通 过 hcHostGetDevicePointer 获取设备指针。 对于设备属性 hcDevAttrCanUseHostPointerForRegisteredMem 具有非零值的设备，也可以使用主机指针 ptr 从设备访问内存。hcHostGetDevicePointer()返回的设备指针可能与原始主机指针 ptr 匹配或不匹配，取决于应用程序可见的设备。如果应用程序可见的所有设备的设备属性都为非零值，则 hcHostGetDevicePointer()返回的设备指针将与原始指针 ptr 匹配。如果应用程序可见的任意设备的设备属性为零值，则hcHostGetDevicePointer()返回的设备指针将与原始主机指针 ptr 不匹配，但只要启用了 UVA，它将适用于所有设备。在这样的系统中，使用设备属性具有非零值的设备上的任一指针来访问存储器是有效的。然而，请注意，这样的设备应该仅使用两个指针中的一个来访问存储器，而不是同时使用这两个指针。 由此函数进行页面锁定的内存必须使用hcHostUnregister()进行注销。

---

### hcHostUnregister

```c
hcError_t hcHostUnregister (void * hostPtr)
```

注销已用 hcHostRegister 注册的内存范围。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hostPtr` | 指向要注销的内存的主机指针 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

取消映射其基地址由 hostPtr 指定的内存范围，并再次使其分页。基地址必须与指定给 hcHostRegister()的基地址相同。

---

### hcMalloc

```c
hcError_t hcMalloc (void ** ptr, size_t sizeBytes)
```

分配设备上的内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `ptr` | 指向已分配设备内存的指针 |
| in | `sizeBytes` | 请求的分配大小，以字节为单位 |

**返回值**

`hcSuccess, hcErrorMemoryAllocation (bad context, not enough memory), hcErrorInvalidValue (null`

**说明 / 约束**

*ptr) 在设备上分配 sizeBytes 字节的线性内存，并在*ptr 中返回一个指向已分配内存的指针。已分配内存对于 任何 类型 的变 量都 是适 当对 齐的 。如 果内 存不 足， hcMalloc() 会 在失 败时返 回 hcErrorMemoryAllocation。

---

### hcMalloc3D

```c
hcError_t hcMalloc3D (struct hcPitchedPtr * pitchedDevPtr, struct hcExtent extent)
```

分配设备上的逻辑三维内存对象设。分配设备上最小宽*高*深字节的线性内存，并返回 hcPitchedPtr，其中 ptr 是指向已分配内存的指针。此函数可以填充分配，以确保满足硬件对齐要求。pitchedDevPtr 的 pitch 字段中返回的间距是分配宽度，以字节为单位。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `pitchedDevPtr` | 指向已分配 pitched 设备内存的指针 |
| in | `extent` | 请求的分配大小，以字节为单位 |

**返回值**

`错误码`

---

### hcMallocHost

```c
hcError_t hcMallocHost (void ** ptr, size_t size, unsigned int flags = hcMallocHostDefault)
```

分配设备可访问的、页面锁定的主机内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `ptr` | 指向已分配主机固页内存的指针 |
| in | `size` | 请求的内存大小 |
| in | `flags` | 已分配内存的请求属性 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorMemoryAllocation`

**说明 / 约束**

分配页面锁定且设备可访问的size 字节的主机内存。驱动跟踪此函数分配的虚拟内存范围，并自动加速对 hcMemcpy*()等函数的调用。由于可以从设备直接访问此内存，因此可以使用比 malloc()等函数获得的分页内存高得多的带宽来读取或写入此内存。使用 hcMallocHost()分配过多的内存可能会降低系统性能，因为它会减少系统可用于分页的内存容量。因此，最好谨慎地使用此函数来分配用于主机和设备之间数据交换的交换区。 flags 参数允许指定影响分配的不同选项，如下所示。 hcMallocHostDefault：内存是映射的，且可移植的。 hcMallocHostPortable：所有上下文都认为内存是注册的。 hcMallocHostMapped：将分配映射到当前设备的地址空间中。可以通过 hcHostGetDevicePointer获取设备指针。 为了使 hcMallocHostMapped 标志生效，HC 上下文必须支持 hcDeviceMapHost 标志，该标志可以用 hcGetDeviceFlags()来检查。hcDeviceMapHost 标志是为通过运行时 API 创建的上下文隐式设置的。

---

### hcMallocPitch

```c
hcError_t hcMallocPitch (void ** ptr, size_t * pitch, size_t width, size_t height)
```

分配设备上的 pitched 内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `ptr` | 指向已分配设备内存的指针 |
| out | `pitch` | 分配的间距，以字节为单位 |
| in | `width` | 请求的 pitched 分配宽度，以字节为单位 |
| in | `height` | 请求的 pitched 分配高度 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorMemoryAllocation`

**说明 / 约束**

在设备上分配至少width*height 字节的线性内存，并在*devPtr 中返回指向已分配内存的指针。该函数可以填充分配，以确保当地址从一行更新到另一行时，任何给定行中的对应指针将继续满足用于合并的对齐要求。hcMallocPitch()在*pitch 中返回的间距是分配宽度，以字节为单位。pitch 的预期用途是作为分配的单独参数，用于计算二维数组内的地址。给定类型T 数组元素的行和列，地址计算为： T* pElement = (T*)((char*)BaseAddress + Row * pitch) + Column; 对于二维数组的分配，建议程序员考虑使用 hcMallocPitch()执行间距分配。由于硬件中的间距对齐限制，如果应用程序将在设备内存的不同区域之间执行二维内存复制，则情况尤其如此。

---
