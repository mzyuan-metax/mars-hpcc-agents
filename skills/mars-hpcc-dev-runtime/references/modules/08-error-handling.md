# 08 · 错误处理

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「错误处理」
> 本模块函数数：4

## 模块描述

本章节介绍 HTHPCC 运行时 API 的错误处理函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcGetErrorName`](#hcgeterrorname) | 以文本形式返回指定错误码的名称。 |
| [`hcGetErrorString`](#hcgeterrorstring) | 返回易用的文本字符串消息来解释错误。 |
| [`hcGetLastError`](#hcgetlasterror) | 返回HTHPCC 运行时 API 调用返回的最后一个错误。 |
| [`hcPeekAtLastError`](#hcpeekatlasterror) | 返回HTHPCC 运行时 API 调用返回的最后一个错误。 |

## 函数详情

### hcGetErrorName

```c
const char * hcGetErrorName (hcError_t hc_error)
```

以文本形式返回指定错误码的名称。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hc_error` | 要转换为名称的错误码 |

**返回值**

`指向以'\0'结尾的错误名称的 const char 指针`

**说明 / 约束**

返回一个包含枚举中错误码名称的字符串。如果错误代码无法识别，则返回“unrecoginzed error code”。

---

### hcGetErrorString

```c
const char * hcGetErrorString (hcError_t hc_error)
```

返回易用的文本字符串消息来解释错误。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hc_error` | 要转换为字符串的错误码 |

**返回值**

`指向以'\0'结尾的错误字符串的 const char 指针`

**说明 / 约束**

返回一个枚举中错误码的描述字符串。如果错误代码无法识别，则返回“unrecoginzed error code”。

---

### hcGetLastError

```c
hcError_t hcGetLastError (void)
```

返回HTHPCC 运行时 API 调用返回的最后一个错误。

**返回值**

`从活跃主机线程调用的最后一个 HC 返回错误码。`

**说明 / 约束**

返回同一个主机线程中任意运行时调用返回的最后一个错误，然后将保存的错误重置为 hcSuccess。

---

### hcPeekAtLastError

```c
hcError_t hcPeekAtLastError (void)
```

返回HTHPCC 运行时 API 调用返回的最后一个错误。

**返回值**

`从活跃主机线程调用的最后一个 HC 返回错误码。`

**说明 / 约束**

返回同一个主机线程中任意运行时调用产生的最后一个错误。请注意，此调用不会像 hcGetLastError()那样将错误重置为 hcSuccess。

---
