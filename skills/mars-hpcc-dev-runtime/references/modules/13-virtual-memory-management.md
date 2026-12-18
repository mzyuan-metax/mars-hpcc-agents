# 13 · 虚拟内存管理

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「虚拟内存管理」
> 本模块函数数：13

## 模块描述

本章节介绍 HTHPCC 运行时 API 的虚拟内存管理函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcMemAddressFree`](#hcmemaddressfree) | 释放虚拟地址范围。 |
| [`hcMemAddressReserve`](#hcmemaddressreserve) | 分配虚拟地址范围预留。 |
| [`hcMemCreate`](#hcmemcreate) | 创建一个HTHPCC 内存句柄，表示由给定属性描述的给定大小的内存分配。 |
| [`hcMemExportToShareableHandle`](#hcmemexporttoshareablehandle) | 将分配导出到请求的可共享句柄类型。 |
| [`hcMemGetAccess`](#hcmemgetaccess) | 获取为给定位置和 ptr 设置的访问标志。 |
| [`hcMemGetAllocationGranularity`](#hcmemgetallocationgranularity) | 计算最小粒度或推荐粒度。 |
| [`hcMemGetAllocationPropertiesFromHandle`](#hcmemgetallocationpropertiesfromhandle) | 检索定义此句柄属性的属性结构的内容。 |
| [`hcMemImportFromShareableHandle`](#hcmemimportfromshareablehandle) | 从请求的可共享句柄类型导入分配。 |
| [`hcMemMap`](#hcmemmap) | 将分配句柄映射到预留的虚拟地址范围。 |
| [`hcMemRelease`](#hcmemrelease) | 释放一个内存句柄，表示先前通过 hcMemCreate 分配的内存分配。 |
| [`hcMemRetainAllocationHandle`](#hcmemretainallocationhandle) | 给定一个地址，返回后备内存分配的分配句柄。 |
| [`hcMemSetAccess`](#hcmemsetaccess) | 为给定虚拟地址范围的 desc 中指定的每个位置设置访问标志。 |
| [`hcMemUnmap`](#hcmemunmap) | 取消映射给定地址范围的后备内存。 |

## 函数详情

### hcMemAddressFree

```c
hcError_t hcMemAddressFree (hcDeviceptr_t ptr, size_t size)
```

释放虚拟地址范围。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `ptr` | 要释放的虚拟地址范围的起始地址 |
| in | `size` | 要释放的预留虚拟地址范围的大小 |

---

### hcMemAddressReserve

```c
hcError_t hcMemAddressReserve (hcDeviceptr_t * ptr, size_t size, size_t alignment, hcDeviceptr_t addr, unsigned long long flags)
```

分配虚拟地址范围预留。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `ptr` | 指向已分配虚拟地址范围起始位置的结果指针 |
| in | `size` | 请求的预留虚拟地址范围的大小 |
| in | `alignment` | 请求的预留虚拟地址范围的对齐 |
| in | `addr` | 请求的固定起始地址范围 |
| in | `flags` | 当前未使用，目前必须为 0 |

---

### hcMemCreate

```c
hcError_t hcMemCreate (hcMemGenericAllocationHandle * handle, size_t size, const hcMemAllocationProp * prop, unsigned long long flags)
```

创建一个HTHPCC 内存句柄，表示由给定属性描述的给定大小的内存分配。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `handle` | 返回的句柄的值。此分配的所有操作都将使用此句柄执行。 |
| in | `size` | 请求的分配的大小 |
| in | `prop` | 要创建的分配的属性 |
| in | `flags` | 供将来使用的标志，目前必须为 0 |

---

### hcMemExportToShareableHandle

```c
hcError_t hcMemExportToShareableHandle (void * shareableHandle, hcMemGenericAllocationHandle handle, enum hcMemAllocationHandleType handleType, unsigned long long flags)
```

将分配导出到请求的可共享句柄类型。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `shareableHandle` | 指向存储请求句柄类型的位置的指针 |
| in | `handle` | 用于内存分配的 HTHPCC 句柄 |
| in | `handleType` | 请求的可共享句柄的类型，定义可共享句柄输出参数的类型和大小 |
| in | `flags` | 预留，目前必须为 0 |

---

### hcMemGetAccess

```c
hcError_t hcMemGetAccess (unsigned long long * flags, const struct hcMemLocation * location, hcDeviceptr_t ptr)
```

获取为给定位置和 ptr 设置的访问标志。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `flags` | 为此位置设置的标志 |
| in | `location` | 检查标志的位置 |
| in | `ptr` | 检查访问标志的地址 |

---

### hcMemGetAllocationGranularity

```c
hcError_t hcMemGetAllocationGranularity (size_t * granularity, const hcMemAllocationProp * prop, hcMemAllocationGranularity_flags option)
```

计算最小粒度或推荐粒度。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `granularity` | 返回的粒度 |
| in | `prop` | 要确定其粒度的属性 |
| in | `option` | 确定要返回的粒度 |

---

### hcMemGetAllocationPropertiesFromHandle

```c
hcError_t hcMemGetAllocationPropertiesFromHandle (hcMemAllocationProp * prop, hcMemGenericAllocationHandle handle)
```

检索定义此句柄属性的属性结构的内容。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `prop` | 指向将保存有此句柄相关信息的属性结构的指针 |
| in | `handle` | 要对其执行查询的句柄 |

---

### hcMemImportFromShareableHandle

```c
hcError_t hcMemImportFromShareableHandle (hcMemGenericAllocationHandle * handle, void * shareableHandle, enum hcMemAllocationHandleType shHandleType)
```

从请求的可共享句柄类型导入分配。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `handle` | 用于内存分配的 HTHPCC 内存句柄 |
| out | `shareableHandle` | 表示要导入的内存分配的可共享句柄 |
| in | `shHandleType` | 导出句柄 hcMemAllocationHandleType 的句柄类型 |

---

### hcMemMap

```c
hcError_t hcMemMap (hcDeviceptr_t ptr, size_t size, size_t offset, hcMemGenericAllocationHandle handle, unsigned long long flags)
```

将分配句柄映射到预留的虚拟地址范围。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `ptr` | 要映射内存的地址 |
| in | `size` | 内存映射的大小 |
| in | `offset` | 要从中开始映射的句柄表示的内存的偏移，当前必须为 0 |
| in | `handle` | 可共享内存的句柄 |
| in | `flags` | 供将来使用的标志，目前必须为 0 |

---

### hcMemRelease

```c
hcError_t hcMemRelease (hcMemGenericAllocationHandle handle)
```

释放一个内存句柄，表示先前通过 hcMemCreate 分配的内存分配。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `handle` | 之前由 hcMemCreate 返回的句柄的值 |

---

### hcMemRetainAllocationHandle

```c
hcError_t hcMemRetainAllocationHandle (hcMemGenericAllocationHandle * handle, void * addr)
```

给定一个地址，返回后备内存分配的分配句柄。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `handle` | 用于后备内存分配的 HTHPCC 内存句柄 |
| in | `addr` | 要查询的、先前已映射的内存地址 |

---

### hcMemSetAccess

```c
hcError_t hcMemSetAccess (hcDeviceptr_t ptr, size_t size, const struct hcMemAccessDesc * desc, size_t count)
```

为给定虚拟地址范围的 desc 中指定的每个位置设置访问标志。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `ptr` | 虚拟地址范围的起始地址 |
| in | `size` | 虚拟地址范围的长度 |
| in | `desc` | hcMemAccessDesc 数组的指针，用于描述如何更改每个指定位置的映射 |
| in | `count` | 描述中的 hcMemAccessDesc 数量 |

---

### hcMemUnmap

```c
hcError_t hcMemUnmap (hcDeviceptr_t ptr, size_t size)
```

取消映射给定地址范围的后备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `ptr` | 要取消映射的虚拟地址范围的起始地址 |
| in | `size` | 要取消映射的虚拟地址范围的大小 |

---
