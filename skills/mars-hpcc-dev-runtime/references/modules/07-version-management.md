# 07 · 版本管理

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「版本管理」
> 本模块函数数：2

## 模块描述

本章节介绍 HTHPCC 运行时 API 的版本管理函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcDriverGetVersion`](#hcdrivergetversion) | 返回HTHPCC 驱动版本。 |
| [`hcRuntimeGetVersion`](#hcruntimegetversion) | 返回HTHPCC 运行时版本。 |

## 函数详情

### hcDriverGetVersion

```c
hcError_t hcDriverGetVersion (int * version)
```

返回HTHPCC 驱动版本。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `version` | 返回 HC 驱动版本 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

在*version 中返回当前 HC 驱动实例的版本号。版本返回格式为：1000 主版本+10 次版本。例如，HC 驱动 1.2 表示为：1020。 如果版本参数为空，此函数会自动返回 hcErrorInvalidValue。

---

### hcRuntimeGetVersion

```c
hcError_t hcRuntimeGetVersion (int * version)
```

返回HTHPCC 运行时版本。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `version` | 返回 HTHPCC 运行时版本 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

在*version 中返回当前 HTHPCC 运行时实例的版本号。版本返回格式为：1000 主版本+10 次版本。例如， HTHPCC 运行时 1.2 表示为：1020。 如果版本参数为空，此函数会自动返回 hcErrorInvalidValue。

---
