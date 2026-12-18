# 01 · 初始化

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「初始化」
> 本模块函数数：1

## 模块描述

本章节介绍 HTHPCC 运行时 API 的初始化函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcInit`](#hcinit) | 显式初始化 HC 运行时。 |

## 函数详情

### hcInit

```c
hcError_t hcInit (unsigned int flags)
```

显式初始化 HC 运行时。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `flags` | HC 的初始化标志 |

**返回值**

`hcErrorInvalidValue, hcSuccess`

**说明 / 约束**

初始化 HTHPCC 运行时设备和上下文，并且必须在其他HC API 之前调用。如果未调用hcInit，则大多数 HC API 将隐式调用 hcInit。

---
