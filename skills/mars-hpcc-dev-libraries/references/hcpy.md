# hcPy 使用手册

> 源文档：`X系列_通用计算GPU_hcPy使用手册_CN_V05.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

本文档主要用于指导用户在 X 系列通用计算 GPU 上安装部署和使用 hcPy。
## hcPy 介绍
hcPy 是一个兼容 NumPy 并使用X 系列 GPU 进行计算加速的 Python 工具库。hcPy 的目标是给 Python用户提供 GPU 的计算加速能力，用户只需要执行简单的代码替换就可以将原有的 NumPy 应用程序代码迁移到 X 系列 GPU 上运行。
hcPy 支持 ndarray 数据对象并提供相关的 API 接口，这些 API 接口兼容与之对应的 NumPy API，不同之处在于 hcPy 底层由 X 系列 GPU 提供计算加速。hcPy 提供的 API 接口如下：
N 维数组（ndarray）：cupy.ndarray
数据类型（dtypes）：boolean（bool）、integer（int8, int16, int32, int64, uint8, uint16, uint32, uint64 ）、float（ float16, float32, float64 ）和 complex
（complex64）
支持与 numpy.ndarray 相同的编程方式，包括基础索引、高级索引和广播
hcPy 例程
模块级函数：cupy.*
线性代数函数：cupy.linalg.*
快速傅里叶变换：cupy.fft.*
随机数生成器：cupy.random.*
hcPy 的 API 构建在 HTHPCC SDK 之上，包括 hcBLAS、hcFFT、hcSPARSE、hcSOLVER、hcRAND、 hcThrust、hcCUB，并由这些底层 SDK 提供最佳的性能。
hcPy 支持对 ndarray 对象应用自定义的核函数（kernel function），包括：
内核模版（Kernel Template）：在单个核函数中快速定义 element-wise 操作和 reduction 操作
原始内核（Raw Kernel）：快速导入现有的 HTHPCC C++代码
及时编译（JIT Compile）：从 Python 代码中编译生成内核
内核融合（Kernel Fusion）：将多个 hcPy 操作融合成一个内核
hcPy 实现了用于数据交换和互操作的标准 API， 包括 DLPack、  array_ufunc   （NEP 13）、
array_function  （NEP 18）和数组API 标准（Array API Standard NEP 47）。基于这些标准的API
和协议，hcPy 可以很容易地和 NumPy、PyTorch、TensorFlow、MPI4Py 以及其他支持相同 API 和协议的 Python 库进行数据互操作。
## 软件包信息
hcPy 提供 了 htx201-hcpy-<VERSION>-linux-x86_64.tar.xz 和 htx201-hcpy-<VERSION>-linux- aarch64.tar.xz，可以使用命令tar -xJf 进行解压，解压后的二进制软件包信息说明参见下表。
表 1-1 hcPy 发布的软件包
| 软件包类型 | 文件名示例 | 说明 |
|---|---|---|
| Python wheel 包 | numbax-x.y.z.n+bu.v.w.m.wb-cp38-cp38-linux_x86_64.whl | 适用于 x86_64 和 Python 3.8的 numbax Python 二进制扩展包 |
| Python wheel 包 | numbax-x.y.z.n+bu.v.w.m.wb-cp310-cp310-linux_x86_64.whl | 适用于 x86_64 和 Python 3.10的 numbax Python 二进制扩展包 |

## 文档大纲

- 表目录
- 概述
- hcPy 介绍
- 软件包信息
- 安装部署
- 依赖关系
- Python 依赖
- hcPy 安装与卸载
- Wheel 包
- 安装
- 卸载
- 升级
- 重安装
- 环境变量设置
- 常见问题
- hcPy 用户指南
- hcPy 基础
- hcPy N 维数组基础
- 当前设备（Current Device）
- 当前流（Current Stream）
- 数据传输（Data Transfer）
- 将数据移动到设备
- 将数据从设备移动主机
- 编写 CPU/GPU 无关代码
- 用户自定义内核
- Elementwise 内核基本概念
- 通用类型的内核
- 原始参数标识符
- Reduction 内核
- 原始内核
- 内核参数
- 用户自定义数据类型
- 原始 modules
- 内核融合
- JIT 编译内核
- 基本使用方式
- 基本设计原则
- 类型规则
- 使用限制
- 快速傅里叶变换
- 用户管理的 FFT 计划
- FFT 计划缓存
- FFT 回调
- 多 GPU FFT
- 半精度 FFT
- 内存管理
- 内存池操作
- Create an array on CPU.
- NumPy allocates 400 bytes in CPU.
- You can access statistics of these memory pools. print(mempool.used_bytes()) # 0
- Transfer the array from CPU to GPU.
- This allocates 400 bytes from the device memory pool, and another 400 # bytes fr…
- allocation size may be rounded to larger value than the requested size # for per…
- When the array goes out of scope, the allocated device memory is released # and …
- You can clear the memory pool by calling `free_all_blocks`. mempool.free_all_blo…
- 限制显存使用量
- 变更内存池
- 高性能最佳实践
- 基准测试
- 一次性开销
- 上下文初始化
- 内核编译
- 使用 hcCUB 对归约和其他例程加速
- 互操作性
- NumPy
- mpi4py
- PyTorch
- 在 PyTorch 中使用用户自定义内核
- Enforce contiguous arrays to simplify RawKernel indexing. hcpy_x = cupy.ascontig…
- the ownership of the device memory backing hcpy_y is implicitly # transferred to…
- going out of scope of this function. torch_y = torch.from_dlpack(hcpy_y) return …
- Enforce contiguous arrays to simplify RawKernel indexing. hcpy_input = cupy.from…
- the ownership of the device memory backing hcpy_grad_x is implicitly
- transferred to torch_y, so this operation is safe even after # going out of scop…
- 内存管理 RMMX
- DLPack
- DLPack 数据交换协议
- 显存指针
- Import
- Export
- HTHPCC 流指针
- Import
- Export
- hcPy 和 NumPy 的差异
- float 到 integer 类型转换
- Random 方法支持 dtype 参数
- 越界索引
- 多次引用同一位置
- 零维数组
- 归约方法
- 类型提升
- 数据类型
- 仅接受 hcPy 数组或标量的通用函数
- Random 数组种子被散列到一个数字
- NaN（not-a-number）处理
- 连续性和步长
- hcPy 编程接口
- 附录
- 术语/缩略语

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（7）

`hcPyLog`, `hcpy_custom_kernel_fwd`, `hcpy_custom_kernel_bwd`, `cp.arange`, `cp.random`, `cp.fft`, `cp.from_dlpack`

### 环境变量 / 大写常量（6）

`F3_V05`, `HTHPCC`, `HTMAP`, `HPCC_PATH`, `CUPY_CACHE_DIR`, `CUPY_ACCELERATORS`
