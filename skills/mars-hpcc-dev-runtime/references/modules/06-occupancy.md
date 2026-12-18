# 06 · 占用（Occupancy）

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「占用（Occupancy）」
> 本模块函数数：5

## 模块描述

本章节介绍 HTHPCC 运行时 API 的占用函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcModuleOccupancyMaxActiveBlocksPerMultiprocessor`](#hcmoduleoccupancymaxactiveblockspermultiprocessor) | 在*numBlocks 中返回设备函数句柄的每个流式多处理器的最大活跃块数。 |
| [`hcOccupancyAvailableDynamicSMemPerBlock`](#hcoccupancyavailabledynamicsmemperblock) | 在 SM 上启动 numBlocks 块时，返回每个块可用的动态共享内存。 |
| [`hcOccupancyMaxActiveBlocksPerMultiprocessorWithFlags`](#hcoccupancymaxactiveblockspermultiprocessorwithflags) | 返回具有指定标志的设备函数的占用率。 |
| [`hcOccupancyMaxPotentialBlockSize`](#hcoccupancymaxpotentialblocksize) | 确定网格和块大小以实现内核的最大占用率。 |
| [`hcOccupancyMaxPotentialBlockSizeWithFlags`](#hcoccupancymaxpotentialblocksizewithflags) | 返回具有指定标志的设备函数达到最大潜在占用率的网格和块大小。 |

## 函数详情

### hcModuleOccupancyMaxActiveBlocksPerMultiprocessor

```c
hcError_t hcModuleOccupancyMaxActiveBlocksPerMultiprocessor (int * numBlocks, hcFunction_t f, int blockSize, size_t dynamicSMemSize)
```

在*numBlocks 中返回设备函数句柄的每个流式多处理器的最大活跃块数。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `numBlocks` | 返回的占用率 |
| in | `f` | 计算占用率的内核函数句柄 |
| in | `blockSize` | 内核要启动的块大小 |
| in | `dynamicSMemSize` | 每个块的预期动态共享内存使用量，以字节为单位 |

**返回值**

`hcSuccess, hcErrorInvalidDevice, hcErrorInvalidDeviceFunction, hcErrorInvalidValue`

---

### hcOccupancyAvailableDynamicSMemPerBlock

```c
hcError_t hcOccupancyAvailableDynamicSMemPerBlock (size_t * dynamicSmemSize, const void * f, int numBlocks, int blockSize)
```

在 SM 上启动 numBlocks 块时，返回每个块可用的动态共享内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `dynamicSmemSize` | 返回的最大动态共享内存 |
| in | `f` | 计算占用率的内核函数 |
| in | `numBlocks` | SM 上要启动的块数 |
| in | `blockSize` | 块的大小 |

**返回值**

`hcSuccess, hcInvalidDevice, hcErrorInvalidValue`

**说明 / 约束**

##### hcError_t hcOccupancyMaxActiveBlocksPerMultiprocessor (int * numBlocks, const void * f, int blockSize, size_t #### dynamicSMemSize) 在*numBlocks 中返回设备函数的每个流式多处理器的最大活跃块数。 ##### 参数 / out / numBlocks / 返回的占用率 / /---/---/---/ / in / f / 计算占用率的内核函数 / / in / blockSize / 内核要启动的块大小 / / in / dynamicSMemSize / 每个块的预期动态共享内存使用量，以字节为单位 / ##### 返回值 hcSuccess, hcErrorInvalidDevice, hcErrorInvalidDeviceFunction, hcErrorInvalidValue

---

### hcOccupancyMaxActiveBlocksPerMultiprocessorWithFlags

```c
hcError_t hcOccupancyMaxActiveBlocksPerMultiprocessorWithFlags (int * numBlocks, const void * f, int blockSize, size_t dynamicSMemSize, unsigned int flags)
```

返回具有指定标志的设备函数的占用率。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `numBlocks` | 返回的占用率 |
| in | `f` | 计算占用率的内核函数 |
| in | `blockSize` | 内核要启动的块大小 |
| in | `dynamicSMemSize` | 每个块的预期动态共享内存使用量，以字节为单位 |
| in | `flags` | 占用率计算器的请求行为 |

**返回值**

`hcSuccess, hcErrorInvalidDevice, hcErrorInvalidDeviceFunction, hcErrorInvalidValue`

---

### hcOccupancyMaxPotentialBlockSize

```c
hcError_t hcOccupancyMaxPotentialBlockSize (int * gridSize, int * blockSize, const void * f, size_t dynSharedMemPerBlk, int blockSizeLimit)
```

确定网格和块大小以实现内核的最大占用率。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `gridSize` | 最大潜在占用率的最小网格尺寸 |
| out | `blockSize` | 最大潜在占用率的块大小 |
| in | `f` | 计算占用率的内核函数 |
| in | `dynSharedMemPer Blk` | 每个块的动态共享内存使用情况，以字节为单位 |
| in | `blockSizeLimit` | 内核的最大块大小，使用 0 表示没有限制 |
|  | `dynSharedMemPerBlk` |  |

**返回值**

`hcSuccess, hcErrorInvalidDevice, hcErrorInvalidValue, hcErrorInvalidDeviceFuntion`

---

### hcOccupancyMaxPotentialBlockSizeWithFlags

```c
hcError_t hcOccupancyMaxPotentialBlockSizeWithFlags (int * gridSize, int * blockSize, const void * f, size_t dynSharedMemPerBlk, int blockSizeLimit, unsigned int flags)
```

返回具有指定标志的设备函数达到最大潜在占用率的网格和块大小。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `gridSize` | 最大潜在占用率的最小网格尺寸 |
| out | `blockSize` | 最大潜在占用率的块大小 |
| in | `f` | 计算占用率的内核函数 |
| in | `dynSharedMemPer Blk` | 每个块的动态共享内存使用情况，以字节为单位 |
| in | `blockSizeLimit` | 内核的最大块大小，使用 0 表示没有限制 |
| in | `flags` | 占用率计算器的请求行为 |
|  | `dynSharedMemPerBlk` |  |

**返回值**

`hcSuccess, hcErrorInvalidDevice, hcErrorInvalidValue, hcErrorInvalidDeviceFuntion`

---
