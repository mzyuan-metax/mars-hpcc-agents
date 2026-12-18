# 补充：手册中出现、但《HTHPCC 运行时 API 参考》CN_V02 未逐条收录的运行时 API

> 说明：API 参考 CN_V02 的 15 个模块 / 181 个函数已全部收录在 `api-index.md` 与 `modules/*.md`。
> 《运行时 API 编程指南》CN_V08 等手册还引用了以下运行时接口（图编程、IPC、P2P、统一内存、设备端运行时等），CN_V02 没有逐函数条目。
> **3.10.2.6 真机校准（2026-12-17）**：这些接口已在 `/opt/hpcc/include/hcr/hc_runtime_api.h` 中确认存在（个别声明但未导出，如 `hcDeviceGetLuid`）；全部 274 个“CN_V02 未收录”函数的分类清单（含签名、说明、是否导出）见 `api-3.10.2.6-not-in-doc.md`，校准报告见 `version-calibration-3.10.2.6.md`。

## 1. 图编程 API（指南 3.8 提到）

| 函数 | 作用（指南描述） |
|---|---|
| `hcGraphInstantiate` | 由图实例化可执行图（指南示例：`hcGraphInstantiate(&graphExec, graph, NULL, NULL, 0)`） |
| `hcGraphLaunch` | 启动实例化图（`hcGraphLaunch(graphExec, stream)`） |
| `hcGraphDestroy` / `hcGraphExecDestroy` | 销毁图 / 实例化图 |
| `hcGraphExecUpdate` | 整图更新（`hcGraphExecUpdate(graphExec, graph, &errorNode, &updateResult)`），成功码 `hcGraphExecUpdateSuccess` |
| `hcGraphExecKernelNodeSetParams` | 单节点更新：kernel 节点参数 |
| `hcGraphExecMemcpyNodeSetParams` | 单节点更新：memcpy 节点参数 |
| `hcGraphExecMemsetNodeSetParams` | 单节点更新：memset 节点参数 |
| `hcGraphExecHostNodeSetParams` | 单节点更新：host 节点参数 |
| `hcGraphExecChildGraphNodeSetParams` | 单节点更新：子图节点参数 |
| `hcGraphExecEventRecordNodeSetEvent` | 单节点更新：事件记录节点 |
| `hcGraphExecEventWaitNodeSetEvent` | 单节点更新：事件等待节点 |
| `hcGraphExecExternalSemaphoresSignalNodeSetParams` | 单节点更新：外部信号量 signal 节点 |
| `hcGraphExecExternalSemaphoresWaitNodeSetParams` | 单节点更新：外部信号量 wait 节点 |
| `hcGraphNodeSetEnabled` / `hcGraphNodeGetEnabled` | 启用/禁用实例化图中的 kernel/memset/memcpy 节点 |
| `hcGraphDebugDotPrint` | 导出 DOT 图用于可视化调试 |
| `hcGraphGetNodes` / `hcGraphGetEdges` | 读取图节点 / 依赖边 |
| `hcGraphHostNodeGetParams` / `hcGraphKernelNodeGetParams` | 读取 host / kernel 节点参数 |

流捕获接口（`hcStreamBeginCapture`、`hcStreamEndCapture`、`hcStreamIsCapturing`、`hcStreamGetCaptureInfo`、`hcStreamUpdateCaptureDependencies`、`hcThreadExchangeStreamCaptureMode`）**已在** `modules/03-stream-management.md` 中逐个收录。

> 其余 `hcGraph*`（如 `hcGraphCreate`、`hcGraphAdd*Node`、`hcGraphAddDependencies`、`hcGraphExecUpdate`、`hcGraphNodeSetEnabled` 等）在 3.10.2.6 头文件中**均存在且已导出**，签名见 `api-3.10.2.6-not-in-doc.md` 的“图编程（hcGraph*）”分类。

## 2. 统一内存 / 托管内存

| 函数 | 说明 |
|---|---|
| `hcMallocManaged` | 分配托管内存（统一内存）。在《运行时 API 编程指南》的协作组示例中被使用（`hcMallocManaged(&sum, sizeof(int))`、`hcMallocManaged(&data, n*sizeof(int))`），也在 hcSPARSE 文档示例中出现。在 API 参考 CN_V02 的内存分配模块中**未列条**。相关：`hcStreamAttachMemAsync`、`hcDevAttrManagedMemory`、`hcDevAttrConcurrentManagedAccess`、`hcDevAttrPageableMemoryAccess`（见 `types-and-enums.md`）。 |

## 3. 多 GPU 点对点（指南 3.5.2）

| 函数 | 说明 |
|---|---|
| `hcDeviceCanAccessPeer` | 查询 `canAccessPeer`（1=可直接访问对端设备全局内存，0=否） |
| `hcDeviceEnablePeerAccess` | 启用从当前设备到 `peerDevice` 的点对点访问（flags 必须为 0；**单向**） |
| `hcDeviceDisablePeerAccess` | 关闭点对点访问 |

（`hcMemcpyPeer` / `hcMemcpyPeerAsync` / `hcMemcpy3DPeer` / `hcMemcpy3DPeerAsync` / `hcDeviceGetP2PAttribute` 已在 API 参考模块中收录。）

## 4. IPC 事件（指南 3.6.6 / 3.7，流序内存分配章节的示例代码）

| 函数 | 说明 |
|---|---|
| `hcIpcGetEventHandle` | 获取可跨进程传递的事件句柄（事件需以 `hcEventInterprocess` 创建） |
| `hcIpcOpenEventHandle` | 在导入进程打开事件句柄，得到 `hcEvent_t` |

示例语义：导出进程 `hcEventCreate(&ev, hcEventDisableTiming | hcEventInterprocess)` → `hcIpcGetEventHandle(&handle, ev)` → 通过共享内存传递 → 导入进程 `hcIpcOpenEventHandle(&ev, &handle)` → `hcStreamWaitEvent(stream, ev, ...)`。内存池侧对应 `hcMemPoolExportToShareableHandle` / `hcMemPoolImportFromShareableHandle` / `hcMemPoolExportPointer` / `hcMemPoolImportPointer`（已在 `modules/14-stream-ordered-allocator.md` 收录）。

## 5. 设备端运行时 API（动态并行，《运行时 API 编程指南》3.7）

| 函数 | 说明 |
|---|---|
| `hcLaunchDevice` | 设备端启动核函数（配合 `hcGetParameterBuffer` 使用） |
| `hcLaunchDeviceV2` | 设备端启动核函数 V2（配合 `hcGetParameterBufferV2`；编译器前端把 `<<<>>>` 转成这两个） |
| `hcGetParameterBuffer` | 获取参数缓冲区（**禁止参数重排序；参数需按结构体对齐；缓冲上限 4KB**） |
| `hcGetParameterBufferV2` | 同上（V2） |

设备端还可用的主机 API 子集：`hcDeviceSynchronize`、`hcMalloc`、`hcFree`、`hcMemcpy*Async`、`hcMemset*Async`（限制见 `dynamic-parallelism.md`）。

## 6. 其它文档中出现、非运行时核心的 `hc*` 函数（勿混淆）

| 名称 | 出处 | 归属 |
|---|---|---|
| `hcVpudOpen`/`hcVpudClose`/`hcVpudCtrl`/`hcVpudGetFrame`/`hcVpudPutFrame`、`hcVpueOpen`/`hcVpueClose`/`hcVpueCtrl`/`hcVpueGetFrame`/`hcVpuePutFrame` | VPU 编程指南 | VPU 视频编解码 API（见 `mars-hpcc-dev-apps`） |
| `hcThomas` | hcSPARSE API 参考 | hcSPARSE 函数（三角求解） |
| `hcPyLog` | hcPy 使用手册 | hcPy 日志接口（见 `mars-hpcc-dev-libraries`） |
| `hcDeviceDestroy` | VPU 编程指南 | VPU/其它，非通用运行时模块 |

## 7. 如何确认未收录接口的真实原型

真机上：
```bash
grep -rn "hcGraphCreate\|hcDeviceCanAccessPeer\|hcIpcGetEventHandle\|hcMallocManaged" /opt/hpcc/include/
```
以头文件声明为准；本文档仅保证"指南提及的事实"。
