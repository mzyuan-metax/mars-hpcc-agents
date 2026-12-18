# 05 · 事件管理

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「事件管理」
> 本模块函数数：9

## 模块描述

本章节介绍 HTHPCC 运行时 API 的事件管理函数。

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcEventCreate`](#hceventcreate) | 创建事件。 |
| [`hcEventCreateWithFlags`](#hceventcreatewithflags) | 创建具有指定标志的事件。 |
| [`hcEventDestroy`](#hceventdestroy) | 销毁指定事件。 |
| [`hcEventElapsedTime`](#hceventelapsedtime) | 返回两个事件运行的持续时间。 |
| [`hcEventElapsedTimeWithFlags`](#hceventelapsedtimewithflags) | 返回两个事件运行的持续时间。 |
| [`hcEventQuery`](#hceventquery) | 查询事件状态。 |
| [`hcEventRecord`](#hceventrecord) | 在指定流中记录事件。 |
| [`hcEventRecordWithFlags`](#hceventrecordwithflags) | 在指定流中记录事件。 |
| [`hcEventSynchronize`](#hceventsynchronize) | 等待事件完成。 此函数将阻塞，直到事件准备就绪，等待在使用 hcEventRecord()记录事件时指定的流中先前所有的工作。 如果尚未对事件调用 hcEventRecord()，此函数将立即返回。 |

## 函数详情

### hcEventCreate

```c
hcError_t hcEventCreate (hcEvent_t * event)
```

创建事件。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in,out | `event` | 返回新创建的事件 |

**返回值**

`hcSuccess, #hcErrorNotInitialized, hcErrorInvalidValue, hcErrorLaunchFailure, #hcErrorOutOfMemory`

---

### hcEventCreateWithFlags

```c
hcError_t hcEventCreateWithFlags (hcEvent_t * event, unsigned int flags)
```

创建具有指定标志的事件。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in,out | `event` | 返回新创建的事件 |
| in | `flags` | 用于控制事件行为的标志。有效值为：cEventDefault、 hcEventBlockingSync、hcEventDisableTiming、 hcEventInterprocess |

**返回值**

`hcSuccess, #hcErrorNotInitialized, hcErrorInvalidValue, hcErrorLaunchFailure, #hcErrorOutOfMemory`

---

### hcEventDestroy

```c
hcError_t hcEventDestroy (hcEvent_t event)
```

销毁指定事件。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `event` | 要销毁的事件 |

**返回值**

`hcSuccess, #hcErrorNotInitialized, hcErrorInvalidValue, hcErrorLaunchFailure`

**说明 / 约束**

释放与事件关联的内存。如果在调用 hcEventDestroy()时事件正在记录，但尚未完成记录，则函数将立即返回，并在稍后同步 hcDevice 时释放 completion_future 资源。

---

### hcEventElapsedTime

```c
hcError_t hcEventElapsedTime (float * ms, hcEvent_t start, hcEvent_t stop)
```

返回两个事件运行的持续时间。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `ms` | 返回启动和停止之间的时间，以 ms 为单位 |
| in | `start` | 启动事件 |
| in | `stop` | 停止事件 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorNotReady, hcErrorInvalidHandle, #hcErrorNotInitialized, hcErrorLaunchFailure`

**说明 / 约束**

计算两个事件运行的持续时间。时间以ms 为单位计算，分辨率约为 1 us。 直到其他所有流上的所有命令完成执行之前，记录在空流中的事件都将阻塞，然后记录时间戳。 记录在非空流中的事件将在到达指定流的头部时记录其时间戳。因此，记录事件的时间可能明显在主机调用hcEventRecord()之后。 如果尚未对任一事件调用 hcEventRecord()，则返回 hcErrorInvalidHandle。如果对两个事件都调用了 hcEventRecord()，但尚未在一个或两个事件上记录时间戳（即，hcEventQuery()将在至少一个事件上返回 hcErrorNotReady），则返回 hcErrorNotReady。

---

### hcEventElapsedTimeWithFlags

```c
hcError_t hcEventElapsedTimeWithFlags (float * ms, hcEvent_t start, hcEvent_t stop, unsigned int flag)
```

返回两个事件运行的持续时间。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `ms` | 返回启动和停止之间的时间，以 ms 为单位 |
| in | `start` | 启动事件 |
| in | `stop` | 停止事件 |
| in | `flag` | 操作的参数 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorNotReady, hcErrorInvalidHandle, #hcErrorNotInitialized, hcErrorLaunchFailure`

**说明 / 约束**

计算两个事件运行的持续时间。时间以 ms 为单位计算，分辨率约为 1 us 。使用标志 hcEventElapsedTimeInterDevice，允许设备间时间流逝。 直到其他所有流上的所有命令完成执行之前，记录在空流中的事件都将阻塞，然后记录时间戳。 在该流中的先前所有命令都已执行完毕之后，记录在非空流中的事件将在到达指定流的头部时记录其时间戳。因此，记录事件的时间可能明显在主机调用hcEventRecord()之后。 如果尚未对任一事件调用 hcEventRecord()，则返回 hcErrorInvalidHandle。如果对两个事件都调用了 hcEventRecord()，但尚未在一个或两个事件上记录时间戳（也就是说，hcEventQuery()将在至少一个事件上返回 hcErrorNotReady），则返回 hcErrorNotReady。

---

### hcEventQuery

```c
hcError_t hcEventQuery (hcEvent_t event)
```

查询事件状态。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `event` | 要查询的事件 |

**返回值**

`hcSuccess, hcErrorNotReady, hcErrorInvalidHandle, hcErrorInvalidValue, #hcErrorNotInitialized, hcErrorLaunchFailure`

**说明 / 约束**

查询指定事件的状态。如果相应流（指定给 hcEventRecord()）中的所有命令都已完成，此函数会返回 hcErrorNotReady。如果该工作尚未完成，或者没有对事件调用hcEventRecord()，则返回hcSuccess。

---

### hcEventRecord

```c
hcError_t hcEventRecord (hcEvent_t event, hcStream_t stream = nullptr)
```

在指定流中记录事件。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `event` | 要记录的事件 |
| in | `stream` | 在其中要记录事件的流句柄 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorNotInitialized, hcErrorInvalidHandle, hcErrorLaunchFailure`

**说明 / 约束**

必须使 用 hcEventQuery() 或 hcEventSynchronize() 来确定事件何时 从 recording （在调用 hcEventRecord()之后）转换为 recorded（如果请求，设置时间戳时）。 在该流中所有先前的命令都已执行完毕之后，记录在非空流中的事件在到达指定流的头部时，将从 recording 状态转换为 recorded 状态。 如果之前在此事件上调用过 hcEventRecord()，则此调用将覆盖事件中的任何现有状态。如果对当前正在记录的事件调用此函数，则结果未定义： 任何一个未完成的记录都可能将状态保存到事件中，并且顺序不受保证。

---

### hcEventRecordWithFlags

```c
hcError_t hcEventRecordWithFlags (hcEvent_t event, hcStream_t stream = nullptr, unsigned int flags = 0)
```

在指定流中记录事件。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `event` | 要记录的事件 |
| in | `stream` | 在其中要记录事件的流 |
| in | `flags` | 操作的参数 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorNotInitialized, hcErrorInvalidHandle, hcErrorLaunchFailure`

**说明 / 约束**

必须使 用 hcEventQuery() 或 hcEventSynchronize() 来确定事件何时 从 recording （在调用 hcEventRecordWithFlags()之后）转换为 recorded（如果请求，设置时间戳时）。 在该流中所有先前的命令都已执行完毕之后，记录在非空流中的事件在到达指定流的头部时，将从 recording 状态转换为 recorded 状态。 如果之前在此事件上调用过 hcEventRecordWithFlags()，则此调用将覆盖事件中的任何现有状态。如果对当前正在记录的事件调用此函数，则结果未定义： 任何一个未完成的记录都可能将状态保存到事件中，并且顺序不受保证。标志包括： hcEventRecordDefault：默认事件记录标志。 hcEventRecordExternal：在执行流捕获时，事件在图中被捕获为外部事件节点。

---

### hcEventSynchronize

```c
hcError_t hcEventSynchronize (hcEvent_t event)
```

等待事件完成。 此函数将阻塞，直到事件准备就绪，等待在使用 hcEventRecord()记录事件时指定的流中先前所有的工作。 如果尚未对事件调用 hcEventRecord()，此函数将立即返回。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `event` | 要等待的事件 |

**返回值**

`hcSuccess, hcErrorInvalidValue, #hcErrorNotInitialized, hcErrorInvalidHandle, hcErrorLaunchFailure`

---
