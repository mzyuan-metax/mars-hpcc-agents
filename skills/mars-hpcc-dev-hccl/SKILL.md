---
name: mars-hpcc-dev-hccl
description: Mars HCCL（HPC Collective Communications Library）集合通信：通信器管理（hcclCommInitRank/InitAll/Destroy/Abort/GetAsyncError）、集合通信（AllReduce/Broadcast/Reduce/AllGather/ReduceScatter/AllToAll/AllToAllv/AllToAlld）、组调用 GroupStart/GroupEnd、点对点 Send/Recv、数据类型/归约操作/返回值，以及多机/极致性能/Arm 等场景的环境变量与调试日志（HCCL_*、HPCC_*、HTLOG_LEVEL）。触发词：HCCL、hcclAllReduce、hcclCommInitRank、hcclUniqueId、集合通信、allreduce、MarsLink、HCCL_ 环境变量。
---

# mars-hpcc-dev-hccl —— Mars HCCL 集合通信

> 源：《X 系列通用计算 GPU HCCL 编程指南》CN_V07。详细摘要：`references/hccl-programming.md`。
> 库文件：`/opt/hpcc/libhtccl.so`（文档中的默认值）；头文件 `hccl.h` 风格；与 PyTorch/hcPyTorch 分布式训练配合使用。

## 真机校准（HCCL 2.30.4 / SDK 3.10.2.6）

- 真机 `libhccl.so` 存在（另有 `libhtccl_21605plugin.so` 插件）；`/opt/hpcc/include/hccl.h` 定义 `HCCL_MAJOR=2`、`HCCL_MINOR=30`、`HCCL_PATCH=4`（`HCCL_VERSION_CODE=23004`）。
- 3.10.2.6 头文件共 **50 个 `hccl*` 函数**；本 skill 正文列出的通信器/集合通信/组调用/点对点 API 均存在。
- **相比 CN_V07 手册，头文件中额外存在的接口**（按需查 `/opt/hpcc/include/hccl.h` 原型）：`hcclAllReduceExt`、`hcclAllGatherExt`、`hcclAllToAllExt`、`hcclAllToAllvExt`、`hcclAllToAlldExt`、`hcclReduceScatterExt`、`hcclSendExt`、`hcclRecvExt`、`hcclCommInitRankConfig`、`hcclCommInitRankScalable`、`hcclCommInitRankMulti`、`hcclCommSplit`、`hcclCommShrink`、`hcclCommFinalize`、`hcclCommRegister`/`hcclCommDeregister`、`hcclCommWindowRegister`/`hcclCommWindowDeregister`、`hcclCommMemStats`、`hcclGather`、`hcclScatter`、`hcclMemAlloc`/`hcclMemFree`、`hcclRedOpCreatePreMulSum`/`hcclRedOpDestroy`、`hcclGetLastError`。
- 样例目录：`/opt/hpcc/samples/hccl_tests`；头文件目录：`/opt/hpcc/include/hccl/`（`hccl_device.h` 等）。

## 一、编程模型

- 通信域：每个进程持有一个 `hcclComm_t`，由 `rank` + `nranks` + `hcclUniqueId`（由 root 进程 `hcclGetUniqueId` 生成后广播）初始化，或单机多卡用 `hcclCommInitAll`。
- 调用是**异步的**：提交到 `hcStream_t`，用 `hcStreamSynchronize(stream)` 或 `hcCommGetAsyncError` 检查完成/错误。
- 多卡/多机通过 PCIe / **MarsLink**（D2D）/ 网络（RoCE/IB）通信，拓扑与环境变量强相关（`HCCL_TOPO_FILE`、`HCCL_*` 系列）。

## 二、API 清单（含签名要点）

### 通信器管理
| API | 签名 / 说明 |
|---|---|
| `hcclGetVersion` | `hcclResult_t hcclGetVersion(int *version)` |
| `hcclGetUniqueId` | `hcclResult_t hcclGetUniqueId(hcclUniqueId* uniqueId)`；root 生成 uniqueId 供其他 rank 初始化 |
| `hcclCommInitRank` | `hcclResult_t hcclCommInitRank(hcclComm_t* comm, int nranks, hcclUniqueId commId, int rank)` |
| `hcclCommInitAll` | `hcclResult_t hcclCommInitAll(hcclComm_t* comm, int ndev, const int* devlist)`；单进程多卡 |
| `hcclCommDestroy` | 正常销毁通信器 |
| `hcclCommAbort` | 异常终止通信器（错误/挂起场景） |
| `hcclGetErrorString` | 错误码转字符串 |
| `hcclCommGetAsyncError` | 查询通信器异步错误（`hcclCommGetAsyncError(comm, &err)`) |
| `hcclCommCount` | 查询通信域大小（rank 数） |
| `hcclCommHcDevice` | 查询通信器绑定的设备号 |
| `hcclCommUserRank` | 查询当前进程的 rank |

### 集合通信
| API | 说明 |
|---|---|
| `hcclAllReduce(sendbuff, recvbuff, count, datatype, op, comm, stream)` | 所有 rank 规约并广播结果 |
| `hcclBroadcast(sendbuff, recvbuff, count, datatype, root, comm, stream)` | root 广播给所有（含 root 的 recvbuff）；`hcclBcast` 是"发送者 sendbuff==recvbuff"的变体 |
| `hcclReduce(sendbuff, recvbuff, count, datatype, op, root, comm, stream)` | 规约到 root |
| `hcclAllGather(sendbuff, recvbuff, sendcount, datatype, comm, stream)` | 收集所有 rank 的数据，每 rank 得到拼接结果 |
| `hcclReduceScatter(sendbuff, recvbuff, recvcount, datatype, op, comm, stream)` | 规约后按块散射到各 rank |
| `hcclAllToAll(sendbuff, recvbuff, count, datatype, comm, stream)` | 均匀全交换 |
| `hcclAllToAllv(sendbuff, sendcounts[], sdispls[], recvbuff, recvcounts[], rdispls[], datatype, comm, stream)` | 变长全交换（计数/偏移数组） |
| `hcclAllToAlld(sendbuff[], sendcounts[], recvbuff[], recvcounts[], datatype, comm, stream)` | 指针数组形式的全交换 |

### 组调用
`hcclGroupStart()` / `hcclGroupEnd()`：把多个通信 API 合并成一组（批量提交，如多缓冲区/多通信域并发），必须在同一线程成对调用；示例中把多个 `hcclReduce`/`hcclAllGather` 包在 group 内。

### 点对点通信
| API | 说明 |
|---|---|
| `hcclSend(sendbuff, count, datatype, peer, comm, stream)` | 发送到 peer rank |
| `hcclRecv(recvbuff, count, datatype, peer, comm, stream)` | 从 peer 接收 |

### 数据类型 `hcclDataType_t`
`hcclInt8`/`hcclChar`、`hcclUint8`、`hcclInt32`/`hcclInt`、`hcclUint32`、`hcclInt64`/`hcclUint64`、`hcclFloat16`/`hcclHalf`、`hcclFloat32`/`hcclFloat`、`hcclFloat64`/`hcclDouble`、`hcclBfloat16` 等。

### 归约操作 `hcclRedOp_t`
`hcclSum`、`hcclProd`、`hcclMax`、`hcclMin`、`hcclAvg`。

### 返回值 `hcclResult_t`
`hcclSuccess`、`hcclUnhandledHpccError`（底层 HTHPCC API 出错）、`hcclSystemError`、`hcclInternalError`、`hcclInvalidArgument`、`hcclInvalidUsage`、`hcclRemoteError`（多节点网络错误）等。

## 三、典型初始化流程（多进程，每进程一卡）

```c
// 程序启动：设置当前设备
hcSetDevice(localRank);
hcStream_t stream; hcStreamCreate(&stream);
// root 生成 uniqueId 并广播到所有进程（如 MPI/共享文件/socket）
hcclUniqueId id;
if (rank == 0) hcclGetUniqueId(&id);
commInit: hcclCommInitRank(&comm, nranks, id, rank);
// 集合通信，例如 allreduce
hcclAllReduce(sendbuf, recvbuf, count, hcclFloat32, hcclSum, comm, stream);
hcStreamSynchronize(stream);
hcclCommDestroy(comm);
```

单机多卡（每进程多设备）可用 `hcclCommInitAll(&comm, ndev, devlist)` 为每个设备建通信器。

## 四、环境变量（按类别，完整见 `references/hccl-programming.md` / 原手册第 4 章）

### 推荐场景（手册给出可直接用的组合）
- **多机环境**：常规无需配网络变量，`HCCL_SOCKET_IFNAME`/`HCCL_SOCKET_FAMILY` 等用于多网卡屏蔽差异。
- **极致性能**（评测算力时）：`FORCE_ACTIVE_WAIT=2`（降 CPU 时延、增 CPU 负载）、`HCCL_FAST_WRITE_BACK=1`、`HCCL_EARLY_WRITE_BACK=15`（提升 cache 行为，可能影响 BLAS kernel）、`HCCL_PCIE_BUFFER_MODE=1`（打开 PCIe 链路）、`HCCL_OPTIMIZATION_A2A=1`（AllToAll 优化）、`HPCC_LAUNCH_MODE=1`（取消不必要的 L2 flush，提升小内核时延）。
- **Arm 服务器**：NUMA 绑核、网卡拓扑相关变量。
- **异构集群**：指定异构插件。
- **虚拟化场景**：关闭 PCIe / 强制 UMD polling 等（`HPCC_SYNC_POLICY` 类）。
- **X204 机型**：`HCCL_DISABLE_OPTIC_LINK` 软件开关机外互联（Dragonfly）。
- **大模型通信日志**：开启 HCCL 日志定位。

### 变量分类（共 ~60 个）
| 类别 | 变量示例 |
|---|---|
| 功能相关 | `HCCL_DISABLE_OPTIC_LINK`、`HCCL_FAST_WRITE_BACK`、`HCCL_EARLY_WRITE_BACK`、`HCCL_GROUP_WRITE_BACK`、`HCCL_DISABLE_MULTI_NODE_FABRIC`、`HCCL_BUFFSIZE`、`HCCL_DISABLE_CACHEABLE_BUFFER`、`HCCL_THRESHOLD_TO_USE_CACHEABLE_BUFFER`、`HCCL_THRESHOLD_TO_USE_CACHEABLE_BUFFER_P2P`、`HCCL_PCIE_BUFFER_MODE`、`HCCL_TUNING_MODEL`、`HCCL_PROTO`、`HCCL_ALGO`、`HCCL_DMABUF_ENABLE`、`HCCL_EXT_CCL_ENABLE`、`HCCL_HC_PLUGIN`、`HCCL_RINGS` |
| 性能相关 | `HCCL_ENABLE_FC`、`HCCL_ENABLE_FC8_OAM`、`HCCL_FC_BYTE_LIMIT`、`HCCL_FC_MAX_BLOCKS`、`HCCL_FC_DISABLE_REMOTE_READ`、`HCCL_FC_BYTE_LIMIT_DRAGONFLY`、`HCCL_FC_MTLK_BLOCKS`、`HCCL_LIMIT_RING_LL_THREADTHRESHOLDS`、`HCCL_CROSS_NIC`、`HCCL_MIN_NCHANNELS`、`HCCL_MAX_NCHANNELS`、`HCCL_RING_TP8_MODE`、`HCCL_NET_DISABLE_INTRA`、`HCCL_PXN_DISABLE`、`HCCL_MIN_P2P_NCHANNELS`、`HCCL_MAX_P2P_NCHANNELS`、`HCCL_P2P_NCHANNELS`、`HCCL_TUNING_FILE`、`HCCL_TOPO_FILE`、`HCCL_TOPO_DUMP_FILE`、`HCCL_P2P_DISABLE`、`HCCL_P2P_LEVEL`、`HCCL_DF16_RINGS`、`HCCL_IGNORE_CPU_AFFINITY`、`HCCL_RUNTIME_CONNECT`、`HCCL_HFC_EP4_KERNEL_LIMIT`、`HCCL_HFC_EP8_KERNEL_LIMIT` |
| 网络相关 | `HCCL_SHM_DISABLE`、`HCCL_IB_GID_INDEX`、`HCCL_IB_DISABLE`、`HCCL_SOCKET_FAMILY`、`HCCL_SOCKET_IFNAME`、`HCCL_IB_HCA`、`HCCL_NET_GDR_LEVEL` |
| 调试相关 | `HCCL_DEBUG`、`HCCL_DEBUG_SUBSYS`、`HCCL_DEBUG_FILE`（大模型通信日志） |
| UMD 相关（通用 HTHPCC） | `FORCE_ACTIVE_WAIT`、`HPCC_LAUNCH_BLOCKING`、`HPCC_VISIBLE_DEVICES`、`HPCC_DEVICE_ORDER`、`HTLOG_LEVEL`、`HPCC_LAUNCH_MODE`、`HPCC_MPS_MODE`、`HPCC_DIRECT_DISPATCH` |
| 工具相关 | `HT_TRACER_ENABLED_HCPTI`、`HCCL_OPTIMIZATION_A2A`、`P2P_MODE` |

> 各变量的取值与默认值见 `references/hccl-programming.md` 与原手册 4.2 节（逐变量小节）。

## 五、实践注意事项

1. **流同步**：HCCL 调用异步排队在 stream 上，发完不等会直接读旧数据 → 必须 `hcStreamSynchronize` / 事件同步。
2. **错误处理**：通信挂起或远端断开时用 `hcclCommAbort` 而非 Destroy，并配合 `HCCL_DEBUG` 定位；`hcclRemoteError` 多指向网络/拓扑问题。
3. **拓扑/网卡**：多机前先确认 `HCCL_SOCKET_IFNAME`/`HCCL_IB_HCA` 是否选中正确网卡；X204 机外互联需 `HCCL_DISABLE_OPTIC_LINK` 等开关。
4. **性能调优影响面**：`HCCL_FAST_WRITE_BACK`/`HCCL_EARLY_WRITE_BACK`/`HPCC_LAUNCH_MODE` 会影响同机 BLAS kernel 行为，需 A/B 实测；AllToAll 密集场景试 `HCCL_OPTIMIZATION_A2A=1`。
5. **大模型训练**：日志开启（`HCCL_DEBUG`）会带来开销，只在定位问题时打开并限制文件。
6. **单机多卡**：优先 `hcclCommInitAll`；多进程时注意每个进程 `hcSetDevice` 选对设备，且 `hcclUniqueId` 要可靠广播。
7. **MPS/虚拟化**：共享/虚拟化下 P2P/共享内存行为不同（`HCCL_P2P_DISABLE`、`HCCL_SHM_DISABLE` 等用于规避），先按手册"虚拟化场景"组合配置。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
