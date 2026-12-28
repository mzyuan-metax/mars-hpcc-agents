---
name: mars-hpcc-dev-libraries
description: Mars HTHPCC 计算库/算子库合集：hcBLAS、hcDNN、hcFFT、hcRAND、hcSOLVER、hcSolverIT（AMGX 风格迭代求解器）、hcSPARSE、hcCUB、hcThrust、hcEigen、hcFaiss、hcJPEG、hcDF、hcPy、HCFLASH（原生 flash-attention 内核库）。每个库的定位、头文件/链接、数据布局与命名约定、主要 API 索引与常见坑，并指向对应手册摘要。触发词：hcBLAS、hcDNN、hcFFT、hcRAND、hcSOLVER、hcSPARSE、hcCUB、hcThrust、hcEigen、hcFaiss、hcJPEG、hcDF、hcPy、HCFLASH、libhcFlashAttn、mha_fwd、mha_bwd、hcdnn、hcblasGemm、hcfftPlan。
---

# mars-hpcc-dev-libraries —— HTHPCC 计算库总览

所有库随 HTHPCC SDK 安装到 `/opt/hpcc`：头文件 `/opt/hpcc/include/...`，库 `/opt/hpcc/lib/`，编译时设置 `HPCC_PATH=/opt/hpcc` 并用 `htcc` 链接。各库详细摘要见 `references/<lib>.md`（概述 + 大纲 + API 符号索引）。

## 选型表

| 库 | 对应 CUDA 生态 | 定位 | 头文件/库（文档所见） | 详细 |
|---|---|---|---|---|
| **hcBLAS** | cuBLAS | 稠密线性代数 BLAS：Level1/2/3、batched/strided-batched、BLAS-Like 扩展（geam/dgmm/getrfBatched/matinvBatched/gemmEx…）、hourglass C99 API | 链接 `-lhcblas`（库名以 `/opt/hpcc/lib` 为准）；类型 `hcblasHandle_t`、`hcblas_int`、`hcblas_half`、`hcComplex` | `references/hcblas.md` |
| **HCFLASH** | FlashAttention / FlashAttention-2 | 原生 flash-attention 注意力内核（forward/backward/varlen/kvcache，split-KV，原生 htcore kernel，torch 无关 C API） | `/opt/hpcc/include/flash_attn/flash_attn.h`；`libhcFlashAttn.so`（随 SDK hcflashattn deb 分发，~1.5GB 含全量实例化） | 见下文 HCFLASH 要点（C API 实测） |
| **hcDNN** | cuDNN | 深度神经网络算子：推理/训练、CNN/RNN/CTC/归一化/激活/池化/张量变换等；API 按 `hcdnn_ops_infer`、`hcdnn_ops_train`、`hcdnn_cnn_infer`、`hcdnn_cnn_train`、`hcdnn_adv_infer`、`hcdnn_adv_train` 分模块 | `hcdnn.h` / `hcdnn_ops_infer.h` 等；`hcdnn*` 前缀 | `references/hcdnn.md` |
| **hcFFT** | cuFFT | 1D/2D/3D FFT、批量、实数/复数变换（`hcfftReal`/`hcfftComplex` 等） | `hcfft.h` 类；`hcfftHandle`、`hcfftPlan*`、`hcfftExec*` | `references/hcfft.md` |
| **hcRAND** | cuRAND | 伪随机/准随机数：XORWOW、MRG32k3a、MTGP32、Philox_4x32_10；主机 `hcrand.h` + 设备 `hcrand_kernel.h`；均匀/正态等分布 | `libhcrand.so` / `libhcrand_static.a`，`include/hcrand/hcrand.h` | `references/hcrand.md` |
| **hcSOLVER** | cuSOLVER | 稠密 LAPACK 类：LU/QR/SVD/LDLT、三角求解、特征值；`hcsolverDN`（单卡，legacy + 新式）、`hcsolverSP`（稀疏 QR）、`hcsolverMG`（多 GPU，**当前版本不支持**）；基于 hcBLAS+hcSPARSE | `libhcsolver`；`hcsolverDn*`/`hcsolverSp*` | `references/hcsolver.md` |
| **hcSolverIT** | AMGX | 稀疏线性系统**迭代求解器与预条件子**：经典/聚合 AMG、Gauss-Seidel/Jacobi、Chebyshev、Krylov（CG/GMRES 变体）、不完全 LU、PCG 等 | `amgx_c.h` 风格接口；`HCSOLVERIT_*`（initialize/finalize/solve/RC/Mode…） | `references/hcsolverit.md` |
| **hcSPARSE** | cuSPARSE | 稀疏矩阵 BLAS：COO/CSR/CSC/BSR/BSRX 格式、格式转换、SpMV/SpMM、预处理、重排序、辅助函数；`hcsparseStatus_t` | `hcsparse.h`、`hcComplex.h`、`library_types.h`；`hcsparse*`、`hcThomas` | `references/hcsparse.md` |
| **hcCUB** | CUB | 块/束/设备级并行原语模板库：WarpExchange/Load/MergeSort/Reduce、BlockLoad、DeviceHistogram/MergeSort/Reduce/Scan… | 头文件模板（`<cub/cub.cuh>` 风格） | `references/hccub.md` |
| **hcThrust** | Thrust | STL 风格并行算法与迭代器：copy/transform/reduce/sort/scan/…；执行策略 | 头文件模板 `thrust/*.h` | `references/hcthrust.md` |
| **hcEigen** | Eigen | 纯头文件线性代数；启用 GPU：在包含 Eigen 头文件**之前**定义宏 `EIGEN_USE_GPU`；头文件位于 `/opt/hpcc/include/Eigen` 与 `unsupported/Eigen` | `references/hceigen.md` |
| **hcFaiss** | Faiss | 向量检索：IVF/LSH/PQ/HNSW 等索引；Python/C++ 接口；可编译源码补丁 | `references/hcfaiss.md` |
| **hcJPEG** | nvJPEG | JPEG 解码/编码：Baseline & Progressive、色度子采样 4:4:4/4:2:2/4:2:0/4:4:0/4:1:1/4:1:0；解码输入主机内存、输出设备内存；支持用户自定义内存分配器；多 GPU | `hcjpeg*`（如 `hcjpegGetProperty`、`hcjpegGetHpccrtProperty`） | `references/hcjpeg.md` |
| **hcDF** | cuDF/pandas | GPU DataFrame：API 类似 pandas（load/join/agg/filter 等）；`hcDF-c` C++ 库；`Dask-hcDF` 分布式 | Python 包 `hcdf`（文档示例 `import hcdf`）；依赖 hcPy、pyarrow 等 | `references/hcdf.md` |
| **hcPy** | CuPy/NumPy | NumPy 兼容的 GPU 数组库：ndarray、dtype、广播/索引、当前设备/流、数据传输、CPU/GPU 无关代码、自定义 kernel（ElementwiseKernel/RawKernel/ReductionKernel） | 文档示例 `import cupy as cp`（CuPy 兼容模块名），请以实际包为准 | `references/hcpy.md` |

## 通用约定

- **命名空间前缀**：`cuda*`→`hc*`，`cudaMalloc`→`hcMalloc`，`cublas*`→`hcblas*`，`cudnn*`→`hcdnn*`，`cufft*`→`hcfft*`，`curand*`→`hcrand*`，`cusolver*`→`hcsolver*`，`cusparse*`→`hcsparse*`；类型后缀 `_t` 保留。注意部分函数用 **驼峰+前缀**（`hcblasGemmEx`、`hcdnnActivationForward`、`hcfftCreate`），部分用**模板占位**（`hcblas<t>gemm`、`hcsolverDn<T>gesv`、`hcdnn` 文档里的 `hcdnn` 泛型）。
- **流**：库句柄通常绑定流（`hcblasHandle_t` + `hcStream_t`；`hcfft` 的 plan 执行带 stream）；默认流同步语义遵循 `mars-hpcc-dev-runtime` 的 `behavior-and-sync.md`。
- **数据布局**：hcBLAS/hcDNN 等为**列主序**（column-major，BLAS 惯例）；用行主序数据要按转置规则换算（hcBLAS 文档「数据布局」一节）。
- **内存**：矩阵/张量需先在设备内存分配（`hcMalloc`），结果传回主机用 `hcMemcpy`；许多文档示例用 `hcMallocManaged`（托管内存）。
- **精度/类型**：支持 `half`、`bfloat16`、`int8` 等（视库与版本）；`hcblas<t>` 中 `<t>` 为 s/d/c/z 或 half 等类型前缀。
- **错误码**：各库有独立状态枚举（`hcblasStatus_t`、`hcsparseStatus_t`、`HCSOLVERIT_RC` 等），不要当 `hcError_t` 用。
- **示例**：每个手册都有 "Hello <lib>" 起步代码与安装/卸载/环境变量章节，先看各自的 `references/<lib>.md` 概述与大纲。

## 各库要点速记

### hcBLAS（`references/hcblas.md`）
- 结构：`[Helper]`、`[Level1]`、`[Level2]`、`[Level3]`、`[BLAS-Like]`；含 batched 与 strided-batched 版本。
- BLAS-Like 扩展：`hcblas<t>geam`、`dgmm`、`getrfBatched`、`getrsBatched`、`getriBatched`、`matinvBatched`、`geqrfBatched`、`gelsBatched`、`tpttr`、`trttp`、`hcblasGemmEx`、`hcblasGemmBatchedEx`、`hcblasGemmStridedBatchedEx`、`hcblasCsyrkEx`、`hcblasCsyrk3mEx`、`hcblasCherkEx`、`hcblasCherk3mEx`、`hcblasNrm2Ex`、`hcblasAxpyEx` 等。
- 数据类型：`hcblasHandle_t`、`hcblas_int`、`hcblas_stride`、`hcblas_half`、`hcComplex`、`hcDoubleComplex`、`hcblasStatus_t`、`hpccDataType_t`、`hcblasOperation_t`、`hcblasFillMode_t`、`hcblasDiagType_t`、`hcblasSideMode_t`、`hcblasPointerMode_t`、`hcblasAtomicsMode_t`、`hcblasGemmAlgo_t`、`hcblasMath_t`。
- 成败判断用 `hcblasStatus_t == HCBLAS_STATUS_SUCCESS`；按文档「Hello hcBLAS」顺序：create handle → set stream → 准备设备数据 → 调用 → 取回。

### hcDNN（`references/hcdnn.md`）
- 头文件分工：`hcdnn.h` 汇总；`hcdnn_ops_infer.h` / `hcdnn_ops_train.h` / `hcdnn_cnn_infer.h` / `hcdnn_cnn_train.h` / `hcdnn_adv_infer.h` / `hcdnn_adv_train.h`。
- 类型：不透明描述符指针（`hcdnnTensorDescriptor_t`、`hcdnnFilterDescriptor_t`、`hcdnnConvolutionDescriptor_t`、`hcdnnPoolingDescriptor_t`、`hcdnnActivationDescriptor_t`、`hcdnnDropoutDescriptor_t`、`hcdnnRNNDescriptor_t`、`hcdnnCTCLossDescriptor_t`、`hcdnnReduceTensorDescriptor_t`、`hcdnnOpTensorDescriptor_t`、`hcdnnLRNDescriptor_t`、`hcdnnSpatialTransformerDescriptor_t`、`hcdnnTensorTransformDescriptor_t` 等）；枚举如 `hcdnnActivationMode_t`（`HCDNN_ACTIVATION_SIGMOID/RELU/TANH/CLIPPED_RELU`…）。
- 文档体量最大（499 个 API 符号），需要具体算子时按 `references/hcdnn.md` 的符号索引 grep 定位，或到原 docx 查。

### hcFFT（`references/hcfft.md`）
- 类型：`hcfftHandle`、`hcfftReal`(float)、`hcfftDoubleReal`、`hcfftComplex`、`hcfftDoubleComplex`、`hcfftLibraryPropertyType`；辅助 `hcComplex`/`hcDoubleComplex`。
- 流程：`hcfftPlan1d/2d/3d`→`hcfftExecC2C/R2C/C2R/Z2Z/...`→`hcfftDestroy`；文档亦有 `hcfftEstimate1d/2d`（plan 估算）。

### hcRAND（`references/hcrand.md`）
- 生成器：XORWOW、MRG32k3a、MTGP32、Philox_4x32_10；概念：Seed / Offset / Order；分布示例。
- 主机 API（`hcrand.h`）创建/销毁/设置生成器、生成；设备 API（`hcrand_kernel.h`，如 `hcrand_init`、`hcrand_uniform`/`hcrand_normal` 等）在 kernel 内使用；需链接 `libhcrand.so`。

### hcSOLVER（`references/hcsolver.md`）
- 两大模块：`hcsolverDN`（单 GPU 稠密：LU/QR/SVD/LDLT/三角求解/特征值等，含 legacy 与新式两套 API）与 `hcsolverSP`（稀疏 QR）；`hcsolverMG` 多 GPU **当前版本不支持**。
- 基于 hcBLAS + hcSPARSE；异步执行；命名约定与库属性、`hcsolverDnCreateParams`/`DestroyParams`/`SetAdvOptions` 等。
- 模板占位 API：`hcsolverDn<T1><T2>gesv/gels/...`（按数据类型实例化）。

### hcSolverIT（`references/hcsolverit.md`）
- 迭代求解器/预条件子（AMGX 风格）：AMG（经典/聚合，循环 CG/CGF/F/V/W）、松弛（Gauss-Seidel/Jacobi 及其变体）、Chebyshev、Krylov（CG/GMRES 及变体）、不完全 LU、PCG 等。
- 接口：`HCSOLVERIT_initialize()`、`HCSOLVERIT_finalize()`、`HCSOLVERIT_initialize_plugins()`、`HCSOLVERIT_finalize_plugins()`、`HCSOLVERIT_get_api_version()`、`HCSOLVERIT_get_error_string()`、`HCSOLVERIT_get_build_info_strings()`、`HCSOLVERIT_Mode`、`HCSOLVERIT_RC`、`HCSOLVERIT_SOLVE_STATUS` 等；完整列表见摘要符号索引（99+ 个 `HCSOLVERIT_*`/`amgx*` 符号）。

### hcSPARSE（`references/hcsparse.md`）
- 格式：COO、CSR、CSC、BSR、BSRX + 稠密；索引基准（0-based）；`hcsparseStatus_t`。
- 功能类：辅助/转换/BLAS1/2/3/预处理/重排序/矩阵操作/泛型；`hcThomas` 三角求解。

### hcCUB / hcThrust / hcEigen
- 均为模板/头文件库（类似 CUB/Thrust/Eigen 在 CUDA 生态的位置），包含 Warp/Block/Device 级原语或算法/迭代器；hcEigen 要 `#define EIGEN_USE_GPU` 后再包含头文件；详见各自摘要（hcCUB 含 33+ 个 `cub::*` 类、hcThrust 含 269 个 `thrust::*` 符号）。

### HCFLASH（原生 flash-attention 内核库，`libhcFlashAttn.so`）

- **定位与来源**：SDK 随 `hcflashattn` deb 包分发的正式组件（仅含 `flash_attn.h` 与 `libhcFlashAttn.so`），
  原生 `htcore1000`/`htcore1500` 注意力 kernel + host tuning table（含 `hcKernelScheduler`/`MHA_SOLUTION_PATH`），
  与厂商 wheel 里的 `flash_attn_3_cuda` 二进制**不同**（后者无 tuning/scheduler 层且 d=64 回退，性能更低）。
- **C API 入口（torch 无关，`extern "C"`，可 ctypes 直绑）**：`mha_fwd`、`mha_varlen_fwd`、`mha_fwd_kvcache`、
  `mha_bwd`、`mha_varlen_bwd`；Tensor 封装 `make_tensor1d..5d` / `release_tensor`（分配释放全在库内）；
  `extend_param` 支持 softcap / leftpad / block_table 等扩展参数（注意 **`extend_param` 的构造函数为头文件 inline，
  ctypes 调用方需自行复刻结构体布局**）；split 数辅助 `compute_num_splits`（`get_*_num_splits` 部分受宏门控）。
- **实测契约要点（真机）**：
  - `mha_fwd`：内部恒 `num_splits=1`（dense/varlen split-KV 不可经它开启）；`lse` 必须传入非空连续张量；
    head_dim 须为 8 倍数（调用方做 0 填充）；支持 causal 底右对齐、window、GQA（`Hq % Hk == 0`）。
  - `mha_varlen_fwd`：lse 内核布局为 `[B, H, max_seqlen_q]`（步长 `max_seqlen_q`），上层若需 FA3 的 `[H, total_q]` 契约需 gather/scatter。
  - `mha_fwd_kvcache`：支持 k/v append（原地写入 cache 并参与注意力）、paged（`block_table`）、`cache_batch_idx`、
    rotary 双模式与 **split-KV（`num_splits` 1..128，<1 报错；0 需先调 `compute_num_splits`；>1 须调用方提供 fp32 accum）**，
    在 htcore1000 **无 Xnack/ATU trap**（与开源 FA2 的 `flash_fwd_splitkv_kernel` 形成对照）。注意 `leftpad` extend 参数未接入。
  - `mha_bwd` / `mha_varlen_bwd`：head_dim ≤256；`softmax_d` 缓冲按 round128(sq) 分配；**GQA/MQA 的 dk/dv 按 `h_q`
    头写出，调用方需自行 group-reduce 到 `h_k`**；deterministic 路径 `dq_accum` 需预置 zeros；varlen bwd 不支持 `seqused_k`。
  - 无 `mha_combine`、无 scheduler metadata 入口；仅有 fp16/bf16 内核（无 fp8）。
- **加载与调用注意**：库约 1.5GB，首次 `dlopen` 秒级；依赖 `libhcblas`/`libhcruntime` 与运行时库路径；
  纯 Python 封装样例见 `flash-attn-3-mars` 仓 `flash_attn_3/_hcflash.py`（ctypes 直绑，零自有编译扩展）。

### hcFaiss / hcDF / hcJPEG / hcPy
- **hcFaiss**：Faiss 的 HTHPCC 实现，支持 IVF/LSH/PQ/HNSW 索引与 Python/C++ 接口；编译需要 OpenBLAS 注意（coredump FAQ）；文档有 "Common problems / 环境变量设置" 章节。
- **hcDF**：DataFrame on GPU（pandas 风格 API），含 `hcdf` Python 包、hcDF-c C++、Dask-hcDF；常见问题：numbax 报错、pyarrow 版本依赖、glibc 版本配套。
- **hcJPEG**：JPEG 编解码 GPU 加速；解码输入主机内存、输出设备内存；支持自定义分配器接口；多 GPU 支持；API 如 `hcjpegGetProperty()`、`hcjpegGetHpccrtProperty()` 等（53 个 `hcjpeg*` 符号）。
- **hcPy**：NumPy 兼容 GPU 数组库；概念：N 维数组基础、当前设备、当前流、数据传输、CPU/GPU 无关代码、用户自定义 kernel（Elementwise/Raw/ReductionKernel）；文档示例 `import cupy as cp`（见 `references/hcpy.md` 与原文确认模块名）。

## 真机校准（3.10.2.6，/opt/hpcc 实测安装清单）

- 真机已安装的库（`/opt/hpcc/lib`）：`libhcblas.so`（HCBLAS 1.0）、`libhcdnn.so`（HCDNN 1.1.1）、`libhcfft.so`（HCFFT 1.0.0）、`libhcrand.so`（HCRAND 1.0.0）、`libhcsolver.so`（HCSOLVER 1.0.0）、`libhcsolverIt.so`、`libhcsolverMg.so`、`libhcsparse.so`、`libhcjpeg.so`、`libhctensor.so`、`libhctlassEx.so`、`libhcpti.so`、`libhcblasLt.so`。
- 头文件：`/opt/hpcc/include/{hcblas,hcdnn,hcdnnLt,hcfft,hcrand,hcsolver,hcsolverIt,hcsparse,hccub,hcjpeg,hcpti,hctensor,hctlass,hctlassEx,hcflashinfer,hcmpp,hckl}` 以及 `cub/`、`cute/`、`thrust/`。
- **本轮真机安装包中未找到**：`hcFaiss`、`hcEigen`、`hcDF`、`hcPy` 的库或头文件目录（`/opt/hpcc/include` 无 `hcfaiss`/`hceigen`/`hcdf`/`hcpy`；`/opt/hpcc/lib` 无对应 `.so`）。对应 `references/hcfaiss.md`、`hceigen.md`、`hcdf.md`、`hcpy.md` 仍为手册摘要，使用前需确认这些组件是否单独提供/另行安装。
- `hcsolverMG`：`libhcsolverMg.so` 在真机存在，但手册称当前版本多 GPU 求解不支持，是否可用需实测。
- 编译/链接在真机进行：`htcc -x hpcc ... --hpcc-path=/opt/hpcc`；本机（Windows）无法运行这些库。

## 常见坑

1. 行主序/列主序：BLAS/hcDNN 默认列主序，直接按行主序传参会算错，需要转置参数或转置数据。
2. 状态码与 `hcError_t` 混淆：库均返回自己的状态类型（`hcblasStatus_t`/`hcsparseStatus_t`/`HCSOLVERIT_RC` 等）。
3. 忘记流同步：库调用是异步的（在当前流排队），读取结果前要 `hcStreamSynchronize`/`hcDeviceSynchronize`。
4. 句柄与数据生命周期：先 create handle，用后 destroy；设备指针要 `hcFree`。
5. `hcsolverMG` 当前版本不支持（想多 GPU 求解需自行拆分或改用其他方案）。
6. hcEigen 未定义 `EIGEN_USE_GPU` 会走 CPU 路径（编得过但没用到 GPU）。
7. hcPy 的模块导入名（`cupy` vs `hcPy`）和 wheel 版本要与 Python 版本匹配（手册列有 3.8/3.10 等配套）。
8. 本机 Windows 无法编译/运行这些库，需真机 Linux + `/opt/hpcc`。

## 待验证 / 已知缺口
- [ ] libhctlassEx `hctlassExHandleCreate` 无可见设备段错误（GAPS #26，③厂商二进制）：
  设备枚举失败（`utils.cpp:10 get device failed`）后构造路径未检查即解引用 → SIGSEGV
  （应返回 `HCTLASS_EX_STATUS_*` 优雅失败）；设备枚举只认 `HPCC_VISIBLE_DEVICES`
  （HC/CUDA/HIP 变体不生效——真机变体矩阵实证）；消费侧门控 = import/调用前设备
  可见性预检（无设备优雅降级）；需厂商修复（二进制无源码）；已入 KNOWN-DEAD-ENDS
  DE-005；最小复现 `mars-hpcc-sdk-patches` `probes/probe-noh-device-segfault/`；
  来源：vllm-mars issue #4 证据包 → mars-torch RSI 反哺派单（2026-12-28）
- [ ] hcJPEG GPU 解码最小尺寸边界：GPU 解码两维 ≥48px 安全、任一维 ≤40px 报错 `ret=4096` 返回垃圾数据（CPU libjpeg 不受影响；无 16 对齐约束）——确切内核约束待 SDK 侧确认，现以 32x32 边界表征锁定（消费侧规避：小图走 CPU 路径或 pad ≥48）；来源：torchvision-mars KI-TV-01
- [ ] hcSPARSE `hcspCoo2CsrKernel` COO 重复项 ATU trap：含重复 (row,col) 项的 COO→CSR 转换触发 trap（隔离取证：含重复 trap / 无重复 OK / 另一主线同输入 OK → 版本/输入面相关）；规避=构造前去重；验证条件：hcSPARSE 版本 + 重复项构造单测；来源：cupy-mars 12.0 线 KI-CUPY-06
- [ ] hcThrust↔`cuda::std::tuple` 代际二体性墙：赋值族（member operator=）/ iterator_traits / 消费链结构性不可 shim——cugraph 87/191 TU 定界（W-GV/W-SORTZIP 根因，M2 91→M3 恢复 4）；候选路径 A/B/C（项目级消费侧手术 / 降代际 / 供应商 hcThrust 升级 CCCL 3.x——升级一次性解锁 87 TU，已呈报）；zip 双输出死路但不阻塞主力算法面；cudf pair CTAD host/device 失配同族；来源：cugraph-mars（M2/M3/M4）+ cudf-mars；消费侧兼容头：`mars-hpcc-sdk-patches` patches/mars-compat-headers/ + rmm-cccl-decl-shim/（2026-12-25 入库；探针 probe-tuple-assignment-wall 待建）
- [ ] hcCUB 代际 API 缺口：`DeviceReduce::TransformReduce` 缺失（CUB_VERSION=101700 vendor 编码；限定名 phase-1 查找→include 层 shim 不可达），同族 `DeviceTopK`/`DeviceFind`/`MergePairs`/`policy_selector` 缺失；规避=等价实现手术——嵌套 transform iterator + `DeviceReduce::Reduce`（cuco-surgery TransformReduce 手术包：cugraph M1 真卡闭环 size() 数值正确 + cudf P27/cuco-P2 复用；TopK→sort / Find→find_if）；限制=`num_items` int→capacity>2^31 截断（仅诊断计数面）；来源：cugraph-mars / cudf-mars（cuml staged CCCL iota-diff 同族）；补丁仓资产：`mars-hpcc-sdk-patches` patches/cccl-transform-reduce/（手术包整包入库，真卡 e2e 闭环记录随包，2026-12-25）
- [x] hcFaiss 真机主发行面缺位——**三形态在案**（2026-12-26）：① 厂商 GPU 包 `hpcc-hcfaiss-1.10.0`（真机验证 4/6 PASS——Flat/IVFFlat/IVFPQ/IVFSQ 与 CPU 逐位一致，HNSW/独立 SQ 无 GPU clone）② faiss-mars CPU 路线 1.16.1（零源码语义改动 + dd SIMD dispatch，官方 oracle labels 100% 全等）③ **faiss GPU 源码自建**（warp-64 + cooperative_groups；Flat/IVFFlat/IVFPQ/IVFSQ 四族真卡对拍 PASS 2026-12-26；`v1.16.1-gpu` / `v1.10.0` 双 Release + wheel；GAPS #23 转支持；配方在 `mars-hpcc-sdk-patches` 维护）；消费侧选型承接：CPU 主力=②，GPU 加速=①/③ 按版本代差与可审计性需求择型（③ 源码自主可控可重建，① 含 IVFPQ/IVFSQ 全 GPU 面）；来源：faiss-mars / 厂商包 / dev-libraries 盘点

- [ ] **HCFLASH C API 的 `leftpad_k` 与 extend 参数完整矩阵补测**：已确认 leftpad 为死参数；其余 block_table/softcap 组合已在 flash-attn-3-mars 覆盖；剩余未测边界（如 head_dim=512 fwd、alibi/attn_mask 非 FA3 面参数）可按需补探针。
- [x] ~~<本技能待真机验证的适配/性能结论>~~（已回填 HCFLASH C API 实测契约）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
