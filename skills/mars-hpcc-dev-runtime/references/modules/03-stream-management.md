# 03 · 流管理

> 源文档：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 · 模块「流管理」
> 本模块函数数：21

## 模块描述

本章节介绍 HTHPCC 运行时 API 的流管理函数。HC 运行时中暂不支持以下流 API： hcStreamAttachMemAsync

## 函数清单

| 函数 | 说明 |
|---|---|
| [`hcStreamAddCallback`](#hcstreamaddcallback) | 向计算流添加回调。 |
| [`hcStreamAttachMemAsync`](#hcstreamattachmemasync) | 将内存异步附加到流。 |
| [`hcStreamBeginCapture`](#hcstreambegincapture) | 开始对流进行图形捕获。 开始对流进行图形捕获。当流处于捕获模式时，推送到流中的所有操作都不会执行，而是会被捕获到一个图形中，该图形将通过hcStreamEndCapture 返回。如果流是::hcStreamLegacy，则可能不会启动捕获。必须在启动捕获的同一流上结束它，并且只有当该流尚未处于捕获模式时才可以发起捕获。可以通过hcStreamIsCapturing 查询捕获模式。可以通过hcStreamGetCaptureInfo 查询表示捕获序列的唯一 id。 如果mode 不是 hcStreamCaptureModeRelaxed，则必须从同一线程对此流调用 hcStreamEndCapture。 |
| [`hcStreamCopyAttributes`](#hcstreamcopyattributes) | 将属性从源流复制到目标流。 |
| [`hcStreamCreate`](#hcstreamcreate) | 创建异步流。 |
| [`hcStreamCreateWithFlags`](#hcstreamcreatewithflags) | 创建异步流。 |
| [`hcStreamCreateWithPriority`](#hcstreamcreatewithpriority) | 创建具有指定优先级的异步流。 |
| [`hcStreamDestroy`](#hcstreamdestroy) | 销毁和清理异步流。 |
| [`hcStreamEndCapture`](#hcstreamendcapture) | 结束对流的捕获，返回捕获的图形。 结束对流的捕获，通过 pGraph 返回捕获的图形。必须通过调用 hcStreamBeginCapture 在流中启动捕获。如果由于违反流捕获规则而导致捕获无效，则会返回 NULL 图形。 如果 hcStreamBeginCapture 的 mode 参数不是::hcstreamCaptureModeRelaxed，则此调用必须与::hcstreamBeginCapture 来自相同的线程。 |
| [`hcStreamGetAttribute`](#hcstreamgetattribute) | 查询流属性。 |
| [`hcStreamGetCaptureInfo`](#hcstreamgetcaptureinfo) | 查询流的捕获状态。 查询与流捕获相关的流状态。 如果在对未使用 hcStreamNonBlocking 创建的流进行捕获时在::hcStreamAllThread（空流）上调用此函数，则返回 hcErrorStreamCaptureImplicit。 只有当以下两项均为真时，才会返回有效数据（捕获状态除外）： 调用返回 hcSuccess 返回的捕获状态为 hcStreamCaptureStatusActive |
| [`hcStreamGetCtx`](#hcstreamgetctx) | 查询与流相关联的上下文。 |
| [`hcStreamGetFlags`](#hcstreamgetflags) | 查询流的标志。 |
| [`hcStreamGetPriority`](#hcstreamgetpriority) | 查询流的优先级。 |
| [`hcStreamIsCapturing`](#hcstreamiscapturing) | 返回流的捕获状态。 通过pCaptureStatus 返回流的捕获状态。成功调用后，*pCaptureStatus 将包含以下内容之一： hcStreamCaptureStatusNone：流未进行捕获。 hcStreamCaptureStatusActive：流正在进行捕获。 hcStreamCaptureStatusInvalidated：流正在进行捕获，但错误使捕获序列无效。必须在启动捕获序列的流上使用 hcStreamEndCapture 终止它，才能继续使用流。 请注意，如果在对同一设备上的阻塞流进行捕获时在::hcStreamLegacy（空流）上调用此函数，它会返 回 hcErrorStreamCaptureImplicit，并且在调用后未指定*pCaptureStatus。阻塞流的捕获不会失效。 对阻塞流进行捕获时，legacy 流将处于不可用状态，直到阻塞流的捕获终止。不支持对 legacy 流进行捕获，且尝试操作会对正在进行捕获的流产生隐式依赖。 |
| [`hcStreamQuery`](#hcstreamquery) | 查询异步流的完成状态。 |
| [`hcStreamSetAttribute`](#hcstreamsetattribute) | 设置流属性。 |
| [`hcStreamSynchronize`](#hcstreamsynchronize) | 等待流任务完成。 |
| [`hcStreamUpdateCaptureDependencies`](#hcstreamupdatecapturedependencies) | 更新正在进行捕获的流中的依赖集合。 修改正在进行捕获的流的依赖集合。依赖集合是流中下一个捕获的节点将依赖的节点集合。 有效的标志是 hcStreamAddCaptureDependencies 和 hcStreamSetCaptureDependencies。这些控制是将传递 给 API 的集合添加 到现有集合或替换 现有集合。标志 值 0 默认 为 hcStreamAddCaptureDependencies。 如果无法从 hcStreamEndCapture 的流访问通过此 API 从依赖集合中删除的节点， 则不会导致 hcErrorStreamCaptureUnjoined。 |
| [`hcStreamWaitEvent`](#hcstreamwaitevent) | 使计算流等待事件。 |
| [`hcThreadExchangeStreamCaptureMode`](#hcthreadexchangestreamcapturemode) | 交换线程的流捕获交互模式。 将调用线程的流捕获交互模式设置为*mode 中包含的值，并用线程的上一个模式覆盖*mode。为了促进跨函数或模块边界的确定性行为，鼓励调用方以推送方式使用此 API： 在流捕获期间（参见 hcStreamBeginCapture），某些操作，例如对 hcMalloc 的调用，可能不安全。对于 hcMalloc ，操作不会异步排队到流，也不会被流捕获观察到。因此，如果通 过 hcStreamBeginCapture 捕获的操作序列取决于每当启动图形时重演的分配，则捕获的图形将无效。 因此，流捕获对可以在 hcStreamBeginCapture-hcStreamEndCapture 序列内或同时进行的 API 调用进行了限制。此行为可以通过此 API 和 hcStreamBeginCapture 的标志进行控制。 线程的模式有： hcStreamCaptureModeGlobal ： 这 是 默 认 模 式 。 如 果 本 地 线 程 具 有 未 在 cuStreamBeginCapture 使用 hcStreamCaptureModeRelaxed 启动的持续捕获序列，或者如果任何其他线程具有使用 hcStreamCaptureModeGlobal 启动的并发捕获序列，则禁止此线程进行可能不安全的 API 调用。 hcStreamCaptureModeThreadLocal ： 如 果 本 地 线 程 具 有 未 使 用 hcStreamCaptureModeRelaxed 启动的持续捕获序列，则禁止其进行可能不安全的 API 调用。忽略其他线程中的并发捕获序列。 hcStreamCaptureModeRelaxed：不禁止本地线程进行可能不安全的 API 调用。请注意，仍然禁止线程进行必然与流捕获冲突的 API 调用，例如，尝试对捕获序列中最后记录的事件执行 hcEventQuery。 |

## 函数详情

### hcStreamAddCallback

```c
hcError_t hcStreamAddCallback (hcStream_t stream, hcStreamCallback_t callback, void * userData, unsigned int flags)
```

向计算流添加回调。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `stream` | 要添加回调的流 |
| in | `callback` | 先前的流操作完成后要调用的函数 |
| in | `userData` | 要传递给回调函数的用户指定数据 |
| in | `flags` | 预留供将来使用，必须为 0 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidResourceHandle, hcErrorNotSupported`

**说明 / 约束**

添加一个回调，以便在流中所有当前排队的项目完成后在主机上调用。对于每个 hcStreamAddCallback调用，回调将只执行一次。回调将阻塞流中后续的工作，直到完成为止。 回调可能会传递 hcSuccess 或错误码。如果发生发生设备错误，所有后续执行的回调都将收到相应的 hcError_t。 回调不得进行任何HC API 调用。尝试使用 HC API 可能会导致 hcErrorNotPermitted。回调不得执行任何同步，同步可能依赖于未完成的设备工作或其他未被强制提前运行的回调。没有强制顺序的回调（在独立流中）以未定义的顺序执行，可能是序列化的。 对于统一内存而言，回调执行做出多项保证： 回调流在回调期间是空闲的。因此，例如，回调可能一直使用附加到回调流的内存。 开始执行回调与同步回调前记录在同一流中的事件具有相同的效果。因此，此函数同步在回调之前已经“加入”的流。 在执行了所有先前的回调之前，将设备工作添加到任意流不会使流处于活跃状态。因此，例如，如果它已经与事件一起正确排序，即使工作已经添加到另一个流中，回调可能会使用全局附加内存。 除上述情况外，完成回调不会导致流变为活跃状态。如果回调之后没有设备工作，则回调流将保持空闲，并且在没有设备工作的连续回调中保持空闲。因此，例如，流同步可以通过在流结束时从回调发出信号来完成。

---

### hcStreamAttachMemAsync

```c
hcError_t hcStreamAttachMemAsync (hcStream_t stream, void * devPtr, size_t length = 0, unsigned int flags = hcMemAttachSingle)
```

将内存异步附加到流。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `stream` | 要在其中排队附加操作的流 |
| in | `devPtr` | 指向内存的指针，必须指向托管内存或系统分配的内存中的有效主机可访问区域 |
| in | `length` | 内存长度，默认为零 |
| in | `flags` | 必须是 hcMemAttachGlobal、hcMemAttachHost 或 hcMemAttachSingle，默认为 hcMemAttachSingle |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidValue, hcErrorInvalidResourceHandle`

**说明 / 约束**

对流中的操作进行排队，以指定从 devPtr 开始的内存长度字节的流关联。此函数是流排序操作，这意味着它依赖于流中的前一项工作，并且只有在该工作完成时才会生效。任何以前的关联都会被自动替换。 devPtr 必须指向以下类型的内存之一： 使用managed 关键字声明或使用 hcMallocManaged 分配的托管内存。 系统分配的分页内存中的有效主机可访问区域。只有当与流关联的设备报告设备属性 hcDevAttrPageableMemoryAccess 的非零值时，才能指定此类型的内存。 对于托管分配，长度必须为零或整个分配的大小。两者都表示整个分配的流关联正在改变。目前，无法更改部分托管分配的流关联。 对于分页分配，长度必须不为零。 流关联是使用标志指 定的，这些标志必须 是 hcMemAttachGlobal 、 hcMemAttachHost 或 cMemAttachSingle。标志的默认值为 hcMemAttachSingle。 如果指定了 hcMemAttachGlobal 标志，则任何设备上的任何流都可以访问内存。 如 果 指 定 了 hcMemAttachHost 标 志 ， 则 程 序 保 证 不 会 从 设 备 属 性 hcDevAttrConcurrentManagedAccess 为零值的设备上的任何流访问设备上的内存。 如果指定了hcMemAttachSingle 标志，并且流与设备属性hcDevAttrConcurrentManagedAccess 的值为零的设备相关联，则程序保证只从流访问设备上的内存。 单独附加到空流（NULL stream）是非法的，因为空流是虚拟全局流，而不是特定流。在这种情况下，会返回错误。 当内存与单个流关联时，统一内存系统将允许 CPU 访问该内存区域，只要流中的所有操作都已完成，而不管其他流是否处于活跃状态。实际上，这将活跃 GPU 对托管内存区域的独占所有权限制为每个流的活动，而不是整个 GPU 的活动。 从与设备无关的流访问设备上的内存将产生未定义的结果。统一内存系统不执行任何错误检查，以确保启动到其他流中的内核不会访问此区域。 程序有责任通过事件、同步或其他方式对 hcStreamAttachMemAsync 进行排序调用，以确保始终合法访问内存。对于遵循流关联更改的所有内核，数据可见性和一致性将适当更改。 如果流在数据与其关联时被销毁，则会删除关联，并且关联将恢复为 hcMallocManaged 中指定分配的默认可见性。对于 managed 变量，默认关联始终为 hcMemAttachGlobal。请注意，销毁流是异步操作，因此，在流中的所有工作完成之前，不会更改为默认关联。

---

### hcStreamBeginCapture

```c
hcError_t hcStreamBeginCapture (hcStream_t stream, hcStreamCaptureMode mode)
```

开始对流进行图形捕获。 开始对流进行图形捕获。当流处于捕获模式时，推送到流中的所有操作都不会执行，而是会被捕获到一个图形中，该图形将通过hcStreamEndCapture 返回。如果流是::hcStreamLegacy，则可能不会启动捕获。必须在启动捕获的同一流上结束它，并且只有当该流尚未处于捕获模式时才可以发起捕获。可以通过hcStreamIsCapturing 查询捕获模式。可以通过hcStreamGetCaptureInfo 查询表示捕获序列的唯一 id。 如果mode 不是 hcStreamCaptureModeRelaxed，则必须从同一线程对此流调用 hcStreamEndCapture。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `stream` | 要在其中启动捕获的流 |
| in | `mode` | 控制此捕获序列与其他可能不安全的 API 调用的交互。更多详细信息，参见 hcThreadExchangeStreamCaptureMode。 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

---

### hcStreamCopyAttributes

```c
hcError_t hcStreamCopyAttributes (hcStream_t dst, hcStream_t src)
```

将属性从源流复制到目标流。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `dst` | 目标流 |
| in | `src` | 源流。相关属性，参见 hcStreamAttrID |

**返回值**

`hcSuccess, hcErrorNotSupported`

**说明 / 约束**

将属性从源流src 复制到目标流 dst。两个流必须具有相同的上下文。

---

### hcStreamCreate

```c
hcError_t hcStreamCreate (hcStream_t * stream)
```

创建异步流。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in,out | `stream` | 指向 hcStream_t 的有效指针 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

创建新的异步流。stream 返回一个不透明（opaque）句柄，可使用该句柄在后续的 hcStream*命令中 引用新创建的流。流是在堆上分配流的，即使句柄超出范围，也会保持分配状态。要释放流使用的内存，应用程序必须调用 hcStreamDestroy。

---

### hcStreamCreateWithFlags

```c
hcError_t hcStreamCreateWithFlags (hcStream_t * pStream, unsigned int flags)
```

创建异步流。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in,out | `pStream` | 指向新流标识符的指针 |
| in | `flags` | 流创建的参数 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

创建新的异步流。flags 参数确定流的行为。支持的 flags 值有： hcStreamDefault：默认流创建标志。 hcStreamNonBlocking：指定在创建的流中运行的工作可以与流 0（空流）中的工作同时运行，并且创建的流不应与流 0 执行隐式同步。

---

### hcStreamCreateWithPriority

```c
hcError_t hcStreamCreateWithPriority (hcStream_t * stream, unsigned int flags, int priority)
```

创建具有指定优先级的异步流。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in,out | `stream` | 指向新流标识符的流指针 |
| in | `flags` | 流创建的标志有关可以传递的有效标志的列表，参见 hcStreamCreateWithFlags |
| in | `priority` | 流的优先级。数字越低表示优先级越高。有关可以传递的有意义的流优先级的详细信息，参见 hcDeviceGetStreamPriorityRange。 |

**返回值**

`hcSuccess, hcErrorInvalidValue`

**说明 / 约束**

创建具有指定优先级的流，并在 pStream 中返回句柄。此 API 更改流中工作的调度程序优先级。较高优先级流中的工作可能会抢占已在低优先级流中执行的工作。 流优先级 遵循约 定 ：数字越 低，优 先 级越高。 0 表示 默 认优先级 。可以 使 用 hcDeviceGetStreamPriorityRange 查询有意义范围的数字优先级。 如果指定的优先级超出 hcDeviceGetStreamPriorityRange 返回的数字范围，它将自动被固定为该范围内的最低或最高数字。

---

### hcStreamDestroy

```c
hcError_t hcStreamDestroy (hcStream_t stream)
```

销毁和清理异步流。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `stream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidResourceHandle销毁和清理流指定的异步流。`

**说明 / 约束**

如果调用 hcStreamDestroy()时设备仍在流流中工作，则该函数将立即返回，并且一旦设备完成流中的所有工作，与流关联的资源将自动释放。

---

### hcStreamEndCapture

```c
hcError_t hcStreamEndCapture (hcStream_t stream, hcGraph_t * pGraph)
```

结束对流的捕获，返回捕获的图形。 结束对流的捕获，通过 pGraph 返回捕获的图形。必须通过调用 hcStreamBeginCapture 在流中启动捕获。如果由于违反流捕获规则而导致捕获无效，则会返回 NULL 图形。 如果 hcStreamBeginCapture 的 mode 参数不是::hcstreamCaptureModeRelaxed，则此调用必须与::hcstreamBeginCapture 来自相同的线程。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `stream` | 要结束捕获的流句柄 |
| out | `pGraph` | 捕获的图形 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorStreamCaptureWrongThread`

---

### hcStreamGetAttribute

```c
hcError_t hcStreamGetAttribute (hcStream_t hStream, hcStreamAttrID attr, hcStreamAttrValue * value_out)
```

查询流属性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hStream` | 要查询的流句柄 |
| in | `attr` | 要查询的流属性参数名称 |
| in,out | `value_out` | 要查询的流属性参数值 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidResourceHandle`

**说明 / 约束**

从 hStream 中查询属性 attr，并将其存储在 value_out 的相应成员中。

---

### hcStreamGetCaptureInfo

```c
hcError_t hcStreamGetCaptureInfo (hcStream_t stream, hcStreamCaptureStatus * captureStatus_out, unsigned long long *id_out = 0, hcGraph_t *graph_out = 0, const hcGraphNode_t **dependencies_out = 0, size_t *numDependencies_out = 0)
```

查询流的捕获状态。 查询与流捕获相关的流状态。 如果在对未使用 hcStreamNonBlocking 创建的流进行捕获时在::hcStreamAllThread（空流）上调用此函数，则返回 hcErrorStreamCaptureImplicit。 只有当以下两项均为真时，才会返回有效数据（捕获状态除外）： 调用返回 hcSuccess 返回的捕获状态为 hcStreamCaptureStatusActive

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| out | `stream` | 要查询的流 |
| out | `captureStatus_out` | 返回流的捕获状态所需的位置 |
| out | `id_out` | 返回捕获序列 ID 的可选位置，该 ID 在进程的整个生命周期内是唯一的 |
| out | `graph_out` | 将要捕获的图形返回到的可选位置在捕获序列进行期间，允许在图形上执行除销毁和节点删除之外的所有操作。此 API 不转移图形的所有权，在 hcStreamEndCapture 处转移或销毁该图形。 请注意，对于某些错误，图形句柄可能会在捕获结束前失效。由于图 形上的直接操作而无法从 hcStreamEndCapture 的原始流访问或变得无法访问的节点不会触发 hcErrorStreamCaptureUnjoined。 |
| out | `dependencies_out` | 存储指向节点数组的指针的可选位置流中要捕获的下一个节点将取决于这组节点，缺少修改这组节点的操作，如事件等待。数组指针在对流进行操作的下一个 API 调用或捕获结束之前都有效。节点句柄可能会被复制出去，并且在它们或图形被销毁之前一直有效。驱动拥有的数组也可以直接传递给在图形（而不是流）上操作的 API，而无需复制。 |
| out | `numDependencies _out` | 存储 dependencies_out 中返回的数组大小的可选位置 |
|  | `numDependencies_out` |  |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorStreamCaptureImplicit`

---

### hcStreamGetCtx

```c
hcError_t hcStreamGetCtx (hcStream_t hStream, hcCtx_t * ctx)
```

查询与流相关联的上下文。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hStream` | 要查询流的句柄 |
| out | `ctx` | 返回的与流关联的上下文 |

**返回值**

`hcSuccess, hcErrorInvalidHandle返回流关联的上下文。`

---

### hcStreamGetFlags

```c
hcError_t hcStreamGetFlags (hcStream_t hStream, unsigned int * flags)
```

查询流的标志。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hStream` | 要查询流的句柄 |
| in,out | `flags` | 指向无符号整数的指针，在该整数中返回流的标志 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidResourceHandle`

**说明 / 约束**

查询流的标志。标志在 flag 中返回。有效标志的列表，参见 hcStreamCreateWithFlags。

---

### hcStreamGetPriority

```c
hcError_t hcStreamGetPriority (hcStream_t hStream, int * priority)
```

查询流的优先级。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hStream` | 要查询流的句柄 |
| in,out | `priority` | 指向带符号整数的指针，在该整数中返回流的优先级 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidResourceHandle`

**说明 / 约束**

查询流 的优先级。优先级 在 priority 中返回。请 注意，如果创建的流 的优先级超出了 hcDeviceGetStreamPriorityRange 返回的有意义的数字范围，则此函数返回固定的优先级。有关优先级固定的详细信息，参见 hcStreamCreateWithPriority。

---

### hcStreamIsCapturing

```c
hcError_t hcStreamIsCapturing (hcStream_t stream, hcStreamCaptureStatus * pCaptureStatus)
```

返回流的捕获状态。 通过pCaptureStatus 返回流的捕获状态。成功调用后，*pCaptureStatus 将包含以下内容之一： hcStreamCaptureStatusNone：流未进行捕获。 hcStreamCaptureStatusActive：流正在进行捕获。 hcStreamCaptureStatusInvalidated：流正在进行捕获，但错误使捕获序列无效。必须在启动捕获序列的流上使用 hcStreamEndCapture 终止它，才能继续使用流。 请注意，如果在对同一设备上的阻塞流进行捕获时在::hcStreamLegacy（空流）上调用此函数，它会返 回 hcErrorStreamCaptureImplicit，并且在调用后未指定*pCaptureStatus。阻塞流的捕获不会失效。 对阻塞流进行捕获时，legacy 流将处于不可用状态，直到阻塞流的捕获终止。不支持对 legacy 流进行捕获，且尝试操作会对正在进行捕获的流产生隐式依赖。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `stream` | 要查询的流 |
| out | `pCaptureStatus` | 返回流的捕获状态 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorStreamCaptureImplicit`

---

### hcStreamQuery

```c
hcError_t hcStreamQuery (hcStream_t stream)
```

查询异步流的完成状态。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `stream` | 流标识符 |

**返回值**

`hcSuccess, hcErrorNotReady`

**说明 / 约束**

如果流中的所有操作都已完成，则返回 hcSuccess；如果未完成，则返回 hcErrorNotReady。对于统一内存而言，hcSuccess 的返回值相当于调用了 hcStreamSynchronize()。

---

### hcStreamSetAttribute

```c
hcError_t hcStreamSetAttribute (hcStream_t hStream, hcStreamAttrID attr, const hcStreamAttrValue * value)
```

设置流属性。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `hStream` | 要为其设置属性的流的句柄 |
| in | `attr` | 要为流设置的属性 |
| in,out | `value` | 要为流设置的属性值 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidResourceHandle`

**说明 / 约束**

根据值的相应属性设置 hStream 上的属性 attr。更新后的属性将应用于提交到流的后续工作。它不会影响以前提交的工作。

---

### hcStreamSynchronize

```c
hcError_t hcStreamSynchronize (hcStream_t stream)
```

等待流任务完成。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `Stream` | 标识符 |
|  | `stream` |  |

**返回值**

`hcSuccess, hcErrorInvalidResourceHandle`

**说明 / 约束**

阻塞，直到流完成所有操作。如果为该设备设置了 hcDeviceScheduleBlockingSync 标志，则主机线程直到流完成其所有任务都将阻塞。

---

### hcStreamUpdateCaptureDependencies

```c
hcError_t hcStreamUpdateCaptureDependencies (hcStream_t stream, hcGraphNode_t * dependencies, size_t numDependencies, unsigned int flags = 0)
```

更新正在进行捕获的流中的依赖集合。 修改正在进行捕获的流的依赖集合。依赖集合是流中下一个捕获的节点将依赖的节点集合。 有效的标志是 hcStreamAddCaptureDependencies 和 hcStreamSetCaptureDependencies。这些控制是将传递 给 API 的集合添加 到现有集合或替换 现有集合。标志 值 0 默认 为 hcStreamAddCaptureDependencies。 如果无法从 hcStreamEndCapture 的流访问通过此 API 从依赖集合中删除的节点， 则不会导致 hcErrorStreamCaptureUnjoined。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `stream` | 要进行捕获的流 |
| in | `dependencies` | 指向要添加/替换的节点数组的指针 |
| in | `numDependencies` | 依赖中数组的大小 |
| in | `flags` | 指定依赖集合的修改方法（添加/替换） |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorIllegalState`

---

### hcStreamWaitEvent

```c
hcError_t hcStreamWaitEvent (hcStream_t stream, hcEvent_t event, unsigned int flags = 0)
```

使计算流等待事件。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
| in | `stream` | 要进行等待的流 |
| in | `event` | 要等待的事件 |
| in | `flags` | 操作的参数 |

**返回值**

`hcSuccess, hcErrorInvalidValue, hcErrorInvalidResourceHandle`

**说明 / 约束**

使提交到流的所有未来工作等待事件中捕获的所有工作。有关事件捕获的内容的详细信息，参见 hcEventRecord()。如果适用，将在设备上高效地执行同步。事件可能来自与流不同的设备。flags 的有效值为： hcEventWaitDefault：默认事件创建标志。 hcEventWaitExternal：在执行流捕获时，事件在图中被捕获为外部事件节点。

---

### hcThreadExchangeStreamCaptureMode

```c
hcError_t hcThreadExchangeStreamCaptureMode (hcStreamCaptureMode * mode)
```

交换线程的流捕获交互模式。 将调用线程的流捕获交互模式设置为*mode 中包含的值，并用线程的上一个模式覆盖*mode。为了促进跨函数或模块边界的确定性行为，鼓励调用方以推送方式使用此 API： 在流捕获期间（参见 hcStreamBeginCapture），某些操作，例如对 hcMalloc 的调用，可能不安全。对于 hcMalloc ，操作不会异步排队到流，也不会被流捕获观察到。因此，如果通 过 hcStreamBeginCapture 捕获的操作序列取决于每当启动图形时重演的分配，则捕获的图形将无效。 因此，流捕获对可以在 hcStreamBeginCapture-hcStreamEndCapture 序列内或同时进行的 API 调用进行了限制。此行为可以通过此 API 和 hcStreamBeginCapture 的标志进行控制。 线程的模式有： hcStreamCaptureModeGlobal ： 这 是 默 认 模 式 。 如 果 本 地 线 程 具 有 未 在 cuStreamBeginCapture 使用 hcStreamCaptureModeRelaxed 启动的持续捕获序列，或者如果任何其他线程具有使用 hcStreamCaptureModeGlobal 启动的并发捕获序列，则禁止此线程进行可能不安全的 API 调用。 hcStreamCaptureModeThreadLocal ： 如 果 本 地 线 程 具 有 未 使 用 hcStreamCaptureModeRelaxed 启动的持续捕获序列，则禁止其进行可能不安全的 API 调用。忽略其他线程中的并发捕获序列。 hcStreamCaptureModeRelaxed：不禁止本地线程进行可能不安全的 API 调用。请注意，仍然禁止线程进行必然与流捕获冲突的 API 调用，例如，尝试对捕获序列中最后记录的事件执行 hcEventQuery。

**参数**

| 方向 | 参数 | 说明 |
|---|---|---|
|  | `mode` |  |

**返回值**

`hcSuccess, hcErrorInvalidValue`

---
