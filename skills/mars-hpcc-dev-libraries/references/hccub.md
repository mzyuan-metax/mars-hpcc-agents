# hcCUB API 参考

> 源文档：`X系列_通用计算GPU_hcCUB API参考_CN_V03.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

在一个线程束的线程之间，重新排列数据项是很常见的。例如，全局内存的访问更倾向于数据项跨线程进行“条带化”的模式（连续线程访问连续数据项），但大多数线程束范围的操作更倾向于跨线程用 “分块”的方式分区（连续数据项属于单个线程）。
WarpExchange 支持以下类型的数据交换：
在分块排列和条带排列之间进行转换
将排列好的项分散为条带排列
### 简单示例
下面的代码段说明了将跨 16 个线程分区的 64 个整数项“分块”排列转换为“条带”排列，每个线程有 4 个项。
### 4
假设线程块中跨线程的条带化输入数据集为{[0，16，32，48]，[1，17，33，49]，…，[15，32，47，63]}。相应的输出线程数据集将会是{[0，1，2，3]，[4，5，6，7]，[8，9，10，11]，…，[60，61，62，63]}。
### class cub::WarpLoad
WarpLoad 类提供了集合数据移动方法，用于将内存中的一段线性数据项加载到一个跨HTHPCC 线程块分块排列中。
### 模板参数
InputT 要读入的数据类型（要求其必须可以转换为输入迭代器的值类型）。
ITEMS_PER_THREAD  分配到每个线程上的连续项数量。
ALGORITHM [可选] cub::WarpLoadAlgorithm 调优策略。默认值：cub::WARP_LOAD_DIRECT。
LOGICAL_WARP_THREADS [可选] 每个“逻辑”线程束的线程数（可能小于硬件线程束的线程数）。默认值是目标HTHPCC 计算能力的线程束大小。必须是二次幂。
PTX_ARCH [可选] 为特化此集合的PTX 计算能力，按照HPCC_ARCH 宏进行格式化。这有助于从主机端确定给定设备上集合的存储需求。默认值：当前编译过程中HPCC_ARCH 的值
### 概述
WarpLoad 类提供单个数据移动抽象（Data Movement Abstraction）， 可以专用于实现不同的 cub::WarpLoadAlgorithm 策略。这有助于针对不同的架构、数据类型、粒度大小等实现不同的性能策略。
WarpLoad 类可以选择通过不同的数据移动策略进行特殊化：
cub::WARP_LOAD_DIRECT：分块排列的数据直接从内存中读取。
cub::WARP_LOAD_STRIPED：条带排列的数据直接从内存中读取。
cub::WARP_LOAD_VECTORIZE：使用 HTHPCC 的内置矢量化加载从内存中直接读取分块排列的数据用作合并优化。
cub::WARP_LOAD_TRANSPOSE：从内存中直接读取条带排列的数据，后在本地转换为分块排列。
### 简单示例
下面的代码段说明了将 64 个整数的线性段加载到跨 16 个线程的“分块”排列中，其中每个线程拥有 4个连续项。加载是针对 WARP_LOAD_TRANSPOSE 进行优化的，这意味着内存引用会使用 warp‑striped访问模式有效地合并（之后，线程间对项进行了本地重新排序）。
假设输入d_data 为 0，1，2，3，4，5，…，这些线程中第一个逻辑线程束上跨线程的thread_data 的集合将是：{[0，1，2，3]，[4，5，6，7]，…，[60，61，62，63]}。
### class cub::WarpMergeSort
WarpMergeSort 类提供了使用归并排序的方法对跨HTHPCC 线程束分区的项进行排序。
### 模板参数
KeyT 键类型。
ITEMS_PER_THREAD  每个线程的项数量。
LOGICAL_WARP_THREADS [可选] 每个“逻辑”线程束的线程数（可能小于硬件线程束的线程数）。默认值是目标HTHPCC 计算能力的线程束大小。必须是二次幂。

## 文档大纲

- CSRD‑23026‑020‑F3_V03 2024‑12‑30
- i
- ii
- 什么是CUB
- 安装
- 在应用程序中使用CUB
- 单指令，多线程（SIMT）原语“集合”
- 线程级单指令，多线程（SIMT）原语“集合”
- 类（Classes） class cub::WarpExchange
- 模板参数
- 概述
- 简单示例
- class cub::WarpLoad
- 模板参数
- 概述
- 简单示例
- class cub::WarpMergeSort
- 模板参数
- 概述
- 简单示例
- include <cub/cub.cuh> // 或 <cub/warp/warp_merge_sort.cuh>
- class cub::WarpReduce
- 模板参数
- 概述
- 性能注意事项
- 简单示例
- class cub::WarpScan
- 模板参数
- 概述
- 性能注意事项
- 简单示例
- class cub::WarpStore
- 模板参数
- 概述
- 简单示例
- 函数
- 模板参数
- 代码段
- cub::ShuffleDown
- 模板参数
- 代码段
- cub::ShuffleIndex
- 模板参数
- 代码段
- 块级别（Block‑wide）的单指令，多线程（SIMT）原语“集合”
- 2.1.2.1 类
- 概述
- 代码段
- class cub::BlockDiscontinuity
- 模板参数
- 概述
- 性能注意事项
- 简单示例
- 性能注意事项
- class cub::BlockExchange
- 模板参数
- 概述
- 简单示例
- 性能注意事项
- class cub::BlockHistogram
- 模板参数
- 概述
- 性能注意事项
- 简单示例
- 性能和使用注意事项
- class cub::BlockLoad
- 模板参数
- 概述
- 简单示例
- class cub::BlockMergeSort
- 模板参数
- 概述
- 简单示例
- class cub::BlockRadixSort
- 模板参数
- 概述
- 支持的类型
- 浮点特殊情况
- 位键转换
- 特定类型的位转换
- 不支持降序排序
- 稳定性
- 性能注意事项
- 简单示例
- class cub::BlockReduce
- 模板参数
- 概述
- 性能注意事项
- 简单示例
- class cub::BlockScan
- 模板参数
- 概述
- 性能注意事项
- 简单示例
- class cub::BlockShuffle
- 模板参数
- 概述
- class cub::BlockStore
- 模板参数
- 概述
- 简单示例
- 设备级原语(Device‑wide primitives)
- 单问题设备级原语(Single‑problem Device‑wide primitives)
- 类
- 概述
- 代码段
- struct cub::DeviceHistogram
- 概述
- 使用注意事项
- struct cub::DeviceMergeSort
- 概述
- 简单示例
- struct cub::DevicePartition
- 概述
- 使用注意事项
- struct cub::DeviceRadixSort
- 概述
- 支持的类型
- 浮点特殊情况
- 变换
- 特定类型的位变换
- 降序排序的位运算变换
- 稳定性
- 使用注意事项
- struct cub::DeviceReduce
- 概述
- 使用注意事项
- struct cub::DeviceRunLengthEncode
- 概述
- 使用注意事项
- struct cub::DeviceScan
- 概述
- 使用注意事项
- struct cub::DeviceSelect
- 概述
- 使用注意事项
- struct cub::DeviceSpmv
- 概述
- 使用注意事项
- 函数
- 概述
- 代码段
- 模板参数
- cub::DeviceAdjacentDifference::SubtractLeft
- 概述
- 代码段
- 模板参数
- cub::DeviceAdjacentDifference::SubtractRightCopy
- 概述
- 代码段
- include <cub/cub.cuh>
- 模板参数
- cub::DeviceAdjacentDifference::SubtractRight
- 概述
- 代码段
- 模板参数
- cub::DeviceHistogram::HistogramEven
- 代码段
- 模板参数
- cub::DeviceHistogram::HistogramEven
- …（共 586 个标题，此处截取前 160 个）

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（112）

`hcMalloc`, `hcMemcpy`, `hcFree`, `cub::GridBarrier`, `cub::GridBarrierLifetime`, `cub::GridEvenShare`, `cub::GridQueue`, `cub::GridMappingStrategy`, `cub::BlockStore`, `cub::BLOCK_STORE_TRANSPOSE`, `cub::BlockRadixSort`, `cub::BlockLoad`, `cub::WarpExchange`, `cub::WarpLoad`, `cub::WarpLoadAlgorithm`, `cub::WARP_LOAD_DIRECT`, `cub::WARP_LOAD_STRIPED`, `cub::WARP_LOAD_VECTORIZE`, `cub::WARP_LOAD_TRANSPOSE`, `cub::WarpMergeSort`, `cub::NullType`, `cub::WarpReduce`, `cub::WarpScan`, `cub::WarpStore`, `cub::WarpStoreAlgorithm`, `cub::WARP_STORE_DIRECT`, `cub::WARP_STORE_STRIPED`, `cub::WARP_STORE_VECTORIZE`, `cub::WARP_STORE_TRANSPOSE`, `cub::ShuffleUp`, `cub::ShuffleDown`, `cub::ShuffleIndex`, `cub::BlockAdjacentDifference`, `cub::BlockDiscontinuity`, `cub::BlockExchange`, `cub::BlockHistogram`, `cub::BlockHistogramAlgorithm`, `cub::BLOCK_HISTO_SORT`, `cub::BLOCK_HISTO_ATOMIC`, `cub::BlockLoadAlgorithm`, `cub::BLOCK_LOAD_DIRECT`, `cub::BlockLoadAlgorithm策略`, `cub::BLOCK_LOAD_STRIPED`, `cub::BLOCK_LOAD_VECTORIZE`, `cub::BLOCK_LOAD_TRANSPOSE`, `cub::BLOCK_LOAD_WARP_TRANSPOSE`, `cub::BLOCK_LOAD_WARP_TRANSPOSE_TIMESLICED`, `cub::BlockMergeSort`, `cub::BlockScanAlgorithm`, `cub::BLOCK_SCAN_WARP_SCANS`, `cub::BlockReduce`, `cub::BLOCK_REDUCE_WARP_REDUCTIONS`, `cub::BLOCK_REDUCE_RAKING_COMMUTATIVE_ONLY`, `cub::BLOCK_REDUCE_RAKING`, `cub::BlockScan`, `cub::BLOCK_SCAN_RAKING`, `cub::BLOCK_SCAN_RAKING_MEMOIZE`, `cub::BlockShuffle`, `cub::BlockStoreAlgorithm`, `cub::BLOCK_STORE_DIRECT`, `cub::BLOCK_STORE_STRIPED`, `cub::BLOCK_STORE_VECTORIZE`, `cub::BLOCK_STORE_WARP_TRANSPOSE`, `cub::BLOCK_STORE_WARP_TRANSPOSE_TIMESLICED`, `cub::DeviceAdjacentDifference`, `cub::DeviceHistogram`, `cub::DeviceMergeSort`, `cub::DevicePartition`, `cub::DeviceRadixSort`, `cub::DeviceReduce`, `cub::DeviceRunLengthEncode`, `cub::DeviceScan`, `cub::DeviceSelect`, `cub::DeviceSpmv`, `cub::KeyValuePair`, `cub::Equality`, `cub::DeviceSegmentedRadixSort`, `cub::DeviceSegmentedReduce`, `cub::DeviceSegmentedSort`, `cub::DoubleBuffer`, `cub::ArgIndexInputIterator`, `cub::CacheModifiedInputIterator`, `cub::CacheLoadModifier`, `cub::CacheModifiedOutputIterator`, `cub::CacheStoreModifier`, `cub::ConstantInputIterator`, `cub::CountingInputIterator`, `cub::DiscardOutputIterator`, `cub::TransformInputIterator`, `cub::LoadDirectBlocked`, `cub::LoadDirectBlockedVectorized`, `cub::LoadDirectStriped`, `cub::LoadDirectWarpStriped`, `cub::StoreDirectBlocked`, `cub::StoreDirectBlockedVectorized`, `cub::StoreDirectStriped`, `cub::StoreDirectWarpStriped`, `cub::ThreadLoad`, `cub::ThreadStore`, `cub::CachingDeviceAllocator`, `cub::SwitchDevice`, `cub::KernelConfig`, `cub::ChainedPolicy`, `cub::CurrentDevice`, `cub::DeviceCountUncached`, `cub::DeviceCount`, `cub::PtxVersionUncached`, `cub::PtxVersion`, `cub::SmVersionUncached`, `cub::SmVersion`, `cub::SyncStream`, `cub::MaxSmOccupancy`

### 环境变量 / 大写常量（66）

`F3_V03`, `HTHPCC`, `BLOCK_THREADS`, `ITEMS_PER_THREAD`, `BLOCK_STORE_TRANSPOSE`, `TOTAL_ITEMS`, `NUM_BLOCKS`, `BLOCK_`, `LOGICAL_WARP_THREADS`, `PTX_ARCH`, `WARP_LOAD_DIRECT`, `WARP_LOAD_STRIPED`, `WARP_LOAD_VECTORIZE`, `WARP_LOAD_TRANSPOSE`, `WARP_STORE_DIRECT`, `WARP_STORE_STRIPED`, `WARP_STORE_VECTORIZE`, `WARP_STORE_TRANSPOSE`, `WARP_THREADS`, `BLOCK_DIM_X`, `BLOCK_DIM_Y`, `BLOCK_DIM_Z`, `WARP_TIME_SLICING`, `BLOCK_HISTO_SORT`, `BLOCK_HISTO_ATOMIC`, `BLOCK_LOAD_DIRECT`, `BLOCK_LOAD_STRIPED`, `BLOCK_LOAD_VECTORIZE`, `BLOCK_LOAD_TRANSPOSE`, `BLOCK_LOAD_WARP_TRANSPOSE`, `BLOCK_LOAD_WARP_TRANSPOSE_TIMESLICED`, `RADIX_BITS`, `MEMOIZE_OUTER_SCAN`, `INNER_SCAN_ALGORITHM`, `BLOCK_SCAN_WARP_SCANS`, `SMEM_CONFIG`, `BLOCK_REDUCE_WARP_REDUCTIONS`, `BLOCK_REDUCE_RAKING_COMMUTATIVE_ONLY`, `BLOCK_REDUCE_RAKING`, `BLOCK_SCAN_RAKING`, `BLOCK_SCAN_RAKING_MEMOIZE`, `BLOCK_STORE_DIRECT`, `BLOCK_STORE_STRIPED`, `BLOCK_STORE_VECTORIZE`, `BLOCK_STORE_WARP_TRANSPOSE`, `BLOCK_STORE_WARP_TRANSPOSE_TIMESLICED`, `NUM_CHANNELS`, `NUM_ACTIVE_CHANNELS`, `CUB_RUNTIME_FUNCTION`, `INT_MAX`, `LOAD_LDG`, `LOAD_CG`, `LOAD_CA`, `LOAD_CS`, `LOAD_CV`, `STORE_WB`, `STORE_CG`, `STORE_CS`, `STORE_WT`, `LOAD_DEFAULT`, `LOAD_VOLATILE`, `STORE_DEFAULT`, `STORE_VOLATILE`, `GRID_MAPPING_RAKE`, `GRID_MAPPING_STRIP_MINE`, `GRID_MAPPING_DYNAMIC`
