# 3.10.2.6 头文件多出 CN_V02 文档的运行时 API 清单（274 个）

> 来源：真机 `<真机内网IP>` 上 `/opt/hpcc/include/hcr/hc_runtime_api.h`（HTHPCC 3.10.2.6）与 `/opt/hpcc/include/hcr/hc_runtime_api_deprecated.h`。
> 比对基准：《X 系列通用计算 GPU HTHPCC 运行时 API 参考》CN_V02 的 181 个函数。
> 结论：CN_V02 的 181 个函数在 3.10.2.6 头文件中**全部存在**；另有 **274** 个函数在头文件声明但 CN_V02 未逐条收录（下表按类别列出）。
> 本清单由脚本从头文件自动提取；`说明` 取自函数前 doxygen 注释的 `@brief`（没有的留空）。

**导出状态**：`是` = `libhcruntime.so` 有导出符号；`否` = 仅头文件声明、该库未导出（3.10.2.6 真机调用会在链接期报 `undefined reference`）。

| 类别 | 函数数 | 其中未导出 |
|---|---:|---:|
| 上下文管理（hcCtx*） | 26 | 0 |
| 图编程（hcGraph* / hcUserObject*） | 90 | 0 |
| 流扩展（hcStream*） | 7 | 0 |
| 执行控制、模块加载与 JIT 扩展（hcLaunch* / hcExt* / hcModule* / hcFunc* / hcLibrary*） | 22 | 2 |
| 设备属性与运行时扩展查询（hcDevice* / hcExtDevice* / 子设备 / 版本） | 32 | 0 |
| 内存管理、VMM 与 IPC 扩展（hcMem* / hcIpc* / hcPointer* / hcMulticast*） | 48 | 0 |
| 性能剖析 API（hcProfiler*） | 12 | 0 |
| 加密与安全（OSCCA/SM2/SM4 扩展） | 5 | 2 |
| 纹理 / 表面 / 图像 / 数组对象（CUDA 兼容层） | 17 | 0 |
| 其他 | 15 | 0 |

## 上下文管理（hcCtx*）（26）

| 函数 | 签名 | 说明 | 导出 |
|---|---|---|:---:|
| `hcCtxCreate` | `hcError_t hcCtxCreate(hcCtx_t *pctx, unsigned int flags, hcDevice_t dev)` | Create a context | 是 |
| `hcCtxCreate_v3` | `hcError_t hcCtxCreate_v3(hcCtx_t *pctx, hcExecAffinityParam *paramsArray, int numParams, unsigned int flags, hcDevice_t dev)` | Create a context width execution affinity | 是 |
| `hcCtxDestroy` | `hcError_t hcCtxDestroy(hcCtx_t ctx)` | Destroy a context | 是 |
| `hcCtxDisablePeerAccess` | `hcError_t hcCtxDisablePeerAccess(hcCtx_t peerContext)` | Disable direct access to memory allocations in a peer context | 是 |
| `hcCtxEnablePeerAccess` | `hcError_t hcCtxEnablePeerAccess(hcCtx_t peerContext, unsigned int Flags)` | Enable direct accessto memory allocations in a peer context | 是 |
| `hcCtxFromGreenCtx` | `hcError_t hcCtxFromGreenCtx(hcCtx_t *pContext, hcCtx_t hCtx)` |  | 是 |
| `hcCtxGetApiVersion` | `hcError_t hcCtxGetApiVersion(hcCtx_t ctx, unsigned int *version)` | Gets the context's api version | 是 |
| `hcCtxGetCacheConfig` | `hcError_t hcCtxGetCacheConfig(enum hcFuncCache_t *pconfig)` | Returns the cache configuration for the context | 是 |
| `hcCtxGetCurrent` | `hcError_t hcCtxGetCurrent(hcCtx_t *pctx)` | Returns the current context | 是 |
| `hcCtxGetDevResource` | `hcError_t hcCtxGetDevResource(hcCtx_t hCtx, hcDevResource *resource, hcDevResourceType type)` |  | 是 |
| `hcCtxGetDevice` | `hcError_t hcCtxGetDevice(hcDevice_t *device)` | Returns the device ID for the current context | 是 |
| `hcCtxGetExecAffinity` | `hcError_t hcCtxGetExecAffinity(hcExecAffinityParam *pExecAffinity, hcExecAffinityType type)` | Returns the execution affinity setting for the current context | 是 |
| `hcCtxGetFlags` | `hcError_t hcCtxGetFlags(unsigned int *flags)` | Returns the flags for the current | 是 |
| `hcCtxGetId` | `hcError_t hcCtxGetId(hcCtx_t ctx, unsigned long long *ctxId)` | Returns the Id for the current | 是 |
| `hcCtxGetLimit` | `hcError_t hcCtxGetLimit(size_t *val, enum hcLimit_t limit)` | Get Resource limits of current device | 是 |
| `hcCtxGetSharedMemConfig` | `hcError_t hcCtxGetSharedMemConfig(enum hcSharedMemConfig *pConfig)` | Get the shared memory configuration | 是 |
| `hcCtxGetStreamPriorityRange` | `hcError_t hcCtxGetStreamPriorityRange(int *leastPriority, int *greatestPriority)` | Returns numerical values that correspond to the least and greatest stream priorities. | 是 |
| `hcCtxPopCurrent` | `hcError_t hcCtxPopCurrent(hcCtx_t *pctx)` | Pop the context and return the popped context | 是 |
| `hcCtxPushCurrent` | `hcError_t hcCtxPushCurrent(hcCtx_t ctx)` | Push the context to be set as a current context | 是 |
| `hcCtxResetPersistingL2Cache` | `hcError_t hcCtxResetPersistingL2Cache()` | Resets all persisting lines in cache to normal status | 是 |
| `hcCtxSetCacheConfig` | `hcError_t hcCtxSetCacheConfig(enum hcFuncCache_t config)` | Sets the cache configuration for the context | 是 |
| `hcCtxSetCurrent` | `hcError_t hcCtxSetCurrent(hcCtx_t ctx)` | Set the passed context as current | 是 |
| `hcCtxSetFlags` | `hcError_t hcCtxSetFlags(unsigned int flags)` | Sets the flags for the current context | 是 |
| `hcCtxSetLimit` | `hcError_t hcCtxSetLimit(enum hcLimit_t limit, size_t value)` | Set Resource limits of current device | 是 |
| `hcCtxSetSharedMemConfig` | `hcError_t hcCtxSetSharedMemConfig(enum hcSharedMemConfig config)` | Set the shared memory configuration | 是 |
| `hcCtxSynchronize` | `hcError_t hcCtxSynchronize()` | Blocks until the default context has completed all preceding requested tasks. | 是 |

## 图编程（hcGraph* / hcUserObject*）（90）

| 函数 | 签名 | 说明 | 导出 |
|---|---|---|:---:|
| `hcGraphAddChildGraphNode` | `hcError_t hcGraphAddChildGraphNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, hcGraph_t childGraph)` | Creates a child graph node and adds it to a graph. | 是 |
| `hcGraphAddDependencies` | `hcError_t hcGraphAddDependencies(hcGraph_t graph, const hcGraphNode_t *from, const hcGraphNode_t *to, size_t numDependencies)` | Adds dependency edges to a graph. | 是 |
| `hcGraphAddDependencies_v2` | `hcError_t hcGraphAddDependencies_v2(hcGraph_t graph, const hcGraphNode_t *from, const hcGraphNode_t *to, const hcGraphEdgeData *edgeData, size_t numDependencies)` | Adds dependency edges to a graph. | 是 |
| `hcGraphAddEmptyNode` | `hcError_t hcGraphAddEmptyNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies)` | Creates an empty node and adds it to a graph. | 是 |
| `hcGraphAddEventRecordNode` | `hcError_t hcGraphAddEventRecordNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, hcEvent_t event)` | Creates an event record node and adds it to a graph. | 是 |
| `hcGraphAddEventWaitNode` | `hcError_t hcGraphAddEventWaitNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, hcEvent_t event)` | Creates an event wait node and adds it to a graph. | 是 |
| `hcGraphAddExternalSemaphoresSignalNode` | `hcError_t hcGraphAddExternalSemaphoresSignalNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, const hcExternalSemaphoreSignalNodeParams *nodeParams)` |  | 是 |
| `hcGraphAddExternalSemaphoresWaitNode` | `hcError_t hcGraphAddExternalSemaphoresWaitNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, const hcExternalSemaphoreWaitNodeParams *nodeParams)` |  | 是 |
| `hcGraphAddHostNode` | `hcError_t hcGraphAddHostNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, const hcHostNodeParams *pNodeParams)` | Creates a host execution node and adds it to a graph. | 是 |
| `hcGraphAddKernelNode` | `hcError_t hcGraphAddKernelNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, const hcKernelNodeParams *pNodeParams)` | Creates a kernel execution node and adds it to a graph. | 是 |
| `hcGraphAddMemAllocNode` | `hcError_t hcGraphAddMemAllocNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, struct hcMemAllocNodeParams *nodeParams)` | Creates an allocation node and adds it to a graph. | 是 |
| `hcGraphAddMemFreeNode` | `hcError_t hcGraphAddMemFreeNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, void *dptr)` | Creates a memory free node and adds it to a graph. | 是 |
| `hcGraphAddMemcpyNode` | `hcError_t hcGraphAddMemcpyNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, const struct hcMemcpy3DParms *pCopyParams)` | Creates a memcpy node and adds it to a graph. | 是 |
| `hcGraphAddMemcpyNode1D` | `hcError_t hcGraphAddMemcpyNode1D(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, void *dst, const void *src, size_t count, hcMemcpyKind kind)` | Creates a 1D memcpy node and adds it to a graph. | 是 |
| `hcGraphAddMemcpyNodeFromSymbol` | `hcError_t hcGraphAddMemcpyNodeFromSymbol(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, void *dst, const void *symbol, size_t count, size_t offset, hcMemcpyKind kind)` | Creates a memcpy node to copy from a symbol on the device and adds it to a graph. | 是 |
| `hcGraphAddMemcpyNodeToSymbol` | `hcError_t hcGraphAddMemcpyNodeToSymbol(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, const void *symbol, const void *src, size_t count, size_t offset, hcMemcpyKind kind)` | Creates a memcpy node to copy to a symbol on the device and adds it to a graph. | 是 |
| `hcGraphAddMemsetNode` | `hcError_t hcGraphAddMemsetNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, const hcMemsetParams *pMemsetParams)` | Creates a memset node and adds it to a graph. | 是 |
| `hcGraphAddNode` | `hcError_t hcGraphAddNode(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, size_t numDependencies, hcGraphNodeParams *nodeParams)` | Creates a kernel execution node and adds it to a graph | 是 |
| `hcGraphAddNode_v2` | `hcError_t hcGraphAddNode_v2(hcGraphNode_t *pGraphNode, hcGraph_t graph, const hcGraphNode_t *pDependencies, const hcGraphEdgeData *dependencyData, size_t numDependencies, hcGraphNodeParams *nodeParams)` | Creates a kernel execution node and adds it to a graph | 是 |
| `hcGraphChildGraphNodeGetGraph` | `hcError_t hcGraphChildGraphNodeGetGraph(hcGraphNode_t node, hcGraph_t *pGraph)` | Gets a handle to the embedded graph of a child graph node. | 是 |
| `hcGraphClone` | `hcError_t hcGraphClone(hcGraph_t *pGraphClone, hcGraph_t originalGraph)` | Clones a graph. | 是 |
| `hcGraphConditionalHandleCreate` | `hcError_t hcGraphConditionalHandleCreate(hcGraphConditionalHandle *pHandle_out, hcGraph_t graph, unsigned int defaultLaunchValue __dparm(0), unsigned int flags __dparm(0))` | Create a conditional handle. | 是 |
| `hcGraphCreate` | `hcError_t hcGraphCreate(hcGraph_t *pGraph, unsigned int flags)` | Creates a graph | 是 |
| `hcGraphDebugDotPrint` | `hcError_t hcGraphDebugDotPrint(hcGraph_t graph, const char *path, unsigned int flags)` | Write a DOT file describing graph structure. | 是 |
| `hcGraphDestroy` | `hcError_t hcGraphDestroy(hcGraph_t graph)` | Destroys a graph | 是 |
| `hcGraphDestroyNode` | `hcError_t hcGraphDestroyNode(hcGraphNode_t node)` | Remove a node from the graph. | 是 |
| `hcGraphEventRecordNodeGetEvent` | `hcError_t hcGraphEventRecordNodeGetEvent(hcGraphNode_t node, hcEvent_t *event_out)` | Returns the event associated with an event record node. | 是 |
| `hcGraphEventRecordNodeSetEvent` | `hcError_t hcGraphEventRecordNodeSetEvent(hcGraphNode_t node, hcEvent_t event)` | Sets an event record node's event. | 是 |
| `hcGraphEventWaitNodeGetEvent` | `hcError_t hcGraphEventWaitNodeGetEvent(hcGraphNode_t node, hcEvent_t *event_out)` | Returns the event associated with an event wait node. | 是 |
| `hcGraphEventWaitNodeSetEvent` | `hcError_t hcGraphEventWaitNodeSetEvent(hcGraphNode_t node, hcEvent_t event)` | Sets an event wait node's event. | 是 |
| `hcGraphExecChildGraphNodeSetParams` | `hcError_t hcGraphExecChildGraphNodeSetParams(hcGraphExec_t hGraphExec, hcGraphNode_t node, hcGraph_t childGraph)` | Updates node parameters in the child graph node in the given graphExec. | 是 |
| `hcGraphExecDestroy` | `hcError_t hcGraphExecDestroy(hcGraphExec_t graphExec)` | Destroys an executable graph | 是 |
| `hcGraphExecEventRecordNodeSetEvent` | `hcError_t hcGraphExecEventRecordNodeSetEvent(hcGraphExec_t hGraphExec, hcGraphNode_t hNode, hcEvent_t event)` | Sets the event for an event record node in the given graphExec. | 是 |
| `hcGraphExecEventWaitNodeSetEvent` | `hcError_t hcGraphExecEventWaitNodeSetEvent(hcGraphExec_t hGraphExec, hcGraphNode_t hNode, hcEvent_t event)` | Sets the event for an event record node in the given graphExec. | 是 |
| `hcGraphExecExternalSemaphoresSignalNodeSetParams` | `hcError_t hcGraphExecExternalSemaphoresSignalNodeSetParams(hcGraphExec_t hGraphExec, hcGraphNode_t hNode, const hcExternalSemaphoreSignalNodeParams *nodeParams)` |  | 是 |
| `hcGraphExecGetFlags` | `hcError_t hcGraphExecGetFlags(hcGraphExec_t graphExec, unsigned long long *flags)` | Query the instantiated flags of executable graph | 是 |
| `hcGraphExecHostNodeSetParams` | `hcError_t hcGraphExecHostNodeSetParams(hcGraphExec_t hGraphExec, hcGraphNode_t node, const hcHostNodeParams *pNodeParams)` | Sets the parameters for a host node in the given graphExec. | 是 |
| `hcGraphExecKernelNodeSetParams` | `hcError_t hcGraphExecKernelNodeSetParams(hcGraphExec_t hGraphExec, hcGraphNode_t node, const hcKernelNodeParams *pNodeParams)` | Sets the parameters for a kernel node in the given graphExec. | 是 |
| `hcGraphExecMemcpyNodeSetParams` | `hcError_t hcGraphExecMemcpyNodeSetParams(hcGraphExec_t hGraphExec, hcGraphNode_t node, const struct hcMemcpy3DParms *pNodeParams)` | Sets the parameters for a memcpy node in the given graphExec. | 是 |
| `hcGraphExecMemcpyNodeSetParams1D` | `hcError_t hcGraphExecMemcpyNodeSetParams1D(hcGraphExec_t hGraphExec, hcGraphNode_t node, void *dst, const void *src, size_t count, hcMemcpyKind kind)` | Sets the parameters for a memcpy node in the given graphExec to perform a 1-dimensional copy. | 是 |
| `hcGraphExecMemcpyNodeSetParamsFromSymbol` | `hcError_t hcGraphExecMemcpyNodeSetParamsFromSymbol(hcGraphExec_t hGraphExec, hcGraphNode_t node, void *dst, const void *symbol, size_t count, size_t offset, hcMemcpyKind kind)` | Sets the parameters for a memcpy node in the given graphExec to copy from a symbol on the * device. | 是 |
| `hcGraphExecMemcpyNodeSetParamsToSymbol` | `hcError_t hcGraphExecMemcpyNodeSetParamsToSymbol(hcGraphExec_t hGraphExec, hcGraphNode_t node, const void *symbol, const void *src, size_t count, size_t offset, hcMemcpyKind kind)` | Sets the parameters for a memcpy node in the given graphExec to copy to a symbol on the device. | 是 |
| `hcGraphExecMemsetNodeSetParams` | `hcError_t hcGraphExecMemsetNodeSetParams(hcGraphExec_t hGraphExec, hcGraphNode_t node, const hcMemsetParams *pNodeParams)` | Sets the parameters for a memset node in the given graphExec. | 是 |
| `hcGraphExecUpdate` | `hcError_t hcGraphExecUpdate(hcGraphExec_t hGraphExec, hcGraph_t hGraph, hcGraphNode_t *hErrorNode_out, hcGraphExecUpdateResult *updateResult_out)` | Check whether an executable graph can be updated with a graph and perform the update if * possible. | 是 |
| `hcGraphExecUpdate_V2` | `hcError_t hcGraphExecUpdate_V2(hcGraphExec_t hGraphExec, hcGraph_t hGraph, hcGraphExecUpdateResultInfo *resultInfo)` | Check whether an executable graph can be updated with a graph and perform the update if * possible. | 是 |
| `hcGraphExternalSemaphoresSignalNodeGetParams` | `hcError_t hcGraphExternalSemaphoresSignalNodeGetParams(hcGraphNode_t hNode, hcExternalSemaphoreSignalNodeParams *params_out)` |  | 是 |
| `hcGraphExternalSemaphoresSignalNodeSetParams` | `hcError_t hcGraphExternalSemaphoresSignalNodeSetParams(hcGraphNode_t hNode, const hcExternalSemaphoreSignalNodeParams *nodeParams)` |  | 是 |
| `hcGraphExternalSemaphoresWaitNodeGetParams` | `hcError_t hcGraphExternalSemaphoresWaitNodeGetParams(hcGraphNode_t hNode, hcExternalSemaphoreWaitNodeParams *params_out)` |  | 是 |
| `hcGraphExternalSemaphoresWaitNodeSetParams` | `hcError_t hcGraphExternalSemaphoresWaitNodeSetParams(hcGraphNode_t hNode, const hcExternalSemaphoreWaitNodeParams *nodeParams)` |  | 是 |
| `hcGraphGetEdges` | `hcError_t hcGraphGetEdges(hcGraph_t graph, hcGraphNode_t *from, hcGraphNode_t *to, size_t *numEdges)` | Returns a graph's dependency edges. | 是 |
| `hcGraphGetEdges_v2` | `hcError_t hcGraphGetEdges_v2(hcGraph_t graph, hcGraphNode_t *from, hcGraphNode_t *to, hcGraphEdgeData *edgeData, size_t *numEdges)` | Returns a graph's dependency edges. | 是 |
| `hcGraphGetNodes` | `hcError_t hcGraphGetNodes(hcGraph_t graph, hcGraphNode_t *nodes, size_t *numNodes)` | Returns graph nodes. | 是 |
| `hcGraphGetRootNodes` | `hcError_t hcGraphGetRootNodes(hcGraph_t graph, hcGraphNode_t *pRootNodes, size_t *pNumRootNodes)` | Returns graph's root nodes. | 是 |
| `hcGraphHostNodeGetParams` | `hcError_t hcGraphHostNodeGetParams(hcGraphNode_t node, hcHostNodeParams *pNodeParams)` | Returns a host node's parameters. | 是 |
| `hcGraphHostNodeSetParams` | `hcError_t hcGraphHostNodeSetParams(hcGraphNode_t node, const hcHostNodeParams *pNodeParams)` | Sets a host node's parameters. | 是 |
| `hcGraphInstantiate` | `hcError_t hcGraphInstantiate(hcGraphExec_t *pGraphExec, hcGraph_t graph, hcGraphNode_t *pErrorNode, char *pLogBuffer, size_t bufferSize)` | Creates an executable graph from a graph | 是 |
| `hcGraphInstantiateWithFlags` | `hcError_t hcGraphInstantiateWithFlags(hcGraphExec_t *pGraphExec, hcGraph_t graph, unsigned long long flags)` | Creates an executable graph from a graph. | 是 |
| `hcGraphInstantiateWithParams` | `hcError_t hcGraphInstantiateWithParams(hcGraphExec_t *pGraphExec, hcGraph_t graph, hcGraphInstantiateParams *instantiateParams)` | Creates an executable graph from a graph. | 是 |
| `hcGraphInstantiate_V2` | `hcError_t hcGraphInstantiate_V2(hcGraphExec_t *pGraphExec, hcGraph_t graph, unsigned long long flags __dparm(0))` | Creates an executable graph from a graph. | 是 |
| `hcGraphKernelNodeCopyAttributes` | `hcError_t hcGraphKernelNodeCopyAttributes(hcGraphNode_t hDst, hcGraphNode_t hSrc)` | Copies attributes from source node to destination node. | 是 |
| `hcGraphKernelNodeGetAttribute` | `hcError_t hcGraphKernelNodeGetAttribute(hcGraphNode_t hNode, hcKernelNodeAttrID attr, hcKernelNodeAttrValue *value_out)` | Gets a node attribute. | 是 |
| `hcGraphKernelNodeGetParams` | `hcError_t hcGraphKernelNodeGetParams(hcGraphNode_t node, hcKernelNodeParams *pNodeParams)` | Gets kernel node's parameters. | 是 |
| `hcGraphKernelNodeSetAttribute` | `hcError_t hcGraphKernelNodeSetAttribute(hcGraphNode_t hNode, hcKernelNodeAttrID attr, const hcKernelNodeAttrValue *value)` | Sets a node attribute. | 是 |
| `hcGraphKernelNodeSetParams` | `hcError_t hcGraphKernelNodeSetParams(hcGraphNode_t node, const hcKernelNodeParams *pNodeParams)` | Sets a kernel node's parameters. | 是 |
| `hcGraphLaunch` | `hcError_t hcGraphLaunch(hcGraphExec_t graphExec, hcStream_t stream)` | launches an executable graph in a stream | 是 |
| `hcGraphMemAllocNodeGetParams` | `hcError_t hcGraphMemAllocNodeGetParams(hcGraphNode_t node, struct hcMemAllocNodeParams *params_out)` | Returns a memory alloc node's parameters. | 是 |
| `hcGraphMemFreeNodeGetParams` | `hcError_t hcGraphMemFreeNodeGetParams(hcGraphNode_t node, void *dptr_out)` | Returns a memory free node's parameters. | 是 |
| `hcGraphMemcpyNodeGetParams` | `hcError_t hcGraphMemcpyNodeGetParams(hcGraphNode_t node, struct hcMemcpy3DParms *pNodeParams)` | Gets a memcpy node's parameters. | 是 |
| `hcGraphMemcpyNodeSetParams` | `hcError_t hcGraphMemcpyNodeSetParams(hcGraphNode_t node, const struct hcMemcpy3DParms *pNodeParams)` | Sets a memcpy node's parameters. | 是 |
| `hcGraphMemcpyNodeSetParams1D` | `hcError_t hcGraphMemcpyNodeSetParams1D(hcGraphNode_t node, void *dst, const void *src, size_t count, hcMemcpyKind kind)` | Sets a memcpy node's parameters to perform a 1-dimensional copy. | 是 |
| `hcGraphMemcpyNodeSetParamsFromSymbol` | `hcError_t hcGraphMemcpyNodeSetParamsFromSymbol(hcGraphNode_t node, void *dst, const void *symbol, size_t count, size_t offset, hcMemcpyKind kind)` | Sets a memcpy node's parameters to copy from a symbol on the device. | 是 |
| `hcGraphMemcpyNodeSetParamsToSymbol` | `hcError_t hcGraphMemcpyNodeSetParamsToSymbol(hcGraphNode_t node, const void *symbol, const void *src, size_t count, size_t offset, hcMemcpyKind kind)` | Sets a memcpy node's parameters to copy to a symbol on the device. | 是 |
| `hcGraphMemsetNodeGetParams` | `hcError_t hcGraphMemsetNodeGetParams(hcGraphNode_t node, hcMemsetParams *pNodeParams)` | Gets a memset node's parameters. | 是 |
| `hcGraphMemsetNodeSetParams` | `hcError_t hcGraphMemsetNodeSetParams(hcGraphNode_t node, const hcMemsetParams *pNodeParams)` | Sets a memset node's parameters. | 是 |
| `hcGraphNodeFindInClone` | `hcError_t hcGraphNodeFindInClone(hcGraphNode_t *pNode, hcGraphNode_t originalNode, hcGraph_t clonedGraph)` | Finds a cloned version of a node. | 是 |
| `hcGraphNodeGetDependencies` | `hcError_t hcGraphNodeGetDependencies(hcGraphNode_t node, hcGraphNode_t *pDependencies, size_t *pNumDependencies)` | Returns a node's dependencies. | 是 |
| `hcGraphNodeGetDependencies_v2` | `hcError_t hcGraphNodeGetDependencies_v2(hcGraphNode_t node, hcGraphNode_t *pDependencies, hcGraphEdgeData *edgeData, size_t *pNumDependencies)` | Returns a node's dependencies. | 是 |
| `hcGraphNodeGetDependentNodes` | `hcError_t hcGraphNodeGetDependentNodes(hcGraphNode_t node, hcGraphNode_t *pDependentNodes, size_t *pNumDependentNodes)` | Returns a node's dependent nodes. | 是 |
| `hcGraphNodeGetDependentNodes_v2` | `hcError_t hcGraphNodeGetDependentNodes_v2(hcGraphNode_t node, hcGraphNode_t *pDependentNodes, hcGraphEdgeData *edgeData, size_t *pNumDependentNodes)` | Returns a node's dependent nodes. | 是 |
| `hcGraphNodeGetEnabled` | `hcError_t hcGraphNodeGetEnabled(hcGraphExec_t hGraphExec, hcGraphNode_t hNode, unsigned int *isEnabled)` | Query whether a node in the given executable graph is enabled. | 是 |
| `hcGraphNodeGetType` | `hcError_t hcGraphNodeGetType(hcGraphNode_t node, hcGraphNodeType *pType)` | Returns a node's type. | 是 |
| `hcGraphNodeSetEnabled` | `hcError_t hcGraphNodeSetEnabled(hcGraphExec_t hGraphExec, hcGraphNode_t hNode, unsigned int isEnabled)` | Enables or disables the specified node in the given executable graph. | 是 |
| `hcGraphReleaseUserObject` | `hcError_t hcGraphReleaseUserObject(hcGraph_t graph, hcUserObject_t object, unsigned int count __dparm(1))` | Release user object from graphs. | 是 |
| `hcGraphRemoveDependencies` | `hcError_t hcGraphRemoveDependencies(hcGraph_t graph, const hcGraphNode_t *from, const hcGraphNode_t *to, size_t numDependencies)` | Removes dependency edges from a graph. | 是 |
| `hcGraphRemoveDependencies_v2` | `hcError_t hcGraphRemoveDependencies_v2(hcGraph_t graph, const hcGraphNode_t *from, const hcGraphNode_t *to, const hcGraphEdgeData *edgeData, size_t numDependencies)` | Removes dependency edges from a graph. | 是 |
| `hcGraphRetainUserObject` | `hcError_t hcGraphRetainUserObject(hcGraph_t graph, hcUserObject_t object, unsigned int count __dparm(1), unsigned int flags __dparm(0))` | Retain user object for graphs. | 是 |
| `hcGraphUpload` | `hcError_t hcGraphUpload(hcGraphExec_t graphExec, hcStream_t stream)` | uploads an executable graph in a stream | 是 |
| `hcUserObjectCreate` | `hcError_t hcUserObjectCreate(hcUserObject_t *object_out, void *ptr, hcHostFn_t destroy, unsigned int initialRefcount, unsigned int flags)` | Create an instance of userObject to manage lifetime of a resource. | 是 |
| `hcUserObjectRelease` | `hcError_t hcUserObjectRelease(hcUserObject_t object, unsigned int count __dparm(1))` | Release number of references to resource. | 是 |
| `hcUserObjectRetain` | `hcError_t hcUserObjectRetain(hcUserObject_t object, unsigned int count __dparm(1))` | Retain number of references to resource. | 是 |

## 流扩展（hcStream*）（7）

| 函数 | 签名 | 说明 | 导出 |
|---|---|---|:---:|
| `hcStreamBeginCaptureToGraph` | `hcError_t hcStreamBeginCaptureToGraph(hcStream_t stream, hcGraph_t graph, const hcGraphNode_t *dependencies, const hcGraphEdgeData *dependencyData, size_t numDependencies, hcStreamCaptureMode mode)` | Begins graph capture on a stream to an existing graph. | 是 |
| `hcStreamCheckQueueAddtionalInfo` | `hcError_t hcStreamCheckQueueAddtionalInfo(hcStream_t stream, uint64_t *info)` | Get hardware queue info related to a stream. | 是 |
| `hcStreamCheckReuseQueue` | `hcError_t hcStreamCheckReuseQueue(const hcStream_t *streams, size_t numStreams, bool *isReuse)` | Check whether there are streams sharing the same hardware queue. | 是 |
| `hcStreamGetDevResource` | `hcError_t hcStreamGetDevResource(hcStream_t hStream, hcDevResource *resource, hcDevResourceType type)` |  | 是 |
| `hcStreamGetDevice` | `hcError_t hcStreamGetDevice(hcStream_t hStream, hcDevice_t *device)` | Query the device ID of a stream | 是 |
| `hcStreamGetGreenCtx` | `hcError_t hcStreamGetGreenCtx(hcStream_t hStream, hcCtx_t *phCtx)` |  | 是 |
| `hcStreamGetId` | `hcError_t hcStreamGetId(hcStream_t hStream, unsigned long long *streamId)` | Query the Id of a stream. | 是 |

## 执行控制、模块加载与 JIT 扩展（hcLaunch* / hcExt* / hcModule* / hcFunc* / hcLibrary*）（22）

| 函数 | 签名 | 说明 | 导出 |
|---|---|---|:---:|
| `hcExtBatchCopyFlagAndWait` | `hcError_t hcExtBatchCopyFlagAndWait(hcCopyFlag_t *copyBatch, size_t cpBatchSize, hcWait_t *waitBatch, size_t waitBatchSize, hcStream_t stream)` |  | 是 |
| `hcExtBatchCopyFlagAndWaitV2` | `hcError_t hcExtBatchCopyFlagAndWaitV2(hcCopyFlag_t *copyBatch, size_t cpBatchSize, hcWait_t *waitBatch, size_t waitBatchSize, hcStream_t stream)` |  | 是 |
| `hcExtGetLinkTypeAndHopCount` | `hcError_t hcExtGetLinkTypeAndHopCount(int device1, int device2, uint32_t *linktype, uint32_t *hopcount)` | @} | 是 |
| `hcExtGetLinkTypeAndSpeedWidth` | `hcError_t hcExtGetLinkTypeAndSpeedWidth(int device1, int device2, uint32_t *linktype, uint32_t *speed, uint32_t *width)` |  | 是 |
| `hcExtLaunchKernelGGL` | `hcError_t hcExtLaunchKernelGGL(void *kernel, dim3 numBlocks, dim3 dimBlocks, void **args, uint32_t sharedMemBytes, hcStream_t stream, hcEvent_t startEvent, hcEvent_t stopEvent, uint32_t flags)` |  | 是 |
| `hcExtModuleLaunchKernel` | `hcError_t hcExtModuleLaunchKernel(hcFunction_t f, uint32_t globalWorkSizeX, uint32_t globalWorkSizeY, uint32_t globalWorkSizeZ, uint32_t localWorkSizeX, uint32_t localWorkSizeY, uint32_t localWorkSizeZ, size_t sharedMemBytes, hcStream_t hStream, void **kernelParams, void **extra, hcEvent_t startEvent __dparm(nullptr), hcEvent_t stopEvent __dparm(nullptr), uint32_t flags __dparm(0))` |  | **否** |
| `hcFuncGetName` | `hcError_t hcFuncGetName(const char **name, const void *func)` | Returns the function name for a device entry function pointer. | 是 |
| `hcFuncGetParamInfo` | `hcError_t hcFuncGetParamInfo(const void *func, size_t paramIndex, size_t *paramOffset, size_t *paramSize)` | Returns the offset and size of a kernel parameter in the device-side parameter layout. | 是 |
| `hcFuncIsLoaded` | `hcError_t hcFuncIsLoaded(hcFunctionLoadingState *state, hcFunction_t function)` | Returns if the function is loaded Returns in \p state the loading state of \p function. | 是 |
| `hcFuncLoad` | `hcError_t hcFuncLoad(hcFunction_t function)` | Loads a function Finalizes function loading for \p function. Calling this API with a fully loaded function h… | 是 |
| `hcFuncSetCacheConfig` | `hcError_t hcFuncSetCacheConfig(const void *func, enum hcFuncCache_t cacheConfig)` | Set cache config for a specific function | 是 |
| `hcFuncSetSharedMemConfig` | `hcError_t hcFuncSetSharedMemConfig(const void *func, enum hcSharedMemConfig config)` | Set shared memory config for a specific function | 是 |
| `hcHccModuleLaunchKernel` | `hcError_t hcHccModuleLaunchKernel(hcFunction_t f, uint32_t globalWorkSizeX, uint32_t globalWorkSizeY, uint32_t globalWorkSizeZ, uint32_t localWorkSizeX, uint32_t localWorkSizeY, uint32_t localWorkSizeZ, size_t sharedMemBytes, hcStream_t hStream, void **kernelParams, void **extra, hcEvent_t startEvent __dparm(nullptr), hcEvent_t stopEvent __dparm(nullptr))` |  | **否** |
| `hcLaunchBatchKernels` | `hcError_t hcLaunchBatchKernels(const hcLaunchParams* launchParamsList, unsigned int numKernels)` | Launches multiple kernels on a stream where these kernels can be executed concurrently on GPU stream must be… | 是 |
| `hcLaunchKernelExC` | `hcError_t hcLaunchKernelExC(const hcLaunchConfig_t *config, const void *func, void **args)` | \brief Launches a HPCC function with launch-time configuration Note that the functionally equivalent variadi… | 是 |
| `hcLibraryGetKernel` | `hcError_t hcLibraryGetKernel(hcKernel_t *pKernel, hcLibrary_t library, const char *name)` | Returns a kernel handle | 是 |
| `hcLibraryLoadData` | `hcError_t hcLibraryLoadData(hcLibrary_t *library, const void *image, hcJitOption *jitOptions, void **jitOptionsValues, unsigned int numJitOptions, hcLibraryOption *libraryOptions, void **libraryOptionValues, unsigned int numLibraryOptions)` | Load a library with specified code and options. | 是 |
| `hcLibraryUnload` | `hcError_t hcLibraryUnload(hcLibrary_t library)` | Unloads a library | 是 |
| `hcModuleGetFunctionCount` | `hcError_t hcModuleGetFunctionCount(unsigned int *count, hcModule_t mod)` | Returns the number of functions within a module Returns in \p count the number of functions in \p mod. | 是 |
| `hcModuleGetLoadingMode` | `hcError_t hcModuleGetLoadingMode(hcModuleLoadingMode *mode)` | Query lazy loading mode, Module loading mode is controlled by HPCC_MODULE_LOADING env variable | 是 |
| `hcModuleLaunchBatchKernels` | `hcError_t hcModuleLaunchBatchKernels(const hcModuleLaunchKernelParams *launchParamsList, unsigned int numKernels)` | Launches multiple kernels on a stream where these kernels can be executed concurrently on GPU stream must be… | 是 |
| `hcModuleLaunchKernelEx` | `hcError_t hcModuleLaunchKernelEx(const hcLaunchConfigExtension *config, hcFunction_t f, void **kernelParams, void **extra)` | launches kernel f with launch parameters and shared memory on stream with arguments passed to kernelparams o… | 是 |

## 设备属性与运行时扩展查询（hcDevice* / hcExtDevice* / 子设备 / 版本）（32）

| 函数 | 签名 | 说明 | 导出 |
|---|---|---|:---:|
| `hcDeviceCanAccessPciePeer` | `hcError_t hcDeviceCanAccessPciePeer(int *canAccessPeer, int deviceId, int peerDeviceId)` | Queries if a device may directly access a peer device's memory by pcie. | 是 |
| `hcDeviceCanAccessPeer` | `hcError_t hcDeviceCanAccessPeer(int *canAccessPeer, int deviceId, int peerDeviceId)` | Queries if a device may directly access a peer device's memory. | 是 |
| `hcDeviceComputeCapability` | `hcError_t hcDeviceComputeCapability(int *major, int *minor, hcDevice_t device)` | Returns the compute capability of the device | 是 |
| `hcDeviceComputeCapability_V2` | `hcError_t hcDeviceComputeCapability_V2(int *major, unsigned char *minor, hcDevice_t device)` | Returns the compute capability of the device | 是 |
| `hcDeviceConfigAsync` | `hcError_t hcDeviceConfigAsync(enum hcDeviceConfig_t config, void* value, hcStream_t stream)` |  | 是 |
| `hcDeviceDisablePeerAccess` | `hcError_t hcDeviceDisablePeerAccess(int peerDeviceId)` | Disables direct access to memory allocations on a peer device. | 是 |
| `hcDeviceEnablePeerAccess` | `hcError_t hcDeviceEnablePeerAccess(int peerDeviceId, unsigned int flags)` | Enables direct access to memory allocations on a peer device. Memory which already allocated on peer device… | 是 |
| `hcDeviceFlushGPUDirectRDMAWrites` | `hcError_t hcDeviceFlushGPUDirectRDMAWrites(enum hcFlushGPUDirectRDMAWritesTarget target, enum hcFlushGPUDirectRDMAWritesScope scope)` | Blocks until remote writes are visible to the specified scope. | 是 |
| `hcDeviceGetByPCIBusId` | `hcError_t hcDeviceGetByPCIBusId(int *device, const char *pciBusId)` | Returns a handle to a compute device. | 是 |
| `hcDeviceGetCacheConfig` | `hcError_t hcDeviceGetCacheConfig(enum hcFuncCache_t *cacheConfig)` | Returns the preferred cache configuration for the current device. | 是 |
| `hcDeviceGetDevResource` | `hcError_t hcDeviceGetDevResource(hcDevice_t dev, hcDevResource *resource, hcDevResourceType type)` |  | 是 |
| `hcDeviceGetExecutionCtx` | `hcError_t hcDeviceGetExecutionCtx(hcExecutionContext_t *ctx, int device)` |  | 是 |
| `hcDeviceGetFabricInfo` | `hcError_t hcDeviceGetFabricInfo(hcFabricInfo *info)` | Query multi node fabric info. | 是 |
| `hcDeviceGetGraphMemAttribute` | `hcError_t hcDeviceGetGraphMemAttribute(int device, hcGraphMemAttributeType attr, void *value)` | Get the mem attribute for graphs. | 是 |
| `hcDeviceGetMarSLinkPortInfo` | `hcError_t hcDeviceGetMarSLinkPortInfo(hcMarsLinkPortInfo *info, int deviceId)` | Query connected marslink port info. | 是 |
| `hcDeviceGetTexture1DLinearMaxWidth` | `hcError_t hcDeviceGetTexture1DLinearMaxWidth(size_t *maxWidthInElements, const hcChannelFormatDesc *fmtDesc, int device)` | Returns the maximum number of elements allocatable in a 1D linear texture for a given element size. | 是 |
| `hcDeviceGraphMemTrim` | `hcError_t hcDeviceGraphMemTrim(int device)` | Free unused memory on specific device used for graph back to OS. | 是 |
| `hcDevicePrimaryCtxGetState` | `hcError_t hcDevicePrimaryCtxGetState(hcDevice_t dev, unsigned int *flags, int *active)` | Get the state of the primary context. | 是 |
| `hcDevicePrimaryCtxReset` | `hcError_t hcDevicePrimaryCtxReset(hcDevice_t dev)` | Resets the primary context on the GPU. | 是 |
| `hcDevicePrimaryCtxRetain` | `hcError_t hcDevicePrimaryCtxRetain(hcCtx_t *pctx, hcDevice_t dev)` | Retain the primary context on the GPU. | 是 |
| `hcDevicePrimaryCtxSetFlags` | `hcError_t hcDevicePrimaryCtxSetFlags(hcDevice_t dev, unsigned int flags)` | Set flags for the primary context. | 是 |
| `hcDeviceSetGraphMemAttribute` | `hcError_t hcDeviceSetGraphMemAttribute(int device, hcGraphMemAttributeType attr, void *value)` | Set the mem attribute for graphs. | 是 |
| `hcExtDeviceCanAccessPeerWithMultiHops` | `hcError_t hcExtDeviceCanAccessPeerWithMultiHops(int *canAccessPeer, int deviceId, int peerDeviceId)` | Queries if a device may directly access a peer device's memory without force PCIe. | 是 |
| `hcExtDeviceGetAttribute` | `hcError_t hcExtDeviceGetAttribute(int *value, enum hcExtDeviceAttribute_t attr, int deviceId)` | Query for a device extended attribute. | 是 |
| `hcGetDriverEntryPoint` | `hcError_t hcGetDriverEntryPoint(const char *symbol, void **funcPtr, unsigned long long flags)` | \brief Returns the requested driver API function pointer Returns in \p **funcPtr the address of the HPCC dri… | 是 |
| `hcGetProcAddress` | `hcError_t hcGetProcAddress(const char *symbol, void **pfn, int hcVersion, uint64_t flags)` | \brief Returns the requested driver API function pointer Returns in \p **pfn the address of the HPCC driver… | 是 |
| `hcGetProcAddress_v2` | `hcError_t hcGetProcAddress_v2(const char *symbol, void **pfn, int hcVersion, uint64_t flags, enum hcDriverEntryPointQueryResult *symbolStatus)` | Returns the requested driver API function pointer Returns in \p **pfn the address of the HPCC driver functio… | 是 |
| `hcGetProfilingDeviceId` | `int hcGetProfilingDeviceId()` | Get the device ID that is being profiled. | 是 |
| `hcGetSubDevice` | `hcError_t hcGetSubDevice(int *deviceId, int *subDeviceId)` |  | 是 |
| `hcGetSubDeviceCount` | `hcError_t hcGetSubDeviceCount(int deviceId, int *count)` |  | 是 |
| `hcRuntimeGetFullVersion` | `hcError_t hcRuntimeGetFullVersion(int *version, int *branch, int *build)` | Returns the HC runtime full version | 是 |
| `hcSetSubDevice` | `hcError_t hcSetSubDevice(int deviceId, int subDeviceId)` |  | 是 |

## 内存管理、VMM 与 IPC 扩展（hcMem* / hcIpc* / hcPointer* / hcMulticast*）（48）

| 函数 | 签名 | 说明 | 导出 |
|---|---|---|:---:|
| `hcDisableMemoryAware` | `hcError_t hcDisableMemoryAware(void)` |  | 是 |
| `hcEnableMemoryAware` | `hcError_t hcEnableMemoryAware(hcMemoryAware_t callback)` |  | 是 |
| `hcExtMallocHostWithFlags` | `hcError_t hcExtMallocHostWithFlags(void **ptr, size_t size, unsigned int flags)` | Allocate device accessible page locked host memory | 是 |
| `hcExtMemExportToShareableHandle` | `hcError_t hcExtMemExportToShareableHandle(hcExtVmmSharableHandle_t *shareableHandle, hcMemGenericAllocationHandle handle, enum hcMemAllocationHandleType handleType, unsigned long long flags)` |  | 是 |
| `hcExtMemImportFromShareableHandle` | `hcError_t hcExtMemImportFromShareableHandle(hcMemGenericAllocationHandle *handle, hcExtVmmSharableHandle_t shareableHandle, enum hcMemAllocationHandleType shHandleType)` |  | 是 |
| `hcExtPointerGetAttributes` | `hcError_t hcExtPointerGetAttributes(hcExtPointerAttribute_t *attributes, hcDeviceptr_t ptr)` |  | 是 |
| `hcIpcCloseMemHandle` | `hcError_t hcIpcCloseMemHandle(void *devPtr)` | Attempts to close memory mapped with hcIpcOpenMemHandle Decrements the reference count of the memory returnd… | 是 |
| `hcIpcCloseMemHandleNonMemAware` | `hcError_t hcIpcCloseMemHandleNonMemAware(void *devPtr)` |  | 是 |
| `hcIpcGetEventHandle` | `hcError_t hcIpcGetEventHandle(hcIpcEventHandle_t *ipc_hdl, hcEvent_t event)` | Disable direct access to memory allocations in a peer context | 是 |
| `hcIpcGetMemHandle` | `hcError_t hcIpcGetMemHandle(hcIpcMemHandle_t *handle, void *devPtr)` | Gets an interprocess memory handle for an existing device memory allocation | 是 |
| `hcIpcGetMemHandleCross` | `hcError_t hcIpcGetMemHandleCross(hcIpcMemHandle_t *handle, void *devPtr)` |  | 是 |
| `hcIpcGetMemHandleCross_v2` | `hcError_t hcIpcGetMemHandleCross_v2(hcIpcCrossMemHandle_t *handle, void *devPtr)` |  | 是 |
| `hcIpcOpenEventHandle` | `hcError_t hcIpcOpenEventHandle(hcEvent_t *event, hcIpcEventHandle_t ipc_hdl)` |  | 是 |
| `hcIpcOpenMemHandle` | `hcError_t hcIpcOpenMemHandle(void **devPtr, hcIpcMemHandle_t handle, unsigned int flags)` | Opens an interprocess memory handle exported from another process and returns a device pointer usable in the… | 是 |
| `hcIpcOpenMemHandleCross` | `hcError_t hcIpcOpenMemHandleCross(void **devPtr, hcIpcMemHandle_t handle, unsigned int flags)` |  | 是 |
| `hcIpcOpenMemHandleCross_v2` | `hcError_t hcIpcOpenMemHandleCross_v2(void **devPtr, hcIpcCrossMemHandle_t *handle, unsigned int flags)` |  | 是 |
| `hcMemAdvise` | `hcError_t hcMemAdvise(const void *dev_ptr, size_t count, hcMemoryAdvise_t advice, int device)` | Advise about the usage of a given memory range to HPCC. | 是 |
| `hcMemAdvise_v2` | `hcError_t hcMemAdvise_v2(const void *dev_ptr, size_t count, hcMemoryAdvise_t advice, struct hcMemLocation location)` | Advise about the usage of a given memory range to HPCC. | 是 |
| `hcMemGetAddressRange` | `hcError_t hcMemGetAddressRange(hcDeviceptr_t *base, size_t *size, hcDeviceptr_t ptr)` | Get information on memory allocations. | 是 |
| `hcMemGetHandleForAddressRange` | `hcError_t hcMemGetHandleForAddressRange(void* handle, void* dptr, size_t size, int handleType, unsigned long long flags)` |  | 是 |
| `hcMemGetHandleForAddressRangeExt` | `hcError_t hcMemGetHandleForAddressRangeExt(void* handle, void* dptr, size_t size, int handleType, unsigned long long flags, uint64_t *offsetPtr)` |  | 是 |
| `hcMemGetInfo` | `hcError_t hcMemGetInfo(size_t *free, size_t *total)` | Gets free and total device memory. | 是 |
| `hcMemMapIova` | `hcError_t hcMemMapIova(void **mappedPtr, hcDeviceptr_t ptr, size_t size, size_t offset, unsigned long long flags)` | Map an allocation to get a IO virtual address that used for IO communication | 是 |
| `hcMemOpenHandleForAddressRange` | `hcError_t hcMemOpenHandleForAddressRange(int fd, void **devPtr, size_t* metadata_size, void** metadata)` |  | 是 |
| `hcMemPrefetchAsync` | `hcError_t hcMemPrefetchAsync(const void *dev_ptr, size_t count, int device, hcStream_t stream __dparm(0))` | Prefetches memory to the specified destination device using HPCC. | 是 |
| `hcMemPtrGetInfo` | `hcError_t hcMemPtrGetInfo(void *ptr, size_t *size)` | Get the memory size of device pointer of the *ptr hcMalloc | 是 |
| `hcMemRangeGetAttribute` | `hcError_t hcMemRangeGetAttribute(void *data, size_t data_size, hcMemRangeAttribute_t attribute, const void *dev_ptr, size_t count)` | Query an attribute of a given memory range in HPCC. | 是 |
| `hcMemRangeGetAttributes` | `hcError_t hcMemRangeGetAttributes(void **data, size_t *data_sizes, hcMemRangeAttribute_t *attributes, size_t num_attributes, const void *dev_ptr, size_t count)` | Query attributes of a given memory range in HPCC. | 是 |
| `hcMemRemap` | `hcError_t hcMemRemap(void **hostPtr, hcDeviceptr_t ptr, size_t size, size_t offset, unsigned long long flags)` | Remaps an allocation to get a host virtual address that host can access directly | 是 |
| `hcMemUnmapHandleForAddressRange` | `hcError_t hcMemUnmapHandleForAddressRange(void *devPtr)` |  | 是 |
| `hcMemUnmapIova` | `hcError_t hcMemUnmapIova(void *ptr, size_t size)` | Unmaps device memory address iova | 是 |
| `hcMemUnmapNonMemAware` | `hcError_t hcMemUnmapNonMemAware(hcDeviceptr_t ptr, size_t size)` |  | 是 |
| `hcMemUnremap` | `hcError_t hcMemUnremap(void *hostPtr, size_t size)` | Unremaps host ptr to make it can not be access from host | 是 |
| `hcMemcpy2DToArray` | `hcError_t hcMemcpy2DToArray(hcArray *dst, size_t wOffset, size_t hOffset, const void *src, size_t spitch, size_t width, size_t height, hcMemcpyKind kind)` |  | 是 |
| `hcMemcpyParam3D` | `hcError_t hcMemcpyParam3D(const hc_Memcpy3D *pCopy)` | Copies memory for 3D arrays. | 是 |
| `hcMemcpyParam3DAsync` | `hcError_t hcMemcpyParam3DAsync(const hc_Memcpy3D *pCopy, hcStream_t hStream)` | Copies memory for 3D arrays. | 是 |
| `hcMemcpyParam3DPeer` | `hcError_t hcMemcpyParam3DPeer(const hc_Memcpy3D_Peer *pCopy)` | Copies memory between contexts. | 是 |
| `hcMemcpyParam3DPeerAsync` | `hcError_t hcMemcpyParam3DPeerAsync(const hc_Memcpy3D_Peer *pCopy, hcStream_t hStream)` | Copies memory between contexts asynchronously.. | 是 |
| `hcMemcpyToArray` | `hcError_t hcMemcpyToArray(hcArray *dst, size_t wOffset, size_t hOffset, const void *src, size_t count, hcMemcpyKind kind)` |  | 是 |
| `hcMulticastAddDevice` | `hcError_t hcMulticastAddDevice(hcMemGenericAllocationHandle hcHandle, hcDevice_t dev)` | \brief Associate a device to a multicast object. Associates a device to a multicast object. The added device… | 是 |
| `hcMulticastBindAddr` | `hcError_t hcMulticastBindAddr(hcMemGenericAllocationHandle hcHandle, size_t hcOffset, hcDeviceptr_t memptr, size_t size, unsigned long long flags)` | \brief Bind a memory allocation represented by a virtual address to a multicast object. Binds a memory alloc… | 是 |
| `hcMulticastBindMem` | `hcError_t hcMulticastBindMem(hcMemGenericAllocationHandle hcHandle, size_t hcOffset, hcMemGenericAllocationHandle memHandle, size_t memOffset, size_t size, unsigned long long flags)` | \brief Bind a memory allocation represented by a handle to a multicast object. Binds a memory allocation spe… | 是 |
| `hcMulticastCreate` | `hcError_t hcMulticastCreate(hcMemGenericAllocationHandle *hcHandle, const hcMulticastObjectProp *prop)` | \brief Create a generic allocation handle representing a multicast object described by the given properties.… | 是 |
| `hcMulticastGetGranularity` | `hcError_t hcMulticastGetGranularity(size_t *granularity, const hcMulticastObjectProp *prop, hcMulticastGranularity_flags option)` | \brief Calculates either the minimal or recommended granularity for multicast object Calculates either the m… | 是 |
| `hcMulticastUnbind` | `hcError_t hcMulticastUnbind(hcMemGenericAllocationHandle hcHandle, hcDevice_t dev, size_t hcOffset, size_t size)` | \brief Unbind any memory allocations bound to a multicast object at a given offset and upto a given size. Un… | 是 |
| `hcPointerGetAttribute` | `hcError_t hcPointerGetAttribute(void *data, hcPointerAttributeType_t attribute_type, hcDeviceptr_t ptr)` | Return information about the specified pointer. | 是 |
| `hcPointerGetAttributes` | `hcError_t hcPointerGetAttributes(hcPointerAttribute_t *attributes, const void *ptr)` | Return attributes for the specified pointer | 是 |
| `hcPointerSetAttribute` | `hcError_t hcPointerSetAttribute(void *data, hcPointerAttributeType_t attribute, hcDeviceptr_t ptr)` | Set attributes on a previously allocated memory region. | 是 |

## 性能剖析 API（hcProfiler*）（12）

| 函数 | 签名 | 说明 | 导出 |
|---|---|---|:---:|
| `hcProfilerConditionSet` | `hcError_t hcProfilerConditionSet(hcProfilerConditon *condition)` | set config info for perf counter | 是 |
| `hcProfilerConfig` | `hcError_t hcProfilerConfig(hcProfilerConfigProp prop)` | Configure profiling. | 是 |
| `hcProfilerConfigFile` | `hcError_t hcProfilerConfigFile(hcProfilerConfigFileProp prop)` | Configure profiling. | 是 |
| `hcProfilerDisable` | `hcError_t hcProfilerDisable(hcProfilerControlProp prop)` | Disable profiling. | 是 |
| `hcProfilerEnable` | `hcError_t hcProfilerEnable(hcProfilerControlProp prop)` | Enable profiling. | 是 |
| `hcProfilerGet` | `hcError_t hcProfilerGet(hcProfilerGetProp prop)` | Get profiling. | 是 |
| `hcProfilerInitialize` | `hcError_t hcProfilerInitialize(const char *configFile, const char *outputFile, hcOutputMode_t outputMode)` | Initialize profiling. | 是 |
| `hcProfilerReset` | `hcError_t hcProfilerReset(hcProfilerControlProp prop)` | Reset profiling. | 是 |
| `hcProfilerSetEventMode` | `hcError_t hcProfilerSetEventMode(hcProfilerEventModeProp prop)` |  | 是 |
| `hcProfilerSetReplayMode` | `hcError_t hcProfilerSetReplayMode(hcProfilerReplayModeProp prop)` |  | 是 |
| `hcProfilerStart` | `hcError_t hcProfilerStart(void)` | Enable profiling. | 是 |
| `hcProfilerStop` | `hcError_t hcProfilerStop(void)` | Disable profiling. | 是 |

## 加密与安全（OSCCA/SM2/SM4 扩展）（5）

| 函数 | 签名 | 说明 | 导出 |
|---|---|---|:---:|
| `hcDecryptECB` | `unsigned char * hcDecryptECB(const unsigned char in[], unsigned int inLen, const unsigned char key[])` | AES ecb decrypt function | **否** |
| `hcEncryptECB` | `unsigned char * hcEncryptECB(const unsigned char in[], unsigned int inLen, const unsigned char key[])` | AES ecb encrypt function | **否** |
| `hcGetSm2PublicKey` | `hcError_t hcGetSm2PublicKey(int device, uint8_t *publicKey, int *keySize)` |  | 是 |
| `hcMemcpySm4Decrypt` | `hcError_t hcMemcpySm4Decrypt(int device, void *dst, const void *src, size_t count, mcSm4Mode mode, uint8_t *iv)` |  | 是 |
| `hcSetSm4EncryptKey` | `hcError_t hcSetSm4EncryptKey(int device, mcSm4Mode mode, uint8_t *encryptKey, int keySize)` |  | 是 |

## 纹理 / 表面 / 图像 / 数组对象（CUDA 兼容层）（17）

| 函数 | 签名 | 说明 | 导出 |
|---|---|---|:---:|
| `hcBindTexture` | `hcError_t hcBindTexture(size_t *offset, const textureReference *texref, const void *devPtr, const hcChannelFormatDesc *desc, size_t size __dparm(UINT_MAX))` |  | 是 |
| `hcBindTexture2D` | `hcError_t hcBindTexture2D(size_t *offset, const textureReference *texref, const void *devPtr, const hcChannelFormatDesc *desc, size_t width, size_t height, size_t pitch)` |  | 是 |
| `hcBindTextureToArray` | `hcError_t hcBindTextureToArray(const textureReference *texref, hcArray_const_t array, const hcChannelFormatDesc *desc)` |  | 是 |
| `hcCreateSurfaceObject` | `hcError_t hcCreateSurfaceObject(hcSurfaceObject_t *pSurfObject, const struct hcResourceDesc *pResDesc)` |  | 是 |
| `hcCreateTextureObject` | `hcError_t hcCreateTextureObject(hcTextureObject_t *pTexObject, const struct hcResourceDesc *pResDesc, const hcTextureDesc *pTexDesc, const struct hcResourceViewDesc *pResViewDesc)` | Create texture object. | 是 |
| `hcDestroySurfaceObject` | `hcError_t hcDestroySurfaceObject(hcSurfaceObject_t surfObject)` |  | 是 |
| `hcDestroyTextureObject` | `hcError_t hcDestroyTextureObject(hcTextureObject_t texObject)` | Destroy texture object. | 是 |
| `hcFreeArray` | `hcError_t hcFreeArray(hcArray *array)` |  | 是 |
| `hcGetChannelDesc` | `hcError_t hcGetChannelDesc(hcChannelFormatDesc *desc, hcArray_const_t array)` |  | 是 |
| `hcGetTextureObjectResourceDesc` | `hcError_t hcGetTextureObjectResourceDesc(struct hcResourceDesc *pResDesc, hcTextureObject_t texObject)` |  | 是 |
| `hcGetTextureObjectResourceViewDesc` | `hcError_t hcGetTextureObjectResourceViewDesc(struct hcResourceViewDesc *pResViewDesc, hcTextureObject_t texObject)` |  | 是 |
| `hcGetTextureObjectTextureDesc` | `hcError_t hcGetTextureObjectTextureDesc(struct hcTextureDesc *pTexDesc, hcTextureObject_t texObject)` |  | 是 |
| `hcImageCreate` | `hcError_t hcImageCreate(hcImage_t *image, hc_channel_order channelOrder, hc_channel_type channelType, hc_mem_object_type imageType, size_t imageWidth, size_t imageHeight, size_t imageDepth, size_t imageArraySize, size_t imageRowPitch, size_t imageSlicePitch, uint32_t numMipLevels, void *buffer)` |  | 是 |
| `hcImageDestroy` | `hcError_t hcImageDestroy(hcImage_t image)` |  | 是 |
| `hcMalloc3DArray` | `hcError_t hcMalloc3DArray(hcArray_t *array, const hcChannelFormatDesc *desc, struct hcExtent extent, unsigned int flags)` | @} End Virtual_Memory | 是 |
| `hcMallocArray` | `hcError_t hcMallocArray(hcArray **array, const hcChannelFormatDesc *desc, size_t width, size_t height, unsigned int flags __dparm(hcArrayDefault))` |  | 是 |
| `hcUnbindTexture` | `hcError_t hcUnbindTexture(const textureReference *texref)` |  | 是 |

## 其他（15）

| 函数 | 签名 | 说明 | 导出 |
|---|---|---|:---:|
| `hcDevApResourceSplit` | `hcError_t hcDevApResourceSplit(hcDevResource *result, unsigned int nbGroups, const hcDevResource *input, hcDevResource *remainder, unsigned int flags, hcDevApResourceGroupParams *groupParams)` |  | 是 |
| `hcDevApResourceSplitByCount` | `hcError_t hcDevApResourceSplitByCount(hcDevResource *result, unsigned int *nbGroups, const hcDevResource *input, hcDevResource *remaining, unsigned int flags, unsigned int minCount)` |  | 是 |
| `hcDevResourceGenerateDesc` | `hcError_t hcDevResourceGenerateDesc(hcDevResourceDesc_t *phDesc, hcDevResource *resources, unsigned int nbResources)` |  | 是 |
| `hcExecutionCtxDestroy` | `hcError_t hcExecutionCtxDestroy(hcExecutionContext_t ctx)` |  | 是 |
| `hcExecutionCtxGetDevResource` | `hcError_t hcExecutionCtxGetDevResource(hcExecutionContext_t ctx, hcDevResource *resource, hcDevResourceType type)` |  | 是 |
| `hcExecutionCtxGetDevice` | `hcError_t hcExecutionCtxGetDevice(int *device, hcExecutionContext_t ctx)` |  | 是 |
| `hcExecutionCtxGetId` | `hcError_t hcExecutionCtxGetId(hcExecutionContext_t ctx, unsigned long long *ctxId)` |  | 是 |
| `hcExecutionCtxRecordEvent` | `hcError_t hcExecutionCtxRecordEvent(hcExecutionContext_t ctx, hcEvent_t event)` |  | 是 |
| `hcExecutionCtxStreamCreate` | `hcError_t hcExecutionCtxStreamCreate(hcStream_t *phStream, hcExecutionContext_t ctx, unsigned int flags, int priority)` |  | 是 |
| `hcExecutionCtxSynchronize` | `hcError_t hcExecutionCtxSynchronize(hcExecutionContext_t ctx)` |  | 是 |
| `hcExecutionCtxWaitEvent` | `hcError_t hcExecutionCtxWaitEvent(hcExecutionContext_t ctx, hcEvent_t event)` |  | 是 |
| `hcMallocManaged` | `hcError_t hcMallocManaged(void **dev_ptr, size_t size, unsigned int flags __dparm(hcMemAttachGlobal))` | Allocates memory that will be automatically managed by the Unified Memory system | 是 |
| `hcOccupancyMaxActiveBlocksPerMultiprocessor` | `hcError_t hcOccupancyMaxActiveBlocksPerMultiprocessor(int *numBlocks, const void *f, int blockSize, size_t dynamicSMemSize)` | Returns in *numBlocks the maximum number of active blocks per streaming multiprocessor for the device functi… | 是 |
| `hcRegisterAllProfilerGet` | `hcError_t hcRegisterAllProfilerGet(void *func)` | Register AllProfilerGet function. | 是 |
| `hcRegisterProfilerSet` | `hcError_t hcRegisterProfilerSet(void *func)` | Register the top-level profiler set function. | 是 |

## 未导出函数汇总（5 个）

| 函数 | 是否在 CN_V02 文档 | 真机验证 |
|---|---|---|
| `hcDecryptECB` | 否 | 跨全部 `/opt/hpcc/lib/*.so` 未找到导出符号 |
| `hcDeviceGetLuid` | 是 | 链接报 `undefined reference to hcDeviceGetLuid` |
| `hcEncryptECB` | 否 | 跨全部 `/opt/hpcc/lib/*.so` 未找到导出符号 |
| `hcExtModuleLaunchKernel` | 否 | 跨全部 `/opt/hpcc/lib/*.so` 未找到导出符号 |
| `hcHccModuleLaunchKernel` | 否 | 跨全部 `/opt/hpcc/lib/*.so` 未找到导出符号 |

## 使用建议

- **上下文管理 `hcCtx*`、图 `hcGraph*`、IPC/P2P、流批量内存操作** 等在 3.10.2.6 中均真实存在；需要精确原型时直接查本表或头文件，不要假设“文档没写=不可用”。
- **`hcDeviceGetLuid`**：CN_V02 有文档、头文件有声明，但 `libhcruntime.so` 未导出，真机链接失败；不要使用（`hcGetDeviceProperties` 的 `uuid` 可替代）。
- 标注 `_v0/_v1` 或 `_v2/_v3` 的符号属于 ABI/版本符号，优先使用无后缀主名；主名不存在时才考虑带版本符号（如 `hcMalloc_v1` 是带 flag 的 3 参版本，`hcMalloc` 是 2 参版本）。
- 纹理/表面/图像/数组对象接口属于 CUDA 兼容层，3.10.2.6 头文件保留，但在 Mars 上是否实现/推荐需按具体功能实测。
