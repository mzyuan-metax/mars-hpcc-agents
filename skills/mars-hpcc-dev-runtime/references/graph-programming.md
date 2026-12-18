# 图编程（Graph Programming）

> 源：《运行时 API 编程指南》CN_V08 3.8「图编程接口」；API 详情见 `modules/` 中所有 `hcGraph*` 函数（主要在 03/04/05 等模块页或按 `grep hcGraph` 检索 `api-index.md`）。

## 1. 两种建图方式

| 方式 | 接口 | 适用 |
|---|---|---|
| **显式图编程 API** | 由 `hcGraphCreate` 等显式建图接口构建 `hcGraph_t`（本手册未逐条列出全部节点构造函数，**以头文件 `hc_runtime.h` 的 `hcGraph*` 声明为准**） | 拓扑已知、需精细控制 |
| **流捕获 API** | `hcStreamBeginCapture(stream, mode)` … `hcStreamEndCapture(stream, &graph)` | 复用现有流式代码（含库内部调用）自动捕获 |

- 捕获期间流处于捕获模式：推入流的所有操作**不执行**，被记录进图；`hcStreamIsCapturing` 查询状态，`hcStreamGetCaptureInfo` 查询捕获 id/依赖。
- 必须在同一流上结束捕获；仅当流尚未处于捕获模式时才能开始；`hcStreamLegacy` 可能不允许捕获。
- `mode` 不是 `hcStreamCaptureModeRelaxed` 时，必须由同一线程调用 `hcStreamEndCapture`。
- 流捕获相关：`hcStreamBeginCapture`、`hcStreamEndCapture`、`hcStreamIsCapturing`、`hcStreamGetCaptureInfo`、`hcStreamUpdateCaptureDependencies`、`hcThreadExchangeStreamCaptureMode`。

典型流程：
```c
hcGraph_t graph;
hcStreamBeginCapture(stream, hcStreamCaptureModeGlobal);
do_work(stream);                       // 普通流式代码
hcStreamEndCapture(stream, &graph);
hcGraphExec_t exec;
hcGraphInstantiate(&exec, graph, NULL, NULL, 0);
hcGraphLaunch(exec, stream);
hcStreamSynchronize(stream);
hcGraphExecDestroy(exec);
hcGraphDestroy(graph);
```

## 2. 实例化图的更新

### 2.1 整图更新 `hcGraphExecUpdate(exec, newGraph, &errorNode, &updateResult)`
- 用于"拓扑相同、参数变化"的新 `hcGraph_t`；
- **限制**：
  - 新图拓扑必须与实例化时的原始图相同；
  - 节点增删顺序必须与原图一致（流捕获时要按相同顺序捕获节点；显式建图时按相同顺序添加/删除节点）。
- 工作流：若已有 `hcGraphExec_t` 且更新成功，直接启动更新后的 exec；若失败则 `hcGraphExecDestroy` + 重新 `hcGraphInstantiate`。
- 结果码 `hcGraphExecUpdateSuccess` 等。

### 2.2 单个节点更新
- `hcGraphExecKernelNodeSetParams`
- `hcGraphExecMemcpyNodeSetParams`
- `hcGraphExecMemsetNodeSetParams`
- `hcGraphExecHostNodeSetParams`
- `hcGraphExecChildGraphNodeSetParams`
- `hcGraphExecEventRecordNodeSetEvent`
- `hcGraphExecEventWaitNodeSetEvent`
- `hcGraphExecExternalSemaphoresSignalNodeSetParams`
- `hcGraphExecExternalSemaphoresWaitNodeSetParams`

节点数量少、已有节点句柄时优先单节点更新（省去实例化与新图创建开销）。

### 2.3 启用/禁用节点
- `hcGraphNodeSetEnabled(exec, node, enabled)` / `hcGraphNodeGetEnabled(exec, node, &enabled)`；
- kernel/memset/memcpy 节点可启用禁用；禁用节点等价空节点；不影响参数；不受单节点更新或 `hcGraphExecUpdate` 影响；禁用期间更新的参数在重新启用时生效。

### 2.4 更新限制
- **Kernel 节点**：原本未使用动态并行的函数节点不能更新为使用动态并行的函数节点。
- **hcMemset / hcMemcpy 节点**：
  - 分配/映射的 HTHPCC 设备不可变更；
  - 源/目标内存必须分配自与原始相同的设备；
  - 只支持更改 1D 节点；
  - 不支持更改内存类型（`hcPitchedPtr`、`hcArray_t` 等）或传输类型（`hcMemcpyKind`）。
- **external semaphore 节点**：不支持更改信号量数量。
- **host / event 节点**：无更新限制。

## 3. 调试接口

| API | 用途 |
|---|---|
| `hcGraphGetNodes` | 取出所有节点 |
| `hcGraphGetEdges` | 取出所有依赖边 |
| `hcGraphHostNodeGetParams` / `hcGraphKernelNodeGetParams` | 读取节点参数 |
| `hcGraphDebugDotPrint` | 把未实例化的图导出为 DOT 文本（含拓扑、节点、属性、参数），可配合 Graphviz 可视化 |

## 4. 注意事项（3.8.4）

- **固定性**：图是任务快照；创建后参数/结构不能随意改，须遵循上面的更新限制。
- **实例化开销**：instantiate 可能耗时；图被反复执行时可摊薄。一次性执行收益有限。
- **资源限制下可能反而变慢**：
  - 硬件队列限制：并发 kernel 数超过进程可用硬件队列数时，调度顺序可能与逐个提交不同；
  - AP 资源限制：多个 kernel 并行会争抢活跃线程/寄存器/共享内存，导致频繁 wave 切换、L1/L2 命中率下降，拉长执行时间。
- **结论**：用 `HPCC_GRAPH_LAUNCH_MODE=1` 做实测对比，符合预期才启用任务图提交模式（默认 0 = 标准核函数提交模式）。
- 图启动模式只针对任务提交；内核启动配置另有 `HPCC_LAUNCH_MODE`（0/1/2，控制 Acquire Fence 与 L2/VL1 flush 策略）。

## 5. 常见坑

1. 捕获期间流里的操作**不会执行**——别指望在 begin/end 之间读结果。
2. 用 `hcGraphExecUpdate` 更新却改了拓扑或增删节点顺序 → 失败；检查 `updateResult` 与 `errorNode`。
3. kernel 节点参数里的函数指针变了但动态并行属性变了 → 不被允许。
4. 只更新 1D memcpy/memset 节点；2D/3D 参数改造受限。
5. 忘记 `hcGraphExecDestroy` / `hcGraphDestroy` 导致泄漏。
6. 把图当成万能加速：短 kernel 数量少、并发资源紧张时，先基准测试再决定。

## 6. 本手册明确出现的图 API

> 注意：《运行时 API 参考》CN_V02 **未收录图 API 的逐函数条目**（仅有 `hcGraph_t`/`hcGraphNode_t`/`hcGraphicsResource_t` 等类型名）。以下为《运行时 API 编程指南》CN_V08 正文中实际出现的接口，其余 `hcGraph*` 接口请以 `/opt/hpcc/include/hc_runtime.h` 为准。

- 图/实例：`hcGraph_t`、`hcGraphExec_t`、`hcGraphNode_t`、`hcGraphExecUpdateResult`、`hcGraphExecUpdateSuccess`
- 实例化/启动/销毁：`hcGraphInstantiate`、`hcGraphLaunch`、`hcGraphDestroy`、`hcGraphExecDestroy`、`hcGraphExecUpdate`
- 捕获：`hcStreamBeginCapture`、`hcStreamEndCapture`、`hcStreamIsCapturing`、`hcStreamGetCaptureInfo`、`hcStreamUpdateCaptureDependencies`、`hcThreadExchangeStreamCaptureMode`
- 单节点更新：`hcGraphExecKernelNodeSetParams`、`hcGraphExecMemcpyNodeSetParams`、`hcGraphExecMemsetNodeSetParams`、`hcGraphExecHostNodeSetParams`、`hcGraphExecChildGraphNodeSetParams`、`hcGraphExecEventRecordNodeSetEvent`、`hcGraphExecEventWaitNodeSetEvent`、`hcGraphExecExternalSemaphoresSignalNodeSetParams`、`hcGraphExecExternalSemaphoresWaitNodeSetParams`
- 节点启用/禁用：`hcGraphNodeSetEnabled`、`hcGraphNodeGetEnabled`
- 调试/读取：`hcGraphDebugDotPrint`、`hcGraphGetNodes`、`hcGraphGetEdges`、`hcGraphHostNodeGetParams`、`hcGraphKernelNodeGetParams`

> 精确签名/参数/返回值请查 `api-index.md` 与 `modules/*.md`；未收录的接口以头文件为准。
