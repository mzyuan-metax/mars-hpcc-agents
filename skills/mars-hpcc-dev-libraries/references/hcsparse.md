# hcSPARSE API 参考

> 源文档：`X系列_通用计算GPU_hcSPARSE API参考_CN_V03.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

hcSPARSE 库是基于HTHPCC 运行时（HTHPCC 工具包的一部分）实现的。它提供了稀疏矩阵和向量的基本线性代数子程序(BLAS)。该库旨在从 C++ 代码中调用。它使用 GPU 设备上运行的HTHPCC 运行库。 hcSPARSE 库的目标是处理具有大量(结构性) 零元素的矩阵，这些零元素约占总条目的 95%。
要使用hcSPARSE API，应用程序必须在GPU 内存空间中分配所需的矩阵和矢量，将数据填入其中，调用所需的hcSPARSE API 函数序列，后将结果从GPU 内存空间上传回主机。
hcSPARSE 的功能被划分为以下几个类别：
hcSPARSE 辅助函数：描述可用于后续库调用的辅助函数。
hcSPARSE 转换函数：描述对稀疏格式的矩阵执行操作以获得不同的矩阵格式。
hcSPARSE BLAS 1 级函数：描述稀疏向量和稠密向量之间的操作。
hcSPARSE BLAS 2 级函数：描述稀疏矩阵和稠密向量之间的操作。
hcSPARSE BLAS 3 级函数：描述稀疏矩阵与稀疏或稠密矩阵之间的操作。
hcSPARSE 预处理函数：描述稀疏预处理函数。
hcSPARSE 重排序函数：描述对稀疏格式的矩阵执行重排序操作。
hcSPARSE 通用函数：描述处理稀疏矩阵的通用操作。
## 命名规则
hcSPARSE 库函数可用于数据类型float，double，hcComplex 和hcDoubleComplex。稀疏 1 级、2级和 3 级函数遵循以下命名规则：hcsparse<t>[<matrix data format>]<operation>[<output matrix data format>] 。
其中，<t> 可以是S，D，C，Z 或X，分别对应数据类型float，double，hcComplex，hcDoubleComplex
和通用类型。
<matrix data format> 可以是dense，coo，csr 或csc，分别对应稠密格式，坐标格式，压缩稀疏行格式和压缩稀疏列格式。
最后，<operation> 可以是axpyi、gthr、gthrz、roti 或sctr，对应 1 级函数；也可以是mv 或 sv，对应 2 级函数；还可以是mm 或sm，对应 3 级函数。
所有函数的返回类型均为hcsparseStatus_t，在接下来的章节中将详细解释。

## 文档大纲

- 介绍
- 命名规则
- 使用hcSPARSE API
- 安装hcSPARSE
- 标量参数
- hcSPARSE 索引和数据格式
- 基准索引格式
- 向量格式
- 稠密格式
- 稀疏格式
- 矩阵格式
- 稠密格式
- 坐标格式(COO)
- 压缩稀疏行格式(CSR)
- 压缩稀疏列格式(CSC)
- 块压缩稀疏行格式(BSR)
- 扩展块压缩稀疏行格式(BSRX)
- hcSPARSE 类型参考
- 数据类型
- hcsparseStatus_t
- hcsparseHandle_t
- hcsparsePointerMode_t
- hcsparseOperation_t
- hcsparseAction_t
- hcsparseDirection_t
- hcsparseMatDescr_t
- hcsparseDiagType_t
- hcsparseFillMode_t
- hcsparseIndexBase_t
- hcsparseMatrixType_t
- hcsparseAlgMode_t
- hcsparseColorInfo_t
- hcsparseSolvePolicy_t
- hcsparseBsrsv2Info_t
- hcsparseCsrgemm2Info_t
- hcsparseCsric02Info_t
- hcsparseCsrilu02Info_t
- hcsparseCsrsm2Info_t
- hcsparseCsrsv2Info_t
- hcSPARSE 管理函数参考
- hcsparseCreate()
- hcsparseDestroy()
- hcsparseGetErrorName()
- hcsparseGetErrorString()
- hcsparseGetProperty()
- hcsparseGetVersion()
- hcsparseGetPointerMode()
- hcsparseSetPointerMode()
- hcsparseGetStream()
- hcsparseSetStream()
- hcSPARSE 辅助函数参考
- hcsparseCreateColorInfo()
- hcsparseCreateMatDescr()
- hcsparseDestroyColorInfo()
- hcsparseDestroyMatDescr()
- hcsparseGetMatDiagType()
- hcsparseGetMatFillMode()
- hcsparseGetMatIndexBase()
- hcsparseGetMatType()
- hcsparseSetMatDiagType()
- hcsparseSetMatFillMode()
- hcsparseSetMatIndexBase()
- hcsparseSetMatType()
- hcsparseCreateCsrsv2Info()
- hcsparseDestroyCsrsv2Info()
- hcsparseCreateCsrsm2Info()
- hcsparseDestroyCsrsm2Info()
- hcsparseCreateCsric02Info()
- hcsparseDestroyCsric02Info()
- hcsparseCreateCsrilu02Info()
- hcsparseDestroyCsrilu02Info()
- hcsparseCreateBsrsv2Info()
- hcsparseDestroyBsrsv2Info()
- hcsparseCreateCsrgemm2Info()
- hcsparseDestroyCsrgemm2Info()
- hcsparseCreatePruneInfo()
- hcsparseDestroyPruneInfo()
- hcSPARSE 1 级函数参考
- hcsparse<t>axpyi()
- hcsparse<t>gthr()
- hcsparse<t>gthrz()
- hcsparse<t>roti()
- hcsparse<t>sctr()
- hcSPARSE 2 级函数参考
- hcsparse<t>bsrmv()
- hcsparse<t>bsrxmv()
- hcsparse<t>bsrsv2_bufferSize()
- hcsparse<t>bsrsv2_analysis()
- hcsparse<t>bsrsv2_solve()
- hcsparseXbsrsv2_zeroPivot()
- hcsparseCsrmvEx()
- hcsparse<t>csrsv2_bufferSize()
- hcsparse<t>csrsv2_analysis()
- hcsparse<t>csrsv2_solve()
- hcsparseXcsrsv2_zeroPivot()
- hcsparse<t>gemvi()
- hcSPARSE 3 级函数参考
- hcsparse<t>bsrmm()
- hcsparse<t>csrsm2_bufferSizeExt()
- hcsparse<t>csrsm2_analysis()
- hcsparse<t>csrsm2_solve()
- hcsparseXcsrsm2_zeroPivot()
- hcsparse<t>gemmi()
- hcSPARSE 额外函数参考
- hcsparse<t>csrgeam2()
- hcsparse<t>csrgemm2()
- hcsparse<t>csr2gebsr()
- hcsparse<t>coo2csr()
- hcsparse<t>csc2dense()
- hcsparse<t>csr2bsr()
- hcsparse<t>csr2coo()
- hcsparse<t>csr2dense()
- hcsparse<t>csr2csr_compress()
- include <stdio.h> #include <sys/time.h> #include <hcsparse.h>
- define ERR_NE(X,Y) do { if ((X) != (Y)) { \
- define HPCC_CALL(X) ERR_NE((X),hpccSuccess)
- define HCSPARSE_CALL(X) ERR_NE((X),HCSPARSE_STATUS_SUCCESS)
- hcsparse<t>dense2csc()
- hcsparse<t>dense2csr()
- hcsparse<t>nnz()
- hcsparseCreateIdentityPermutation()
- hcsparseXcoosort()
- hcsparseXcsrsort()
- hcsparseXcscsort()
- hcsparseXcsru2csr()
- hcsparseXpruneDense2csr()
- hcsparseXpruneCsr2csr()
- hcsparseXpruneDense2csrPercentage()
- hcsparseXpruneCsr2csrByPercentage()
- hcsparse<t>nnz_compress()
- hcSPARSE 通用API 参考
- 通用类型参考
- hpccDataType_t
- hcsparseFormat_t
- hcsparseOrder_t
- hcsparseIndexType_t
- 稀疏向量API
- hcsparseCreateSpVec()
- hcsparseDestroySpVec()
- hcsparseSpVecGet()
- hcsparseSpVecGetIndexBase()
- hcsparseSpVecGetValues()
- hcsparseSpVecSetValues()
- 稀疏矩阵API
- hcsparseCreateCoo()
- hcsparseCreateCsr()
- hcsparseCreateCsc()
- hcsparseDestroySpMat()
- hcsparseCooGet()
- hcsparseCsrGet()
- hcsparseCsrSetPointers()
- hcsparseCscSetPointers()
- hcsparseCooSetPointers()
- hcsparseSpMatGetSize()
- hcsparseSpMatGetFormat()
- hcsparseSpMatGetIndexBase()
- hcsparseSpMatGetValues()
- hcsparseSpMatSetValues()
- 稠密向量APIs
- hcsparseCreateDnVec()
- …（共 187 个标题，此处截取前 160 个）

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（215）

`hcsparseXcsric02_zeroPivot`, `hcsparseXcsrilu02_zeroPivot`, `hcsparseCreateIdentityPermutation`, `hcsparseXcoosort`, `hcsparseXcsrsort`, `hcsparseXcscsort`, `hcsparseXcsru2csr`, `hcsparseXpruneDense2csr`, `hcsparseXpruneCsr2csr`, `hcsparseXpruneDense2csrPercentage`, `hcsparseXpruneCsr2csrByPercentage`, `hcsparseCreateSpVec`, `hcsparseDestroySpVec`, `hcsparseSpVecGet`, `hcsparseSpVecGetIndexBase`, `hcsparseSpVecGetValues`, `hcsparseSpVecSetValues`, `hcsparseCreateCoo`, `hcsparseCreateCsr`, `hcsparseCreateCsc`, `hcsparseDestroySpMat`, `hcsparseCooGet`, `hcsparseCsrGet`, `hcsparseCsrSetPointers`, `hcsparseCscSetPointers`, `hcsparseCooSetPointers`, `hcsparseSpMatGetSize`, `hcsparseSpMatGetFormat`, `hcsparseSpMatGetIndexBase`, `hcsparseSpMatGetValues`, `hcsparseSpMatSetValues`, `hcsparseCreateDnVec`, `hcsparseDestroyDnVec`, `hcsparseDnVecGet`, `hcsparseDnVecGetValues`, `hcsparseDnVecSetValues`, `hcsparseCreateDnMat`, `hcsparseDestroyDnMat`, `hcsparseDnMatGet`, `hcsparseDnMatGetValues`, `hcsparseDnSetValues`, `hcsparseDnMatGetStridedBatch`, `hcsparseDnMatSetStridedBatch`, `hcsparseSparseToDense`, `hcsparseDenseToSparse`, `hcsparseAxpby`, `hcsparseGather`, `hcsparseScatter`, `hcsparseRot`, `hcsparseSpVV`, `hcsparseSpMV`, `hcsparseSpSV`, `hcsparseSpMM`, `hcsparseSpSM`, `hcsparseSDDMM`, `hcsparseSpGEMM`, `hcsparseSpGEMMreuse`, `hcMalloc`, `hcsparseCreate`, `hcsparseSetPointerMode`, `hcsparseDestroy`, `hcsparseGetErrorName`, `hcsparseGetErrorString`, `hcsparseGetProperty`, `hcsparseGetVersion`, `hcsparseGetPointerMode`, `hcsparseGetStream`, `hcsparseSetStream`, `hcsparseCreateColorInfo`, `hcsparseCreateMatDescr`, `hcsparseDestroyColorInfo`, `hcsparseDestroyMatDescr`, `hcsparseGetMatDiagType`, `hcsparseGetMatFillMode`, `hcsparseGetMatIndexBase`, `hcsparseGetMatType`, `hcsparseSetMatDiagType`, `hcsparseSetMatFillMode`, `hcsparseSetMatIndexBase`, `hcsparseSetMatType`, `hcsparseCreateCsrsv2Info`, `hcsparseDestroyCsrsv2Info`, `hcsparseCreateCsrsm2Info`, `hcsparseDestroyCsrsm2Info`, `hcsparseCreateCsric02Info`, `hcsparseDestroyCsric02Info`, `hcsparseCreateCsrilu02Info`, `hcsparseDestroyCsrilu02Info`, `hcsparseCreateBsrsv2Info`, `hcsparseDestroyBsrsv2Info`, `hcsparseCreateCsrgemm2Info`, `hcsparseDestroyCsrgemm2Info`, `hcsparseCreatePruneInfo`, `hcsparseDestroyPruneInfo`, `hcsparseSbsrxmv`, `hcsparseDbsrxmv`, `hcsparseCbsrxmv`, `hcsparseXbsrsv2_zeroPivot`, `hcsparseDbsrsv2_bufferSize`, `hcsparseDbsrsv2_analysis`, `hcsparseDbsrsv2_solve`, `hcFree`, `hcDeviceSynchronize`, `hcsparseCsrmvEx`, `hcsparseScsrsv2_analysis`, `hcsparseDcsrsv2_analysis`, `hcsparseCcsrsv2_analysis`, `hcsparseZcsrsv2_analysis`, `hcsparseDcsrsv2_solve`, `hcsparseCcsrsv2_solve`, `hcsparseZcsrsv2_solve`, `hcsparseDcsrsv2_bufferSize`, `hcsparseXcsrsv2_zeroPivot`, `hcsparseCbsrmm`, `hcsparseZbsrmm`, `hcsparseCcsrsm2_bufferSizeExt`, `hcsparseZcsrsm2_bufferSizeExt`, `hcsparseDcsrsm2_analysis`, `hcsparseCcsrsm2_analysis`, `hcsparseZcsrsm2_analysis`, `hcsparseScsrsm2_solve`, `hcsparseDcsrsm2_solve`, `hcsparseCcsrsm2_solve`, `hcsparseXcsrsm2_zeroPivot`, `hcsparseCcsrgeam2_bufferSizeExt`, `hcsparseZcsrgeam2_bufferSizeExt`, `hcsparseXcsrgeam2Nnz`, `hcsparseScsrgeam2_bufferSizeExt`, `hcMemcpy`, `hcsparseScsrgeam2`, `hcsparseDcsrgemm2_bufferSizeExt`, `hcsparseCcsrgemm2_bufferSizeExt`, `hcsparseZcsrgemm2_bufferSizeExt`, `hcsparseDcsrgemm2`, `hcsparseCcsrgemm2`, `hcsparseXcsrgemm2Nnz`, `hcsparseScsric02_bufferSize`, `hcsparseDcsric02_bufferSize`, `hcsparseCcsric02_bufferSize`, `hcsparseDcsrilu02_bufferSize`, `hcsparseDcsrilu02_analysis`, `hcsparseDcsrilu02`, `hcThomas`, `hcsparseXcsr2gebsrNnz`, `hcsparseScsr2gebsr_bufferSize`, `hcsparseScsr2gebsr`, `hcsparseXcsr2bsrNnz`, `hcMallocManaged`, `hcsparseSdense2csr`, `hcsparseXcscsort_bufferSizeExt`, `hcsparseDgthr`, `hcsparseZcsru2csr`, `hcsparseScsr2csru`, `hcsparseDcsr2csru`, `hcsparseCcsr2csru`, `hcsparseZcsr2csru`, `hcsparseSparse2Dense`, `hcsparseDense2Sparse`, `hcsparseSpVV_bufferSize`, `hcsparseSpSV_bufferSize`, `hcsparseSpSV_analysis`, `hcsparseSpSV_solve`, `hcsparseSpMM_bufferSize`, `hcsparseSpMM_preprocess`, `hcsparseSpSM_bufferSize`, `hcsparseSpSM_analysis`, `hcsparseSpSM_solve`, `hcsparseSDDMM_preprocess`, `hcsparseSpGEMM_workEstimation`, `hcsparseSpGEMM_compute`, `hcsparseSpGEMMreuse_workEstimation`, `hcsparseSpGEMMreuse_nnz`, `hcsparseSpGEMMreuse_copy`, `hcsparse`, `hcsparseFormat_t`, `hcsparseOrder_t`, `hcsparseIndexType_t`, `hcsparseStatus_t`, `hcsparseIndexBase_t`, `hcsparseMatDescr_t`, `hcsparseHandle_t`, `hcsparsePointerMode_t`, `hcsparseOperation_t`, `hcsparseAction_t`, `hcsparseDirection_t`, `hcsparseDiagType_t`, `hcsparseFillMode_t`, `hcsparseMatrixType_t`, `hcsparseAlgMode_t`, `hcsparseCsrmvEx_bufferSize`, `hcsparseColorInfo_t`, `hcsparseSolvePolicy_t`, `hcsparseBsrsv2Info_t`, `hcsparseCsrgemm2Info_t`, `hcsparseCsric02Info_t`, `hcsparseCsrilu02Info_t`, `hcsparseCsrsm2Info_t`, `hcsparseCsrsv2Info_t`, `hcsparseDbsrmm`, `hcsparseCreateCsru2csrInfo`, `hcsparseDestroyCsru2csrInfo`, `hcsparseSparseToDense_bufferSize`, `hcsparseSparseTo`, `hcsparseDenseToSparse_bufferSize`, `hcsparseDenseToSparse_analysis`, `hcsparseDenseToSparse_convert`, `hcsparseDens`, `hcsparseSpMV_bufferSize`, `hcsparseSpSV_`, `hcsparseSp`, `hcsparseSpMatSetAttribute`, `hcsparseSDDMM_bufferSize`, `hcsparseS`, `hcsparseSpGEMM_copy`, `hcsparseSpGEMMreuse_compute`

### 环境变量 / 大写常量（80）

`F3_V03`, `HTHPCC`, `HCSPARSE_STATUS_SUCCESS`, `HCSPARSE_STATUS_NOT_INITIALIZED`, `HCSPARSE_STATUS_ALLOC_FAILED`, `HCSPARSE_STATUS_INVALID_VALUE`, `HCSPARSE_STATUS_EXECUTION_FAILED`, `HCSPARSE_STATUS_INTERNAL_ERROR`, `HCSPARSE_STATUS_MATRIX_TYPE_NOT_`, `HCSPARSE_STATUS_NOT_SUPPORTED`, `HCSPARSE_STATUS_INSUFFICIENT_`, `HCSPARSE_POINTER_MODE_HOST`, `HCSPARSE_POINTER_MODE_DEVICE`, `HCSPARSE_OPERATION_NON_`, `HCSPARSE_OPERATION_TRANSPOSE`, `HCSPARSE_OPERATION_CONJUGATE_`, `HCSPARSE_ACTION_SYMBOLIC`, `HCSPARSE_ACTION_NUMERIC`, `HCSPARSE_DIRECTION_ROW`, `HCSPARSE_DIRECTION_COLUMN`, `HCSPARSE_DIAG_TYPE_NON_UNIT`, `HCSPARSE_DIAG_TYPE_UNIT`, `HCSPARSE_FILL_MODE_LOWER`, `HCSPARSE_FILL_MODE_UPPER`, `HCSPARSE_INDEX_BASE_ZERO`, `HCSPARSE_INDEX_BASE_ONE`, `HCSPARSE_MATRIX_TYPE_GENERAL`, `HCSPARSE_MATRIX_TYPE_SYMMETRIC`, `HCSPARSE_MATRIX_TYPE_HERMITIAN`, `HCSPARSE_MATRIX_TYPE_TRIANGULAR`, `HCSPARSE_ALG_MERGE_PATH`, `HCSPARSE_SOLVE_POLICY_NO_LEVEL`, `HCSPARSE_SOLVE_POLICY_USE_LEVEL`, `MAJOR_VERSION`, `MINOR_VERSION`, `PATCH_LEVEL`, `HCSPARSE_SOLVE_POLICY_USE_`, `HCSPARSE_OPERATION_NON_TRANSPOSE`, `HCSPARSE_STATUS_ZERO_PIVOT`, `HCSPARSE_SOLVE_POLICY_`, `USE_LEVEL`, `HCSPARSE_SOLVE_POLICY_NO_`, `ERR_NE`, `HPCC_CALL`, `HCSPARSE_CALL`, `HCSPARSE_`, `INDEX_BASE_ZERO`, `PARSE_MATRIX_TYPE_GENERAL`, `SPARSE_MATRIX_TYPE_GENERAL`, `ARSE_MATRIX_TYPE_GENERAL`, `HPCC_R_32F`, `HPCC_C_32F`, `HPCC_R_64F`, `HPCC_C_64F`, `HPCC_R_8I`, `HPCC_R_32I`, `HCSPARSE_FORMAT_COO`, `HCSPARSE_FORMAT_COO_AOS`, `HCSPARSE_FORMAT_CSR`, `HCSPARSE_FORMAT_CSC`, `HCSPARSE_FORMAT_BLOCKED_ELL`, `HCSPARSE_ORDER_ROW`, `HCSPARSE_ORDER_COL`, `HCSPARSE_INDEX_16U`, `HCSPARSE_INDEX_32I`, `HCSPARSE_INDEX_64I`, `HPCC_R_16F`, `HPCC_R_16BF`, `HPCC_C_16F`, `HPCC_C_16BF`, `HCSPARSE_SPARSETODENSE_ALG_DEFAULT`, `HCSPARSE_DENSETOSPARSE_ALG_DEFAULT`, `HCSPARSE_MV_ALG_DEFAULT`, `HCSPARSE_SPMV_ALG_DEFAULT`, `HCSPARSE_COOMV_ALG`, `HCSPARSE_SPMV_COO_ALG1`, `HCSPARSE_SPMV_COO_ALG2`, `PARSE_OPERATION_NON_TRANSPOSE`, `HCSPARSE_CSRMV_ALG1`, `HCSPARSE_SPMV_CSR_ALG1`
