# 运行时常规行为：默认流同步 与 API 同步语义

> 源：《HTHPCC 运行时 API 参考》CN_V02「常规行为-流同步」「常规行为-API 同步」+《运行时 API 编程指南》CN_V08。

## 1. 默认流（`stream = 0` / `NULL`）

传 `0` 作为 `hcStream_t`，或使用不接收流参数的隐式 API 时，操作进入**默认流**。默认流有两种可配置语义：

| 语义 | 行为 | 如何启用 |
|---|---|---|
| **遗留（legacy）默认流**（默认） | 隐式流，与同一 `hcContext` 中**所有阻塞流（blocking stream）**同步 | 默认；也可用句柄 `hcStreamLegacy` 显式引用 |
| **每线程（per-thread）默认流** | 线程 + `hcContext` 本地的隐式流，**不与其他流同步**（类似普通显式流） | 编译选项 `--default-stream per-thread`（htcc）；或在包含任意 HTHPCC 头文件前 `#define HPCC_API_Per_thread_DEFAULT_STREAM`；也可用 `hcStreamPerThread` 显式引用 |

### 遗留默认流的同步规则（重要）

在遗留流中执行操作（内核启动、`hcStreamWaitEvent()` 等）时：

1. 遗留流先等待**所有阻塞流**；
2. 操作排入遗留流；
3. 所有阻塞流再等待遗留流。

示例：`my_stream` 启动 `my_kernel_1` → 默认流启动 `my_kernel_2` → `my_stream` 启动 `my_kernel_3`，实际效果是 `my_kernel_2` 阻塞 `my_kernel_1`，且 `my_kernel_3` 阻塞 `my_kernel_2`（隐式串行）。

- 用 **`hcStreamNonBlocking`** 标志创建的流不与遗留默认流同步。
- 每线程默认流不是非阻塞流；若程序中同时使用 legacy 和 per-thread 默认流，per-thread 流会与 legacy 流同步。

**实践建议**：要真正并发，显式创建 `hcStreamNonBlocking` 流，或全局切换 `--default-stream per-thread`，不要依赖默认流"自动并发"。

## 2. 同步 / 异步 memcpy 语义

运行时为 memcpy/memset 提供同步形式与带 `Async` 后缀的异步形式。**每个函数的同步/异步行为还取决于内存类型（分页主机 / 固页主机 / 设备 / 托管）**。

### Memcpy：同步版本（如 `hcMemcpy`）

| 传输方向 | 相对主机的行为 |
|---|---|
| 任意同内存区域 | 完全同步 |
| 分页（pageable）主机内存 → 设备 | 启动前做流同步；分页缓冲拷到 staging 后函数返回，DMA 到设备可能尚未完成 |
| 固页（pinned）主机内存 → 设备 | 相对主机同步 |
| 设备 → 分页/固页主机内存 | **复制完成后才返回** |
| 设备 → 设备 | 不做主机端同步 |
| 主机 → 主机（任意） | 相对主机完全同步 |

### Memcpy：异步版本（如 `hcMemcpyAsync`）

| 方向 | 行为 |
|---|---|
| 设备 → 分页主机内存 | 复制完成后函数才返回（并非异步！） |
| 主机 → 主机 | 相对主机完全同步 |
| 分页内存需先暂存到固页内存时 | 驱动可能与流同步并做暂存 |
| 其他所有传输 | 相对主机**完全异步** |

### Memset

- 同步版本（`hcMemset` 等）：相对主机**异步**；除非目标是**固页主机内存**或**统一内存区域**，此时完全同步。
- 异步版本（`hcMemsetAsync` 等）：相对主机始终异步。

### 内核启动

- 内核启动相对主机**始终异步**。并发内核/数据传输细节见 `programming-guide.md` 的「流与事件」。
- 想强制同步便于调试：设置 `HPCC_LAUNCH_BLOCKING=1`（内核启动表现为同步，仅调试用）。

## 3. 三条同步粒度（API 层）

| 粒度 | API |
|---|---|
| 设备级 | `hcDeviceSynchronize()` |
| 流级 | `hcStreamSynchronize(stream)`、`hcStreamQuery(stream)` |
| 事件级 | `hcEventSynchronize(event)`、`hcEventQuery(event)`、`hcStreamWaitEvent(stream, event, flags)` |
| 主机回调 | `hcStreamAddCallback(stream, callback, userData, flags)`、`hcLaunchHostFunc(stream, fn, userData)` |

**回调约束（`hcStreamAddCallback`）**：
- 每个回调只执行一次；回调执行期间**阻塞该流后续操作**；
- 回调内**禁止调用任何 HC API**（可能返回 `hcErrorNotPermitted`）；
- 回调内不得做依赖未完成设备工作的同步；
- 独立流中的回调无强制顺序；
- 回调流在回调期间视为空闲（可安全使用与该流关联的内存）。

## 4. 事件与流间依赖

```c
hcEvent_t ev;
hcEventCreate(&ev);                        // 或 hcEventCreateWithFlags(&ev, hcEventDisableTiming | hcEventInterprocess)
hcEventRecord(ev, stream1);                // 在 stream1 中标记同步点
hcStreamWaitEvent(stream2, ev, 0);         // stream2 等待该事件，不阻塞主机线程
hcEventElapsedTime(&ms, startEv, stopEv);  // 计时（需非 hcEventDisableTiming 的事件）
hcEventDestroy(ev);
```

- 事件标志：`hcEventDefault`、`hcEventBlockingSync`、`hcEventDisableTiming`、`hcEventInterprocess`。
- 记录标志（WithFlags 版本）：`hcEventRecordDefault`、`hcEventRecordExternal`；等待标志：`hcEventWaitDefault`、`hcEventWaitExternal`。
- `hcEventElapsedTimeWithFlags`、`hcEventElapsedTimeInterDevice` 用于跨设备等场景。
- 事件可用于 IPC（`hcIpcGetEventHandle` / `hcIpcOpenEventHandle`，配合 `hcEventInterprocess`）。

## 5. 内存拷贝/设置的边界提醒

- `hcMemcpy` 要求 `src` 与 `dst` 不重叠。
- `hcMemcpyAsync` 在使用分页主机内存时，DMA 前可能复制到内部固页缓冲；对性能敏感场景请用 `hcMallocHost` 或 `hcHostRegister` 申请固页内存。
- 异步拷贝的正确性依赖流排序；跨流必须用事件或 `hcStreamSynchronize` 显式排序。
