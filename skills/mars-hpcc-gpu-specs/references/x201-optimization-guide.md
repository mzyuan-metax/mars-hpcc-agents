# Mars X201 GPU 优化指南（CUDA Kernel 移植与调优）

> 对应《Metax C500 GPU Optimization Guide for CUDA Kernels》的 **Mars X201 版本**。
> 证据基准：X201 真机（2×X201，SDK 3.10.2.6 / htcc 1.0.0，`/opt/hpcc`）+《X201 通用计算 GPU 产品规格书 V02》。
> 标注约定：**【实测】**= 真机运行/编译验证；**【规格】**= 规格书标称；**【沿用】**= 沿用 C500 指南经验、X201 未单独复测。
> 同源提醒：X201 为白牌 C500（htcore1000）。规格书只列算力与板级参数，SM/寄存器/warp 等微观指标以真机 `cudaDeviceProp` 为准。
>
> **X203 说明**：X203（htcore1500）与 X201 共用同一 HTHPCC 软件栈与本文方法论；
> 微架构差异（如 i8 16×16×32 MMA 的 `__HPCC_ARCH__ >= 1500` 门控）以真机探针先行为准。

---

## 1. 定位与兼容性

X201 是 Mars 自主 GPGPU（**htcore1000** 架构），通过 HTHPCC 软件栈的 cu-bridge 兼容 CUDA 编程模型。与 CUDA/C500 相比，有三条**影响移植的硬差异**：

| 项 | Metax C500 | Mars X201 |
|---|---|---|
| 编译器 | `cucc`（`-arch=sm_80`） | **`htcc -x hpcc -offload-arch native`**（arch 名是 `htcore1000`，没有 `sm_80`） |
| Warp 宽度 | 32（与 NVIDIA 一致） | **64**（wave64） |
| 设备端架构宏 | `__CUDA_ARCH__ = 800` | **`__HPCC_ARCH__ = 1000`**；`__CUDA_ARCH__` **不会被定义** |

其余兼容面（【实测】位于 `/opt/hpcc/tools/cu-bridge/include`）：`cuda_runtime.h`、`cuda.h`、`cublas_v2.h` / `cublasLt.h`（→ hcblas）、`cudnn.h`、`nccl.h`、`cufft.h`、`cub`、`thrust`、`cutlass`、`cooperative_groups.h`、`cuda_pipeline_*`、`cuda_fp16/bf16/fp8.h`。

**不支持/需绕开**（【实测】）：
- 内联 PTX 不可用：`asm("mma.sync.aligned...")` 会让后端报 `Broken function found`；矩阵乘必须走 `hthpcc::wmma` 或 `__builtin_htc_mma_*`。
- `__dp4a` 无原生实现（见 §7）。
- `cuda_pipeline.h` 在 cu-bridge 里是空壳；要用 cp.async 类原语需 `<cooperative_groups.h>` + `<cuda_pipeline_primitives.h>`。

---

## 2. 关键规格（【规格】+【实测】）

| 项目 | 数值 | 来源 |
|---|---|---|
| 架构 | htcore1000；`cudaDeviceProp` 报 CC 10.0（cu-bridge 呈现值，非 NVIDIA 语义），`__HPCC_ARCH__=1000` | 实测 |
| SM 数 | 104 | 实测 / 规格一致 |
| 算力 | FP64 15 / 30、FP32 15 / 30、TF32 120、FP16 240、BF16 240 TFLOPS；INT8 480 TOPS（vector / matrix） | 规格 |
| 核心时钟 | 1.6 GHz（`clockRate=1600000 kHz`） | 实测 |
| Warp / 线程 | warpSize **64**；maxThreadsPerBlock 1024；maxThreadsPerSM 2048（32 warps）；maxBlocksPerSM 32 | 实测 |
| 寄存器 | 131072 × 32-bit / SM（128K），131072 / block；每线程上限 255（CUDA 约定） | 实测 |
| 共享内存 | 64 KiB / block（默认即 opt-in）、64 KiB / SM | 实测 |
| L1 | 无独立字段上报（视为与 shared 共享 64KB 阵列） | 实测 |
| L2 | 8 MiB（8388608 B）；**persistingL2CacheMaxSize = 0**（不支持 L2 持久化） | 实测 |
| 显存 | 64 GB HBM2e，4096-bit，1800 MHz，**1.8 TB/s**；可用 63.6 GiB（68283269120 B） | 规格 + 实测 |
| 常量内存 | totalConstMem 2 GiB−1；maxTexture1D 131072；2D 131072×65536 | 实测 |
| 特性位 | asyncEngineCount 2；concurrentKernels 1；cooperativeLaunch 1；managedMemory 1；unifiedAddressing 1；canMapHostMemory 1；directManagedMemAccessFromHost 0；pageableMemoryAccess 0；hostNativeAtomicSupported 0；kernelExecTimeout **0**（挂死 kernel 不会自动被杀） | 实测 |
| 互联 | 3 × MarsLink，384 GB/s 双向；Bridge 卡组 2/4 卡 | 规格 |
| 功耗/形态 | ≤350 W，2× PCIe 8-Pin（禁用 CPU 8-Pin），被动散热，0–50 °C，SRIOV 1/2/4/8 VF | 规格 |

> 无 MIG 实证：X201 对外只支持 SRIOV VF 虚拟化；C500 的 "MIG 最多 7 实例" 与 "2:4 结构化稀疏" 在 X201 规格书中未出现，也未在真机上验证，**不要按 C500 的特性清单假设可用**。

---

## 3. 内存层次优化

### 3.1 全局访存

- 峰值 1.8 TB/s。真机微基准（`/home/test/llama/probe/bw.cu`：float4、512 线程/块、416 块、128 MB、20 次、`cudaEventElapsedTime`）【实测】：
  - **只读型**（sum，4 路浮点累加）：**1465 GB/s ≈ 81.4%** 理论峰值 → 可视为 memory-bound kernel 的实测上限基准；
  - **读写拷贝**：**1097 GB/s ≈ 60.9%**（读写混合，受总线读写切换影响）。
- 合并访问、向量化原则与 A100/C500 相同：`float4` / `half2` / `__nv_bfloat162`；`bfloat162` 写法示例：

```cuda
const __nv_bfloat162* vec = reinterpret_cast<const __nv_bfloat162*>(row);
#pragma unroll 4
for (int i = tid; i < hidden/2; i += stride) {
    __nv_bfloat162 v = vec[i];
    float v0 = __bfloat162float(v.x), v1 = __bfloat162float(v.y);
}
```

- 【沿用】避免 `ldg.u8`/`ldg.i8`，改用 32/64 位读；每线程每次访存尽量 ≥ 32 字节（向量化合并）。

### 3.2 L2

- 8 MB，可复用于 attention 的 K/V tile 复用、weight 复用。
- **不能用** `cudaAccessPolicyWindow` / L2 持久化（`persistingL2CacheMaxSize=0`【实测】）。

### 3.3 Shared Memory

- **硬上限 64 KB / block**（默认值与 opt-in 值都是 65536【实测】；C500 指南注释里写的 "164 KB" 不适用于 X201）。因此：
  - `cudaFuncSetAttribute(k, cudaFuncAttributeMaxDynamicSharedMemorySize, 64*1024)` 可设，但不会超过 64 KB；
  - static + dynamic 共享内存合计 ≤ 64 KB，且要为 cub 临时存储/编译器保留留余量；
  - 用 64 KB 的 block **每 SM 只能驻留 1 个**（64 KB/SM），occupancy 见 §6。
- `cooperative_groups.h` 可用（cooperativeLaunch=1）；cluster / distributed shared memory 无证据，勿用。

---

## 4. Warp 级优化（核心差异：64 宽 wave）

- 一个 warp = 64 个 lane，从 0 到 63。**全 warp 集合操作一律用 64 位掩码**：`0xffffffffffffffffULL`（`unsigned long long`）。⚠️ **32 位掩码 `0xffffffff` 的语义须按原语区分**（真机探针实证，详表见 §4.1）：`__shfl_*_sync` / `__any_sync` 用 32 位掩码 = **独立 32-lane 子组** NVIDIA 语义（lane 0-31 与 32-63 各自成组、段相对寻址；半 warp 参与无死锁——AutoDock-GPU / cv-cuda-mars 跨项目 2/2 实证）；而 `__ballot_sync`（上 32-lane 子组全错）/ `__all_sync`（恒假）/ `__reduce_add_sync`（仅 32-lane 子组内归约）用 32 位掩码会**静默算错**——不报错，最难排查。全 warp 语义统一用 64 位掩码规避歧义。
- 经 llama.cpp 移植实测（47483 条算子测试全过）验证可用的写法【实测】：`__shfl_sync(mask64, v, src, 64)`、`__shfl_xor_sync(mask64, v, off, 64)`、`__shfl_up_sync(mask64, v, delta, 64)`；`ggml_cuda_thread_mask_t = uint64_t`。

**Warp 归约（64 宽，6 步）**：

```cuda
__device__ __forceinline__ float warp_reduce_sum(float v) {
    #pragma unroll
    for (int off = 32; off > 0; off >>= 1) {
        v += __shfl_xor_sync(0xffffffffffffffffULL, v, off, 64);
    }
    return v;
}
// 通用：ReductionOp 仿 C500 指南的 WarpAllReduce，但起点 32、6 步、mask 64 位
template <template <typename> class ReductionOp, typename T>
__device__ __forceinline__ T WarpAllReduce(T v) {
    #pragma unroll
    for (int mask = 32; mask > 0; mask /= 2) {
        v = ReductionOp<T>()(v, __shfl_xor_sync(0xffffffffffffffffULL, v, mask, 64));
    }
    return v;
}
```

- `__ballot_sync(mask64, pred)` 返回 64 位掩码（`unsigned long long`），popcount 用 `__builtin_popcountll`（注意：`__popcll` 在 htcc 里只在设备端可用【实测】）。
- 需要 32 宽的"半 warp"子归约时：shfl 接口带 `width` 参数（`__shfl_xor_sync(mask, v, off, 32)`）存在；该组合未在最终日志单独验证数值，**首次使用时请写自检**。
- **上游 32-lane 硬编码代码的适配模式（跨项目晋升——AutoDock-GPU + cv-cuda-mars 2/2 实证，正文晋升 2026-12-24 用户批准）**：上游 CUDA 代码常带 32-lane warp 假设，典型形态：① warpmask/warpbits 运行时常量硬编码 31/5（单点设置）；② `__shfl_sync/__any_sync(0xffffffff)` + `^1..^16` 五步 XOR 蝶形归约（32-lane 假设）；③ 两级归约 warp 槽数组 `[32]` + `blockDim.x/32` + "warp 0 收尾"；④ `__CUDA_ARCH__==NNN` 条件编译。**适配策略二选一**：**A 保 32 组语义**——warp 逻辑零改动（warpmask=31/warpbits=5 原样、REDUCE 五步蝶形原样），依赖 `__shfl_sync(0xffffffff)`=独立 32 组真机实证（AutoDock-GPU 策略 A 真卡验证通过：5 系统+4 参考 .dlg 结果级对拍 1stp 全局最小差 ≤0.02 kcal/mol、REPRO 100/100；cv-cuda-mars 同结论）；**B 64-lane 全适配**——warpmask/warpbits 改 63/6、蝶形加第 6 步 `^32`、掩码用 `0xffffffffffffffffULL` + `width 64`（本文 §4 已实测模式，llama.cpp 47483 算子实测）。半 warp 参与（如仅 warp 0 收尾分支）的 `__shfl_sync` 收敛语义为最敏感点（AutoDock 实证半 warp 无死锁值正确），移植前真机自检；`__CUDA_ARCH__==750` 条件在目标工具链自然走 #else 分支（launch_bounds minBlocks 被忽略=良性）。补充（AutoDock-GPU 实测）：设备侧真正的移植改动常不在 warp 面——内联 PTX mov.b64（htcc asm 仅 32 位整型→memcpy 替代）、遗留 `ulong` typedef→uint64_t、死依赖 curand 摘除、`__constant__` ToSymbol/FromSymbol 经兼容层直接可用。
- `__vsub4`、`__vcmpne4`、`__byte_perm`、`__ffs/__clz/__brev/__mul24`、`__hmax2/__hmin2` 原生可用【实测】。

### 4.1 ballot / redux / all / 掩码语义（warp64 关键——cudf-mars W7 真机实证）

> 来源：cudf-mars W7 深层 kernel 正确性攻克（Mars GPU，htcore1000，SDK 3.10.2.6，真机探针
> 实证）。**这是「每 32-lane 写一个 word / 做集合操作」类 kernel（bitmask 打包、validity 掩码、
> warp 聚合、归约）移植到 warp64 硬件的头号坑**——32 位掩码原语在 64-lane warp 上静默算错。

| 原语（32 位掩码 `0xFFFFFFFF`） | warp64 实测语义 | 后果 |
|---|---|---|
| `__shfl_down/xor/up_sync(0xFFFFFFFF, v, off)` | **独立 32-lane 子组**内 NVIDIA 语义（lane 0-31 与 32-63 各自成组；边界 lane 31/63 返自身） | 32-lane shuffle 集合**可用**（映射到硬件子组） |
| `__ballot_sync(0xFFFFFFFF, pred)` | **低 32 位恒反映 lanes 0-31 的谓词**；lanes 32-63 拿不到自己的谓词（也得到 0xffffffff 类的低半值） | **上 32-lane 子组的 ballot 全错** |
| `__all_sync(0xFFFFFFFF, pred)` | **恒假**（即使掩码内所有 lane 谓词为真；实测应 1 得 0） | all 聚合不可用 |
| `__any_sync(0xFFFFFFFF, pred)` | 正常 | 可用 |
| `__reduce_add_sync(0xFFFFFFFF, v)` | **按 32-lane 子组归约**（lane0 得 Σ(子组0)、lane32 得 Σ(子组1)，不跨 32/64） | 全 warp 归约错 |

**正确做法（warp64）**：
- **64 位掩码 + 64 位返回值**：`unsigned long long b = __ballot_sync(0xFFFFFFFFFFFFFFFFull, pred)`
  → bit k = 硬件 lane k 的谓词（全 lane 得到同一 64 位值）【实测可用，llama.cpp 移植 47483 算子
  全过同源】。`__shfl_*_sync(0xFFFFFFFFFFFFFFFFull, v, off, 64)` 同理（6 步归约 32→1）。
- **bitmask 打包 / validity 类 kernel**（每 32 lane 写一个 32-bit word 的模式，如 cudf
  `valid_if_kernel`）：32 位 ballot 会让**上 32-lane 子组 leader 写错 word**（奇数 word 全损）。
  修式：改 64 位 ballot，硬件 warp 的 **lane0 与 lane32 两个子组 leader 各写自己的 32-bit word**
  （`ballot64 & 0xFFFFFFFF` / `ballot64 >> 32`，leader 判据 `threadIdx.x % 32 == 0` 不变）。
  cudf-mars P87（`valid_if.cuh`）即此修，真机 n=1…65537 全尺寸匹配 CPU。
- **全 warp 归约**：用 64 位掩码 shfl/redux（6 步），或 shared memory + `__syncthreads`（整 block
  正确【实测】）；勿依赖 32 位 redux 跨 64 lane。
- **诊断范式**：设备端结果 vs host 转换分离取证（`to_numpy`/`to_cupy` 对拍 `to_pandas`）可快速
  区分「kernel 计算错」与「host 转换/打包错」；逐 kernel 独立设备探针（控制组 manual kernel +
  原语直测 + 修复方案 vs CPU 参考）是 warp64 正确性攻克的有效范式。
- ⚠️ **`warpSize` 仅报告值（=64）**；32 位掩码原语的硬件同步粒度仍是 32 lane。勿以 `warpSize`
  推断掩码语义。`__CUDA_ARCH__` 不定义（用 `__HPCC_ARCH__=1000` / `__HPCCCC__`）。

---

## 5. Block 级优化

- `__syncthreads()` 正常；block 内 warp 数 = `blockDim.x / 64`（512 线程 = 8 warp，1024 = 16 warp）。
- **cub 可用**【实测】：头在 `/opt/hpcc/include/cub/cub.cuh`（**不在** cu-bridge 目录），编译需加 `-I/opt/hpcc/include`。`cub::BlockReduce<float, 512>` 编译通过：

```cuda
#include <cub/cub.cuh>
template <class Op, typename T, int BLOCK>
__device__ __forceinline__ T BlockAllReduce(T val) {
    typedef cub::BlockReduce<T, BLOCK> BR;
    __shared__ typename BR::TempStorage tmp;
    __shared__ T bcast;
    T r = BR(tmp).Reduce(val, Op());
    if (threadIdx.x == 0) bcast = r;
    __syncthreads();
    return bcast;
}
```

- 若不想引入 cub：两级归约（warp 归约 → shared 数组 → 第一个 warp 再归约），注意 shared 归约段只覆盖 `blockDim.x/64` 个 warp 项，且 ≤ 64。

---

## 6. Occupancy 调优

| 资源 | X201 实测值 | 换算 |
|---|---|---|
| 线程/SM | 2048（32 warps × 64） | 满占用 = 2 个 1024 线程块 或 4 个 512 线程块 |
| 寄存器/SM | 131072 | 2048 线程 → 64 regs/thread；1024 线程 → 128；512 线程 → 256（上限 255） |
| 共享内存/SM | 64 KiB | 用 32 KB/block → 2 blocks/SM；用 48 KB → 1 block；用 64 KB → 1 block |
| block 数/SM | 32 | 64 线程小 block 才能打满 32 个/SM |

- **默认线程数**：512（16 个 64-lane warp 里实际 8 个 warp）。归约/softmax 用 512；element-wise 256–512；attention 512（受 shared 限制）。1024 线程仅当寄存器 ≤128 且 shared ≤64 KB 时考虑。
- **Grid 大小**：尽量取 104 的倍数（`num_blocks = ((n + 103) / 104) * 104`），但注意尾块负载均衡，可用 `grid-stride loop`（`bw.cu` 的写法即可跑出 81% 读带宽）。
- `__launch_bounds__(512)` 在 htcc 下可用【实测】。
- 多卡：真机 2 卡；单进程可用 `cudaSetDevice`/`CUDA_VISIBLE_DEVICES` 选卡。注意真机可能被他人占用（曾遇 GPU0 被 `vllm-omni` 占用 39 GB，导致 queue 创建超时）——选卡前先 `ht-smi`。

---

## 7. 精度与 Tensor Core（MMA）

X201 htcore1000 的矩阵乘能力【实测，`probe/mma_feature_matrix.cpp` + 布局探针】：

| 指令 | 形状 | X201 状态 |
|---|---|---|
| f16 | 16×16×16 | ✅ `__builtin_htc_mma_16x16x16f16` / `wmma 16,16,16` |
| bf16 | 16×16×16 | ✅ `__builtin_htc_mma_16x16x16bf16` / `wmma` |
| tf32 | 16×16×8 | ✅ `__builtin_htc_mma_16x16x8tf32` / `wmma tf32` |
| i8 | 16×16×16 | ✅ `__builtin_htc_mma_16x16x16i8` / `wmma` |
| i8 | **16×16×32** | ❌ **不支持**（htcore1000；clang 头 `__clang_hpcc_mma_functions.h` 以 `__HPCC_ARCH__ >= 1500` 门控） |
| f64 | 16×16×4 | builtin 存在（`__builtin_htc_mma_16x16x4f64`），未测 |

- 两种编程接口：
  1. **WMMA 风格**：`#include <__clang_hpcc_mma_functions.h>`，`namespace wmma = hthpcc::wmma;`，fragment / `load_matrix_sync` / `mma_sync` / `store_matrix_sync` 与 CUDA wmma 同形（16×16×16 f16/bf16/i8、16×16×8 tf32）。
  2. **底层 builtin**：`__builtin_htc_mma_<shape><type>(a, b, c)`，操作数是按 lane 打包的寄存器向量；布局为每 lane 持 4 个 C 元素（16×16 / 64 lane = 4），索引规则 `D[4*(l/16)+u][l%16]` 与 AMD CDNA MFMA 同构【实测：256/256 逐元素一致】。
- **warp 64 语义**：一条 16×16×16 MMA 由整个 64-lane wave 协作完成（每 lane 4 个累加器）。不要按 NVIDIA m16n8k16 的 32-lane 假设去写。
- 实测吞吐（`probe/mars_mma_bench`：208 blocks × 20000 次，单指令循环、无 K 维流水调优）【实测】：

| 数据类型 | 实测 | 规格峰值 | 占比 |
|---|---|---|---|
| FP16 MMA | 105.1 TFLOP/s | 240 TFLOPS | 43.8% |
| BF16 MMA | 116.1 TFLOP/s | 240 TFLOPS | 48.4% |
| INT8 MMA | 216.6 TOPS | 480 TOPS | 45.1% |

  → 说明 GEMM 类 kernel 有 ~105–116 TFLOP/s 的可达下限；做好 K 维流水/双缓冲（cp.async 或寄存器预取）后可继续逼近峰值。**TF32 未测**。
- **int8 乘累加的特殊点**：`__dp4a` 在 X201 无原生实现（探针 0 命中；llama.cpp shim 用 `ext_vector_type(4) signed char` 写了软件 dp4a，数值正确但吞吐低）。**量化类 kernel 优先用 i8 16×16×16 MMA 或把 4 字节点积展开到 f16/bf16 MMA，不要依赖 `__dp4a`。**
- **内联 `mma.sync` PTX 编译不过**（后端崩溃），不要照搬 NVIDIA 手写 PTX 的 GEMM 模板；`cutlass` 头在 cu-bridge 内，是否可在 htcore1000 上完整编译未验证。
- 精度选择建议（沿用 C500 经验）：训练/推理高动态范围用 BF16；需要精度且要快用 TF32（16×16×8）；FP16 注意溢出；INT8 用于量化推理。
- **INT4 量化支持**：AWQ、W4A16、GPTQ-INT4 已支持——INT4 权重 kernel 的乘累加同样落到 i8/f16 MMA 路径（权重反量化到计算精度），无专用 INT4 MMA 假设。

---

## 8. 编译与构建（对照 C500 的 `cucc -arch=sm_80` / `build.toml`）

```bash
source /etc/profile.d/hpcc.sh    # HPCC_PATH=/opt/hpcc，PATH 含 htcc，LD_LIBRARY_PATH=/opt/hpcc/lib

# 单文件算子（等价 C500 指南的 cucc -std=c++17 ./op.cu -o op -lcudart）
htcc -x hpcc -offload-arch native -O3 -std=c++17 \
  --hpcc-path=/opt/hpcc \
  -I/opt/hpcc/tools/cu-bridge/include \
  -I/opt/hpcc/include \
  -I/opt/hpcc/include/hcblas \
  my_kernel.cu -o my_kernel \
  -L/opt/hpcc/lib -lruntime_cu -lhcblas -lhcblasLt
```

要点（全部【实测】）：
- `-offload-arch native` 等价于 `--offload-arch=htcore1000`（X201 上解析结果；X203 为 htcore1500）。
- `--offload-arch=sm_80` 报 `invalid target ID: sm_80 (A target ID is a processor name, e.g. 'htcore1000')`；`-arch=sm_80` 报 unknown argument —— **C500 的 `-arch=sm_80` 不能照抄**。
- 链接库：`-lruntime_cu` 必需；用到 hcBLAS 再加 `-lhcblas -lhcblasLt`；用到 dlopen 加 `-ldl -lpthread`。用 `htcc` 链接（它负责设备 fatbin 注册），不要用裸 `g++` 链接含设备代码的 `.o`。
- `-I/opt/hpcc/include` 用于 cub/thrust；`-I/opt/hpcc/include/hcblas` 在包含 `cublasLt.h`（cu-bridge wrapper）时必需。
- **架构宏**：设备端 `__HPCC_ARCH__ == 1000`（X203 为 1500）；`__CUDA_ARCH__` **未定义**（设备代码里 `#ifdef __CUDA_ARCH__` 为假）。移植旧 CUDA 代码时：
  - 推荐把 `#if __CUDA_ARCH__ >= 800` 这类条件改为 `#if defined(__HPCC_ARCH__) || ...` 或按能力直写；
  - 若确实需要 `__CUDA_ARCH__`（如 llama.cpp ggml-cuda 的分支判断），可自行 `-D__CUDA_ARCH__=<值>`，但它在 host/device 两个 pass 都生效，需评估副作用。
- cp.async 类原语：

```cuda
#include <cuda_runtime.h>
#include <cooperative_groups.h>
#include <cuda_pipeline_primitives.h>   // 注意：cuda_pipeline.h 在 cu-bridge 是空壳
// __pipeline_memcpy_async(&s[tid], &g[tid], 4); __pipeline_commit(); __pipeline_wait_prior(0);
```
  编译通过【实测】，**功能/数值未在真机回归**，首次使用请写自检（尤其 `size_and_align` 取 16 字节时）。

对应 C500 `build.toml` 的字段没有直接等价物（X201 没有 `sm_80` 这种 capability 名）：CMake/构建系统若要描述目标，写 `offload-arch = htcore1000`（X203 写 `htcore1500`）。

---

## 9. X201 特有注意事项（移植/优化踩坑清单）

| 项 | 说明 | 依据 |
|---|---|---|
| warp 64 假设 | 32-lane 掩码 / 只归约 5 步 / `lane < 32` 判断都会静默错 | 实测 |
| `__CUDA_ARCH__` | 不定义；用 `__HPCC_ARCH__=1000` | 实测 |
| 内联 PTX | `mma.sync` asm 编译崩溃 | 实测 |
| `__dp4a` | 无原生；软件实现或换 i8 MMA | 实测 |
| i8 16×16×32 MMA | htcore1000 不支持 | 实测 |
| L2 持久化 | `persistingL2CacheMaxSize=0`，API 不可用 | 实测 |
| 共享内存 | 64 KB 硬上限（block 与 SM 均同） | 实测 |
| 原子操作 | 尽量不用（C500 指南经验；X201 `hostNativeAtomicSupported=0`，设备端原子存在但吞吐低） | 沿用 + 实测字段 |
| 8 位 load | `ldg.u8/i8` 避免，改 32/64 位读 | 沿用 |
| 动态并行 | prop 报 `hasDynamicParallelism=0`，但官方样例 `dynamicParallelism` 能跑 → 该字段不可信 | 实测 |
| VMM | cu-bridge 头有 `cuMemCreate/Map`，但未经真机验证；llama.cpp 移植用 `GGML_HIP_NO_VMM` 绕开 | 实测 |
| API 缺口 | `hcDeviceGetLuid` 未导出（链接失败）；`reservedSharedMemPerBlock` 属性查询返回 invalid argument | 实测 |
| kernel 挂死 | `kernelExecTimeoutEnabled=0`：不会自动超时，需手动 `kill -9`（同 C500 指南做法） | 实测 |
| 共享机器 | GPU 可能被他人进程占用（`ht-smi` 看进程），用 `CUDA_VISIBLE_DEVICES` 选卡 | 实测 |
| 多卡 P2P | 2 卡真机；卡间 MarsLink 384 GB/s；`cudaDeviceCanAccessPeer` 行为未验证，拷贝前自测 | 规格 + 未验证 |

---

## 10. 性能预期与已验证基线（【实测】，2026-12-18/19 真机）

| 负载 | 指标 | X201 实测 | 备注 |
|---|---|---|---|
| 显存只读 sum | GB/s | 1465（81.4% 峰值） | float4 / 512 线程 / 416 块 / 128 MB×20 |
| 显存拷贝 | GB/s | 1097（60.9% 峰值） | 同上 |
| FP16 MMA 16×16×16 | TFLOP/s | 105.1 | 208 块×20000 次微基准 |
| BF16 MMA 16×16×16 | TFLOP/s | 116.1 | 同上 |
| INT8 MMA 16×16×16 | TOPS | 216.6 | 同上 |
| llama.cpp（Qwen3-0.6B Q4_K_M，2 卡切层） | tok/s | **144.6**（CPU 基线 95–98） | 贪心 32 tokens，输出与 CPU 逐字一致 |
| ggml `test-backend-ops` | 用例 | 47483 通过 / 0 失败 | 含 MUL_MAT 5831、MUL_MAT_ID 3212、FLASH_ATTN_EXT 9142、SSM_SCAN 112、GATED_DELTA_NET 216 |

**基线口径（2026-12-24 确立）**：项目性能基线以 **Mars SDK 自带算子库（hcBLAS / hcDNN / HCFLASH 等）同 shape / dtype / 精度 / 卡数下的真卡实测**为第一参照；CPU 基线（如 llama.cpp 行）仅作功能一致性辅助，不作平台性能基线。**基线不是上限**——SDK 算子库往往仍有优化空间（host dispatch 配置、per-shape 表、grid layout、warp64 语义、htcore MMA 分块、HCCL 编排、融合减访存等），达到 SDK 基线后仍须评估是否存在提升空间，详见 `mars-hpcc-github` §6A.15。

---

## 11. Profiling

- 系统级：`ht-smi`（3.100.2：GPU-Util、功率、温度、显存、进程、P-state），`ht-diagease` / `ht-exporter`（见 `mars-hpcc-dev-overview`）。
- Kernel 计时：`cudaEventElapsedTime` 实测可用（本指南的带宽/MMA 基准均用它）。C500 指南提到的 McTrace / cycle trace 工具在 X201 上的对应物未验证；`cudaEvent` + 自写微基准是目前可靠的量化手段。
- 排障顺序沿用 C500 指南：先确认是否运行成功（无错误/崩溃/OOM/挂死，5 分钟不退出则 `kill -9`），再校精度，最后看性能是否达标。

---

## 12. 最佳实践汇总

1. **Warp 是 64**：mask 用 `0xffffffffffffffffULL`，归约 6 步（32→1），每 lane 4 个 MMA 累加器。
2. **访存合并 + 向量化**（float4 / bf16x2）；目标带宽：读 ≥ 80%（实测 1465 GB/s），copy ≥ 60%。
3. **每线程每次访存 ≥ 32 字节**；避免 8 位 load，用 32/64 位读。
4. **Shared ≤ 64 KB**（block 与 SM 同额）；大 tile 会直接把 occupancy 压到 1 block/SM。
5. **默认 512 线程/块**；1024 线程需寄存器 ≤ 128；grid 取 104 的倍数或 grid-stride。
6. **矩阵乘走 wmma / `__builtin_htc_mma_*`**，不要写 PTX；X201 没有 i8 16×16×32，`__dp4a` 是软件模拟。
7. **尽量不用 atomic**（沿用 C500 经验）。
8. **用 `__HPCC_ARCH__` 做架构条件编译**，`__CUDA_ARCH__` 不自动定义。
9. **编译架构写 `-offload-arch native` 或 `htcore1000`**（X203 为 `htcore1500`）；`sm_80` 非法。
10. **自测先行**：用 `cudaEvent` 做 microbench、用参照实现对拍；cp.async / P2P / VMM 这类未回归特性先写小自检。
11. **真机共享**：先 `ht-smi` 看占用，`CUDA_VISIBLE_DEVICES` 选空闲卡。
12. **量化 kernel**：AWQ / W4A16 / GPTQ-INT4 走 i8/f16 MMA 反量化路径；不依赖 `__dp4a`。

---

## 13. C500 vs X201 速查对照

| 维度 | Metax C500 | Mars X201 |
|---|---|---|
| 架构目标 | sm_80（CC 8.0） | htcore1000（prop 报 CC 10.0） |
| 编译器 | cucc | htcc（`-x hpcc`） |
| Warp | 32 | **64** |
| SM / 核 | 104 / 6912 | 104 / （规格书未列核数） |
| 寄存器/SM | 64K | **128K** |
| Shared/SM | 64 KB（可配 32 KB L1） | 64 KB（L1 无独立字段） |
| L2 | 8 MB | 8 MB（无持久化） |
| 带宽 | 1.55–2.0 TB/s | 1.8 TB/s（实测读 1.47 / copy 1.10 TB/s） |
| FP16/BF16/INT8 峰值 | —（未列） | 240/240 TFLOPS、480 TOPS |
| i8 16×16×32 | （C500 指南未涉及） | ❌ 不支持 |
| MIG / 2:4 稀疏 | 支持（指南声称） | 无实证（仅 SRIOV VF） |
| 设备端架构宏 | `__CUDA_ARCH__` | `__HPCC_ARCH__`（`__CUDA_ARCH__` 未定义） |

---

---

## 14. Host 侧 dispatch 调优：kernel 配置选择与 grid 布局（2026-12-24 真卡实测）

> 来源项目：`flash-attention-mars`（FA2 移植）在 htcore1000 上的实测调优。结论具有跨库通用性：
> **在动 device kernel 代码之前，先确认预生成的 host dispatch 默认档位是否最优。**

### 14.1 模式与收益（实测）

| 调优维度 | 做法（纯 host 层） | htcore1000 注意力实测收益 | 适用条件 / 回退 |
|---|---|---|---|
| 前向 tile config（`block_m, block_n, k_nwarps`） | 按 head_dim/seqlen/causal 选已预生成 kernel traits（如 m64n64 4w → m128n64 4w），env 可覆盖 | d=128 峰值 102.3 → **140.3–140.9 TFLOPS（+38%）**；d=64 93.9 → **110.8（+18%）**；单 config 在 24 形状点中 22 个最优 | 仅限**已预生成**且 host `run_flash_*_template` 已实例化的 config；env 设回旧 config 即回退 |
| grid 维度顺序（`block_type` / `gtype`） | 改变 grid 的 `(batch, head, m_block)` 维度排布顺序（0..5 枚举） | `block_type=4`（`(b,h,m)`）平均 **111.2 vs 101.9 TFLOPS（+9.3%）**，causal 形状收益最大（d=128 c1 S1024 79.3→101.9） | 纯 launch grid 映射变化，输出数值精度不变（已验证 fp16/bf16 对拍 PASS）；env 可改回 |
| per-shape tuning table | 用 `table[(headdim, seqlen, causal, dtype)] -> cfg` 覆盖个别次优点，env override 优先级最高 | 剩余 2/24 点（d=64 大 S）由 m128n128 再提 ≤1% | env 覆盖永远排在表之前，便于线上回滚 |
| 反向 tile config | 反向预生成 config 较少时（如每 dim 2 个），同样需实测切换而非沿用默认 | d=128 m32n64→**m32n128 8w**：fwdbwd +23%~+36%；d=64 m64n64→**m16n128 4w**：+12% | 改默认后必须重跑梯度精度门禁（与旧 config 逐位对比） |

### 14.2 方法论与踩坑（通用结论）

1. **host 迭代快**：改 dispatch 头文件或 `flash_launch_parameter` 只重编 host 静态库 + 链接扩展（分钟级），
   不用重编数百个 device kernel TU——适合先快速扫参找到收益，再决定是否改 kernel 本体。
2. **禁止盲加未实例化 config**：kernel 预生成 `.cpp` 与 host `run_*_template` 包装 `.cpp` 可能**数量不一致**
   （实例：hdim64 的 fwd splitkv kernel 只生成了 2 个 tile 配置，而其余 3 个仅有普通 fwd 模板）。
   只改 `switch` 加分支会导致链接期 `undefined symbol`（表现为 `import` 扩展 `.so` 失败而非编译失败）。
   扫描前取「kernel 实例化集合 ∩ host run 模板实例化集合」。
3. **粗测会误判默认值**：grid 布局早期只测 6 个点曾得出「原默认最好」的错误结论；改为**全 24 形状网格 +
   每点多次取中位/最小**后，发现另一档平均快 9%、causal 快 25%。共享机器有 ±2–5 TFLOPS 噪声，**对比实验
   必须同机同次、交替或紧邻计时**，避免跨时段把机器负载波动当成调优收益。
4. **split-KV 路径先探活再调优**：htcore1000 上开源 FA2 的 `flash_fwd_splitkv_kernel` 在**所有 config**（含原默认）
   下触发 `Xnack Error/ATU Fault (0x8)`（illegal memory access，会污染进程 GPU 上下文导致后续同进程用例级联报错，
   每个 config 应在独立子进程跑）；而 SDK 的 HCFLASH 库（`libhcFlashAttn.so`）在 kvcache 路径的 split-KV 正常。
   **区分「kernel 路径不可用」与「参数没调好」——cfg0 基线若同样 trap，即为平台/kernel 缺陷，不是调优问题。**
5. **进程隔离跑危险探针**：每个待测 config / grid 模式在独立 Python 子进程执行并捕获 trap 日志；一旦某 config
   触发 device trap，后续测量须重新起进程，避免上下文残留。

## 附：本指南依据的真机探针与日志

- 设备属性：`/home/test/llama/probe/devprops.cu` → `devprops`（§2 全部实测值）
- 带宽基准：`/home/test/llama/probe/bw.cu` → `bw`（§3.1 / §10）
- 架构宏：`/home/test/llama/probe/p_arch.cu` → `p_arch`（`__CUDA_ARCH__=0`, `__HPCC_ARCH__=1000`）
- MMA 能力/布局/吞吐：`probe/mma_feature_matrix.cpp`、`probe/mars_mma_probe2.cpp`、`probe/mars_mma_bench.cpp`（日志 `probe/mma-probe-2026-12-18.log`、`probe/probe-results-2026-12-18.log`）
- 端到端：`/home/test/llama/gen_demo` + `logs/gen_demo_gpu.log` / `gen_demo_cpu.log`