# 11 · 内存设置

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「内存设置」
> 本模块函数数：18

## 模块描述

本章节介绍 HTHPCC 运行时 API 的内存设置函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcMemset`](#hcmemset) | 将设备内存初始化或设置为某个值。 |
| [`hcMemset2D`](#hcmemset2d) | 用常数值填充 dst 指向的内存区域。 |
| [`hcMemset2DAsync`](#hcmemset2dasync) | 用常数值异步填充 dst 指向的内存区域。 |
| [`hcMemset3D`](#hcmemset3d) | 用常量值同步填充 pitchedDevPtr 指向的内存区域。 |
| [`hcMemset3DAsync`](#hcmemset3dasync) | 用常量值异步填充 pitchedDevPtr 指向的内存区域。 |
| [`hcMemsetAsync`](#hcmemsetasync) | 将设备内存初始化或设置为某个值。 |
| [`hcMemsetD16`](#hcmemsetd16) | 初始化设备内存。 |
| [`hcMemsetD16Async`](#hcmemsetd16async) | 异步设置设备内存。 |
| [`hcMemsetD2D16`](#hcmemsetd2d16) | 初始化设备内存。 |
| [`hcMemsetD2D16Async`](#hcmemsetd2d16async) | 异步初始化设备内存。 |
| [`hcMemsetD2D32`](#hcmemsetd2d32) | 初始化设备内存。 |
| [`hcMemsetD2D32Async`](#hcmemsetd2d32async) | 异步初始化设备内存。 |
| [`hcMemsetD2D8`](#hcmemsetd2d8) | 初始化设备内存。 |
| [`hcMemsetD2D8Async`](#hcmemsetd2d8async) | 异步初始化设备内存。 |
| [`hcMemsetD32`](#hcmemsetd32) | 初始化设备内存。 |
| [`hcMemsetD32Async`](#hcmemsetd32async) | 异步初始化设备内存。 |
| [`hcMemsetD8`](#hcmemsetd8) | 初始化设备内存。 |
| [`hcMemsetD8Async`](#hcmemsetd8async) | 异步初始化设备内存。 |

## 函数详情

### hcMemset

```c
hcError_t hcMemset (void * dst, int value, size_t sizeBytes)
```

将设备内存初始化或设置为某个值。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dst` | 指向设备内存的指针 |
| in | `value` | 为指定内存的每个字节设置的值 |
| in | `sizeBytes` | 要设置的大小，以字节为单位 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorMemoryAllocation`

**说明 / 约束**

用常量字节值value 填充 dst 指向的设备内存区域的第一个 sizeBytes 字节。

---

### hcMemset2D

```c
hcError_t hcMemset2D (void * dst, size_t pitch, int value, size_t width, size_t height)
```

用常数值填充 dst 指向的内存区域。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `dst` | 指向设备内存的指针 |
| in | `pitch` | 数据大小，以字节为单位 |
| in | `value` | 要设置的常数值 |
| in | `width` | 要设置的宽度 |
| in | `height` | 要设置的高度 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorMemoryFree`

---

### hcMemset2DAsync

```c
hcError_t hcMemset2DAsync (void * dst, size_t pitch, int value, size_t width, size_t height, hcStream_t stream)
```

用常数值异步填充 dst 指向的内存区域。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dst` | 指向设备内存的指针 |
| in | `pitch` | 数据大小，以字节为单位 |
| in | `value` | 要设置的常数值 |
| in | `width` | 要设置的宽度 |
| in | `height` | 要设置的高度 |
| in | `stream` | 要设置的流句柄 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorMemoryFree`

---

### hcMemset3D

```c
hcError_t hcMemset3D (struct hcPitchedPtr pitchedDevPtr, int value, struct hcExtent extent)
```

用常量值同步填充 pitchedDevPtr 指向的内存区域。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `pitchedDevPtr` | 要设置的内存区域指针 |
| in | `value` | 要设置的常数值 |
| in | `extent` | 要设置的拓展域 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorMemoryFree`

---

### hcMemset3DAsync

```c
hcError_t hcMemset3DAsync (struct hcPitchedPtr pitchedDevPtr, int value, struct hcExtent extent, hcStream_t stream)
```

用常量值异步填充 pitchedDevPtr 指向的内存区域。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `pitchedDevPtr` | 要设置的内存区域指针 |
| in | `value` | 要设置的常数值 |
| in | `extent` | 要设置的拓展域 |
| in | `stream` | 要设置的流句柄 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorMemoryFree`

---

### hcMemsetAsync

```c
hcError_t hcMemsetAsync (void * dst, int value, size_t sizeBytes, hcStream_t stream)
```

将设备内存初始化或设置为某个值。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `dst` | 指向设备内存的指针 |
| in | `value` | 为指定内存的每个字节设置的值 |
| in | `sizeBytes` | 要设置的大小，以字节为单位 |
| in | `stream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorMemoryFree`

**说明 / 约束**

用常量字节值value 填充dst 指向的设备内存区域的第一个sizeBytes 字节。hcMemsetAsync()相对于主机是异步的，因此调用可能在memset 完成之前返回。可以选择性地通过传递非零 stream 参数将操作与流关联。如果流不为零，则操作可能与其他流中的操作重叠。

---

### hcMemsetD16

```c
hcError_t hcMemsetD16 (hcDeviceptr_t dstDevice, unsigned short mValue, size_t mSize)
```

初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `mValue` | 要设置的值 |
| in | `mSize` | 元素的数量 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将 nSize 16 位值的内存范围设置为指定值 mValue。dstDevice 指针必须是 2 个字节对齐的。

---

### hcMemsetD16Async

```c
hcError_t hcMemsetD16Async (hcDeviceptr_t dstDevice, unsigned short mValue, size_t mSize, hcStream_t hStream)
```

异步设置设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `mValue` | 要设置的值 |
| in | `mSize` | 元素的数量 |
| in | `hStream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将 mSize 16 位值的内存范围设置为指定值 mValue。dstDevice 指针必须是 2 个字节对齐的。

---

### hcMemsetD2D16

```c
hcError_t hcMemsetD2D16 (hcDeviceptr_t dstDevice, size_t dstPitch, unsigned short mValue, size_t mWidth, size_t mHeight)
```

初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `dstPitch` | 指定每行之间的字节数，如果 mHeight 为 1，则未使用 |
| in | `mValue` | 要设置的值 |
| in | `mWidth` | 行的宽度 |
| in | `mHeight` | 行的数量 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将mWidth 16 位值的内存范围设置为指定值 mValue。Height 指定要设置的行数，dstPitch 指定每行之间的字节数。dstDevice 指针和 dstPitch 偏移量必须是 2 个字节对齐的。当间距是由 hcMallocPitch()传回的时，此函数执行得最快。

---

### hcMemsetD2D16Async

```c
hcError_t hcMemsetD2D16Async (hcDeviceptr_t dstDevice, size_t dstPitch, unsigned short mValue, size_t mWidth, size_t mHeight, hcStream_t hStream)
```

异步初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `dstPitch` | 指定每行之间的字节数，如果 mHeight 为 1，则未使用 |
| in | `mValue` | 要设置的值 |
| in | `mWidth` | 行的宽度 |
| in | `mHeight` | 行的数量 |
| in | `hStream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将mWidth 16 位值的内存范围设置为指定值 mValue。Height 指定要设置的行数，dstPitch 指定每行之间的字节数。dstDevice 指针和 dstPitch 偏移量必须是 2 个字节对齐的。当间距是由 hcMallocPitch()传回的时，此函数执行得最快。

---

### hcMemsetD2D32

```c
hcError_t hcMemsetD2D32 (hcDeviceptr_t dstDevice, size_t dstPitch, unsigned int mValue, size_t mWidth, size_t mHeight)
```

初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针，必须为 4 个字节对齐的 |
| in | `dstPitch` | 指定每行之间的字节数，如果 mHeight 为 1，则未使用 |
| in | `mValue` | 要设置的值 |
| in | `mWidth` | 行的宽度 |
| in | `mHeight` | 行的数量 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将mWidth 32 位值的二维内存范围设置为指定值 mValue。Height 指定要设置的行数，dstPitch 指定每行之间的字节数。dstDevice 指针和 dstPitch 偏移量必须是 4 个字节对齐的。当间距是由 hcMallocPitch()传回的时，此函数执行得最快。

---

### hcMemsetD2D32Async

```c
hcError_t hcMemsetD2D32Async (hcDeviceptr_t dstDevice, size_t dstPitch, unsigned int mValue, size_t mWidth, size_t mHeight, hcStream_t hStream)
```

异步初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针，必须为 4 个字节对齐的 |
| in | `dstPitch` | 指定每行之间的字节数，如果 mHeight 为 1，则未使用 |
| in | `mValue` | 要设置的值 |
| in | `mWidth` | 行的宽度 |
| in | `mHeight` | 行的数量 |
| in | `hStream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将mWidth 32 位值的二维内存范围设置为指定值 mValue。Height 指定要设置的行数，dstPitch 指定每行之间的字节数。dstDevice 指针和 dstPitch 偏移量必须是 4 个字节对齐的。当间距是由 hcMallocPitch()传回的时，此函数执行得最快。

---

### hcMemsetD2D8

```c
hcError_t hcMemsetD2D8 (hcDeviceptr_t dstDevice, size_t dstPitch, unsigned char mValue, size_t mWidth, size_t mHeight)
```

初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `dstPitch` | 指定每行之间的字节数，如果 mHeight 为 1，则未使用 |
| in | `mValue` | 要设置的值 |
| in | `mWidth` | 行的宽度 |
| in | `mHeight` | 行的数量 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将 mWidth 8 位值的二维内存范围设置为指定值 mValue。Height 指定要设置的行数，dstPitch 指定每行之间的字节数。当间距是由hcMallocPitch()传回的时，此函数执行得最快。

---

### hcMemsetD2D8Async

```c
hcError_t hcMemsetD2D8Async (hcDeviceptr_t dstDevice, size_t dstPitch, unsigned char mValue, size_t mWidth, size_t mHeight, hcStream_t hStream)
```

异步初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `dstPitch` | 指定每行之间的字节数，如果 mHeight 为 1，则未使用 |
| in | `mValue` | 要设置的值 |
| in | `mWidth` | 行的宽度 |
| in | `mHeight` | 行的数量 |
| in | `hStream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将 mWidth 8 位值的二维内存范围设置为指定值 mValue。Height 指定要设置的行数，dstPitch 指定每行之间的字节数。当间距是由hcMallocPitch()传回的时，此函数执行得最快。

---

### hcMemsetD32

```c
hcError_t hcMemsetD32 (hcDeviceptr_t dstDevice, unsigned int mValue, size_t mSize)
```

初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针，必须为 4 个字节对齐的 |
| in | `mValue` | 要设置的值 |
| in | `mSize` | 元素的数量 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将 nSize 32 位值的内存范围设置为指定值 mValue。dstDevice 指针必须是 4 个字节对齐的。

---

### hcMemsetD32Async

```c
hcError_t hcMemsetD32Async (hcDeviceptr_t dstDevice, unsigned int mValue, size_t mSize, hcStream_t hStream)
```

异步初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针，必须为 4 个字节对齐的 |
| in | `mValue` | 要设置的值 |
| in | `mSize` | 元素的数量 |
| in | `hStream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将 mSize 32 位值的内存范围设置为指定值 mValue。dstDevice 指针必须是 4 个字节对齐的。

---

### hcMemsetD8

```c
hcError_t hcMemsetD8 (hcDeviceptr_t dstDevice, unsigned char mValue, size_t mSize)
```

初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `mValue` | 要设置的值 |
| in | `mSize` | 元素的数量 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将 nSize 8 位值的内存范围设置为指定值 mValue。

---

### hcMemsetD8Async

```c
hcError_t hcMemsetD8Async (hcDeviceptr_t dstDevice, unsigned char mValue, size_t mSize, hcStream_t hStream)
```

异步初始化设备内存。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dstDevice` | 目标设备指针 |
| in | `mValue` | 要设置的值 |
| in | `mSize` | 元素的数量 |
| in | `hStream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorDeinitialized, hcErrorInitializationError, hcErrorDeviceUninitialized, hcErrorInvalidValue`

**说明 / 约束**

将 nSize 8 位值的内存范围设置为指定值 mValue。

---
