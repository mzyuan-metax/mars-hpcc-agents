# 14 · 流序内存分配器

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「流序内存分配器」
> 本模块函数数：17

## 模块描述

本章节介绍 HTHPCC 运行时 API 的流序内存分配器函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcFreeAsync`](#hcfreeasync) | 使用流序语义释放内存。 |
| [`hcMallocAsync`](#hcmallocasync) | 使用流序语义分配内存。 |
| [`hcMallocFromPoolAsync`](#hcmallocfrompoolasync) | 从具有流序语义的指定池中分配内存。 |
| [`hcMemAllocAsync`](#hcmemallocasync) | 使用流序语义分配内存。 |
| [`hcMemAllocFromPoolAsync`](#hcmemallocfrompoolasync) | 从具有流序语义的指定池中分配内存。 |
| [`hcMemFreeAsync`](#hcmemfreeasync) | 使用流序语义释放内存。 |
| [`hcMemPoolCreate`](#hcmempoolcreate) | 创建内存池。 |
| [`hcMemPoolDestroy`](#hcmempooldestroy) | 销毁指定的内存池。 |
| [`hcMemPoolExportPointer`](#hcmempoolexportpointer) | 导出数据以在进程之间共享内存池分配。 |
| [`hcMemPoolExportToShareableHandle`](#hcmempoolexporttoshareablehandle) | 将内存池导出为请求的句柄类型。 |
| [`hcMemPoolGetAccess`](#hcmempoolgetaccess) | 从设备返回内存池的可访问性。 |
| [`hcMemPoolGetAttribute`](#hcmempoolgetattribute) | 获取内存池的属性。 |
| [`hcMemPoolImportFromShareableHandle`](#hcmempoolimportfromshareablehandle) | imports a memory pool from a shared handle. |
| [`hcMemPoolImportPointer`](#hcmempoolimportpointer) | 从另一个进程导入内存池分配。 |
| [`hcMemPoolSetAccess`](#hcmempoolsetaccess) | 控制设备之间池的可见性。 |
| [`hcMemPoolSetAttribute`](#hcmempoolsetattribute) | 设置内存池的属性。 |
| [`hcMemPoolTrimTo`](#hcmempooltrimto) | 尝试将内存释放回操作系统。 |

## 函数详情

### hcFreeAsync

```c
hcError_t hcFreeAsync (void * devPtr, hcStream_t hStream)
```

使用流序语义释放内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `devPtr` | 设备指针 |
| in | `hStream` | 建立流排序承诺的流 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorNotSupported`

**说明 / 约束**

在 hStream 中插入一个空闲操作。流执行到空闲操作后，不得访问分配。此 API 返回后，从 GPU 上启动的任意后续工作访问内存或查询其指针属性将导致未定义的行为。

---

### hcMallocAsync

```c
hcError_t hcMallocAsync (void ** devPtr, size_t size, hcStream_t hStream)
```

使用流序语义分配内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `devPtr` | 返回的设备指针 |
| in | `size` | 要分配的字节数 |
| in | `hStream` | 建立流排序契约的流和要从中分配的内存池 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorNotSupported`

**说明 / 约束**

在 hStream 中入一个分配操作。指向已分配内存的指针会立即在*devPtr 中返回。在分配操作完成之前，不得访问分配。分配来自与流设备关联的内存池。

---

### hcMallocFromPoolAsync

```c
hcError_t hcMallocFromPoolAsync (void ** ptr, size_t size, hcMemPool_t memPool, hcStream_t stream)
```

从具有流序语义的指定池中分配内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `ptr` | 返回的设备指针 |
| in | `size` | 要分配的字节数 |
| in | `memPool` | 要从中分配的内存池 |
| in | `stream` | 建立流顺序承诺的流 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorNotSupported`

**说明 / 约束**

在 stream 中入一个分配操作。指向已分配内存的指针会立即在*ptr 中返回。在分配操作完成之前，不 得访问分配。分配来自指定的内存池。 基本流排序允许将来提交到同一个流中的工作使用分配。可使用流查询、流同步和 HTHPCC 事件确保在单独流中提交的工作运行之前完成分配操作。

---

### hcMemAllocAsync

```c
hcError_t hcMemAllocAsync (hcDeviceptr_t * dptr, size_t bytesize, hcStream_t hStream)
```

使用流序语义分配内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dptr` | 返回的设备指针 |
| in | `bytesize` | 要分配的字节数 |
| in | `hStream` | 建立流排序契约的流和要从中分配的内存池 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorNotSupported, hcErrorMemoryAllocation`

**说明 / 约束**

在hStream 中入一个分配操作。指向已分配内存的指针会立即在*dptr 中返回。在分配操作完成之前，不得访问分配。分配来自流设备的当前内存池。

---

### hcMemAllocFromPoolAsync

```c
hcError_t hcMemAllocFromPoolAsync (hcDeviceptr_t * dptr, size_t bytesize, hcMemPool_t pool, hcStream_t hStream)
```

从具有流序语义的指定池中分配内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dptr` | 返回的设备指针 |
| in | `bytesize` | 要分配的字节数 |
| in | `pool` | 要从中分配的内存池 |
| in | `hStream` | 建立流顺序承诺的流 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorNotSupported, hcErrorMemoryAllocation`

**说明 / 约束**

在hStream 中入一个分配操作。指向已分配内存的指针会立即在*dptr 中返回。在分配操作完成之前，不得访问分配。分配来自指定的内存池。 基本流排序允许将来提交到同一个流中的工作使用分配。可使用流查询、流同步和 HTHPCC 事件确保在单独流中提交的工作运行之前完成分配操作。

---

### hcMemFreeAsync

```c
hcError_t hcMemFreeAsync (hcDeviceptr_t dptr, hcStream_t hStream)
```

使用流序语义释放内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dptr` | 要释放的内存指针 |
| in | `hStream` | 建立流排序契约的流 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorNotSupported`

**说明 / 约束**

在 hStream 中插入一个空闲操作。流执行到空闲操作后，不得访问分配。此 API 返回后，从 GPU 上启动的任意后续工作访问内存或查询其指针属性将导致未定义的行为。

---

### hcMemPoolCreate

```c
hcError_t hcMemPoolCreate (hcMemPool_t * memPool, const struct hcMemPoolProps * poolProps)
```

创建内存池。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `memPool` | 内存池句柄 |
| in | `poolProps` | 内存池的属性 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorNotSupported`

**说明 / 约束**

创建一个 HTHPCC 内存池，并在 memPool 中返回句柄。poolProps 确定池的属性，例如后备设备和 IPC 功能。 默认情况下，可以从分配内存池的设备访问其内存。

---

### hcMemPoolDestroy

```c
hcError_t hcMemPoolDestroy (hcMemPool_t memPool)
```

销毁指定的内存池。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `memPool` | 内存池句柄 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

如果在调用 hcMemPoolDestroy 时，从该池获得的指针尚未释放，或者该池有尚未完成的释放操作，则该函数将立即返回，并且一旦没有未完成的分配，与该池关联的资源将自动释放。 销毁设备的当前内存池会将该设备的默认内存池设置为该设备的当前内存池。

---

### hcMemPoolExportPointer

```c
hcError_t hcMemPoolExportPointer (struct hcMemPoolPtrExportData * exportData, void * ptr)
```

导出数据以在进程之间共享内存池分配。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `exportData` | 返回的导出数据 |
| in | `ptr` | 指向正在导出的内存的指针 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

从已共 享内存池构造为了 共享特定分配 的 exportData 。接收方 进程可以使用 hcMemPoolImportPointer API 导入分配。数据不是句柄，可以通过任意 IPC 机制共享。

---

### hcMemPoolExportToShareableHandle

```c
hcError_t hcMemPoolExportToShareableHandle (void * sharedHandle, hcMemPool_t memPool, enum hcMemAllocationHandleType handleType, unsigned int flags)
```

将内存池导出为请求的句柄类型。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `sharedHandle` | 指向存储请求句柄的位置的指针 |
| in | `memPool` | 要导出的内存池 |
| in | `handleType` | 要创建的句柄的类型 |
| in | `flags` | 必须为 0 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

给定一个支持 IPC 的内存池，创建一个操作系统句柄，以便与另一个进程共享该池。接收方进程可以使用 hcMemPoolImportFromShareableHandle 将可共享句柄转换为内存池。然后可以与 hcMemPoolExportPointer 和 hcMemPoolImportPointer API 共享各个指针。可共享句柄是什么以及如何传输的实现由请求的句柄类型定义。

---

### hcMemPoolGetAccess

```c
hcError_t hcMemPoolGetAccess (enum hcMemAccessFlags * flags, hcMemPool_t memPool, struct hcMemLocation * location)
```

从设备返回内存池的可访问性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `flags` | 指定位置内存池的可访问性 |
| in | `memPool` | 正在查询的内存池 |
| in | `location` | 访问内存的位置。 |

---

### hcMemPoolGetAttribute

```c
hcError_t hcMemPoolGetAttribute (hcMemPool_t memPool, enum hcMemPoolAttr attr, void * value)
```

获取内存池的属性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `memPool` | 要获取属性的内存池 |
| in | `attr` | 要获取的属性 |
| in | `value` | 检索值 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

---

### hcMemPoolImportFromShareableHandle

```c
hcError_t hcMemPoolImportFromShareableHandle (hcMemPool_t * memPool, void * sharedHandle, enum hcMemAllocationHandleType handleType, unsigned int flags)
```

imports a memory pool from a shared handle.

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `memPool` | 返回的内存池 |
| in | `sharedHandle` | 要打开的内存池的操作系统句柄 |
| in | `handleType` | 要导入的句柄类型 |
| in | `flags` | 必须为 0 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

可以使用hcMemPoolImportPointer 从导入的池中导入特定的分配。

---

### hcMemPoolImportPointer

```c
hcError_t hcMemPoolImportPointer (void ** ptr, hcMemPool_t memPool, struct hcMemPoolPtrExportData * exportData)
```

从另一个进程导入内存池分配。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `ptr` | 指向导入内存的指针 |
| in | `memPool` | 要从中导入的池 |
| in | `exportData` | 指定要导入的内存的数据 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInitializationError, hcErrorMemoryAllocation`

**说明 / 约束**

在 ptr 中返回指向导入内存的指针。在导出进程中完成分配操作之前，不得访问导入的内存。导入的内存必须先从所有导入进程中释放，然后才能在导出进程中释放。可以使用 hcFree 或 hcFreeAsync 释放指针。如果使用hcFreeAsync，则必须先在导入进程中完成释放，然后才能在导出进程中释放。

---

### hcMemPoolSetAccess

```c
hcError_t hcMemPoolSetAccess (hcMemPool_t memPool, const struct hcMemAccessDesc * descList, size_t count)
```

控制设备之间池的可见性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `memPool` | 正在修改的内存池 |
| in | `descList` | 访问描述符数组。每个描述符为单个 GPU 指示启用访问 |
| in | `count` | 映射数组中的描述符数 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

---

### hcMemPoolSetAttribute

```c
hcError_t hcMemPoolSetAttribute (hcMemPool_t memPool, enum hcMemPoolAttr attr, void * value)
```

设置内存池的属性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `memPool` | 要修改的内存池 |
| in | `attr` | 要修改的属性 |
| in | `value` | 指向要赋予的值的指针 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

---

### hcMemPoolTrimTo

```c
hcError_t hcMemPoolTrimTo (hcMemPool_t memPool, size_t minBytesToKeep)
```

尝试将内存释放回操作系统。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `memPool` | 要修剪的内存池 |
| in | `minBytesToKeep` | 如果内存池预留的字节数少于 minBytesToKeep，则 TrimTo 操作为 no-op。否则，要保证内存池在操作后至少预留的 minBytesToKeep字节 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorNotSupported`

**说明 / 约束**

将内存释放回操作系统，直到池中包含的预留字节数少于minBytesToKeep，或者分配器无法安全释放更多内存。分配器无法释放支持未完成异步分配的操作系统分配。操作系统分配的粒度可能与用户分配的粒度不同。

---
