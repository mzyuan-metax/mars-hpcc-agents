# 15 · 流内存操作

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「流内存操作」
> 本模块函数数：4

## 模块描述

本章节介绍 HTHPCC 运行时 API 的流内存操作函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcStreamWaitValue32`](#hcstreamwaitvalue32) | 在指定流中等待 ptr 指向的 32 位内存值满足条件（由 flags 指定比较方式），常用于跨流/跨设备同步。 |
| [`hcStreamWaitValue64`](#hcstreamwaitvalue64) | 在指定流中等待 ptr 指向的 64 位内存值满足条件（由 flags 指定比较方式）。 |
| [`hcStreamWriteValue32`](#hcstreamwritevalue32) | 在指定流中向 ptr 指向的 32 位内存写入 value，写入操作按流顺序执行。 |
| [`hcStreamWriteValue64`](#hcstreamwritevalue64) | 在指定流中向 ptr 指向的 64 位内存写入 value，写入操作按流顺序执行。 |

## 函数详情

### hcStreamWaitValue32

```c
hcError_t hcStreamWaitValue32 (hcStream_t stream, void *ptr, uint32_t value, unsigned int flags)
```

在指定流中等待 ptr 指向的 32 位内存值满足条件（由 flags 指定比较方式），常用于跨流/跨设备同步。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `stream` |  |
|  | `ptr` |  |
|  | `value` |  |
|  | `flags` |  |

---

### hcStreamWaitValue64

```c
hcError_t hcStreamWaitValue64 (hcStream_t stream, void *ptr, uint64_t value, unsigned int flags)
```

在指定流中等待 ptr 指向的 64 位内存值满足条件（由 flags 指定比较方式）。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `stream` |  |
|  | `ptr` |  |
|  | `value` |  |
|  | `flags` |  |

---

### hcStreamWriteValue32

```c
hcError_t hcStreamWriteValue32 (hcStream_t stream, void *ptr, uint32_t value, unsigned int flags)
```

在指定流中向 ptr 指向的 32 位内存写入 value，写入操作按流顺序执行。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `stream` |  |
|  | `ptr` |  |
|  | `value` |  |
|  | `flags` |  |

---

### hcStreamWriteValue64

```c
hcError_t hcStreamWriteValue64 (hcStream_t stream, void *ptr, uint64_t value, unsigned int flags)
```

在指定流中向 ptr 指向的 64 位内存写入 value，写入操作按流顺序执行。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `stream` |  |
|  | `ptr` |  |
|  | `value` |  |
|  | `flags` |  |

---
