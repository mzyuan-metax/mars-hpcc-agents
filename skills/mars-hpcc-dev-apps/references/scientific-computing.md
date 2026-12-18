# 科学计算用户手册

> 源文档：`X系列_通用计算GPU_科学计算用户手册_CN_V03.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

## 编写目的
本文档主要用于介绍科学计算软件框架，并指导用户使用这一软件框架助力高性能科学计算（HPC）程序的开发和使用。
图 1-1 X 系列 GPU 通用计算架构
## 科学计算软件框架介绍
HTHPCC SDK 集成了可靠的编译器、经过验证和优化的数学库、AI 算子库、支持多卡互联的通讯库以及调试分析工具，旨在提供高效的高性能科学计算程序开发和使用的支持。
HTHPCC 编译器支持使用 C 和 C++编程语言进行开发。使用 C/C++进行 GPU 内核（kernel）编程可以结合 driver API 和 runtime API，实现对 GPU 行为的精细控制，以最大程度地优化 GPU 调度，充分发挥 GPU 的性能潜力。针对 Fortran，可以使用 Fortran 与C/C++ GPU 内核函数混编的形式，实现Fortran 科学计算应用的 GPU 移植和加速。
HPC SDK 提供了一系列经过验证和优化的数学库，如基本线性代数库hcBLAS、稀疏矩阵库 hcSPARSE、线性方程直接求解器hcSOLVER、快速傅里叶变换（FFT）库 hcFFT、随机数库 hcRAND 以及并行算法和
数据结构库 hcCUB、hcThrust 等。这些数学库的持续优化和扩展，旨在帮助用户在 X 系列 GPU 平台上运行高性能科学计算程序，不断提升性能。
此外，HPC SDK 以及经 HTHPCC 充分验证的 HPC 应用，将通过 Docker 镜像的方式进行发布，简化了应用开发到部署的过程。容器将 SDK 模块及其所有依赖的软件开发环境打包合并为一个软件包，使其在不受底层主机操作系统限制的情况下使用。

## 文档大纲

- 概述
- 编写目的
- 科学计算软件框架介绍
- HTHPCC 容器化应用
- 基于 Docker 的容器化应用
- 准备步骤
- 验证编译和运行环境
- 发布 HTHPCC 的应用程序
- 容器提交构建方式
- Dockerfile 构建方式
- 基于 Singularity 的容器化应用
- 示例
- 基于 Slurm 集群的容器化应用
- 示例
- hcThrust 并行库
- 并行算法
- thrust::transform
- thrust::reduce
- thrust::copy
- 迭代器 iterator
- thrust::constant_iterator
- thrust::counting_iterator
- thrust::permutation_iterator
- thrust::transform_iterator
- thrust::zip_iterator 与 thrust::tuple
- 统一寻址内存模型
- 使用方法
- 技术实现
- 使用示例（C++）
- 示例 1
- 示例 2
- OpenMP 与 OpenACC
- OpenMP
- 计算构件
- 代码示例 1
- C/C++
- Fortran
- 代码示例 2
- C/C++
- Fortran
- 数据管理
- C/C++
- Fortran
- OpenACC
- 计算构件
- Kernels 构件
- C/C++
- Fortran
- Parallel 构件
- C/C++
- Fortran
- Loop 构件
- C/C++
- Fortran
- C/C++
- Fortran
- 数据管理
- C/C++
- Fortran
- 调用 HTHPCC
- MPI 通讯协议
- 常用 API
- 使用示例
- 编译 MPI 程序
- 运行 MPI 程序
- MPI 程序性能分析
- 并行编程库适配
- Kokkos 与 RAJA
- Kokkos 与 RAJA 的基本用法
- 安装与编译
- Kokkos 安装
- RAJA 安装
- 应用程序的编译与执行
- Kokkos 应用程序
- RAJA 应用程序
- Kokkos 代码示例
- RAJA 代码示例
- Kokkos/RAJA 与 HTHPCC 平台的适配
- shuffle 相关接口的使用
- 汇编指令
- 高性能求解器适配
- PETSc 与 HYPRE
- PETSc 与 HYPRE 的使用
- MARS DockerHub HPC APP
- 基准测试
- HPL
- hpccHPCG
- SHOC
- 材料力学与分子动力学
- VASP
- CP2K
- GROMACS
- LAMMPS
- OpenMM
- NAMD
- Amber
- 并行编程库
- RAJA
- Kokkos
- 求解器
- PETSc
- HYPRE
- 生物医学与健康
- AutoDock
- BlastP
- RELION
- BART
- 力学
- PyFR
- MARSFOAM（OpenFOAM）
- SPECFEM3D
- 可视化
- Cycles
- 附录
- 术语/缩略语

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（4）

`F3_V03`, `HTHPCC`, `MEMORY_ORDER`, `MEMORY_SCOPE`
