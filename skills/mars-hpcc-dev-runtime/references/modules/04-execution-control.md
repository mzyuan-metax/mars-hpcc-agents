# 04 · 执行控制

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「执行控制」
> 本模块函数数：8

## 模块描述

本章节介绍 HTHPCC 运行时 API 的执行控制函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcLaunchKernel`](#hclaunchkernel) | 启动设备功能。 |
| [`hcModuleLaunchKernel`](#hcmodulelaunchkernel) | 使用启动参数和流上的共享内存启动内核 f，参数传递给 kernelparams 或extra。 |
| [`hcLaunchHostFunc`](#hclaunchhostfunc) | 将主机函数调用加入流中的队列。 |
| [`hcLaunchCooperativeKernel`](#hclaunchcooperativekernel) | 使用启动参数和流上的共享内存启动内核f，参数传递给 kernelparams 或extra，线程块可以在执行时进行协作和同步。 |
| [`hcLaunchCooperativeKernelMultiDevice`](#hclaunchcooperativekernelmultidevice) | 在多个设备上启动内核，线程块可以在执行时进行协作和同步。 |
| [`hcExtLaunchMultiKernelMultiDevice`](#hcextlaunchmultikernelmultidevice) | 在多个设备上启动内核，并确保在从其他线程对指定流上的其他工作进行排队之前，所有指定的内核都在各自的流上调度。 |
| [`hcFuncGetAttributes`](#hcfuncgetattributes) | 找出给定函数的属性。 |
| [`hcFuncSetAttribute`](#hcfuncsetattribute) | 设置特定函数的属性。 |

## 函数详情

### hcLaunchKernel

```c
hcError_t hcLaunchKernel (const void * function_address, dim3 numBlocks, dim3 dimBlocks, void ** args, size_t sharedMemBytes = 0, hcStream_t stream = 0)
```

启动设备功能。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `function_address` | 内核存根函数指针 |
| in | `numBlocks` | 块的数量 |
| in | `dimBlocks` | 块尺寸 |
| in | `args` | 内核参数 |
| in | `sharedMemBytes` | 要分配给此内核的动态共享内存容量。HPCC-Clang 编译器支持外部共享声明 |
| in | `stream` | 应该调度内核的流。可以是 0，在这种情况下，默认流与关联的同步规则一起使用 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcInvalidDevice`

---

### hcModuleLaunchKernel

```c
hcError_t hcModuleLaunchKernel (hcFunction_t f, unsigned int gridDimX, unsigned int gridDimY, unsigned int gridDimZ, unsigned int blockDimX, unsigned int blockDimY, unsigned int blockDimZ, unsigned int sharedMemBytes, hcStream_t stream, void ** kernelParams, void ** extra)
```

使用启动参数和流上的共享内存启动内核 f，参数传递给 kernelparams 或extra。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `f` | 要启动的内核 |
| in | `gridDimX` | 指定为 blockDimX 倍数的 X 网格尺寸 |
| in | `gridDimY` | 指定为 blockDimY 倍数的 Y 网格尺寸 |
| in | `gridDimZ` | 指定为 blockDimZ 倍数的 Z 网格尺寸 |
| in | `blockDimX` | 工作项中指定的 X 块尺寸 |
| in | `blockDimY` | 工作项中指定的 Y 块尺寸 |
| in | `blockDimZ` | 工作项中指定的 Z 块尺寸 |
| in | `sharedMemBytes` | 要分配给此内核的动态共享内存容量。hc-Clang 编译器支持外部共享声明 |
| in | `stream` | 应该调度内核的流。可以是 0，在这种情况下，默认流与关联的同步规则一起使用 |
| in | `kernelParams` | 用户核函数要传入的参数 |
| in | `extra` | 指向内核参数的指针。直接传递给内核，并且必须在内核所期望的内存布局和对齐中 |

**返回值**

`hcSuccess, hcInvalidDevice, hcErrorInitializationError, hcErrorInvalidValue`

---

### hcLaunchHostFunc

```c
hcError_t hcLaunchHostFunc (hcStream_t stream, hcHostFn_t fn, void * userData)
```

将主机函数调用加入流中的队列。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `stream` | 应该调度主机函数的流 |
| in | `fn` | 先前的流操作完成后要调用的函数 |
| in | `userData` | 要传递给函数的用户指定数据 |

**返回值**

`hcSuccess, hcErrorInvalidResourceHandle, hcErrorInvalidValue, hcErrorNotSupported`

**说明 / 约束**

将主机函数加入队列，以便在流中运行。该函数将在当前排队的工作之后调用，并将阻塞在其之后添加 的工作。主机函数不得进行任何 HTHPCC 运行时 API 调用。尝试使用 HTHPCC API 可能会导致 hcErrorNotPermitted，但这不是必需的。主机函数不得执行任何同步，同步可能依赖于未被强制提前运 行的未完成的 HTHPCC 工作的同步。没有强制顺序的主机函数（例如在独立流中）以未定义的顺序执行， 可能是序列化的。 对于统一内存而言，执行做出多项保证： 流在函数执行期间是空闲的。因此，例如，函数可能总是使用附加到它所在队列的流的内存。 函数执行的开始与同步在函数之前、记录在同一流中的事件具有相同的效果。因此，此函数同步在函数之前已经“加入”的流。 在所有前面的主机函数和流回调执行之前，向任何流添加设备工作都不会使流处于活跃状态。因此，例如，如果工作已在带有事件的函数调用之后排序，即使工作已添加到另一个流，函数也可能使用 全局附加内存。 除上述情况外，完成函数不会导致流变为活跃状态。如果函数后面没有设备工作，则流将保持空闲，并且在没有设备工作的情况下，流将在连续的主机函数或流回调之间保持空闲。因此，例如，流同 步可以通过在流结束时从主机函数发出信号来完成。

---

### hcLaunchCooperativeKernel

```c
hcError_t hcLaunchCooperativeKernel (const void * f, dim3 gridDim, dim3 blockDim, void ** kernelParams, unsigned int sharedMemBytes, hcStream_t stream)
```

使用启动参数和流上的共享内存启动内核f，参数传递给 kernelparams 或extra，线程块可以在执行时进行协作和同步。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `f` | 要启动的内核 |
| in | `gridDim` | 指定为 blockDim 倍数的网格尺寸 |
| in | `blockDim` | 工作项（work-item）中指定的块尺寸 |
| in | `kernelParams` | 内核参数列表 |
| in | `sharedMemBytes` | 要分配给此内核的动态共享内存容量。Clang 编译器支持外部共享声明 |
| in | `stream` | 应该调度内核的流。可以是 0，在这种情况下，默认流与关联的同步规则一起使用 |

**返回值**

`hcSuccess, hcInvalidDevice, hcErrorInitializationError, hcErrorInvalidValue, hcErrorCooperativeLaunchTooLarge`

**说明 / 约束**

该函数调用块的 gridDim（gridDim.x gridDim.y gridDim.z）网格上的内核函数。每个块包含 blockDim （blockDim.x blockDim.y blockDim.z）线程。调用此内核的设备的设备属性 hcDevAttrCooperativeLaunch 必须为非零值。 启动的块总数不能超过 hcOccupancyMaxActiveBlocksPerMultiprocessor（或 hcOccupancyMaxActiveBlocksPerMultiprocessorWithFlags）返回的每个多处理器的最大块数乘以设备属性 hcDevAttrMultiProcessorCount 指定的多处理器数。 内核无法利用动态并行性。 如果内核有 N 个参数，那么 args 应该指向N 个指针的数组。从 args[0]到 args[N-1]的每个指针都指向将从中复制实际参数的内存区域。 对于模板化函数，按如下方式传递函数符号： func_name<template_arg_0,...,template_arg_N> sharedMem 设置每个线程块可用的动态共享内存容量。 stream 指定与调用关联的流。

---

### hcLaunchCooperativeKernelMultiDevice

```c
hcError_t hcLaunchCooperativeKernelMultiDevice (hcLaunchParams * launchParamsList, int numDevices, unsigned int flags)
```

在多个设备上启动内核，线程块可以在执行时进行协作和同步。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hcLaunchParams` | 启动参数列表，每个设备一个 |
| in | `numDevices` | launchParamsList 数组的大小 |
| in | `flags` | 用于控制启动行为的标志 |
|  | `launchParamsList` |  |

**返回值**

`hcSuccess, hcInvalidDevice, hcErrorInitializationError, hcErrorInvalidValue, hcErrorCooperativeLaunchTooLarge`

---

### hcExtLaunchMultiKernelMultiDevice

```c
hcError_t hcExtLaunchMultiKernelMultiDevice (hcLaunchParams * launchParamsList, int numDevices, unsigned int flags)
```

在多个设备上启动内核，并确保在从其他线程对指定流上的其他工作进行排队之前，所有指定的内核都在各自的流上调度。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hcLaunchParams` | 启动参数列表，每个设备一个 |
| in | `numDevices` | launchParamsList 数组的大小 |
| in | `flags` | 用于控制启动行为的标志 |
|  | `launchParamsList` |  |

**返回值**

`hcSuccess, hcInvalidDevice, hcErrorInitializationError, hcErrorInvalidValue`

---

### hcFuncGetAttributes

```c
hcError_t hcFuncGetAttributes (struct hcFuncAttributes * attr, const void * func)
```

找出给定函数的属性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `attr` | 返回的指向函数属性的指针 |
| in | `func` | 设备函数符号 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidDeviceFunction`

**说明 / 约束**

此函数获取通过 func 指定的函数的属性。func 是一个设备函数符号，必须声明为全局（global）函数。获取的属性放置在 attr 中。如果指定的函数不存在，则返回 hcErrorInvalidDeviceFunction。对于模板 化函数，按如下方式传递函数符号：func_name<template_arg_0,...,template_arg_N>。

---

### hcFuncSetAttribute

```c
hcError_t hcFuncSetAttribute (const void * func, hcFuncAttribute attr, int value)
```

设置特定函数的属性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `func` | 要设置属性的函数 |
| in | `attr` | 请求的属性 |
| in | `value` | 要设置的值 |

**返回值**

`hcSuccess, hcErrorInvalidDeviceFunction, hcErrorInvalidValue`

**说明 / 约束**

此函数设置通过 func 指定的函数的属性。参数 func 必须是指向在设备上执行的函数的指针。func 指定 的参数必须声明为全局函数。将attr 定义的枚举设置为 value 定义的值。如果指定的函数不存在，则返回 hcErrorInvalidDeviceFunction。如果指定的属性无法写入，或者值不正确，则返回 hcErrorInvalidValue。 支持的属性有效值为： hcFuncAttributeMaxDynamicSharedMemorySize：请求的动态分配共享内存的最大大小，以字节为 单 位 。 此 值 与 函 数 属 性 sharedSizeBytes 之 和 不 能 超 过 设 备 属 性 hcDeviceAttributeMaxSharedMemoryPerBlock。可请求的动态共享内存的最大大小可能因 GPU 架构而异。 hcFuncAttributePreferredSharedMemoryCarveout：在 L1 缓存和共享内存使用相同硬件资源的设备上，这将设置共享内存划分首选项，占总共享内存的百分比。这只是一个提示，如果需要执行此函数，驱动可以选择不同的比例。

---
