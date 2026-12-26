---
name: mars-hpcc-dev-cpp
description: Mars HTHPCC C++ 编程指南（设备端语言扩展与 Cooperative Groups）。覆盖 __global__/__device__/__host__ 执行空间、__device__/__constant__/__shared__/__managed__ 存储空间、half/bfloat16/向量类型、内置变量、内存栅栏与同步、数学/内建/原子/warp 函数、纹理、异步拷贝 memcpy_async、assert/trap/printf、执行配置 <<<>>>、launch bounds、#pragma unroll、内联汇编，以及协作组（thread_block/grid_group/tile/partition/sync/reduce/scan）。触发词：__global__、__shared__、__syncthreads、warpSize、atomicAdd、cooperative_groups、tiled_partition、memcpy_async、launch bounds、HTHPCC C++。
---

# mars-hpcc-dev-cpp —— HTHPCC C++ 语言扩展与协作组

> 源：《X 系列通用计算 GPU HTHPCC C++ 编程指南》CN_V04（`references/cpp-guide.md` 有概述/大纲/符号索引）。
> **重要**：该 docx 的提取文本中双下划线被 Word 排版吞掉（例如正文写成 `global`、`device`、`syncthreads`、`launch_bounds`）。实际源码标识符与 CUDA C++ 一致：`__global__`、`__device__`、`__host__`、`__shared__`、`__constant__`、`__managed__`、`__syncthreads()`、`__syncwarp()`、`__launch_bounds__()`、`__restrict__`、`__ldg()` 等，以 `htcc` 与头文件为准。

## 与 CUDA C++ 的关系

HTHPCC C++ 是 C++ 的最小扩展集（`__global__/__device__/__host__`、`__shared__`、`<<<>>>`、内置变量、数学/原子/warp 原语、Cooperative Groups），命名空间前缀由 `cuda*` 换成 `hc*`；**waveSize = 64**（不是 32）。源文件含扩展语法必须用 `htcc` 编译。

## 一、执行空间标识符

| 标识符 | 语义 | 约束 |
|---|---|---|
| `__global__` | kernel 函数：设备端执行，可被 host 调用、也可被 device 调用 | **返回类型必须 void**；不能是类成员函数；默认调用异步 |
| `__device__` | device 函数：设备端执行，只能被 `__device__`/`__global__` 调用 | 与 `__global__` 不能同时修饰同一函数 |
| `__host__` | host 函数：主机端执行，只能被 host 调用 | 与 `__global__` 不能同时用；**`__device__` + `__host__` 可同时使用**（双端编译） |
| 宏 `HPCC_ARCH` | 区分 host/device 编译路径（对应 CUDA 的 `__CUDA_ARCH__`） | 未定义时按 host 编译；不可依赖未定义行为 |

- `__noinline__` / `__forceinline__` 控制内联（与 CUDA 同名）。

## 二、变量存储空间标识符

| 标识符 | 存储空间 / 作用域 | 要点 |
|---|---|---|
| `__device__` | 全局内存（设备侧）；可带常量数组 | 全局唯一，kernel 间共享；可被 host API `hcMemcpyToSymbol`/`hcMemcpyFromSymbol` 读写 |
| `__constant__` | 常量内存，只读 | 主机端写入（`hcMemcpyToSymbol`），设备端只读；全局可见 |
| `__shared__` | 线程块内共享内存（WSM） | 块内线程可见；静态或 `extern __shared__` 动态（启动时 `sharedMemBytes` 指定） |
| `__managed__` | 托管（统一）内存 | 可由 host 与 device 直接访问，由统一内存系统迁移；需要设备支持 |

## 三、内置类型与向量类型

- **半精度**：`half`、`half2`（IEEE 754 binary16 语义、指数编码、转换/算术/比较/数学函数齐全）；**bfloat16**：`hpcc_bfloat16`、`hpcc_bfloat162`（`hpcc_bfloat162` 与 `hpcc_bfloat16` 的关系同 half2/half）。
- 支持 bfloat16 的算术、比较、精度转换与数据移动、数学函数。
- **内置向量类型**：`char/short/int/long/longlong/float/double` 的向量（如 `float2/float4/int4` 等）以及 `dim3`（3 维维度类型，用于 grid/block 配置）。

## 四、内置变量

`gridDim`、`blockIdx`、`blockDim`、`threadIdx`、`warpSize`（X 系列 GPU 为 **64**）。

## 五、同步与内存序

| 类别 | 函数（文档写法） |
|---|---|
| 线程块/束内同步 | `syncthreads()`（= `__syncthreads`）、`syncwarp()`（= `__syncwarp`） |
| 内存栅栏（Memory Fence） | `threadfence()`、`threadfence_block()`、`threadfence_system()`（文档「Memory Fence 函数」章节） |
| 系统/设备同步（主机 API） | `hcDeviceSynchronize`、`hcStreamSynchronize`、`hcEventSynchronize` |
| 组内同步 | `g.sync()`、`cooperative_groups::sync(g)`（见下） |

## 六、数学、内建与特化函数（指南第 1.8 / 1.9 等节）

- 单精度/双精度数学函数、整数型数学函数；单/双精度 intrinsic（如 `__sinf`/`__expf` 类快速intrinsic，文档按单/双精度与整数分类）；类型转换 intrinsic；SIMD intrinsic。
- **半精度/bf16 函数族**：half/half2 与 bfloat16/bfloat162 的算术、比较、转换与数据移动、数学函数（数量很大，按类型分节）。
- **Warp 级**：`Warp Vote`（ballot/any/all）、`Warp Shuffle`（`shfl*` 系列）、`Warp Reduce`、`Warp Match`（`match_*`）、`Nanosleep`（`nanosleep`）、**Warp matrix（`wmma` 类矩阵片段 API）**。
- **Texture 函数**：Texture Object API（`tex1Dfetch()`、`tex1D()` 等）与 Texture Reference API；只读数据缓存区加载函数（`__ldg` 风格）；使用缓存提示的加载/存储函数。
- **时间函数**：`clock()`/`clock64()` 类。
- **Atomic 函数**：算术 `atomicAdd/atomicSub/atomicExch/atomicMin/atomicMax/atomicInc/atomicDec/atomicCAS`；位运算 `atomicAnd/atomicOr/atomicXor`；`atomicAdd_system` 等系统级变体。
- **地址空间谓词**：`isGlobal()`、`isShared()`、`isLocal()`；**地址空间转换**：`cvta_generic_to_global/shared/constant/local()` 与反向 `cvta_*_to_generic()`。
- **Alloca**：`alloca()`。
- **编译器优化提示**：`builtin_assume_aligned()`、`builtin_assume()`、`assume()`、`builtin_expect()`、`builtin_unreachable()`（有使用限制）。

## 七、异步数据拷贝（1.25）

- `memcpy_async` API（配合 `cooperative_groups::memcpy_async` / barrier 使用）；对比"没有 memcpy_async"的写法，以及流水线/双缓冲场景（与 `pipeline` 相关的 async copy）。
- 约束与语义见指南 1.25 各小节（源/目标地址空间、对齐、barrier 完成语义）。

## 八、断言、Trap、调试辅助

| 函数 | 用途 |
|---|---|
| `assert()` | 设备端断言（失败触发 trap/打印） |
| `trap()` | 主动触发 trap（调试/不可恢复错误） |
| `breakpoint()` | 调试断点 |
| 格式化输出 | `printf`-风格设备端输出；Format Specifiers 支持与限制、示例（同一 wave 内 64 线程顺序打印，wave 之间顺序不保证） |

## 九、动态 Global 内存操作（1.30）

- 设备端堆分配（`malloc`/`new`/`free`）；与 host 内存交互的 API；**Per-Thread 分配** 与 **Per-Block 分配** 模式及示例；受 `hcLimitMallocHeapSize` 限制（见 `mars-hpcc-dev-runtime` 的 `dynamic-parallelism.md`）。

## 十、执行配置与编译提示

- 启动语法：`kernel<<<gridDim, blockDim, sharedMemBytes, stream>>>(args...)`；`gridDim`/`blockDim` 可为 `dim3`。
- **Launch Bounds（启动边界）**：`__launch_bounds__(maxThreadsPerBlock, minBlocksPerMultiprocessor)` 告知编译器每块最大线程数/每 SM 最少块数，影响寄存器分配。
- **`#pragma unroll`**：循环展开提示（可带展开因子）。
- **内联汇编**：支持（有约束，见指南 1.34）。
- **C++ 语言支持**：C++98/11/14/17 及之后标准支持状态（末尾章节给出各标准特性支持表；如 `memcpy_async`/`reduce`/`scan` 需 C++11 及以上，`htcc --std=c++11`）。

## 十一、Cooperative Groups（第 2 章）

头文件：`#include <cooperative_groups.h>`，命名空间 `cooperative_groups`（常 `namespace cg = cooperative_groups;`）。需 `htcc` 正常编译；使用 `memcpy_async/reduce/scan` 且 host 编译器默认方言低于 C++11 时加 `--std=c++11`。

### 组类型
| 类别 | 类型 / 获取方式 |
|---|---|
| 隐式组 | `thread_block`（`this_thread_block()`）、`grid_group`（`this_grid()`）、`multi_grid_group`（多设备协同启动时 `this_multi_grid()`） |
| 显式组 | `thread_block_tile<N>`（`tiled_partition<N>(group)`，编译期 tile 大小）、`coalesced_group`（`coalesced_threads()`） |
| 动态划分 | `tiled_partition(group, tileSize)`（运行期）、`labeled_partition(group, label)`、`binary_partition(group, predicate)` |

- 隐式组句柄创建是集体操作：所有线程都要参与，且不要在分支内创建（可能死锁/数据损坏）；建议在内核早期统一创建并全程使用。
- 专门化的 group 编译优化更好（通用 `thread_group` 损失优化）。

### 组操作
| 操作 | 接口 |
|---|---|
| 同步 | `g.sync()`、`cooperative_groups::sync(g)`、`thread_block::sync()`（等价 `__syncthreads` 语义，粒度=块/束/组）；grid 级 `grid.sync()`；多设备 `multi_grid.sync()` |
| 查询 | `g.size()`、`g.thread_rank()`、`g.is_valid()`；block 组另有 `g.thread_index()`（blockIdx 等价）、`g.group_index()`、`g.group_dim()`、`g.dim_threads()` |
| 数据移动 | `cooperative_groups::memcpy_async(group, dst, src, size, alignment)` + `wait(group)`；`memcpy_async` 配合 barrier |
| 集体算法 | `reduce(group, ...)`、`reduce_sum(group, ...)`、`scan`/`inclusive_scan`/`exclusive_scan`、`reduce_sum`（runtime 指南示例里出现 `reduce_sum(g, temp, my_sum)`） |
| 划分 | `tiled_partition<32>(g)`、`tiled_partition(g, n)`、`labeled_partition(g, label)`、`binary_partition(g, pred)` |
| 低层硬件加速 | `thread_block_tile` 内置 shuffle（`shfl_down` 等） |

- 网格级同步必须用 **协作启动**：`hcLaunchCooperativeKernel`（运行时 API，见 `mars-hpcc-dev-runtime`）；跨设备用 `hcLaunchCooperativeKernelMultiDevice`。
- 同步/集体操作要求组内所有线程都到达同一调用点，注意分支一致性。

## 真机校准（3.10.2.6 / 2×Mars X201）

- 编译命令 `htcc -x hpcc -offload-arch native <src.cpp> -o <out> --hpcc-path=/opt/hpcc`（先 `source /etc/profile.d/hpcc.sh`）实测可用；`vectorAdd`、`dynamicParallelism` 样例均编译运行通过。
- 设备端 kernel 内读取 `warpSize` 实测返回 **64**（`hcDeviceProp.warpSize == waveSize == 64`、`hcDeviceAttributeWarpSize == 64`）；`<<<grid, block, shmem, stream>>>` 与 `blockIdx/threadIdx` 语义工作正常。
- 真机 `hcGetDeviceProperties().arch.hasDynamicParallelism == 0`，但 `dynamicParallelism` 样例（kernel 内 `child<<<...>>>(...)`）实际运行输出 `dynamic parallelism test passed`：**不要用该 arch 位判断动态并行是否可用**，以实测为准。
- X201 关键规格：104 个 MP、CC 10.0、每块共享内存 64 KiB、每块最多 1024 线程、每 SM 最多 2048 线程、每块寄存器 131072。
- 真机头文件 `/opt/hpcc/include/hcr/*.h`；`half`/`bfloat16`/`fp8` 相关类型头文件在 `/opt/hpcc/include/common/`（`hpcc_fp16.h`、`hpcc_bfloat16.h`、`hpcc_fp8.h`）。

## 常见坑

1. `__global__` 函数返回非 void / 写成类成员函数 → 编译错误。
2. 在 `if` 分支里创建隐式组句柄或调用 `sync()` → 死锁或未定义行为。
3. 把 `__shared__`/私有地址传给子内核或异步 memcpy（动态并行）→ 未定义；用 `isGlobal()` 检查。
4. 以为 wave 是 32 → 块大小/束内操作按 64 设计（`warpSize`/`waveSize=64`）。
5. 忘记 `__syncthreads()`：`__shared__` 写后读跨线程需要同步；共享内存声明 `extern __shared__` 时启动配置要传动态共享内存字节数。
6. `__constant__` 在设备端写入/运行中修改 → 非法；必须先主机写入。
7. `__launch_bounds__` 过紧导致寄存器溢出/编译失败；先看 `hcFuncGetAttributes` 的寄存器/共享内存占用。
8. 文本提取丢下划线是文档转换产物，不要按提取文本里的无下划线写法编码。

## 与其它 skills 的配合

- 运行时 API 签名/语义/枚举：`mars-hpcc-dev-runtime`
- 库函数：`mars-hpcc-dev-libraries`；集合通信：`mars-hpcc-dev-hccl`
- 性能剖析工具：`mars-hpcc-dev-profiling`

## 待验证 / 已知缺口
- [ ] hctlass/cute `make_gather_tensor` 缺口：SDK cute 无此 API——块稀疏/gather 类 kernel 需替代方案（flash-moba gather tensor 替代实证；block-sparse 同源预期复现，跨项目 ≥2 候选）；验证条件：cute API 面核验 + 替代方案口径；来源：flash-moba-mars
- [x] htcc 内联汇编约束面仅 32 位整型、不支持 64 位 `l` 寄存器约束：设备端 LDMATRIX 类操作 lane 约束 + 内联汇编 `l`/64 位寄存器约束不支持（apex group_norm/fast_layer_norm 缺口同族；AutoDock-GPU 内联 PTX mov.b64 死路→memcpy 替代同族，gpu-specs 已录）——跨项目计数 4（flash-moba / apex / AutoDock-GPU / **faiss-mars**）；规避 = memcpy / C++ 重解释 / 内建函数替代；**指令轴处置 = PTX→ROCm C++ 移植替代**（`mars-hpcc-sdk-patches recipes/ptx-rocm-cxx-substitution.md`）——**faiss-mars 规模化验证（2026-12-25/26）**：faiss/gpu 62 处 `l`-约束 PTX 经上游自带 `USE_AMD_ROCM` C++ 路径（`__builtin_nontemporal_load`/`ext_vector_type`，htcc clang 基支持）+ PtxUtils warp 原语 C++ 适配全数消解 → `libfaiss_gpu.a` 源码构建通过 + **真卡对拍闭环**（GpuIndexFlatL2 maxdist_err 5.7e-6 / 0 不匹配 + IVFFlat PASS，2026-12-26；GAPS #6/#23 转支持）；探针实证：仅 `r` 识别（l/h/f/d 全拒，probe-asm-constraint-matrix）；来源：flash-moba-mars / apex-mars / autodock-gpu-mars / faiss-mars
- [x] **htcore 64-lane warp shuffle：原始 `__shfl_*_sync` 不可用，须经 cooperative_groups（2026-12-26 faiss-mars 实证，GAPS #23 转支持）**：原始 `__shfl_*_sync` 掩码为 32 位 `unsigned int`、无法命名 64 lane → 第 32–63 lane 不纳入 shuffle（静默算错：64-lane 蝶形求和期望 2080 实得 64）或 lane 索引越界（`memory violation`）；htcc cooperative_groups 运行时**支持 64-lane `tiled_partition`**（双探针实证：原始败 64 / CG 胜 2080）。处置 = warp 内通信改走 `cg::tiled_partition<64>` 的 shfl 族（库有集中式 warp 原语头时单点改写全局生效；`tiled_partition<N>` 要求 N 编译期常量 + block 为 N 倍数；指针/half 位转整型后 shuffle）；兜底 = 64 位掩码 + width=64 六步蝶形（gpu-specs 32 位掩码裁决条目之「独立 32 组」结论与本条不冲突——彼为 32-lane 子组语义、本为 64-lane 全 warp 语义）。应用 = faiss/gpu `WarpShuffles.cuh` → GpuIndexFlatL2 + IVFFlat 真卡对拍 CPU PASS（`v1.16.1-gpu` / `v1.10.0` Release）；资产配方 = `mars-hpcc-sdk-patches recipes/htcc-warp64-cooperative-groups.md`；RAPIDS/cuGraph 等 warp kernel 移植同理适用。来源：faiss-mars
- [ ] htcc 设备端不支持 `__int128` 运算表达式：int128 × counting_iterator / 迭代器适配层实例化失败（cuml W-C1 iota-diff 墙）；cudf 同族（P11b int128 全局=0 自然检测 / P12 int128+asm 预处理器包裹）；规避 = staged CCCL 补丁 + `__HPCCCC__` 门控预处理器包裹 + 类型精确 `__builtin_trap()`（禁 `sizeof>8` 尺寸代理——gpu-specs trap 宽度纪律）；跨项目 ≥2（cuml + cudf）；验证条件：htcc int128 表达式最小 kernel 矩阵复验；来源：cuml-mars / cudf-mars；补丁仓资产：`mars-hpcc-sdk-patches` patches/cccl-iota-diff/ + recipes/cccl-int128-workaround.md（2026-12-25 入库；main 开发线平铺，验证后切 sdk-版本分支）
- [ ] htcc 不传播 `CXX/CUDA_VISIBILITY_PRESET hidden` + namespace 导出宏到目标定义：g++ 传播 DEFAULT、htcc 不传播→定义 HIDDEN，下游 cimport / 跨 TU 链接未定义（导出符号 2057→3826 实证）；规避 = CMake preset 改 default（构建侧门控）；跨项目 ≥2（cudf P86 pylibcudf 加载期墙 + cuml W-C5 namespace visibility 失效）；验证条件：最小共享库 visibility 传播探针（hidden preset × namespace 宏 × 跨 TU 引用）；来源：cudf-mars / cuml-mars；补丁仓资产：`mars-hpcc-sdk-patches` recipes/htcc-visibility-preset-fix.md（2026-12-25 入库）；**探针 probe-visibility-propagation 已建+真机取证（2026-12-25）：host-only 单 attribute 复现不触发**（htcc 与 g++ 均正确导出，定界收窄）——真实触发面待 CUDA 编译路径 / P86 原始 CMake 组合深挖，**不得据 host-only 单侧结论关闭缺口**

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
- [ ] **hcTriton `hpcc.shfl.sync` op 未注册（MLIR→LLIR 翻译层）→ 含该 op 的 Triton kernel 编译失败**（报错 `custom op 'hpcc.shfl.sync' is unknown`）：**跨项目 ≥2 复现，已晋升平台级候选**（2026-12-24 登记）——flash-kda-mars（KDA chunk intra kernel，12/12 autotune 配置全灭）+ flash-linear-attention-mars（`chunk_dplr_delta_rule` fp32/fp16、`chunk_rwkv7` fp32/bf16）。触发面 = bf16/fp32 tile 乘积 feeding `tl.trans`/`tl.dot` 的布局转换；**非 chunk 家族普遍问题**（GDN chunk 全系 kernel 编译通过，真卡实证）。无源码级稳定绕法（fp32 提升/积后置 trans/去掩码/配置裁剪均实证无效）→ 规避 = 路线选择（recurrent/单 kernel 递归/包内等价 kernel；fla 系项目走 Triton 回退或 fused_recurrent 路径）。待深挖：触发边界最小 kernel 矩阵测绘。源项目技能：`mars-hpcc-flash-kda`、`mars-hpcc-flash-linear-attention`（移植经验节有完整取证）。
