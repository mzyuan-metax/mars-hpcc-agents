# hcBLAS API 参考

> 源文档：`X系列_通用计算GPU_hcBLAS API参考_CN_V04.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

hcBLAS 库是基于HTHPCC 运行时的基本线性代数子程序（Basic Linear Algebra Subprograms，BLAS）的实现。它允许用户访问X 系列GPU 的计算资源。
要使用hcBLAS API，应用程序必须在GPU 内存空间中分配所需的矩阵和向量并使用数据填充，调用所需hcBLAS 函数的序列，后将结果从GPU 内存空间上传回主机。hcBLAS API 还提供了用于从GPU 写入和检索数据的辅助函数。
hcBLAS 提供了与传统BLAS 功能相似的高性能健壮实现，适用于在GPU 上运行。 hcBLAS 以C++14 和HTHPCC 编写。它使用HTHPCC 运行时以在GPU 设备上运行。 hcBLAS API 是一个使用沙漏模式（Hourglass Pattern）的精简C99 API。它包含：
[Helper]、[ Level1]、[ Level2]、[ Level3 ] 和[BLAS‑Like] BLAS 函数，具有批处理（batched）版本和跨步批处理（strided‑batched）版本。
## 安装hcBLAS
library	hcBLAS
HPCC .	
.
.
hcBLAS 库随HTHPCC 工具包一起发布。HTHPCC 工具包的安装，参见《X 系列通用计算GPU 快速上手指南》。安装后，确保设置了环境变量 HPCC_PATH。
这里的 /opt/hpcc 路径为 HTHPCC 工具包的默认安装路径。如果安装时选择了其它路径， 则将 HPCC_PATH 设置为该路径。下面列出了与hcBLAS API 相关的文件。
在使用hcBLAS 库进行编译之前，请确保环境变量ISU_FASTMODEL 设置为 1。
## Hello hcBLAS
有关示例代码参考，请参见下面的两个示例。它们展示了使用有两种索引样式的hcBLAS 库API 和C 语言编写应用程序（示例 1.“使用 C 和hcBLAS 的应用程序：基于 1 的索引”和示例 2.“使用 C 和hcBLAS的应用程序：基于 0 的索引”）。
(下页继续)
(续上页)
(下页继续)
(续上页)
hcblasSscal (handle, n-q, &alpha, &m[IDX2C(p,q,ldm)], ldm); hcblasSscal (handle, ldm-p, &beta, &m[IDX2C(p,q,ldm)], 1);
}
int main (void){
int hcStat; hcblasStatus_t stat; hcblasHandle_t handle; int i, j;
float* devPtrA; float* a = 0;
a = (float *)malloc (M * N * sizeof (*a)); if (!a) {
printf ("host memory allocation failed"); return EXIT_FAILURE;
}
for (j = 0; j < N; j++) { for (i = 0; i < M; i++) {
a[IDX2C(i,j,M)] = (float)(i * N + j + 1);
}
}
hcStat = hcMalloc ((void**)&devPtrA, M*N*sizeof(*a)); if (hcStat != 0) {
printf ("device memory allocation failed"); return EXIT_FAILURE;
}
stat = hcblasCreate(&handle);
if (stat != HCBLAS_STATUS_SUCCESS) {
printf ("hcBLAS initialization failed\n"); return EXIT_FAILURE;
}

## 文档大纲

- 简介
- 安装hcBLAS
- Hello hcBLAS
- 数据布局
- HCBLAS_STATUS_SUCCESS 成功。
- hcblas<t>trsmBatched()
- hcblas<t>hemm()
- hcblas<t>herk()
- hcblas<t>her2k()
- hcblas<t>herkx()
- BLAS‑Like 扩展函数
- hcblas<t>geam()
- hcblas<t>dgmm()
- hcblas<t>getrfBatched()
- hcblas<t>getrsBatched()
- hcblas<t>getriBatched()
- hcblas<t>matinvBatched()
- hcblas<t>geqrfBatched()
- hcblas<t>gelsBatched()
- hcblas<t>tpttr()
- hcblas<t>trttp()
- hcblas<t>gemmEx()
- hcblasGemmEx()
- hcblasGemmBatchedEx()
- hcblasGemmStridedBatchedEx()
- hcblasCsyrkEx()
- hcblasCsyrk3mEx()
- hcblasCherkEx()
- hcblasCherk3mEx()
- hcblasNrm2Ex()
- hcblasAxpyEx()
- hcblasDotEx()
- hcblasRotEx()
- hcblasScalEx()

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（112）

`hcblasCreate`, `hcblasDestroy`, `hcblasGetVersion`, `hcblasGetProperty`, `hcblasGetStatusName`, `hcblasGetStatusString`, `hcblasSetStream`, `hcblasSetWorkspace`, `hcblasGetStream`, `hcblasGetPointerMode`, `hcblasSetPointerMode`, `hcblasSetVector`, `hcblasGetVector`, `hcblasSetMatrix`, `hcblasGetMatrix`, `hcblasSetVectorAsync`, `hcblasGetVectorAsync`, `hcblasSetMatrixAsync`, `hcblasGetMatrixAsync`, `hcblasSetAtomicsMode`, `hcblasGetAtomicsMode`, `hcblasSetMathMode`, `hcblasGetMathMode`, `hcblasSetSmCountTarget`, `hcblasGetSmCountTarget`, `hcblasLoggerConfigure`, `hcblasGetLoggerCallback`, `hcblasSetLoggerCallback`, `hcblasSscal`, `hcMalloc`, `hcFree`, `hcblasDeviceSynchronize`, `hcblasSgbmv`, `hcblasDgbmv`, `hcblasCgbmv`, `hcblasZgbmv`, `hcblasSger`, `hcblasDger`, `hcblasCgeru`, `hcblasCgerc`, `hcblasZgeru`, `hcblasZgerc`, `hcblasZgemvBatched`, `hcblasHSHgemvBatched`, `hcblasHSSgemvBatched`, `hcblasTSTgemvBatched`, `hcblasTSSgemvBatched`, `hcblasHSHgemvStridedBatched`, `hcblasHSSgemvStridedBatched`, `hcblasTSTgemvStridedBatched`, `hcblasTSSgemvStridedBatched`, `hcblasSgemmBatched`, `hcblasDgemmBatched`, `hcblasCgemmBatched`, `hcblasZgemmBatched`, `hcblasSsymm`, `hcblasDsymm`, `hcblasCsymm`, `hcblasZsymm`, `hcblasSsyr2k`, `hcblasDsyr2k`, `hcblasCsyr2k`, `hcblasZsyr2k`, `hcblasStrmm`, `hcblasDtrmm`, `hcblasCtrmm`, `hcblasZtrmm`, `hcblasStrsm`, `hcblasDtrsm`, `hcblasCtrsm`, `hcblasZtrsm`, `hcblasGemmEx`, `hcblasGemmBatchedEx`, `hcblasGemmStridedBatchedEx`, `hcblasCsyrkEx`, `hcblasCsyrk3mEx`, `hcblasCherkEx`, `hcblasCherk3mEx`, `hcblasNrm2Ex`, `hcblasAxpyEx`, `hcblasDotEx`, `hcblasRotEx`, `hcblasScalEx`, `hcblasHandle_t`, `hcblas_int`, `hcblas_stride`, `hcblas_half`, `hcblasStatus_t`, `hcblasOperation_t`, `hcblasFillMode_t`, `hcblasDiagType_t`, `hcblasSideMode_t`, `hcblasPointerMode_t`, `hcblasAtomicsMode_t`, `hcblasGemmAlgo_t`, `hcblasMath_t`, `hcblasComputeType_t`, `hcblasI`, `hcblas`, `hcblasSgemmEx`, `hcblasLtMatmul`, `hcblasLoggerConfigure拷贝logFileName`, `hcblasOperation_`, `hcblas_bfloat16`, `hcblasSgemvBatched`, `hcblasHgemm`, `hcblasgeam`, `hcblasdgmm`, `hcblasCgemmEx`, `hcblasCsyrk`, `hcblasCherk`, `hcblasDotcEx`

### 环境变量 / 大写常量（70）

`F3_V04`, `HTHPCC`, `HPCC_PATH`, `EXIT_FAILURE`, `HCBLAS_STATUS_SUCCESS`, `EXIT_SUCCESS`, `HCBLAS_STATUS_NOT_INITIALIZED`, `HCBLAS_STATUS_ALLOC_FAILED`, `HCBLAS_STATUS_INVALID_VALUE`, `HCBLAS_STATUS_ARCH_MISMATCH`, `HCBLAS_STATUS_MAPPING_ERROR`, `HCBLAS_STATUS_EXECUTION_FAILED`, `HCBLAS_STATUS_INTERNAL_ERROR`, `HCBLAS_STATUS_NOT_SUPPORTED`, `HPCC_R_16F`, `HPCC_C_16F`, `HPCC_R_16BF`, `HPCC_C_16BF`, `HPCC_R_32F`, `HPCC_C_32F`, `HPCC_R_64F`, `HPCC_C_64F`, `HPCC_R_8I`, `HPCC_C_8I`, `HPCC_R_8U`, `HPCC_C_8U`, `HPCC_R_32I`, `HPCC_C_32I`, `HCBLAS_OP_N`, `HCBLAS_OP_T`, `HCBLAS_OP_C`, `HCBLAS_FILL_MODE_LOWER`, `HCBLAS_FILL_MODE_UPPER`, `HCBLAS_FILL_MODE_FULL`, `HCBLAS_DIAG_NON_UNIT`, `HCBLAS_DIAG_UNIT`, `HCBLAS_SIDE_LEFT`, `HCBLAS_SIDE_RIGHT`, `HCBLAS_POINTER_MODE_HOST`, `HCBLAS_POINTER_MODE_DEVICE`, `HCBLAS_ATOMICS_NOT_ALLOWED`, `HCBLAS_ATOMICS_ALLOWED`, `HCBLAS_GEMM_DEFAULT`, `HCBLAS_GEMM_ALGO0`, `HCBLAS_GEMM_ALGO23`, `HCBLAS_GEMM_DEFAULT_TENSOR_OP`, `HCBLAS_GEMM_ALGO0_TENSOR_OP`, `HCBLAS_GEMM_ALGO15_TENSOR_OP`, `HCBLAS_COMPUTE_32F_FAST_16F`, `HCBLAS_DEFAULT_MATH`, `HCBLAS_PEDANTIC_MATH`, `HCBLAS_TF32_TENSOR_OP_MATH`, `HCBLAS_MATH_DISALLOW_REDUCED_`, `PRECISION_REDUCTION`, `HCBLAS_TENSOR_OP_MATH`, `HCBLAS_COMPUTE_16F`, `HCBLAS_COMPUTE_16F_PEDANTIC`, `HCBLAS_COMPUTE_32F`, `HCBLAS_COMPUTE_32F_PEDANTIC`, `HCBLAS_COMPUTE_32F_FAST_16BF`, `HCBLAS_COMPUTE_32F_FAST_TF32`, `HCBLAS_COMPUTE_64F`, `HCBLAS_COMPUTE_64F_PEDANTIC`, `HCBLAS_COMPUTE_32I`, `HCBLAS_COMPUTE_32I_PEDANTIC`, `HCBLAS_MATH_DISALLOW_REDUCED_PRECISION_REDUCTION`, `HCBLAS_LOGINFO_DBG`, `HCBLAS_LOGDEST_DBG`, `HCBLAS_OP`, `HCBLAS_SID`
