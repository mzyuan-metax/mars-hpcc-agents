# hcSOLVER API 参考

> 源文档：`X系列_通用计算GPU_hcSOLVER API参考_CN_V03.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

hcSOLVER 库是一个基于 hcBLAS 和 hcSPARSE 库的高级软件包。它在 HTHPCC Runtime（HTHPCC Toolkit 的一部分）上实现了类似LAPACK 的功能，例如稠密矩阵的常用矩阵分解和三角求解例程、稀疏最小二乘法求解器和特征值求解器等。包括两个模块，对应两个API 集合：
在单GPU 上的hcSOLVER API
在单节点多GPU 上的hcsolverMG API
hcsolverMG 适用于多GPU 应用程序。它在当前版本不受支持。
hcSOLVER 将三个独立的组件整合到了统一的框架下。hcSOLVER 的第一部分叫做 hcsolverDN，主要用于处理稠密矩阵分解和求解例程，例如LU 分解、QR 分解、SVD 分解和LDLT 分解，hcSOLVER 还提供了一些有用的工具函数，如矩阵和向量置换。其次，hcsolverSP 基于稀疏 QR 分解方法 (sparse QR factorization) 提供了一组新的稀疏例程(sparse routines)。由于在因式分解中，并不是所有矩阵都具有适合并行处理(parallelism) 的良好稀疏性模式(sparsity pattern)，所以hcsolverSP 库还提供了处理类顺序矩阵(sequential‑like matrices) 的CPU 路径。对于那些具有高并行性的矩阵，这种GPU 路径将提供更高的性能。最后一部分是hcsolverRF，这是一个稀疏重因式分解（sparse re‑factorization）软件包，在解决一系列具有相同稀疏性模式但系数变化的矩阵时可以提供非常好的性能。
当前版本暂不支持hcsolverSp 和hcsolverRf。
## hcsolverDN：Dense LAPACK
hcsolverDN 库被设计用于求解形如以下的稠密线性系统(dense linear systems)
Ax = b
其中系数矩阵 A ∈ Rnxn ，右端向量 b ∈ Rn 和结果向量 x ∈ Rn。hcsolverDN 库提供了 QR 分解 (QR factorization) 和使用部分主元消元法(partial pivoting) 的LU 分解以处理可能是非对称的一般矩阵A 。 Cholesky 分解(Cholesky factorization) 也用于对称/厄米特矩阵(symmetric/Hermitian matrices)。对于对称不定矩阵(symmetric indefinite matrices)，我们提供了Bunch‑Kaufman（LDL）分解。
hcsolverDN 库还提供了非常有用的双对角化例程(bidiagonalization routine) 和奇异值分解（singular value decomposition, SVD）。
hcsolverDN 库主要面向LAPACK 中广受欢迎的计算稠密型(computationally‑intensive) 例程，而且提供了与LAPACK 兼容的API。用户可以使用hcsolverDN 加速这些耗时的例程，其他例程继续在LAPACK中，无需对现有代码进行重大修改。
## 命名约定(Naming Conventions)
hcsolverDN 库提供两个不同的API：legacy 和generic 。
传统 API 中的函数支持 float, double, hcComplex 和 hcDoubleComplex 这些数据类型。传统 API的命名约定如下：

## 文档大纲

- 介绍
- hcsolverDN：Dense LAPACK
- 命名约定(Naming Conventions)
- 异步执行(Asynchronous Execution)
- 库属性
- hcsolverDnCreateParams()
- hcsolverDnDestroyParams()
- hcsolverDnSetAdvOptions()
- 稠密线性求解器参考（legacy）
- hcsolverDn<t>potrf()

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（120）

`hcsolverDnCreate`, `hcsolverDnDestroy`, `hcsolverDnSetStream`, `hcsolverDnGetStream`, `hcsolverDnCreateSyevjInfo`, `hcsolverDnDestroySyevjInfo`, `hcsolverDnXsyevjSetTolerance`, `hcsolverDnXsyevjSetMaxSweeps`, `hcsolverDnXsyevjSetSortEig`, `hcsolverDnXsyevjGetResidual`, `hcsolverDnXsyevjGetSweeps`, `hcsolverDnCreateGesvdjInfo`, `hcsolverDnDestroyGesvdjInfo`, `hcsolverdnxgesvdjsettolerance`, `hcsolverDnXgesvdjSetMaxSweeps`, `hcsolverDnXgesvdjSetSortEig`, `hcsolverDnXgesvdjGetResidual`, `hcsolverDnXgesvdjGetSweeps`, `hcsolverDnCreateParams`, `hcsolverDnDestroyParams`, `hcsolverDnSetAdvOptions`, `hcsolverDnPotrf`, `hcsolverDnPotrs`, `hcsolverDnGetrf`, `hcsolverDnGetrs`, `hcsolverDnGeqrf`, `hcsolverDnGesvd`, `hcsolverDnSyevd`, `hcsolverDnSyevdx`, `hcsolverDnXpotrf`, `hcsolverDnXpotrs`, `hcsolverDnXgetrf`, `hcsolverDnXgetrs`, `hcsolverDnXgeqrf`, `hcsolverDnXsytrs`, `hcsolverDnXtrtri`, `hcsolverDnXgesvd`, `hcsolverDnXgesvdp`, `hcsolverDnXgesvdr`, `hcsolverDnXsyevd`, `hcsolverDnXsyevdx`, `hcMemcpy`, `hcMalloc`, `hcMemcpyAsync`, `hcsolverDnZKgesv_bufferSize`, `hcsolverDnZEgesv_bufferSize`, `hcsolverDnZYgesv_bufferSize`, `hcsolverDnCCgesv_bufferSize`, `hcsolverDnCKgesv_bufferSize`, `hcsolverDnCEgesv_bufferSize`, `hcsolverDnCYgesv_bufferSize`, `hcsolverStatus_t`, `hcsolverDnDDgesv_bufferSize`, `hcsolverDnDSgesv_bufferSize`, `hcsolverDnDHgesv_bufferSize`, `hcsolverDnDBgesv_bufferSize`, `hcsolverDnDXgesv_bufferSize`, `hcsolverDnSSgesv_bufferSize`, `hcsolverDnSHgesv_bufferSize`, `hcsolverDnSBgesv_bufferSize`, `hcsolverDnZCgesv`, `hcsolverDnZKgesv`, `hcsolverDnZEgesv`, `hcsolverDnZYgesv`, `hcsolverDnCCgesv`, `hcsolverDnCKgesv`, `hcsolverDnCEgesv`, `hcsolverDnCYgesv`, `hcsolverDnDDgesv`, `hcsolverDnDSgesv`, `hcsolverDnDHgesv`, `hcsolverDnDBgesv`, `hcsolverDnDXgesv`, `hcsolverDnSSgesv`, `hcsolverDnGesvd_bufferSize`, `hcsolverDnSyevdx_bufferSize`, `hcsolverDnXsytrf`, `hcsolverDnXsytrs_bufferSize`, `hcsolverDN`, `hcsolverDnHandle_t`, `hcsolverEigType_t`, `hcsolverEigMode_t`, `hcsolverDnFunction_t`, `hcsolverAlgMode_t`, `hcsolverDn`, `hcsolverMG`, `hcsolverSP`, `hcsolverRF`, `hcsolverSp`, `hcsolverRf`, `hcsolver`, `hcsolver_STATUS_NOT_INITIALIZED`, `hcsolverDN_GETRF`, `hcsolver_ALG_0`, `hcsolver_STATUS_NOT_SUPPORTED`, `hcsolver_ALG_1`, `hcsolverDnGetrf_bufferSize`, `hcsolverDnSetAdvOptions函数设置`, `hcsolverDNGetrf`, `hcsolver_STATUS_SUCCESS`, `hcsolverDnZZgesv`, `hcsolverDnSHgesv`, `hcsolverDnSBgesv`, `hcsolverHandle_t`, `hcsolverDnGeqrf_bufferSize`, `hcsolverDnXgesvdjSetTolerance`, `hcsolver_EIG_MODE_VECTOR`, `hcsolverDnSyevd_bufferSize`, `hcsolver_EIG_MODE_NOVECTOR`, `hcsolverDnXpotrf_bufferSize`, `hcsolverDnXgetrf_bufferSize`, `hcsolverDnXgetrss`, `hcsolverDnXgeqrf_bufferSize`, `hcsolverDnXtrtri_bufferSize`, `hcsolverDnXgesvd_bufferSize`, `hcsolverDnXgesvdp_bufferSize`, `hcsolverDnXgesvdr_bufferSize`, `hcsolverDnXsyevd_bufferSize`, `hcsolverdnxsyyevd`, `hcsolverDnXsyevdx_bufferSize`

### 环境变量 / 大写常量（39）

`F3_V03`, `HTHPCC`, `MAJOR_VERSION`, `MINOR_VERSION`, `PATCH_LEVEL`, `HCBLAS_FILL_MODE_LOWER`, `HCBLAS_FILL_MODE_UPPER`, `HCBLAS_OP_N`, `HCBLAS_OP_T`, `HCBLAS_OP_C`, `HCSOLVER_EIG_TYPE_1`, `HCSOLVER_EIG_TYPE_2`, `HCSOLVER_EIG_TYPE_3`, `HCSOLVER_EIG_MODE_NOVECTOR`, `HCSOLVER_EIG_MODE_VECTOR`, `HCSOLVER_STATUS_SUCCESS`, `HCSOLVER_STATUS_NOT_INITIALIZED`, `HCSOLVER_STATUS_ALLOC_FAILED`, `HCSOLVER_STATUS_INVALID_VALUE`, `HCSOLVER_STATUS_EXECUTION_FAILED`, `HCSOLVER_STATUS_INTERNAL_ERROR`, `HCSOLVER_STATUS_MATRIX_TYPE_NOT_SUPPORTED`, `HCSOLVER_STATUS_NOT_SUPPORTED`, `HCSOLVER_STATUS_IRS_INFOS_NOT_INITIALIZED`, `HPCC_R_32F`, `HPCC_R_64F`, `HPCC_C_32F`, `HPCC_C_64F`, `HCSOLVER_ALG_0`, `HCSOLVER_ALG_1`, `HCSOLVER_STATUS_IRS_OUT_OF_RANGE`, `HCSOLVER_STATUS_INVALID_WORKSPACE`, `HCBLAS_SIDE_LEFT`, `HCBLAS_SIDE_RIGHT`, `HCSOLVER_EIG_RANGE_ALL`, `HCSOLVER_EIG_RANGE_V`, `HCSOLVER_EIG_RANGE_I`, `HCBLAS_FILL_MODE_LOWERV`, `HCSOLVER_EIG_MODE_VECTORL`
