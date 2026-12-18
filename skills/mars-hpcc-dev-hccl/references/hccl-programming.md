# HCCL 编程指南

> 源文档：`X系列_通用计算GPU_HCCL编程指南_CN_V07.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

本文档详细描述了使用Mars HPC Collective Communications Library（HCCL）的软件开发方法，旨在帮助开发人员利用X 系列 GPU 提供的计算资源，快速构建自己的应用。
本文档主要适用于利用Mars HCCL 的软件开发人员。

## 文档大纲

- 概述
- 简介
- 系统架构
- 编程模型
- 通讯器管理
- hcclGetVersion
- hcclGetUniqueId
- hcclCommInitRank
- hcclCommInitAll
- hcclCommDestroy
- hcclCommAbort
- hcclGetErrorString
- hcclCommGetAsyncError
- hcclCommCount
- hcclCommHcDevice
- hcclCommUserRank
- 示例
- 集合通讯
- hcclAllReduce
- hcclBroadcast
- hcclReduce
- hcclAllGather
- hcclReduceScatter
- hcclAllToAll
- hcclAllToAllv
- hcclAllToAlld
- 示例
- 组调用
- hcclGroupStart
- hcclGroupEnd
- 点对点通讯
- hcclSend
- hcclRecv
- 数据类型
- 返回值类型
- 归约操作类型
- 环境变量
- 推荐环境变量
- 多机环境
- 极致性能
- Arm 服务器
- 异构集群
- 虚拟化场景
- X204 机型
- 阡视服务器
- 大模型通信日志
- 环境变量说明
- 功能相关
- HCCL_DISABLE_OPTIC_LINK
- HCCL_FAST_WRITE_BACK
- HCCL_EARLY_WRITE_BACK
- HCCL_GROUP_WRITE_BACK
- HCCL_DISABLE_MULTI_NODE_FABRIC
- HCCL_BUFFSIZE
- HCCL_DISABLE_CACHEABLE_BUFFER
- HCCL_THRESHOLD_TO_USE_CACHEABLE_BUFFER
- HCCL_THRESHOLD_TO_USE_CACHEABLE_BUFFER_P2P
- HCCL_PCIE_BUFFER_MODE
- HCCL_TUNING_MODEL
- HCCL_PROTO
- HCCL_ALGO
- HCCL_DMABUF_ENABLE
- HCCL_EXT_CCL_ENABLE
- HCCL_HC_PLUGIN
- HCCL_RINGS
- 性能相关
- HCCL_ENABLE_FC
- HCCL_ENABLE_FC8_OAM
- HCCL_FC_BYTE_LIMIT
- HCCL_FC_MAX_BLOCKS
- HCCL_FC_DISABLE_REMOTE_READ
- HCCL_FC_BYTE_LIMIT_DRAGONFLY
- HCCL_FC_MTLK_BLOCKS
- HCCL_LIMIT_RING_LL_THREADTHRESHOLDS
- HCCL_CROSS_NIC
- HCCL_MIN_NCHANNELS
- HCCL_MAX_NCHANNELS
- HCCL_RING_TP8_MODE
- HCCL_NET_DISABLE_INTRA
- HCCL_PXN_DISABLE
- HCCL_MIN_P2P_NCHANNELS
- HCCL_MAX_P2P_NCHANNELS
- HCCL_P2P_NCHANNELS
- HCCL_TUNING_FILE
- HCCL_TOPO_FILE
- HCCL_TOPO_DUMP_FILE
- HCCL_P2P_DISABLE
- HCCL_P2P_LEVEL
- HCCL_DF16_RINGS
- HCCL_IGNORE_CPU_AFFINITY
- HCCL_RUNTIME_CONNECT
- HCCL_HFC_EP4_KERNEL_LIMIT
- HCCL_HFC_EP8_KERNEL_LIMIT
- 网络相关
- HCCL_SHM_DISABLE
- HCCL_IB_GID_INDEX
- HCCL_IB_DISABLE
- HCCL_SOCKET_FAMILY
- HCCL_SOCKET_IFNAME
- HCCL_IB_HCA
- HCCL_NET_GDR_LEVEL
- 调试相关
- HCCL_DEBUG
- HCCL_DEBUG_SUBSYS
- HCCL_DEBUG_FILE
- UMD 相关
- FORCE_ACTIVE_WAIT
- HPCC_LAUNCH_BLOCKING
- HPCC_VISIBLE_DEVICES
- HPCC_DEVICE_ORDER
- HTLOG_LEVEL
- HPCC_LAUNCH_MODE
- HPCC_MPS_MODE
- HPCC_DIRECT_DISPATCH
- 工具相关
- HT_TRACER_ENABLED_HCPTI
- HCCL_OPTIMIZATION_A2A
- P2P_MODE
- 附录
- 调试信息
- 共享内存
- 术语/缩略语

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（58）

`hcclGetVersion`, `hcclGetUniqueId`, `hcclCommInitRank`, `hcclCommInitAll`, `hcclCommDestroy`, `hcclCommAbort`, `hcclGetErrorString`, `hcclCommGetAsyncError`, `hcclCommCount`, `hcclCommHcDevice`, `hcclCommUserRank`, `hcclAllReduce`, `hcclBroadcast`, `hcclBcast`, `hcclReduce`, `hcclAllGather`, `hcclReduceScatter`, `hcclAllToAll`, `hcclAllToAllv`, `hcclAllToAlld`, `hcclGroupStart`, `hcclGroupEnd`, `hcclAllReduceScatter`, `hcclToAllAllv`, `hcclSend`, `hcclRecv`, `hcclResult_t`, `hcclUniqueId`, `hcclComm_t`, `hcclDataType_t`, `hcclRedOp_t`, `hcclFloat`, `hcclSum`, `hcclInt8`, `hcclChar`, `hcclUint8`, `hcclInt32`, `hcclInt`, `hcclUint32`, `hcclInt64`, `hcclUint64`, `hcclFloat16`, `hcclHalf`, `hcclFloat32`, `hcclFloat64`, `hcclDouble`, `hcclBfloat16`, `hcclSuccess`, `hcclUnhandledHpccError`, `hcclSystemError`, `hcclInternalError`, `hcclInvalidArgument`, `hcclInvalidUsage`, `hcclRemoteError`, `hcclProd`, `hcclMax`, `hcclMin`, `hcclAvg`

### 环境变量 / 大写常量（70）

`F3_V07`, `HTHPCC`, `FORCE_ACTIVE_WAIT`, `HCCL_FAST_WRITE_BACK`, `HCCL_EARLY_WRITE_BACK`, `HCCL_PCIE_BUFFER_MODE`, `HCCL_OPTIMIZATION_A2A`, `HPCC_LAUNCH_MODE`, `HCCL_DISABLE_OPTIC_LINK`, `HCCL_GROUP_WRITE_BACK`, `HCCL_DISABLE_MULTI_NODE_FABRIC`, `HCCL_BUFFSIZE`, `HCCL_DISABLE_CACHEABLE_BUFFER`, `HCCL_THRESHOLD_TO_USE_CACHEABLE_BUFFER`, `HCCL_THRESHOLD_TO_USE_CACHEABLE_BUFFER_P2P`, `HCCL_TUNING_MODEL`, `HCCL_PROTO`, `HCCL_ALGO`, `HCCL_DMABUF_ENABLE`, `HCCL_EXT_CCL_ENABLE`, `HCCL_HC_PLUGIN`, `HCCL_RINGS`, `HCCL_ENABLE_FC`, `HCCL_ENABLE_FC8_OAM`, `HCCL_FC_BYTE_LIMIT`, `HCCL_FC_MAX_BLOCKS`, `HCCL_FC_DISABLE_REMOTE_READ`, `HCCL_FC_BYTE_LIMIT_DRAGONFLY`, `HCCL_FC_MTLK_BLOCKS`, `HCCL_LIMIT_RING_LL_THREADTHRESHOLDS`, `HCCL_CROSS_NIC`, `HCCL_MIN_NCHANNELS`, `HCCL_MAX_NCHANNELS`, `HCCL_RING_TP8_MODE`, `HCCL_NET_DISABLE_INTRA`, `HCCL_PXN_DISABLE`, `HCCL_MIN_P2P_NCHANNELS`, `HCCL_MAX_P2P_NCHANNELS`, `HCCL_P2P_NCHANNELS`, `HCCL_TUNING_FILE`, `HCCL_TOPO_FILE`, `HCCL_TOPO_DUMP_FILE`, `HCCL_P2P_DISABLE`, `HCCL_P2P_LEVEL`, `HCCL_DF16_RINGS`, `HCCL_IGNORE_CPU_AFFINITY`, `HCCL_RUNTIME_CONNECT`, `HCCL_HFC_EP4_KERNEL_LIMIT`, `HCCL_HFC_EP8_KERNEL_LIMIT`, `HCCL_SHM_DISABLE`, `HCCL_IB_GID_INDEX`, `HCCL_IB_DISABLE`, `HCCL_SOCKET_FAMILY`, `AF_INET6`, `HCCL_SOCKET_IFNAME`, `HCCL_IB_HCA`, `HCCL_NET_GDR_LEVEL`, `HCCL_DEBUG`, `HCCL_DEBUG_SUBSYS`, `HCCL_DEBUG_FILE`, `HPCC_LAUNCH_BLOCKING`, `HPCC_VISIBLE_DEVICES`, `HPCC_DEVICE_ORDER`, `FASTEST_FIRST`, `PCI_BUS_ID`, `HTLOG_LEVEL`, `HPCC_MPS_MODE`, `HPCC_DIRECT_DISPATCH`, `HT_TRACER_ENABLED_HCPTI`, `P2P_MODE`
