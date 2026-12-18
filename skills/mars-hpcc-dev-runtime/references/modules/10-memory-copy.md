# 10 · 内存复制

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「内存复制」
> 本模块函数数：26

## 模块描述

本章节介绍 HTHPCC 运行时 API 的内存复制函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcGetSymbolAddress`](#hcgetsymboladdress) | 查找与 HTHPCC 符号关联的地址。 |
| [`hcGetSymbolSize`](#hcgetsymbolsize) | 查找与 HTHPCC 符号关联的对象的大小。 |
| [`hcMemcpy`](#hcmemcpy) | 将数据从src 复制到 dst。src 和 dst 不能重叠。 |
| [`hcMemcpy2D`](#hcmemcpy2d) | 在主机和设备之间复制数据。 |
| [`hcMemcpy2DAsync`](#hcmemcpy2dasync) | 将数据从src 复制到 dst。src 和 dst 不能重叠。 |
| [`hcMemcpy2DUnaligned`](#hcmemcpy2dunaligned) | 复制二维数组的内存。 |
| [`hcMemcpy3D`](#hcmemcpy3d) | 复制二维数组的内存。此函数根据指针值推断传输类型：主机到主机、主机到设备、设备到设备、设备到主机。 |
| [`hcMemcpy3DAsync`](#hcmemcpy3dasync) | 异步复制二维数组的内存。此函数根据指针值推断传输类型：主机到主机、主机到设备、设备到设备、设备到主机。 |
| [`hcMemcpy3DPeer`](#hcmemcpy3dpeer) | 在上下文之间异步复制内存。 |
| [`hcMemcpy3DPeerAsync`](#hcmemcpy3dpeerasync) | 在上下文之间复制内存。 |
| [`hcMemcpyAsync`](#hcmemcpyasync) | 将数据从src 复制到 dst。src 和 dst 不能重叠。 |
| [`hcMemcpyDtoD`](#hcmemcpydtod) | 在设备之间复制内存。 |
| [`hcMemcpyDtoDAsync`](#hcmemcpydtodasync) | 在设备之间异步复制内存。 |
| [`hcMemcpyDtoH`](#hcmemcpydtoh) | 在主机和设备之间复制数据。 |
| [`hcMemcpyDtoHAsync`](#hcmemcpydtohasync) | 在主机和设备之间异步复制数据。 |
| [`hcMemcpyFromSymbol`](#hcmemcpyfromsymbol) | 从设备上的给定符号指针复制数据。 |
| [`hcMemcpyFromSymbolAsync`](#hcmemcpyfromsymbolasync) | 异步复制设备上给定符号的数据。 |
| [`hcMemcpyHtoD`](#hcmemcpyhtod) | 将内存从主机复制到设备。 |
| [`hcMemcpyHtoDAsync`](#hcmemcpyhtodasync) | 将内存从主机异步复制到设备。 |
| [`hcMemcpyParam2D`](#hcmemcpyparam2d) | 复制二维数组的内存。 |
| [`hcMemcpyParam2DAsync`](#hcmemcpyparam2dasync) | 复制二维数组的内存。 |
| [`hcMemcpyPeer`](#hcmemcpypeer) | Copy memory from one device to memory on another device. |
| [`hcMemcpyPeerAsync`](#hcmemcpypeerasync) | 在两个设备之间异步复制内存。 |
| [`hcMemcpyToSymbol`](#hcmemcpytosymbol) | 将数据复制到设备上的给定符号。 |
| [`hcMemcpyToSymbolAsync`](#hcmemcpytosymbolasync) | 将数据异步复制到设备上的给定符号。 |
| [`hcMemcpyWithStream`](#hcmemcpywithstream) | 使用Stream 异步地将数据从 src 复制到 dst。 ##### 说明 如果未固定主机或目标，则将同步执行内存复制。为了获得最佳性能，请使用 hcMallocHost 来分配异步传输的主机内存。 在 HCC 上，hcMemcpyWithStream 不支持重叠的 H2D 和 D2H 副本。对于 hcMemcpy，始终由与指定流关联的设备执行复制。 对于多 GPU 或端对端配置，建议使用附加在 src 数据物理位于其中的设备上的流。对于最优的端对端复制，复制设备必须能够访问 src 和 dst 指针（通过调用 hcDeviceEnablePeerAccess，将复制代理作为当前设备，将 src/dest 作为 peerDevice 参数）。如果不这样做，hcMemcpy 仍然可以工作，但会使用主机上的暂存缓冲区执行复制。 |

## 函数详情

### hcGetSymbolAddress

```c
hcError_t hcGetSymbolAddress (void ** devPtr, const void * symbol)
```

查找与 HTHPCC 符号关联的地址。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `symbol` | 设备符号指针 |
| out | `devPtr` | 返回的与 symbol 关联的设备指针 |

**返回值**

`hcSuccess, hcErrorInvalidSymbol, hcErrorNoKernelImageForDevice`

**说明 / 约束**

在*devPtr 中返回设备上符号 symbol 的地址。symbol 是驻留在全局或常量内存空间中的变量。如果找不到 symbol，或者 symbol 没有在全局或常量内存空间中声明，则*devPtr 保持不变，并返回错误 hcErrorInvalidSymbol。

---

### hcGetSymbolSize

```c
hcError_t hcGetSymbolSize (size_t * size, const void * symbol)
```

查找与 HTHPCC 符号关联的对象的大小。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `symbol` | 设备符号指针 |
| out | `size` | 与 symbol 关联的对象的大小 |

**返回值**

`hcSuccess, hcErrorInvalidSymbol, hcErrorNoKernelImageForDevice`

**说明 / 约束**

在*size 中返回符号 symbol 的大小。symbol 是驻留在全局或常量内存空间中的变量。如果找不到 symbol ，或者 symbol 没有在全局或常量内存空间中声明，则*size 保持不变，并返回错误 hcErrorInvalidSymbol。

---

### hcMemcpy

```c
hcError_t hcMemcpy (void * dst, const void * src, size_t count, hcMemcpyKind kind)
```

将数据从src 复制到 dst。src 和 dst 不能重叠。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dst` | 目标内存地址 |
| in | `src` | 源内存地址 |
| in | `count` | 要复制的大小，以字节为单位 |
| in | `kind` | 传输的类型 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorMemoryAllocation`

**说明 / 约束**

将 count 字节从 src 指向的内存区域复制到 dst 指向的内存区域，其中kind 指定复制的方向，并且必须 是 hcMemcpyHostToHost 、 hcMemcpyHostToDevice 、 hcMemcpyDeviceToHost 、 hcMemcpyDeviceToDevice 或 hcMemcpyDefault 其中之一。建议传递 hcMemcpyDefault，在这种情况下，传输类型是从指针值推断出来的。但是，只有支持 UVA 的系统才允许使用 hcMemcpyDefault。

---

### hcMemcpy2D

```c
hcError_t hcMemcpy2D (void * dst, size_t dpitch, const void * src, size_t spitch, size_t width, size_t height, hcMemcpyKind kind)
```

在主机和设备之间复制数据。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dst` | 目标内存地址 |
| in | `dpitch` | 目标内存的 pitch |
| in | `src` | 源内存地址 |
| in | `spitch` | 源存的 pitch |
| in | `width` | 矩阵传输的宽度（列），以字节为单位 |
| in | `height` | 矩阵传输的高度（行） |
| in | `kind` | 传输的类型 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidPitchValue, hcErrorInvalidDevicePointer, hcErrorInvalidMemcpyDirection`

---

### hcMemcpy2DAsync

```c
hcError_t hcMemcpy2DAsync (void * dst, size_t dpitch, const void * src, size_t spitch, size_t width, size_t height, hcMemcpyKind kind, hcStream_t stream)
```

将数据从src 复制到 dst。src 和 dst 不能重叠。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dst` | 目标内存地址 |
| in | `dpitch` | 目标内存的 pitch |
| in | `src` | 源内存地址 |
| in | `spitch` | 源存的 pitch |
| in | `width` | 矩阵传输的宽度（列），以字节为单位 |
| in | `height` | 矩阵传输的高度（行） |
| in | `kind` | 传输的类型 |
| in | `stream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorMemoryAllocation, hcErrorUnknown`

**说明 / 约束**

将一个矩阵（每 width 字节的 height 行）从 src 指向的内存区域复制到dst 指向的内存区域，其中 kind 指定复制的方向，并且必须是 hcMemcpyHostToHost、hcMemcpyHostToDevice、 hcMemcpyDeviceToHost、hcMemcpyDeviceToDevice 或hcMemcpyDefault 其中之一。建议传递 hcMemcpyDefault，在这种情况下，传输类型是从指针值推断出来的。然而，只有支持 UVA 的系统才允许使用 hcMemcpyDefault。dpitch 和spitch 是dst 和src 指向的二维数组的内存宽度（以字节为单位），包括添加到每行末尾的填充。内存区域可能不重叠。width 不得超过 dpitch 或 spitch。 使用与复制方向不匹配的 dst 和 src 指针调用 hcMemcpy2DAsync()会导致未定义的行为。如果 dpitch 或 spitch 大于允许的最大值，hcMemcpy2DAsync()会返回错误。

---

### hcMemcpy2DUnaligned

```c
hcError_t hcMemcpy2DUnaligned (const hc_Memcpy2D * pCopy)
```

复制二维数组的内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `pCopy` |  |

**返回值**

`hcSuccess, hcErrorInvalidValue`

---

### hcMemcpy3D

```c
hcError_t hcMemcpy3D (const struct hcMemcpy3DParms * pCopy)
```

复制二维数组的内存。此函数根据指针值推断传输类型：主机到主机、主机到设备、设备到设备、设备到主机。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `pCopy` | 内存复制的参数 |

---

### hcMemcpy3DAsync

```c
hcError_t hcMemcpy3DAsync (const struct hcMemcpy3DParms * pCopy, hcStream_t hStream)
```

异步复制二维数组的内存。此函数根据指针值推断传输类型：主机到主机、主机到设备、设备到设备、设备到主机。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `pCopy` | 内存复制的参数 |
| in | `hStream` | 流标识符 |

---

### hcMemcpy3DPeer

```c
hcError_t hcMemcpy3DPeer (const hcMemcpy3DPeerParms * pCopy)
```

在上下文之间异步复制内存。

> **3.10.2.6 真机校准**：真机头文件原型为 `const hcMemcpy3DPeerParms *pCopy`（CN_V02 旧版误写为 `hcMemcpy3DParms`）。`hcMemcpy3DPeerParms` 含 `srcArray/srcPos/srcPtr/srcDevice`、`dstArray/dstPos/dstPtr/dstDevice` 与 `extent`；真机 `sizeof=168`，编译验证通过。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `pCopy` | 内存复制的参数 |

---

### hcMemcpy3DPeerAsync

```c
hcError_t hcMemcpy3DPeerAsync (const hcMemcpy3DPeerParms * pCopy, hcStream_t hStream)
```

在上下文之间复制内存。

> **3.10.2.6 真机校准**：签名同 `hcMemcpy3DPeer`，第一参数为 `const hcMemcpy3DPeerParms *pCopy`（非 `hcMemcpy3DParms`）。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `pCopy` | 内存复制的参数 |
| in | `hStream` | 流标识符 |

---

### hcMemcpyAsync

```c
hcError_t hcMemcpyAsync (void * dst, const void * src, size_t count, hcMemcpyKind kind, hcStream_t stream = 0)
```

将数据从src 复制到 dst。src 和 dst 不能重叠。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dst` | 目标内存地址 |
| in | `src` | 源内存地址 |
| in | `sizeBytes` | 要复制的大小，以字节为单位 |
| in | `kind` | 传输的类型 |
| in | `stream` | 流标识符 |
|  | `count` |  |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorMemoryAllocation`

**说明 / 约束**

将 count 字节从 src 指向的内存区域复制到 dst 指向的内存区域，其中kind 指定复制的方向，并且必须 是 hcMemcpyHostToHost 、 hcMemcpyHostToDevice 、 hcMemcpyDeviceToHost 、 hcMemcpyDeviceToDevice 或 hcMemcpyDefault 其中之一。建议传递 hcMemcpyDefault，在这种情况下，传输类型是从指针值推断出来的。但是，只有支持 UVA 的系统才允许使用 hcMemcpyDefault。

---

### hcMemcpyDtoD

```c
hcError_t hcMemcpyDtoD (hcDeviceptr_t dstDevice, hcDeviceptr_t srcDevice, size_t ByteCount)
```

在设备之间复制内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `srcDevice` | 源设备指针 |
| in | `ByteCount` | 内存复制的大小，以字节为单位 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

从设备内存复制到设备内存。dstDevice 和 srcDevice 分别是目标和源的基址指针。ByteCount 指定要复制的字节数。

---

### hcMemcpyDtoDAsync

```c
hcError_t hcMemcpyDtoDAsync (hcDeviceptr_t dstDevice, hcDeviceptr_t srcDevice, size_t ByteCount, hcStream_t hStream)
```

在设备之间异步复制内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `srcDevice` | 源设备指针 |
| in | `ByteCount` | 内存复制的大小，以字节为单位 |
| in | `hStream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue, hcErrorInvalidResourceHandle`

**说明 / 约束**

从设备内存复制到设备内存。dstDevice 和 srcDevice 分别是目标和源的基址指针。ByteCount 指定要复制的字节数。

---

### hcMemcpyDtoH

```c
hcError_t hcMemcpyDtoH (void * dstHost, hcDeviceptr_t srcDevice, size_t ByteCount)
```

在主机和设备之间复制数据。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstHost` | 目标主机指针 |
| in | `srcDevice` | 源设备指针 |
| in | `ByteCount` | 内存复制的大小，以字节为单位 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

从设备内存复制到主机内存。dstHost 和 srcDevice 分别是目标和源的基址指针。ByteCount 指定要复制的字节数。

---

### hcMemcpyDtoHAsync

```c
hcError_t hcMemcpyDtoHAsync (void * dstHost, hcDeviceptr_t srcDevice, size_t ByteCount, hcStream_t hStream)
```

在主机和设备之间异步复制数据。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstHost` | 目标主机指针 |
| in | `srcDevice` | 源设备指针 |
| in | `ByteCount` | 内存复制的大小，以字节为单位 |
| in | `hStream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue, hcErrorInvalidResourceHandle`

**说明 / 约束**

从设备内存复制到主机内存。dstHost 和 srcDevice 分别是目标和源的基址指针。ByteCount 指定要复制的字节数。

---

### hcMemcpyFromSymbol

```c
hcError_t hcMemcpyFromSymbol (void * dst, const void * symbol, size_t sizeBytes, size_t offset = 0, hcMemcpyKind kind = hcMemcpyDefault)
```

从设备上的给定符号指针复制数据。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dst` | 目标内存地址 |
| in | `symbol` | 设备符号地址 |
| in | `sizeBytes` | 内存复制的大小，以字节为单位 |
| in | `offset` | 从符号地址开始的偏移量（offset），以字节为单位 |
| in | `kind` | 内存复制的方向 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidSymbol, hcErrorNoKernelImageForDevice, hcErrorInvalidMemcpyDirection`

**说明 / 约束**

将 sizeBytes 字节从符号 symbol 开头的 offset 字节指向的内存区域复制到 dst 指向的内存区域。内存域可能不重叠。symbol 是驻留在全局或常量内存空间中的变量。建议将 hcMemcpyDefault 作为 kind 的传递，因为HTHPCC 支持 UVA。

---

### hcMemcpyFromSymbolAsync

```c
hcError_t hcMemcpyFromSymbolAsync (void * dst, const void * symbol, size_t sizeBytes, size_t offset = 0, hcMemcpyKind kind = hcMemcpyDefault, hcStream_t stream = nullptr)
```

异步复制设备上给定符号的数据。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dst` | 目标内存地址 |
| in | `symbol` | 设备符号地址 |
| in | `sizeBytes` | 内存复制的大小，以字节为单位 |
| in | `offset` | 从符号地址开始的偏移量（offset），以字节为单位 |
| in | `kind` | 内存复制的方向 |
| in | `stream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidSymbol, hcErrorNoKernelImageForDevice, hcErrorInvalidMemcpyDirection`

**说明 / 约束**

将 sizeBytes 字节从符号 symbol 开头的 offset 字节指向的内存区域复制到 dst 指向的内存区域。内存域可能不重叠。symbol 是驻留在全局或常量内存空间中的变量。建议将 hcMemcpyDefault 作为 kind 的传递，因为HTHPCC 支持 UVA。

---

### hcMemcpyHtoD

```c
hcError_t hcMemcpyHtoD (hcDeviceptr_t dstDevice, const void * srcHost, size_t ByteCount)
```

将内存从主机复制到设备。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `srcHost` | 源主机指针 |
| in | `ByteCount` | 内存复制的大小，以字节为单位 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

从主机内存复制到设备内存。dstDevice 和 srcHost 分别是目标和源的基址指针。ByteCount 指定要复制的字节数。

---

### hcMemcpyHtoDAsync

```c
hcError_t hcMemcpyHtoDAsync (hcDeviceptr_t dstDevice, const void * srcHost, size_t ByteCount, hcStream_t hStream)
```

将内存从主机异步复制到设备。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `srcHost` | 源主机指针 |
| in | `ByteCount` | 内存复制的大小，以字节为单位 |
| in | `hStream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue, hcErrorInvalidResourceHandle`

**说明 / 约束**

从主机内存复制到设备内存。dstDevice 和 srcHost 分别是目标和源的基址指针。ByteCount 指定要复制的字节数。

---

### hcMemcpyParam2D

```c
hcError_t hcMemcpyParam2D (const hc_Memcpy2D * pCopy)
```

复制二维数组的内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `pCopy` | 内存复制的参数 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidPitchValue, hcErrorInvalidDevicePointer, hcErrorInvalidMemcpyDirection`

---

### hcMemcpyParam2DAsync

```c
hcError_t hcMemcpyParam2DAsync (const hc_Memcpy2D * pCopy, hcStream_t stream = 0)
```

复制二维数组的内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `pCopy` | 内存复制的参数 |
| in | `stream` | 要使用的流 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidPitchValue, hcErrorInvalidDevicePointer, hcErrorInvalidMemcpyDirection`

---

### hcMemcpyPeer

```c
hcError_t hcMemcpyPeer (void * dst, int dstDevice, const void * src, int srcDevice, size_t sizeBytes)
```

Copy memory from one device to memory on another device.

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `dst` | 目标设备指针 |
| in | `dstDevice` | 目标设备 |
| in | `src` | 源设备指针 |
| in | `srcDevice` | 源设备 |
| in | `sizeBytes` | 内存复制的大小，以字节为单位 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidDevice`

**说明 / 约束**

将内存从一个设备复制到另一个设备。dst 是目标内存的基址设备指针，dstDevice 是目标设备。src是源内存的基址设备指针，srcDevice 是源设备。sizeBytes 指定要复制的字节数。请注意，此函数相对于主机是异步的，但对当前设备、srcDevice 和 dstDevice 中所有挂起和将来的异步工作进行序列化（使用 hcMemcpyPeerAsync 来避免这种同步）。

---

### hcMemcpyPeerAsync

```c
hcError_t hcMemcpyPeerAsync (void * dst, int dstDevice, const void * src, int srcDevice, size_t sizeBytes, hcStream_t stream)
```

在两个设备之间异步复制内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `dst` | 目标设备指针 |
| in | `dstDevice` | 目标设备 |
| in | `src` | 源设备指针 |
| in | `srcDevice` | 源设备 |
| in | `sizeBytes` | 内存复制的大小，以字节为单位 |
| in | `stream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidDevice`

**说明 / 约束**

将内存从一个设备复制到另一个设备。dst 是目标内存的基址设备指针，dstDevice 是目标设备。src是源内存的基址设备指针，srcDevice 是源设备。sizeBytes 指定要复制的字节数。请注意，此函数相对于主机是异步的，所有工作都在其他设备上进行。

---

### hcMemcpyToSymbol

```c
hcError_t hcMemcpyToSymbol (const void * symbol, const void * src, size_t sizeBytes, size_t offset = 0, hcMemcpyKind kind = hcMemcpyDefault)
```

将数据复制到设备上的给定符号。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `symbol` | 设备符号地址 |
| in | `src` | 源内存地址 |
| in | `sizeBytes` | 内存复制的大小，以字节为单位 |
| in | `offset` | 从符号地址开始的偏移量（offset），以字节为单位 |
| in | `kind` | 内存复制的方向 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidSymbol, hcErrorNoKernelImageForDevice, hcErrorInvalidMemcpyDirection`

**说明 / 约束**

将 sizeBytes 字节从 src 指向的内存区域复制到符号 symbol 开头的 offset 字节指向的内存区域。内存域可能不重叠。symbol 是驻留在全局或常量内存空间中的变量。建议将 hcMemcpyDefault 作为 kind 的传递，因为HTHPCC 支持 UVA。

---

### hcMemcpyToSymbolAsync

```c
hcError_t hcMemcpyToSymbolAsync (const void * symbol, const void * src, size_t sizeBytes, size_t offset = 0, hcMemcpyKind kind = hcMemcpyDefault, hcStream_t stream = nullptr)
```

将数据异步复制到设备上的给定符号。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `symbol` | 设备符号地址 |
| in | `src` | 源内存地址 |
| in | `sizeBytes` | 内存复制的大小，以字节为单位 |
| in | `offset` | 从符号地址开始的偏移量（offset），以字节为单位 |
| in | `kind` | 内存复制的方向 |
| in | `stream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidSymbol, hcErrorNoKernelImageForDevice, hcErrorInvalidMemcpyDirection`

**说明 / 约束**

将 sizeBytes 字节从 src 指向的内存区域复制到符号 symbol 开头的 offset 字节指向的内存区域。内存域可能不重叠。symbol 是驻留在全局或常量内存空间中的变量。建议将 hcMemcpyDefault 作为 kind 的传递，因为HTHPCC 支持 UVA。

---

### hcMemcpyWithStream

```c
hcError_t hcMemcpyWithStream (void * dst, const void * src, size_t sizeBytes, hcMemcpyKind kind, hcStream_t stream)
```

使用Stream 异步地将数据从 src 复制到 dst。 ##### 说明 如果未固定主机或目标，则将同步执行内存复制。为了获得最佳性能，请使用 hcMallocHost 来分配异步传输的主机内存。 在 HCC 上，hcMemcpyWithStream 不支持重叠的 H2D 和 D2H 副本。对于 hcMemcpy，始终由与指定流关联的设备执行复制。 对于多 GPU 或端对端配置，建议使用附加在 src 数据物理位于其中的设备上的流。对于最优的端对端复制，复制设备必须能够访问 src 和 dst 指针（通过调用 hcDeviceEnablePeerAccess，将复制代理作为当前设备，将 src/dest 作为 peerDevice 参数）。如果不这样做，hcMemcpy 仍然可以工作，但会使用主机上的暂存缓冲区执行复制。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `dst` | 正复制过来的数据 |
| in | `src` | 正复制出去的数据 |
| in | `sizeBytes` | 数据大小，以字节为单位 |
| in | `kind` | 传输的类型 |
| in | `stream` | 要使用的流 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorMemoryFree, hcErrorUnknown`

---
