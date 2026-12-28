---
name: mars-hpcc-dev-runtime
description: Mars HTHPCC(hc_runtime) 运行时 API 全量参考与编程指南。覆盖《HTHPCC 运行时 API 参考》CN_V02 的全部 15 个模块、181 个 hc* API（设备管理/流/事件/内存/执行控制/模块加载/图/占用率/虚拟内存/流序内存分配器等）与《运行时 API 编程指南》CN_V08 的编程模型、同步规则、动态并行、图编程、MPS、多 GPU、环境变量。已按真机 HTHPCC 3.10.2.6（2×Mars X201）校准 API 存在性/签名/导出状态。触发词：hc_runtime、hcInit、hcMalloc、hcMemcpy、hcLaunchKernel、hcStream、hcEvent、hcGraph、hcMemPool、动态并行、MPS、HTHPCC 运行时 API、hcError_t。
---

# mars-hpcc-dev-runtime —— hc_runtime 运行时 API 与编程指南

Mars HTHPCC 软件栈的运行时（Runtime）API：以 `hc` 前缀替代 CUDA Runtime 的 `cuda`（`hcMalloc` ↔ `cudaMalloc`、`hcLaunchKernel` ↔ `cudaLaunchKernel`、`hcStream_t` ↔ `cudaStream_t`）。头文件 `hc_runtime.h`，安装根目录 `/opt/hpcc`。

## 覆盖范围（已全量落盘）

| 内容 | 文件 |
|---|---|
| **181 个 API 全量总表**（模块 → 函数 → 一句话 → 链接） | `references/api-index.md` |
| **15 个模块逐函数详情**（签名/参数/返回值/约束） | `references/modules/01-init.md` … `15-stream-memory-ops.md` |
| 编程模型、内存层次、流/事件/同步、流序分配、多 GPU、编译调试、环境变量 | `references/programming-guide.md` |
| 默认流（legacy/per-thread）与 API 同步语义（memcpy/memset/launch） | `references/behavior-and-sync.md` |
| 动态并行（设备端运行时 API、限制、启动池/堆限制） | `references/dynamic-parallelism.md` |
| 图编程（显式图 / 流捕获 / 图更新 / 调试 / 限制） | `references/graph-programming.md` |
| MPS 多进程服务与多 GPU 点对点 | `references/mps-and-multigpu.md` |
| 错误码、设备属性、枚举常量索引 | `references/types-and-enums.md` |
| 手册提到但 API 参考未列条的接口（hcGraph*、hcMallocManaged、P2P、IPC 事件、设备端 hcLaunchDevice*） | `references/supplementary-apis.md` |
| **真机 3.10.2.6 校准报告**（181 API 对照、签名差异、未导出 API、设备实测值、环境变量核对、编译运行记录） | `references/version-calibration-3.10.2.6.md` |
| **3.10.2.6 头文件多出 CN_V02 的 274 个 API**（分类 + 签名 + 导出状态） | `references/api-3.10.2.6-not-in-doc.md` |
| 真机校准程序（可拷贝到真机编译运行） | `scripts/calib_check.cpp`、`scripts/luid_test.cpp`、`scripts/vecadd_verified.cpp` |

模块清单：

| # | 模块 | 函数数 | # | 模块 | 函数数 |
|---|---|---|---|---|---|
| 01 | 初始化 | 1 | 09 | 内存分配（Memory Malloc） | 11 |
| 02 | 设备管理 | 27 | 10 | 内存复制 | 26 |
| 03 | 流管理 | 21 | 11 | 内存设置（Memset） | 18 |
| 04 | 执行控制 | 8 | 12 | 模块管理 | 15 |
| 05 | 事件管理 | 9 | 13 | 虚拟内存管理 | 13 |
| 06 | 占用（Occupancy） | 5 | 14 | 流序内存分配器 | 17 |
| 07 | 版本管理 | 2 | 15 | 流内存操作 | 4 |
| 08 | 错误处理 | 4 | | | |

## 怎么用本 skill

0. **先看版本差异**：`references/version-calibration-3.10.2.6.md`（真机 SDK 3.10.2.6 实测：哪些可用、哪些未导出、哪些是文档外新增 API）。
1. **要某个 API 的签名/参数/返回值/约束**：先 `grep -n "<api>" references/api-index.md` 定位模块，再读 `references/modules/<模块>.md` 对应小节；若文档没有，`grep -n "<api>" references/api-3.10.2.6-not-in-doc.md`。
2. **要"某个任务怎么做"**：查下面的「任务 → API」速查表，再按需读 `references/programming-guide.md` 的对应章节。
3. **写代码前必读**：`references/behavior-and-sync.md`（默认流同步行为和 memcpy 同步/异步语义是 hc_runtime 最容易踩的坑）。
4. **不确定枚举/错误码名**：查 `references/types-and-enums.md`（`hcDevAttr*`、`hcLimit*`、`hcStream*`、`hcEvent*`、`hcMem*`、`hcError*`）。

## 任务 → API 速查

| 任务 | 主要 API |
|---|---|
| 初始化 / 版本 | `hcInit`（可不显式调用，首次 API 调用隐式初始化）、`hcRuntimeGetVersion`、`hcDriverGetVersion` |
| 枚举/选择设备 | `hcGetDeviceCount`、`hcGetDeviceProperties`、`hcDeviceGetAttribute`、`hcSetDevice`、`hcGetDevice`、`hcChooseDevice`、`hcDeviceGetName`、`hcDeviceTotalMem`、`hcDeviceSynchronize`、`hcDeviceReset` |
| 设备内存 | `hcMalloc`、`hcFree`、`hcMallocHost`、`hcFreeHost`、`hcMallocPitch`、`hcMalloc3D`、`hcMallocManaged`、`hcHostRegister`/`hcHostUnregister` |
| 拷贝 / 填充 | `hcMemcpy`/`hcMemcpyAsync`、`hcMemcpy2D`/`2DAsync`、`hcMemcpy3D`/`3DAsync`、`hcMemcpyPeer`/`PeerAsync`、`hcMemcpyDtoD/DtoH/HtoD`(及 Async)、`hcMemset`/`hcMemsetAsync`、`hcMemset2D/3D`、`hcMemsetD8/D16/D32`(及 Async)、`hcMemcpyToSymbol`/`hcMemcpyFromSymbol` |
| 流 | `hcStreamCreate`/`WithFlags`/`WithPriority`、`hcStreamDestroy`、`hcStreamQuery`、`hcStreamSynchronize`、`hcStreamWaitEvent`、`hcStreamAddCallback`、`hcStreamGetFlags`/`Priority`/`Attribute`、`hcStreamSetAttribute` |
| 事件/计时 | `hcEventCreate`/`WithFlags`、`hcEventRecord`、`hcEventQuery`、`hcEventSynchronize`、`hcEventElapsedTime`、`hcEventDestroy` |
| 内核启动 | 语法 `<<<grid, block, sharedMem, stream>>>`（编译期映射为 `hcLaunchKernel`）；也可直接调 `hcLaunchKernel`、`hcLaunchCooperativeKernel`、`hcLaunchHostFunc` |
| 模块加载 / JIT | `hcModuleLoad`/`LoadData`/`LoadDataEx`、`hcModuleGetFunction`、`hcModuleLaunchKernel`、`hcModuleUnload`、`hcModuleGetGlobal`、`hcFuncGetAttribute`/`hcFuncGetAttributes`/`hcFuncSetAttribute`、`hcGetFuncBySymbol`（运行时编译经 `hcrtc.h`: `hcrtcCreateProgram`/`hcrtcCompileProgram`/`hcrtcGetCode` → `hcModuleLoadData`） |
| 占用率 | `hcOccupancyMaxActiveBlocksPerMultiprocessor`、`hcOccupancyMaxActiveBlocksPerMultiprocessorWithFlags`、`hcOccupancyMaxPotentialBlockSize`、`hcOccupancyMaxPotentialBlockSizeWithFlags`、`hcOccupancyAvailableDynamicSMemPerBlock` |
| 错误处理 | `hcGetLastError`、`hcPeekAtLastError`、`hcGetErrorName`、`hcGetErrorString` |
| 图编程 | 捕获：`hcStreamBeginCapture`/`hcStreamEndCapture`/`hcStreamIsCapturing`/`hcStreamGetCaptureInfo`；实例化/启动：`hcGraphInstantiate`、`hcGraphLaunch`、`hcGraphDestroy`、`hcGraphExecDestroy`；整图更新：`hcGraphExecUpdate`；单节点更新：`hcGraphExec*NodeSetParams`；节点开关：`hcGraphNodeSetEnabled`/`GetEnabled`；调试：`hcGraphDebugDotPrint`、`hcGraphGetNodes`/`hcGraphGetEdges`（**注意：API 参考 CN_V02 未逐条收录图 API，其余 `hcGraph*` 以 `hc_runtime.h` 为准**） |
| 流序内存分配 | `hcMallocAsync`、`hcFreeAsync`、`hcMallocFromPoolAsync`、`hcMemPoolCreate`/`Destroy`/`TrimTo`/`SetAccess`/`GetAccess`/`SetAttribute`/`GetAttribute`、`hcDeviceGetDefaultMemPool`/`hcDeviceGetMemPool`/`hcDeviceSetMemPool` |
| 虚拟内存管理 | `hcMemCreate`/`Release`/`AddressReserve`/`AddressFree`/`Map`/`Unmap`/`SetAccess`/`GetAccess`/`GetAllocationGranularity`、`hcMemExport/ImportFromShareableHandle`、`hcMemRetainAllocationHandle` |
| 多 GPU 点对点 | `hcDeviceCanAccessPeer`、`hcDeviceEnablePeerAccess`、`hcDeviceDisablePeerAccess`、`hcMemcpyPeer`/`hcMemcpyPeerAsync`、`hcDeviceGetP2PAttribute` |
| 占用率/属性查询 | `hcDeviceGetAttribute(..., hcDevAttr*, id)` |
| IPC | `hcIpcGetEventHandle`、`hcIpcOpenEventHandle`、`hcMemPoolExportToShareableHandle`/`ImportFromShareableHandle`、`hcMemPoolExportPointer`/`ImportPointer` |
| 流内存操作 | `hcStreamWriteValue32/64`、`hcStreamWaitValue32/64` |
| 设备端（动态并行） | `hcLaunchDevice`、`hcLaunchDeviceV2`、`hcGetParameterBuffer`、`hcGetParameterBufferV2`、`hcDeviceSynchronize` 等（见 `references/dynamic-parallelism.md`；真机样例 `dynamicParallelism` 实测通过） |
| 文档外扩展（3.10.2.6 已核实） | 上下文 `hcCtx*`（26）、图 `hcGraph*`（90）、流扩展 `hcStreamGetId/GetDevice/CheckReuseQueue/BeginCaptureToGraph`（7）、`hcLaunchKernelExC/hcLaunchBatchKernels`、`hcMemAdvise/hcMemPrefetchAsync`、`hcIpc*/hcMulticast*`、`hcProfiler*`（12）、`hcExtDevice*/hcExtGetLinkTypeAndHopCount`、`hcSetSm4EncryptKey/hcMemcpySm4Decrypt`、`hcDeviceGetLuid`（未导出，不可用）→ 见 `references/api-3.10.2.6-not-in-doc.md` |

## 编程模型要点（写代码前必须知道）

- **编译**：含 `<<<>>>` 或设备代码的源文件必须用 `htcc` 编译（`htcc -x hpcc` 或直接 `htcc app.cpp -o app`），链运行时库；设备代码在单个源文件里可直接与宿主机代码混写。JIT 需 `hcrtc.h`。
- **执行模型**：SIMT；**waveSize = 64**（一个线程束 64 线程，不同于 NVIDIA 的 32）；真机 X201 实测 `warpSize=waveSize=64`、104 个 MP、CC 10.0、每块共享内存 64KiB、每块最多 1024 线程；线程块大小按 64 的倍数选取更高效。
- **内存层次**：线程私有内存（private）、线程块共享内存（WSM，`__shared__`/动态共享内存）、全局内存（`__device__`）、常量内存（只读）。`hcMalloc` 分配的是 **SVM（统一虚拟寻址，CPU/GPU 均可访问）** 设备内存；`hcMallocHost` 分配钉住（pinned）主机内存；`hcMallocManaged` 为统一内存（需要设备支持 `hcDevAttrManagedMemory`）。
- **异步模型**：内核启动、流操作、异步 memcpy 相对主机异步；同步点靠 `hcDeviceSynchronize` / `hcStreamSynchronize` / `hcEventSynchronize` / `hcEventQuery`。**但 `hcMemcpy` 等非 Async 版对不同内存类型可能是同步或异步的**，务必看 `references/behavior-and-sync.md`。
- **默认流**：传 `0`/`NULL` 的流是默认流，其行为可配置为 **legacy（与所有阻塞流同步）** 或 **per-thread（不与其他流同步）**；用 `--default-stream` 编译选项或宏 `HPCC_API_Per_thread_DEFAULT_STREAM` 控制；`hcStreamLegacy` / `hcStreamPerThread` 可显式引用。**默认是 legacy**（与 CUDA 旧行为一致，易导致隐式串行/死锁依赖）。
- **设备初始化**：首次调用运行时 API 时自动隐式初始化并创建 primary context（设备级共享）；`hcDeviceReset()` 销毁当前设备 primary context。
- **错误检查**：API 返回 `hcError_t`；`hcGetLastError()`/`hcPeekAtLastError()` 取线程错误；`hcGetErrorName`/`hcGetErrorString` 转字符串。`hcError_t` 名称见 `references/types-and-enums.md`。
- **图**：`hcStreamBeginCapture(stream, mode)` 到 `hcStreamEndCapture(stream, &graph)` 之间的流操作不被执行而被捕获；之后 `hcGraphInstantiate` + `hcGraphLaunch`。更新实例化图用 `hcGraphExecUpdate`（整图，拓扑须一致）或 `hcGraphExec*NodeSetParams`（单节点）。开启 `HPCC_GRAPH_LAUNCH_MODE=1` 启用任务图提交模式。
- **动态并行（设备端运行时）**：可在 kernel 内 `child<<<...>>>(...)`；仅支持隐式 NULL 流、**不支持事件/命名流/多 GPU 查询**；启动池 `hcLimitDevRuntimePendingLaunchCount` 默认 2048，堆 `hcLimitMallocHeapSize`、栈 `hcLimitStackSize` 用 `hcDeviceSetLimit` 在启动前设置；`hcMalloc` 在设备端=设备 malloc 堆，主机分配的指针不能在设备端 `hcFree`（反之亦然）。
- **流序内存分配器**：`hcMallocAsync`/`hcFreeAsync` 绑定流排序；按内存池（默认池/显式池）管理；`hcMemPoolAttrReleaseThreshold` 控制物理页缓存（默认 0=每次同步尽量归还 OS）；IPC 池不支持 `TrimTo` 回收。
- **MPS**：`HPCC_MPS_MODE=0` 独占 / `1` 共享；仅 Linux + UVA，需要内核 `CONFIG_DRM_SCHED`（否则只能独占模式）。
- **环境变量**：`HPCC_VISIBLE_DEVICES`、`HPCC_DEVICE_ORDER`、`HPCC_LAUNCH_BLOCKING`、`HPCC_TRAP_HANDLER`、`HPCC_GRAPH_LAUNCH_MODE`、`HPCC_LAUNCH_MODE`、`HPCC_DIRECT_DISPATCH`、`HPCC_CPU_THREAD_POLICY`、`HPCC_SYNC_POLICY`、`HPCC_MODULE_LOADING`、`HPCC_MPS_MODE`、`HPCC_CACHE_*`、`HTLOG_LEVEL` 等，详见 `references/programming-guide.md` 的「环境变量」与 `references/environment-variables.md`。

## 最小骨架（主机端）

```cpp
#include <hc_runtime.h>
#include <cstdio>

__global__ void vecAdd(const float* a, const float* b, float* c, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) c[i] = a[i] + b[i];
}

int main() {
    int n = 1024; size_t bytes = n * sizeof(float);
    float *hA = new float[n], *hB = new float[n], *hC = new float[n];
    float *dA, *dB, *dC;
    hcMalloc((void **)&dA, bytes); hcMalloc((void **)&dB, bytes); hcMalloc((void **)&dC, bytes);  // C++ 必须 (void**) 强转
    hcMemcpy(dA, hA, bytes, hcMemcpyHostToDevice);
    hcMemcpy(dB, hB, bytes, hcMemcpyHostToDevice);

    hcStream_t s; hcStreamCreate(&s);
    vecAdd<<<(n + 255) / 256, 256, 0, s>>>(dA, dB, dC, n);   // 编译期映射为 hcLaunchKernel
    hcStreamSynchronize(s);
    hcMemcpy(hC, dC, bytes, hcMemcpyDeviceToHost);

    hcStreamDestroy(s); hcFree(dA); hcFree(dB); hcFree(dC);
    delete[] hA; delete[] hB; delete[] hC;
    return 0;
}
```

编译（真机 3.10.2.6 已验证）：`source /etc/profile.d/hpcc.sh && htcc -x hpcc -offload-arch native vecAdd.cpp -o vecAdd --hpcc-path=/opt/hpcc`；运行前确保 `LD_LIBRARY_PATH` 含 `/opt/hpcc/lib`，用户在 `video` 组。

## 易错点清单

1. 把 `hcMemcpy`（非 Async）当成纯异步 → 从分页/固页主机内存拷贝的语义不同，见 `behavior-and-sync.md`。
2. 在 legacy 默认流里做并发 → 非阻塞流需 `hcStreamNonBlocking` 创建标志，否则默认流会与它们隐式同步。
3. 用设备端 `hcMalloc` 分配的指针回主机 `hcFree`（或反之）→ 未定义/不支持。
4. 动态并行里启动子网格后忘了隐式同步规则；把私有/共享内存指针传给子 kernel → UB；传给 `hcMemcpyAsync` 也可能非法。
5. `hcMemPool` 释放阈值默认 0，频繁分配/释放时每次同步都可能归还 OS → 性能抖动，需设 `hcMemPoolAttrReleaseThreshold`。
6. 图更新要求拓扑一致（`hcGraphExecUpdate`）；kernel 节点不能从"非动态并行"更新为"动态并行"。
7. 任何 `hc*` 名字与 CUDA 同名接口一一对应但**枚举/结构体成员名不同**（如 `hcMemcpyHostToDevice`、`hcDevAttr*`），不要混写 `cuda*`。
8. **真机环境（3.10.2.6）已校准**：`<真机IP>`（Ubuntu 22.04，2×Mars X201，`/opt/hpcc`，离线），用 `htcc -x hpcc -offload-arch native ... --hpcc-path=/opt/hpcc` 编译运行；详见 `references/version-calibration-3.10.2.6.md`。
9. `hcDeviceGetLuid` 在 3.10.2.6 **未导出**（链接报 undefined reference），不要调用；用 `hcGetDeviceProperties()` 的 `uuid`。
10. `hcMemcpy3DPeer` / `hcMemcpy3DPeerAsync` 的参数是 `const hcMemcpy3DPeerParms *`，不是 `hcMemcpy3DParms *`。
11. 设备属性枚举的 C 类型是 `enum hcDeviceAttribute_t`；C++ 写 `(enum hcDeviceAttribute_t)`，没有 `hcDeviceAttr_t` 这个 typedef。
12. `hcDeviceProp.arch.hasDynamicParallelism` 在 X201 真机上报 0，但动态并行样例实际运行通过——不要用该位判断是否支持；以实测为准。
13. 带 flag 的 `hcMalloc` 3 参版本只以历史符号 `hcMalloc_v1(ptr, size, flag)` 导出；`hcMalloc` 主名是 2 参。

## 相关 skills

| 需求 | skill |
|---|---|
| C++ 语言扩展、`__global__/__shared__`、warp/原子/协作组等设备端写法 | `mars-hpcc-dev-cpp` |
| hcBLAS/hcDNN/hcFFT/hcRAND/hcSOLVER/hcSPARSE/hcCUB/hcThrust/hcEigen/hcFaiss/hcJPEG/hcDF/hcPy | `mars-hpcc-dev-libraries` |
| HCCL 集合通信 | `mars-hpcc-dev-hccl` |
| hcPyTorch/hcApex/hcTriton | `mars-hpcc-dev-frameworks` |
| hcProfiler/hcTracer 性能剖析 | `mars-hpcc-dev-profiling` |
| AI 推理(HpccRT)/AI 训练/科学计算/VPU/FFmpeg | `mars-hpcc-dev-apps` |
| 驱动/ht-smi/htvs/容器/htcc 编译器手册 | `mars-hpcc-dev-overview` |

## 待验证 / 已知缺口

- [ ] htkw 队列块创建争用（GAPS #25，③驱动/运行时层；2026-12-28 定界）：
  `htkwCreateQueueBlock` type:21=`HT_QUEUE_COMPUTE_MQL`（创建源=`htc::CEQueue::acquireQueue`）
  在对端进程活动 GPU 上下文在位时，内核 `gpu_sched_timeout`(10s) 窗耗尽 → ETIMEDOUT →
  libhtkw 用户态重试（~10.24s/条）不收敛 → 转入无超时等待（wchan=`htos_wait_event_interruptible`），
  进程不可自行终止；高发窗口 = 对端进程退出期（teardown 队列重建/排空）；争用对端须为
  完整推理服务器足迹（最小/准最小画像 21+3 格全 CLEAN——「活动上下文在位」非充分条件）；
  跨框架同签名（vllm/sglang/llama.cpp 三记录）；门控缓解配方 `mars-hpcc-sdk-patches`
  `recipes/htkw-queueblock-teardown-contention.md`（teardown 窗错峰/停对端判别/硬退出策略，
  env 旋钮门控禁默认启用）；**需厂商 P0**：重试预算耗尽应失败返回（进程可终止性）+
  驱动侧队列块资源语义；定界证据 `probes/probe-htkw-queueblock-contention/`（REPORT.md 行级）；
  来源：vllm-mars issue #4 → mars-torch RSI 反哺派单（2026-12-28）
- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
