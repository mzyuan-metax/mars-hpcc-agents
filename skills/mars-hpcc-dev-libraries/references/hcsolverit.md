# hcSolverIT API 参考

> 源文档：`X系列_通用计算GPU_hcSolverIT API参考_CN_V03.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

hcSolverIT 库是建立在HTHPCC 运行时环境(HTHPCC 工具包的一部分) 和MARS 软件库之上实现的稀疏线性系统迭代求解器和预条件子。该库设计成可从 C++ 代码中调用。它使用 MARS 的HTHPCC 运行时环境在GPU 设备上运行。
hcSolverIT 库支持以下求解器或预条件子：
代数多网格(AMG)：提供经典的AMG 和聚合AMG，其中包含AMG 求解过程的不同选项。例如，循环可以是CG，CGF，F，V 或W。
简单的松弛迭代求解器：例如，高斯‑赛戴尔(Gauss‑Seidel)、雅可比(Jacobi)  及其变体。
多项式迭代求解器：例如，切比雪夫多项式(Chebyshev Polynomial) 方法。
克雷洛夫求解器：例如，共轭梯度 (Conjugate Gradient，CG)、广义最小残差 (Generalized Minimum Residual，GMRES) 及其变体。
不完全直接求解器：例如，不完全LU 分解。
预条件求解器：例如，预条件共轭梯度(Preconditioned Conjugate Gradient，PCG)、预条件广义最小残差(Preconditioned Generalized Minimum Residual，PGMRES) 等。
hcSolverIT 的功能分为以下几类：
实用程序参考：描述用于内存管理、文件输入/输出以及链接库实用程序的可用实用程序函数。
配置参考：描述配置句柄的操作，该句柄将包含内存信息和求解器设置。
资源参考：描述资源句柄的操作，该句柄指示求解器将使用的内存资源。
矩阵参考：描述矩阵句柄的操作。
向量参考：描述向量句柄的操作。
求解器参考：描述求解器句柄的操作。
## 安装hcSolverIT
hcSolverIT 是一个与HTHPCC 工具包一起发布和安装的库。HTHPCC 工具包的安装，参见《X 系列通用计算GPU 快速上手指南》。安装 HTHPCC 工具包后，请确保设置了环境变量HPCC_PATH。
hcSolverIT API 相关文件如下所示。
在使用hcSolverIT 库编译代码之前，请确保环境变量ISU_FASTMODEL 设置为 1。
#### 1
## 示例
请参考使用hcSolverIT 编写代码的示例。它们展示了使用 hcSolverIT 库应用程序编程接口(Application Programing Interface，API) 编写的一些C++ 应用程序。一个单节点示例如下所示。
#include <vector>
#include <stdio.h> #include <stdlib.h> #include <string.h>
#include "amgx_c.h" #include "hc_runtime.h"
int main() {
// 步骤 1：输入索引基数为 0 的 Csr 矩阵
int n = 12; int nnz = 61;
int block_dimx = 1; int block_dimy = 1;
| std::vector<int> A_rows = {0, ‹→61}; | std::vector<int> A_rows = {0, ‹→61}; | std::vector<int> A_rows = {0, ‹→61}; | 4, | 8, | 13, 21, 25, 32, 36, 41, | 13, 21, 25, 32, 36, 41, | 46, | 50, | 57, |
|---|---|---|---|---|---|---|---|---|---|

## 文档大纲

- i
- iii
- 介绍
- 安装hcSolverIT
- 示例
- include <vector>
- include <stdio.h> #include <stdlib.h> #include <string.h>
- include "amgx_c.h" #include "hc_runtime.h"
- hcSolverIT 应用程序编程接口
- HCSOLVERIT_Mode
- HCSOLVERIT_RC
- HCSOLVERIT_SOLVE_STATUS
- HCSOLVERIT_initialize()
- HCSOLVERIT_API HCSOLVERIT_finalize()
- HCSOLVERIT_initialize_plugins()
- HCSOLVERIT_finalize_plugins()
- HCSOLVERIT_get_api_version()
- 输入
- HCSOLVERIT_get_error_string()
- 输入
- 输出
- HCSOLVERIT_get_build_info_strings()
- 输出
- HCSOLVERIT_pin_Memory()
- 输入
- HCSOLVERIT_unpin Memory()
- 输入
- HCSOLVERIT_install_signal_handler()
- HCSOLVERIT_reset_signal_handler()
- HCSOLVERIT_register_print_callback()
- 输入
- HCSOLVERIT_read_system()
- 输入
- 输出
- HCSOLVERIT_read_system_distributed()
- 输入
- 输出
- HCSOLVERIT_read_system_global()
- 输出
- HCSOLVERIT_read_system_maps_one_ring()
- 输入
- 输出
- HCSOLVERIT_free_system_maps_one_ring()
- 输入
- HCSOLVERIT_write_system()
- 输入
- HCSOLVERIT_write_system_distributed()
- 输入
- HCSOLVERIT_config_create()
- 输入
- 输出
- HCSOLVERIT_config_create_from_file()
- 输入
- 输出
- HCSOLVERIT_config_get_default_number_of_rings()
- 输入
- 输出
- HCSOLVERIT_config_destroy()
- 输入
- HCSOLVERIT_resources_create()
- 输入
- 输出
- HCSOLVERIT_resources_create_simple()
- 输入
- 输出
- HCSOLVERIT_resources_destroy()
- 输入
- HCSOLVERIT_matrix_create()
- 输入
- 输出
- HCSOLVERIT_matrix_destroy()
- 输入
- HCSOLVERIT_matrix_upload_all()
- 输入
- HCSOLVERIT_matrix_upload_all_global()
- 输入
- 输出
- HCSOLVERIT_matrix_replace_coefficients()
- 输入
- HCSOLVERIT_matrix_get_size()
- 输入
- 输出
- HCSOLVERIT_matrix_comm_from_maps()
- 输入
- HCSOLVERIT_matrix_comm_from_maps_one_ring()
- 输入
- HCSOLVERIT_vector_create()
- 输入
- 输出
- HCSOLVERIT_vector_destroy()
- 输入
- HCSOLVERIT_vector_upload()
- 输入
- HCSOLVERIT_vector_download()
- 输入
- 输出
- HCSOLVERIT_vector_set_zero()
- 输入
- HCSOLVERIT_vector_get_size()
- 输入
- 输出
- HCSOLVERIT_vector_bind()
- 输入
- HCSOLVERIT_solver_create()
- 输入
- 输出
- HCSOLVERIT_solver_destroy()
- 输入
- HCSOLVERIT_solver_setup()
- 输入
- HCSOLVERIT_solver_solve()
- 输入
- 输出
- HCSOLVERIT_solver_solve_with_0_initial_guess()
- 输入
- 输出
- HCSOLVERIT_solver_get_iterations_number()
- 输入
- 输出
- HCSOLVERIT_solver_get_iteration_residual()
- 输入
- 输出
- HCSOLVERIT_solver_get_status()
- 输入
- 输出

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（102）

`hcMalloc`, `hcMemcpy`, `hcFree`, `HCSOLVERIT_Mode`, `HCSOLVERIT_RC`, `HCSOLVERIT_SOLVE_STATUS`, `HCSOLVERIT_initialize`, `HCSOLVERIT_API`, `HCSOLVERIT_finalize`, `HCSOLVERIT_initialize_plugins`, `HCSOLVERIT_finalize_plugins`, `HCSOLVERIT_get_api_version`, `HCSOLVERIT_get_error_string`, `HCSOLVERIT_get_build_info_strings`, `HCSOLVERIT_pin_Memory`, `HCSOLVERIT_unpin`, `HCSOLVERIT_install_signal_handler`, `HCSOLVERIT_reset_signal_handler`, `HCSOLVERIT_register_print_callback`, `HCSOLVERIT_read_system`, `HCSOLVERIT_read_system_distributed`, `HCSOLVERIT_read_system_global`, `HCSOLVERIT_read_system_maps_one_ring`, `HCSOLVERIT_free_system_maps_one_ring`, `HCSOLVERIT_write_system`, `HCSOLVERIT_write_system_distributed`, `HCSOLVERIT_config_create`, `HCSOLVERIT_config_create_from_file`, `HCSOLVERIT_config_get_default_number_of_rings`, `HCSOLVERIT_config_destroy`, `HCSOLVERIT_resources_create`, `HCSOLVERIT_resources_create_simple`, `HCSOLVERIT_resources_destroy`, `HCSOLVERIT_matrix_create`, `HCSOLVERIT_matrix_destroy`, `HCSOLVERIT_matrix_upload_all`, `HCSOLVERIT_matrix_upload_all_global`, `HCSOLVERIT_matrix_replace_coefficients`, `HCSOLVERIT_matrix_get_size`, `HCSOLVERIT_matrix_comm_from_maps`, `HCSOLVERIT_matrix_comm_from_maps_one_ring`, `HCSOLVERIT_vector_create`, `HCSOLVERIT_vector_destroy`, `HCSOLVERIT_vector_upload`, `HCSOLVERIT_vector_download`, `HCSOLVERIT_vector_set_zero`, `HCSOLVERIT_vector_get_size`, `HCSOLVERIT_vector_bind`, `HCSOLVERIT_solver_create`, `HCSOLVERIT_solver_destroy`, `HCSOLVERIT_solver_setup`, `HCSOLVERIT_solver_solve`, `HCSOLVERIT_solver_solve_with_0_initial_guess`, `HCSOLVERIT_solver_get_iterations_number`, `HCSOLVERIT_solver_get_iteration_residual`, `HCSOLVERIT_solver_get_status`, `HCSOLVERIT_mode_dDDI`, `HCSOLVERIT_config_handle`, `HCSOLVERIT_resources_handle`, `HCSOLVERIT_matrix_handle`, `HCSOLVERIT_vector_handle`, `HCSOLVERIT_solver_handle`, `HCSOLVERIT_SOLVE_FAILED`, `HCSOLVERIT_unset`, `HCSOLVERIT_modeRange`, `HCSOLVERIT_mode_hDDI`, `HCSOLVERIT_mode_hDFI`, `HCSOLVERIT_mode_hFFI`, `HCSOLVERIT_mode_dDFI`, `HCSOLVERIT_mode_dFFI`, `HCSOLVERIT_mode_hIDI`, `HCSOLVERIT_mode_hIFI`, `HCSOLVERIT_mode_dIDI`, `HCSOLVERIT_mode_dIFI`, `HCSOLVERIT_mode_hZZI`, `HCSOLVERIT_mode_hZCI`, `HCSOLVERIT_mode_hCCI`, `HCSOLVERIT_mode_dZZI`, `HCSOLVERIT_mode_dZCI`, `HCSOLVERIT_mode_dCCI`, `HCSOLVERIT_modeNum`, `HCSOLVERIT_ModeInst`, `HCSOLVERIT_RC_OK`, `HCSOLVERIT_RC_BAD_PARAMETERS`, `HCSOLVERIT_RC_UNKNOWN`, `HCSOLVERIT_RC_NOT_SUPPORTED_TARGET`, `HCSOLVERIT_RC_NOT_SUPPORTED_BLOCKSIZE`, `HCSOLVERIT_RC_HPCC_FAILURE`, `HCSOLVERIT_RC_THRUST_FAILURE`, `HCSOLVERIT_RC_NO_MEMORY`, `HCSOLVERIT_RC_IO_ERROR`, `HCSOLVERIT_RC_BAD_MODE`, `HCSOLVERIT_RC_CORE`, `HCSOLVERIT_RC_PLUGIN`, `HCSOLVERIT_RC_BAD_CONFIGURATION`, `HCSOLVERIT_RC_NOT_IMPLEMENTED`, `HCSOLVERIT_RC_LICENSE_NOT_FOUND`, `HCSOLVERIT_RC_INTERNAL`, `HCSOLVERIT_SOLVE_SUCCESS`, `HCSOLVERIT_SOLVE_DIVERGED`, `HCSOLVERIT_SOLVE_NOT_CONVERGED`, `amgx_c`

### 环境变量 / 大写常量（25）

`F3_V03`, `HCSOLVERIT_RC`, `HCSOLVERIT_SOLVE_STATUS`, `HCSOLVERIT_API`, `HTHPCC`, `HCSOLVERIT_SOLVE_FAILED`, `HCSOLVERIT_RC_OK`, `HCSOLVERIT_RC_BAD_PARAMETERS`, `HCSOLVERIT_RC_UNKNOWN`, `HCSOLVERIT_RC_NOT_SUPPORTED_TARGET`, `HCSOLVERIT_RC_NOT_SUPPORTED_BLOCKSIZE`, `HCSOLVERIT_RC_HPCC_FAILURE`, `HCSOLVERIT_RC_THRUST_FAILURE`, `HCSOLVERIT_RC_NO_MEMORY`, `HCSOLVERIT_RC_IO_ERROR`, `HCSOLVERIT_RC_BAD_MODE`, `HCSOLVERIT_RC_CORE`, `HCSOLVERIT_RC_PLUGIN`, `HCSOLVERIT_RC_BAD_CONFIGURATION`, `HCSOLVERIT_RC_NOT_IMPLEMENTED`, `HCSOLVERIT_RC_LICENSE_NOT_FOUND`, `HCSOLVERIT_RC_INTERNAL`, `HCSOLVERIT_SOLVE_SUCCESS`, `HCSOLVERIT_SOLVE_DIVERGED`, `HCSOLVERIT_SOLVE_NOT_CONVERGED`
