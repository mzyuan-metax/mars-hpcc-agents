---
name: mars-hpcc-ngia
description: 维护 ngia-mars 仓库（nGIA Greedy Incremental Alignment 基因/蛋白序列聚类 → Mars HTHPCC，上游无 tag 以 commit 短哈希承载）：CUDA 原生直移 + 8 项平台适配（64-lane warp 归约/私有内存 4KB/线程上限 line 栈→全局 scratch/1024 线程 cap/MPI_Finalize 补齐）、作者样例数据端到端字节对拍（makeDB+cluster 全模式 cmp 一致）、__reduce_add_sync 32-lane 分组语义实证。触发词：ngia-mars 维护、nGIA Mars、序列聚类 Mars、gene clustering GPU、增量对齐 Mars。
---

# mars-hpcc-ngia —— ngia-mars 仓库维护

> 维护 `mzyuan-metax/ngia-mars`（tag v-main-hpcc3.10.2.6 形态）——nGIA（Greedy
> Incremental Alignment 基因/蛋白序列聚类，FGCS 2022，SIAT-HPCC/gene-sequence-clustering）
> → Mars HTHPCC。上游**无 tag/版本号**，基线 = upstream main commit `205e2443`（2023-06
> 末次活动）；**算法与结果与上游逐位一致**（作者样例数据端到端字节对拍）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/ngia-mars |
| 上游基线 | SIAT-HPCC/gene-sequence-clustering main @ 205e2443（无 tag） |
| Mars 版本标识 | `ngia205e244-hpcc3.10.2.6`（commit 短哈希代版本位；tag 建议 v205e244-hpcc3.10.2.6 形式） |
| 分支 | main（上游 main 基线 + Mars 适配；上游无 tag 无版本分支） |
| 交付形态 | C/CUDA 工具（makeDB + cluster 可执行；上游预编译 NVIDIA x86 二进制剔除——由源码构建） |
| 工作树 | dsh-space `ngia-mars-work/ngia-mars/`（data/ 作者样例 = 验证 oracle） |

## 依赖关系

**构建依赖**：HTHPCC SDK（/opt/hpcc，含 cu-bridge tools 与 OpenMPI ompi/）+ cu-bridge
nvcc 包装器（fa-cudir）+ g++（OpenMP）+ MPI 头/libmpi.so（SDK ompi/ 自带，SONAME=
libmpi.so.40——环境缺符号链接时自建链接目录 + LD_LIBRARY_PATH，tilelang-mars 同型先例）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | cu-bridge 编译链 / 真卡验证方法论 |
| `mars-hpcc-gpu-specs` / `mars-hpcc-dev-cpp` | warp 64 / 私有内存上限 / intrinsic 语义口径 |
| `mars-hpcc-dev-runtime` | hc_runtime API 对照 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（核心资产——8 项平台适配）

1. **私有内存 4KB/线程上限适配（关键墙）**：上游 `uint32_t line[2048]`（8KB）+ 局部
   变量 ≈ 9KB/线程栈帧 > 系统私有内存上限（mars.ko pri_mem_sz=4KB/Thread，共享机不可
   重载模块）→ kernel_dynamic 无法启动。规避：**line 改全局 scratch**（lineScratch +
   index*wordsPerThread；host 按 remainCount×(longest+31)/32 分配一次）——语义逐位等价
   （local memory 本为全局后端+缓存）。
2. **MPI_Finalize 补齐**：上游缺失 → OpenMPI prterun 判 "exited without calling
   finalize" 异常终止（退出码 1 但计算实际完成；MPICH 宽松故上游未暴露）→ main.cpp
   补 MPI_Finalize()。
3. **k=18 线程数超限**：自动调优公式 thread = maxThreadsPerMultiProcessor/block 在
   block=1 时得 2048 > maxThreadsPerBlock=1024 → launch 必失败。规避：
   `thread = min(thread, 1024)` cap 守护（上游 RTX 参数下 no-op，本平台实际生效）。
4. **MakeTable 潜在越界读（上游缺陷）**：取 word 读相邻字 read[order+entropy+e] 对最后
   一条序列可越界（NVIDIA 分配粒度下无害，其他平台或 trap）→ bufferH/bufferD/representD
   分配 +64 uint32 清零 padding（越界读只影响被守护的写入——结果不变，字节对拍实证）。
5. **jobCount==0 时 grid=0 launch**（上游潜在非法 launch，错误被忽略）→ if (jobCount>0)
   守护（与上游"错误忽略"语义一致）。
6. **64-lane warp 归约适配** + **managed→双缓冲** + **缓冲区 padding**（见 COVERAGE.md ③）。
7. **平台探针实证**（probe_platform.cu）：warpSize=64；sharedMemPerMultiprocessor=65536；
   maxThreadsPerBlock=1024；multiProcessorCount=104；cudaMallocManaged+cudaMemPrefetch
   **可用**；`__reduce_add_sync(0xFFFFFFFF)` = **32-lane 分组语义**（lane0=1+..+32、
   lane32=33+..+64）——与移植版 shared-mem 分组归约逐位等价。
8. **上游行为特征（非缺陷，保留）**：蛋白 5-bit 编码表大小写不敏感（28 字符表，解码仅
   大写——roundtrip 对大小写有损）；stdout "similarlity" 拼写原样；序列最长 65535
   （USHRT_MAX，makeDB 限制）。

## 编译

```bash
bash mars/scripts/build_mars.sh    # 产物 build/makeDB + build/cluster
# 运行：./build/makeDB -f data/gene.fasta -p gene.packed -t 0
#       mpirun -n 1 ./build/cluster -p gene.packed -r result.txt -s 0.95 -m 0
```

无 -arch=sm_80（上游 Makefile 为 NVIDIA 口径）——目标架构由 cu-bridge/htcc 决定；htcc
`--offload-arch=native unused` 为无害 warning。多卡：mpirun -n K（K≤GPU 数，rank%
deviceCount 自动分布）；单卡多进程亦可（CUDA_VISIBLE_DEVICES 门控实证有效）。

## 测试与验证

- **makeDB 字节对拍**：gene.fasta（25000 序列）→ packed 与作者 data/gene.packed **cmp
  字节一致**（13,703,815B；0.07s 8 核 OpenMP）；
- **cluster 字节对拍全模式**：mode0 近似（16.25s，2990 簇，自动调优选 kLength=14）/
  mode1 精确 DP（11.10s——本数据规模反而更快，调优+过滤开销未摊薄）/ -n 2 MPI 控制面
  （work-split/Gather/Bcast/协作写出全路径）——**均与作者 result.txt cmp 字节一致**；
  mode0==mode1 = 过滤器零误拒实证；
- **protein 路径**（-t 1 entropy=5）：合成样本 3 簇结构全对、kLength=18 独立生效、
  mode0==mode1、解码 roundtrip（seqA 精确/seqC 大小写不敏感一致）；
- 覆盖率：算子 15/15、API 15/15、CLI 7/7（均 100%；mars/reports/）；一键复现
  run_tests.sh；HCR 零；
- **性能实测**（诚实记录本平台绝对值，上游论文基线为 RTX 30 系无直接对照）：makeDB
  0.07s / cluster mode0 16.25s / mode1 11.10s / -n2 12.6s / protein 0.16s。

## 性能优化波次（2026-12-26 轮 #29 闭环）

- **mars/PERF.md 在位**：管线墙钟基线（protein.fasta 样本）——makeDB **6.4 ms** /
  cluster mode0 **488.7 ms** / mode1 **484.8 ms**（GPU 聚类段亚秒级；mode 差异不在
  计算主路径）；规模扫描面待补。
- 复现：`NGIA_TEST_GPU=<gpu> bash mars/benchmarks/mars_perf.sh`。

## 已知限制 / 边界

- 领域定位：niche 生信工具（序列去冗余聚类），价值取决于用户需求面；
- 多节点 MPI 未验证（控制面载荷全 host int 理论跨机可用；单机多进程 -n 2 已验证）；
  一进程一卡多卡分布未实测（GPU 资源纪律，非技术缺口）；
- 序列长度上限 65535（上游 USHRT_MAX 未改动）；蛋白编码大小写不敏感（上游设计）；
- lineScratch 显存上界 = remainCount×(longest+31)/32×4B（样例 5MB；64GB 显存内充裕）；
- 上游预编译二进制未随树发布（源码构建替代）。

## 更新说明

- 2026-12-24：v-main-hpcc3.10.2.6 发布（C/CUDA 工具形态）；维护技能建立。

## SDK 兼容

以 hpcc SDK 3.10.2.6（KMD 3.100.2）+ OpenMPI libmpi.so.40 校准；私有内存 4KB/线程上限
为 mars.ko 模块参数——平台侧调整须复验 lineScratch 路径；__reduce_add_sync 32-lane
分组语义为平台实证结论，工具链变更须重跑 probe_platform.cu。