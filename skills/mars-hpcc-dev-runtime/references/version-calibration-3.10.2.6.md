# 版本校准报告：HTHPCC 3.10.2.6 真机实测（vs CN_V02/V08 文档）

> 校准时间：2026-12-17
> 真机：`<真机内网IP>`（用户 `test`，Ubuntu 22.04.5，内核 5.15.0-119，完全离线）
> SDK：`/opt/hpcc` → `/opt/hpcc-3.10.2`，`/opt/hpcc/Version.txt` = **3.10.2.6**
> 结论：**CN_V02 文档中的 181 个运行时 API 在 3.10.2.6 中全部存在**；1 个不可用（`hcDeviceGetLuid` 未导出，链接失败）、2 个签名参数类型需更正（`hcMemcpy3DPeer*`）；另有 274 个文档未收录的 API 在头文件中（见 `api-3.10.2.6-not-in-doc.md`）。

## 1. 真机环境

| 项 | 实测值 |
|---|---|
| 主机 | `<真机内网IP>`，用户 `test`（属于 `video` 组），系统 Ubuntu 22.04.5 LTS x86_64 |
| SDK | `/opt/hpcc` 软链到 `/opt/hpcc-3.10.2`，Version.txt = `3.10.2.6` |
| 环境脚本 | `/etc/profile.d/hpcc.sh`：`HPCC_PATH=/opt/hpcc`，`PATH=$HPCC_PATH/bin:$HPCC_PATH/htgpu_llvm/bin:...`，`LD_LIBRARY_PATH=$HPCC_PATH/lib:$HPCC_PATH/ompi/lib:...` |
| 编译器 | `htcc version 1.0.0 (a4e493749b)`，Target `x86_64-unknown-linux-gnu`，InstalledDir `/opt/hpcc-3.10.2/htgpu_llvm/bin` |
| 驱动/管理 | `ht-smi 3.100.2`：2× **Mars X201**，每卡 65536 MiB（`hcDeviceProp` 报告可用 `totalGlobalMem=68283269120` ≈ 63.6 GiB），驱动版本 3.100.2，BIOS 1.38.5.0 |
| 设备节点 | `/dev/htcd`（无 `/dev/nvidia*`） |
| 运行时版本 | `hcRuntimeGetVersion=3100`、`hcDriverGetVersion=3100`、`hcRuntimeGetFullVersion → version=3100 branch=2 build=6` |
| 头文件宏 | `#define HPCCRT_VERSION 3000`（`hc_runtime_api.h`） |
| 其他目录 | `/opt/htdriver`（驱动）、`/opt/maca`→`/opt/maca-3.5.3`（旧 Maca 栈仍在）、`/opt/conda`（无 torch） |

## 2. 实测设备属性（`hcGetDeviceProperties(0)` / `hcDeviceGetAttribute`）

| 属性 | 值 |
|---|---|
| name | `Mars X201` |
| totalGlobalMem | 68283269120（63.6 GiB） |
| multiProcessorCount | 104 |
| warpSize / waveSize | **64 / 64**（设备端 kernel 内读 `warpSize` 也得到 64） |
| major.minor | 10.0（枚举 `hcDeviceAttributeComputeCapabilityMajor/Minor` 同值） |
| sharedMemPerBlock | 65536（64 KiB） |
| maxThreadsPerBlock | 1024 |
| regsPerBlock | 131072 |
| maxThreadsPerMultiProcessor | 2048 |
| memoryBusWidth | 4096 |
| l2CacheSize | 8388608（8 MiB） |
| cooperativeLaunch / managedMemory / canMapHostMemory / unifiedAddressing | 1 / 1 / 1 / 1 |
| arch.has3dGrid | 1 |
| arch.hasDynamicParallelism | **0**（但见 §5：动态并行样例实际编译运行通过，该标志位不可作为“不支持”依据） |
| `hcGetDeviceCount` | 2 |

## 3. 181 个文档 API 核对结果

核对方法：拉取真机 `/opt/hpcc/include/hcr/hc_runtime_api.h`、`hc_runtime_api_deprecated.h`，解析函数声明；拉取 `nm -D --defined-only /opt/hpcc/lib/libhcruntime.so` 导出符号（639 个 `hc*` 符号）；与技能内 `runtime_api.json` 的 181 个函数逐项比对；并真机编译运行。

| 核对项 | 结果 |
|---|---|
| 181 个函数在 3.10.2.6 头文件中声明 | **181 / 181 存在** |
| 在 `libhcruntime.so` 中导出 | 180 / 181 |
| 唯一未导出 | **`hcDeviceGetLuid`**：头文件有声明、文档有条目，但 `libhcruntime.so` 无该符号；真机链接报 `undefined reference to 'hcDeviceGetLuid'`。**3.10.2.6 不可用**，请用 `hcGetDeviceProperties()` 的 `uuid` 字段替代 |
| 文档签名 vs 头文件签名 | 179 / 181 一致；2 个不一致（见下） |
| 文档未收录的新增/扩展 API | **274 个**（全部有头文件声明，269 个已导出；完整分类清单见 `api-3.10.2.6-not-in-doc.md`） |

### 3.1 签名更正（2 处）

| API | CN_V02 文档写法 | 3.10.2.6 头文件真实原型 |
|---|---|---|
| `hcMemcpy3DPeer` | `hcError_t hcMemcpy3DPeer(const struct hcMemcpy3DParms *pCopy)` | `hcError_t hcMemcpy3DPeer(const hcMemcpy3DPeerParms *pCopy)` |
| `hcMemcpy3DPeerAsync` | `hcError_t hcMemcpy3DPeerAsync(const struct hcMemcpy3DParms *pCopy, hcStream_t hStream)` | `hcError_t hcMemcpy3DPeerAsync(const hcMemcpy3DPeerParms *pCopy, hcStream_t hStream)` |

`hcMemcpy3DPeerParms` 结构体（`hc_runtime_types.h`，真机实测 `sizeof=168`）字段：
`srcArray`、`srcPos`、`srcPtr`（`struct hcPitchedPtr`）、`srcDevice`（int）、`dstArray`、`dstPos`、`dstPtr`、`dstDevice`（int）、`extent`（`struct hcExtent`）。真机已编译验证通过。
`hcMemcpy3D` / `hcMemcpy3DAsync` 仍使用 `const struct hcMemcpy3DParms *`，未变化。

### 3.2 符号版本与已弃用接口（`hc_runtime_api_deprecated.h`）

3.10.2.6 中存在 `_v0/_v1` 历史符号，属于 ABI 兼容，优先用无后缀主名：

| 主名 | 并存版本符号 | 说明 |
|---|---|---|
| `hcMalloc(void**, size_t)`（2 参） | `hcMalloc_v0(ptr,size)`、`hcMalloc_v1(ptr,size,flag)` | 带 `flag` 的 3 参形态仅以 **`hcMalloc_v1`** 导出（flag 文档写 `HC_MEM_SVM_UNCACHE`）；`hcMalloc` 主名是 2 参 |
| `hcMallocHost` | `hcMallocHost_v0` | — |
| `hcHostAlloc` | `hcHostAlloc_v0` | 注意：`_v0` 有导出但主名 `hcHostAlloc` 不在 `hc_runtime_api.h`；文档未列 |
| `hcMemcpyAsync` / `hcMemcpyPeer` / `hcMemcpyPeerAsync` | 各自 `_v0` | — |
| `hcOccupancyAvailableDynamicSMemPerBlock`、`hcOccupancyMaxActiveBlocksPerMultiprocessor`、`hcOccupancyMaxActiveBlocksPerMultiprocessorWithFlags`、`hcOccupancyMaxPotentialBlockSize`、`hcOccupancyMaxPotentialBlockSizeWithFlags` | 各自 `_v0`（另 `hcOccupancyAvailableDynamicSMemPerBlock_v0` 等） | — |
| — | `hcDevicePrimaryCtxRelease`、`hcGetLaunchKernelError`、`hcResetLaunchKernelError`、`hcSetPrimaryCtxBindState`、`hcGetPrimaryCtxBindState`、`hcStreamBatchMemOp`、`hcGraphAddBatchMemOpNode`、`hcGraphBatchMemOpNodeGetParams/SetParams`、`hcGraphExecBatchMemOpNodeSetParams`、`hcGetSymbolByFunc` | 仅在 `hc_runtime_api_deprecated.h` 声明且**有导出**；文档 CN_V02 未收录 |

### 3.3 主头文件中带版本后缀的“新版本”接口

`hcCtxCreate_v3`、`hcGetProcAddress_v2`、`hcGraphAddDependencies_v2`、`hcGraphAddNode_v2`、`hcGraphGetEdges_v2`、`hcGraphNodeGetDependencies_v2`、`hcGraphNodeGetDependentNodes_v2`、`hcGraphRemoveDependencies_v2`、`hcIpcGetMemHandleCross_v2`、`hcIpcOpenMemHandleCross_v2`、`hcMemAdvise_v2`、`hcGraphExecUpdate_V2`、`hcGraphInstantiate_V2`。
同名无后缀主函数均仍导出。新增能力优先按头文件原型用主名或最新版本符号。

### 3.4 CN_V02 未收录的 274 个 API 分类概览

| 类别 | 数量 | 关键函数举例 |
|---|---:|---|
| 上下文管理 `hcCtx*` | 26 | `hcCtxCreate/Destroy/SetCurrent/GetCurrent/PushCurrent/PopCurrent/GetDevice/GetLimit/SetLimit/Synchronize` |
| 图编程 `hcGraph*` / `hcUserObject*` | 90 | `hcGraphCreate/Destroy/AddKernelNode/AddMemcpyNode/AddMemsetNode/Instantiate/Launch/Upload/ExecUpdate/NodeSetEnabled/DebugDotPrint`、条件节点 `hcGraphConditionalHandleCreate` |
| 流扩展 `hcStream*` | 7 | `hcStreamGetId`、`hcStreamGetDevice`、`hcStreamGetCtx`、`hcStreamCheckReuseQueue`、`hcStreamGetDevResource`、`hcStreamBeginCaptureToGraph`、`hcStreamCheckQueueAddtionalInfo` |
| 执行/模块/JIT 扩展 | 22 | `hcLaunchKernelExC`、`hcLaunchBatchKernels`、`hcModuleLaunchKernelEx`、`hcModuleLaunchBatchKernels`、`hcExtLaunchKernelGGL`、`hcExtModuleLaunchKernel`、`hcFuncLoad`、`hcFuncIsLoaded`、`hcFuncGetParamInfo`、`hcLibraryLoadData` |
| 设备/查询扩展 | 32 | `hcExtDeviceGetAttribute`、`hcExtDeviceCanAccessPeerWithMultiHops`、`hcExtGetLinkTypeAndHopCount`、`hcExtGetLinkTypeAndSpeedWidth`、`hcGetSubDevice`、`hcGetSubDeviceCount`、`hcSetSubDevice`、`hcDeviceCanAccessPciePeer`、`hcGetProcAddress_v2`、`hcRuntimeGetFullVersion`、`hcDeviceGetLuid`（未导出） |
| 内存/VMM/IPC 扩展 | 48 | `hcMemAdvise`/`_v2`、`hcMemPrefetchAsync`、`hcMemGetInfo`、`hcMemGetAddressRange`、`hcPointerGetAttribute(s)`/`SetAttribute`、`hcIpcGetMemHandle`、`hcIpcOpenMemHandle`、`hcIpcGetEventHandle/OpenEventHandle`、`hcMulticastCreate/BindMem/Unbind`、`hcMemMapIova`、`hcEnableMemoryAware` |
| 性能剖析 API `hcProfiler*` | 12 | `hcProfilerInitialize/Start/Stop/Enable/Disable/Reset/Config/ConfigFile/Get/ConditionSet/SetEventMode/SetReplayMode` |
| 加密与安全（OSCCA） | 5 | `hcSetSm4EncryptKey`、`hcMemcpySm4Decrypt`、`hcGetSm2PublicKey`、`hcEncryptECB`（未导出）、`hcDecryptECB`（未导出） |
| 纹理/表面/图像/数组（CUDA 兼容层） | 17 | `hcMallocArray`/`FreeArray`、`hcMemcpyToArray`、`hcMemcpy2DToArray`、`hcBindTexture*`、`hcCreateTextureObject`、`hcCreateSurfaceObject`、`hcImageCreate` |
| 其他 | 15 | `hcMallocManaged`、`hcOccupancyMaxActiveBlocksPerMultiprocessor`、`hcExecutionCtx*`（7 个）、`hcDevApResource*`（3 个） |

> 每个函数的完整签名、简短说明与“是否导出”见 **`api-3.10.2.6-not-in-doc.md`**。
> 另有 163 个 `libhcruntime.so` 导出的 `hc*` 符号不在公开头文件中（`_spt` 后缀、`hcJpeg*`、部分内部接口），属实现细节，普通开发不应直接使用。

## 4. 编程模型 / 头文件细节校准

1. **`waveSize` 是宏**：`hc_runtime_api.h` 定义 `#define waveSize warpSize`（`warpSize` 为 64）；`hcDeviceProp` 同时有 `warpSize` 和 `waveSize` 字段。真机设备端 kernel 内实测 `warpSize == 64`。
2. **设备属性枚举类型名**：头文件为 `enum hcDeviceAttribute_t`（成员 `hcDeviceAttributeMaxThreadsPerBlock` 等）；`hcDeviceGetAttribute(int *value, enum hcDeviceAttribute_t attr, int deviceId)`。C++ 中若写 `(hcDeviceAttr_t)` 会编译失败（无此 typedef）。
3. **`hcMalloc` 参数强转**：C++ 中 `float *d; hcMalloc(&d, bytes)` 编译报错（`float**` 不能转 `void**`），必须写 `hcMalloc((void **)&d, bytes)`。本 skill 原骨架代码已据此修正。
4. **`hcDeviceProp.arch.hasDynamicParallelism = 0`**：实测该位为 0，但 `/opt/hpcc/samples/0_Introduction/dynamicParallelism` 编译并运行输出 `dynamic parallelism test passed`，动态并行在 X201 + 3.10.2.6 上**可用**；不要依赖该 arch 位判断是否支持动态并行。
5. **文档中的枚举/错误码拼写**：头文件同时存在历史拼写 `hcErrorInavlidDevice`/`hcErrorInavlidValue` 与正确拼写 `hcErrorInvalidDevice`/`hcErrorInvalidValue`，按头文件为准。
6. **`hcDevAttrHandleTypePosixFileDescriptor`**：CN_V02 中有该写法，头文件中不存在；真实名称以 `hc_runtime_types.h` 中 `hcDeviceAttribute*` 为准（该条不影响主流程）。

## 5. 真机编译与运行验证

### 5.1 工具链验证（vectorAdd 样例）

```bash
source /etc/profile.d/hpcc.sh
cd /tmp/hpcc-calib/vectorAdd && make && ./vectorAdd
# /opt/hpcc/htgpu_llvm/bin/htcc -x hpcc -offload-arch native vectorAdd.cpp -o vectorAdd --hpcc-path=/opt/hpcc
# [Vector addition of 50000 elements] ... Test PASSED / HPCC Sample Done
```

编译命令模式已验证：`htcc -x hpcc -offload-arch native <src.cpp> -o <out> --hpcc-path=/opt/hpcc`。

### 5.2 动态并行样例

`/opt/hpcc/samples/0_Introduction/dynamicParallelism`：`make` 成功，运行输出 `dynamic parallelism test passed`。

### 5.3 自写校准程序（`scripts/calib_check.cpp`）

```bash
source /etc/profile.d/hpcc.sh
htcc -x hpcc -offload-arch native scripts/calib_check.cpp -o calib_check --hpcc-path=/opt/hpcc
./calib_check
```

实测输出要点（完整输出见下）：

```
hcRuntimeGetVersion: err=0 version=3100
hcDriverGetVersion: err=0 version=3100
hcRuntimeGetFullVersion: err=0 version=3100 branch=2 build=6
hcGetDeviceCount: err=0 count=2
name=Mars X201  totalGlobalMem=68283269120 (63.6 GiB)  multiProcessorCount=104
warpSize=64 waveSize=64 major=10 minor=0
hcGetErrorString(hcErrorInvalidValue)='invalid argument'
waveProbe launch err=0 (no error)
kernel-observed warpSize: 64 64 64 64 (memcpy err=0)
hcMemcpy3DPeerParms sizeof=168 (compile check ok)
```

`scripts/luid_test.cpp`（调用 `hcDeviceGetLuid`）编译通过、链接失败：
```
undefined reference to `hcDeviceGetLuid'
```

## 6. 环境变量核对

- **指南 CN_V08 表 4-1 的 15 个变量在已安装二进制中全部可检出**（`strings`/`grep` 覆盖 `/opt/hpcc/lib/*.so`、`/opt/hpcc/bin/*`）：
  `HPCC_VISIBLE_DEVICES`（`libhtkw.so`、`libruntime_cu.so`、`libhcdebuger.so`）、`HPCC_DEVICE_ORDER`（`libhtkw.so`、`libruntime_cu.so`）、`HPCC_CACHE_DISABLE`（`libruntime_cu.so`）、`HPCC_CACHE_PATH`（`libhcruntime.so`、`libruntime_cu.so`）、`HPCC_CACHE_MAXSIZE`（`libhccompiler.so`、`libruntime_cu.so`）、`HPCC_LAUNCH_BLOCKING`（`libhcruntime.so`、`libhtc-runtime64.so`、`libhccl.so` 等）、`HPCC_TRAP_HANDLER`（`libhcruntime.so`、`libhtc-runtime64.so` 等）、`HPCC_GRAPH_LAUNCH_MODE`、`HPCC_LAUNCH_MODE`、`HPCC_DIRECT_DISPATCH`、`HPCC_CPU_THREAD_POLICY`、`HPCC_SYNC_POLICY`、`HPCC_MODULE_LOADING`、`HPCC_MPS_MODE`、`HPCC_STREAM_TRACE_MODE`。日志级别 `HTLOG_LEVEL` 可在 `libhcdebuger.so`、`libhcpti.so`、`libhtvpu.so` 等中检出；`HCCL_LAUNCH_MODE` 在 `libhccl.so`、`libhtccl_21605plugin.so` 中检出。
- **3.10.2.6 新增 `HPCC_EXT_*` 别名/扩展变量**（`libhtc-runtime64.so` 中可见，与上表同名变量并存）：
  `HPCC_EXT_API_TRACE_CONFIG`、`HPCC_EXT_CYCLE_TRACE_MODE`、`HPCC_EXT_CPU_THREAD_POLICY`、`HPCC_EXT_DEVICE_IMAGE_MALLOC_POLICY`、`HPCC_EXT_DIRECT_DISPATCH`、`HPCC_EXT_FORCE_COMP_PERF_ENABLE`、`HPCC_EXT_GRAPH_LAUNCH_MODE`、`HPCC_EXT_GRAPH_OPTIMIZE_POLICY`、`HPCC_EXT_HCCL_QUEUE_NUM`、`HPCC_EXT_HCTX_PROTO_VERSION`、`HPCC_EXT_HCTX_TARGET_INIT`、`HPCC_EXT_IPC_ACCESS_POLICY`、`HPCC_EXT_KERNEL_TIMEOUT_CONFIG`、`HPCC_EXT_MALLOC_POLICY`、`HPCC_EXT_MEMORY_TRACE_CONFIG`、`HPCC_EXT_MONITOR_HANG_TIMEOUT`、`HPCC_EXT_MPS_MODE`、`HPCC_EXT_MULTI_HOPS_ACCESS_MODE`、`HPCC_EXT_NUMA_MEMORY_POLICY`、`HPCC_EXT_PRIORITY_QUEUE_POLICY`、`HPCC_EXT_RING_BUFFER_SIZE`、`HPCC_EXT_SAVE_GRAPH_DOT_FILE`、`HPCC_EXT_STREAM_CREATE_TIMEOUT`、`HPCC_EXT_SYNC_POLICY`、`HPCC_EXT_TRAP_HANDLER`。
  文档未列、但二进制中存在的其他变量（仅作线索，使用前需实测）：
  `HPCC_PRINTF_FILE_PATH`、`HPCC_MEMCPY2D`、`HPCC_MEMCPY3D`、`HPCC_D2D_COPY_MODE`、`HPCC_H2D2H_COPY_MODE`、`HPCC_GRAPH_OPTIMIZE_POLICY`、`HPCC_HCCL`、`HPCC_HCCL_QUEUE_NUM`、`HPCC_HOTSPOT_MEMSTACK`、`HPCC_KERNEL_TIMEOUT`、`HPCC_MONITOR_HANG_TIMEOUT`、`HPCC_NUMA_MEMORY_POLICY`、`HPCC_MALLOC_POLICY`、`HPCC_PRIORITY_QUEUE_POLICY`、`HPCC_RING_BUFFER_SIZE`、`HPCC_STREAM_CREATE_TIMEOUT`、`HPCC_THREAD_PRIVATE_MEMSIZE`、`HPCC_TRACING_MODE`、`HPCC_UMD_TRACE`、`HPCC_GREEN_CONTEXT_MODE`、`HPCC_WIP_*`、`HPCC_PRIV_*`。
- 结论：`references/environment-variables.md` 中的指南变量均仍受支持；`HPCC_MPS_MODE`、`HPCC_TRAP_HANDLER`、`HPCC_GRAPH_LAUNCH_MODE`、`HPCC_DIRECT_DISPATCH`、`HPCC_CPU_THREAD_POLICY`、`HPCC_SYNC_POLICY` 同时存在 `HPCC_EXT_*` 形式。优先使用文档中的 `HPCC_*` 名称。

## 7. 其他组件在真机的安装状况（供相关 skill 参考）

| 组件 | 真机 3.10.2.6 状态 |
|---|---|
| 运行时库 | `libhcruntime.so` 存在，639 个 `hc*` 导出符号 |
| HCCL | `libhccl.so`、`/opt/hpcc/include/hccl.h` 存在；版本宏 `HCCL_MAJOR=2, MINOR=30, PATCH=4` → **2.30.4**（`HCCL_VERSION_CODE=23004`）；`/opt/hpcc/samples/hccl_tests` 存在 |
| 计算库 | `libhcblas.so`（HCBLAS 1.0）、`libhcdnn.so`（HCDNN 1.1.1）、`libhcfft.so`（1.0.0）、`libhcrand.so`（HCRAND 1.0.0）、`libhcsolver.so`（HCSOLVER 1.0.0）、`libhcsolverIt.so`、`libhcsolverMg.so`、`libhcsparse.so`、`libhcjpeg.so`、`libhctensor.so`、`libhctlassEx.so`、`hcpti`、`libhtvpu.so` 均存在 |
| 头文件目录 | `/opt/hpcc/include`：`hcblas hccub hcdnn hcdnnLt hcfft hcimage hcjpeg hcsolver hcsolverIt hcsparse hcrand hcpti hccl hcr hckl hctensor hctlass hctlassEx hcflashinfer hcmpp htshmem htsml htkw hcctrl`、`cub/cute/thrust` 等；**未见 `hcfaiss`、`hceigen`、`hcdf`、`hcpy`** |
| Python / 框架 | 系统 `python3` 与 `/opt/conda` 均**无 torch**；`/opt/hpcc/wheel` 仅 `ht_exporter-3.10.2.6-py3-none-any.whl`；未安装 hcPyTorch/hcApex/hcTriton/htx 轮子 |
| 推理套件 | `/opt/hpcc` 下**未发现 HpccRT / HpccConverter / HpccQuantizer / vLLM 适配**（需另行部署） |
| Profiling | `/opt/hpcc/bin/hcTracer` 存在（`Version 3.10.2.6-45b5573`，支持 `-t api,stream,ringbuffer,all`、`--attach`、`--hctx`、`--odname`、`--name`）；`libhcToolsExt.so`、`libhcToolsExt_lite.so` 存在；**`hcProfiler*` 12 个运行时 API 已导出**；但在 `/opt/hpcc` 下未找到 hcProfiler 独立工具/可执行文件 |
| FFmpeg | `/opt/hpcc/ffmpeg/bin/ffmpeg`、`ffprobe` 存在，但直接运行报 `error while loading shared libraries: libxcb-shm.so.0: cannot open shared object file`（系统缺少运行依赖）；头文件/库在 `/opt/hpcc/ffmpeg/include|lib` |
| 编译器家族 | `htcc`、`htfortran`（flang-new）、`flang-new`、`lld`、`llvm-*`、`mlir-*` 在 `/opt/hpcc/htgpu_llvm/bin` |
| 样例 | `/opt/hpcc/samples`：`0_Introduction`（含 vectorAdd、asyncExec、asyncMemcpy、asyncMemset、dynamicParallelism、graph、osccaCrypto、pinnedMemory、profilerScope、sharedMemory、simpleIPC、simpleMultiGpusProcess、singleProcessMultiGpus、soma、unifiedMemory、vectorAdd_hcrtc）、`3_HPCC_Features`、`7_hcDNN_Libraries`、`8_hcBLAS_Libraries`、`9_hcFft_Libraries`、`10_hcSPARSE_Libraries`、`hccl_tests`、`Common` |

## 8. 复现步骤

```bash
# 1) 登录真机（SSH 到 <真机内网IP>，用户 test；凭据由使用者提供，不写入技能文件）
source /etc/profile.d/hpcc.sh
cat /opt/hpcc/Version.txt
htcc --version | head -2
ht-smi | head -20

# 2) 重新核对导出符号与文档 API
nm -D --defined-only /opt/hpcc/lib/libhcruntime.so | awk '$2=="T"{print $3}' | sort -u > /tmp/hcruntime_syms.txt

# 3) 运行校准程序（把 scripts/calib_check.cpp 拷到真机）
htcc -x hpcc -offload-arch native calib_check.cpp -o calib_check --hpcc-path=/opt/hpcc
./calib_check
```

## 9. 尚未验证 / 限制

- 真机为 2×X201、`ht-smi` 显示两个 vLLM Worker 进程常驻（每卡显存占用约 28 GB）；校准程序仅在空闲显存内做小规模分配与 kernel 启动验证，未做大规模带宽/性能基准。
- 多卡 P2P（`hcDeviceCanAccessPeer*`、`hcMemcpyPeer*`）、IPC（`hcIpc*`）、MPS 模式、图更新等行为未在真机运行验证，仅确认符号存在与头文件原型。
- 未安装 torch / hcPyTorch / HpccRT 等，相应 skill 的安装/命令部分仍以文档为依据，需在部署这些套件后再校准。
- `hcEncryptECB` / `hcDecryptECB` / `hcExtModuleLaunchKernel` / `hcHccModuleLaunchKernel` 在头文件中声明但跨所有 `/opt/hpcc/lib/*.so` 未找到导出，推测为未启用/内部保留接口，不要依赖。
