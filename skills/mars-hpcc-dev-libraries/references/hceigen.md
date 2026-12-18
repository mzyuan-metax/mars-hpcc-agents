# hcEigen 用户指南

> 源文档：`X系列_通用计算GPU_hcEigen用户指南_CN_V03.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

Eigen 是一个用C++ 实现的开源线性代数库。它速度快、适用性强，可以胜任从大规模的数值计算到简单的向量运算等任务。
## 安装
在安装HTHPCC  工具包时，会将Eigen  的头文件复制到系统上的标准HTHPCC  包含目录中。HTHPCC工具包的安装，参见《X 系列通用计算GPU 快速上手指南》。安装后，确保设置了环境变量 HPCC_PATH。
这里的 /opt/hpcc 路径为 HTHPCC 工具包的默认安装路径。如果安装时选择了其它路径， 则将
HPCC_PATH 设置为该路径。以下是与hcEigen 相关的头文件所在目录
Eigen 使用纯头文件库，也就是说所有源码都包含在头文件中。没有单独用于函数和类定义的 .cpp文件——所有内容都在 .h 文件中。这就让使用 Eigen 变得非常简单。只需要简单的在自己代码的开头 #include 这些头文件就可以使用Eigen。
## Eigen 应用
要使用Eigen，您只需要在Eigen 子目录和unsupported/Eigen 子目录中包含头文件。如果您想启用GPU 功能, 需要在包含 Eigen 头文件之前定义一个宏EIGEN_USE_GPU。如果目标平台是HTHPCC，则在使用htcc 编译时还需要定义一个宏EIGEN_USE_HPCC。
以下是一个使用Eigen 的简单示例：
(下页继续)
### 1
### hcEigen 用户指南
(续上页)
constexpr int n_size = 128;
std::cout << "Testing for (" << m_size << "," << k_size << "," << n_size
‹→<< ")" << std::endl;
Eigen::Tensor<float, 3, Eigen::ColMajor> t_input(m_size, k_size, n_size); Eigen::Tensor<float, 3, Eigen::ColMajor> t_result(m_size, k_size, n_
‹→size);
Eigen::Tensor<float, 3, Eigen::ColMajor> t_result_gpu(m_size, k_size, n_
‹→size);
t_input.setRandom();
std::size_t t_input_bytes = t_input.size() * sizeof(float); std::size_t t_result_bytes = t_result.size() * sizeof(float);
float* d_t_input; float* d_t_result;
gpuMalloc((void**)(&d_t_input), t_input_bytes); gpuMalloc((void**)(&d_t_result), t_result_bytes);
gpuMemcpy(d_t_input, t_input.data(), t_input_bytes,
‹→gpuMemcpyHostToDevice);
Eigen::GpuStreamDevice stream; Eigen::GpuDevice gpu_device(&stream);
Eigen::TensorMap<Eigen::Tensor<float, 3, Eigen::ColMajor> > gpu_t_input(d_t_input, Eigen::array<int, 3>(m_size, k_size, n_size));

## 文档大纲

- i
- ii
- 介绍
- 安装
- Eigen 应用
- hcEigen 用户指南
- continue;
- hcEigen 用户指南
- 工程项目中使用hcEigen
- hcEigen 用户指南
- 使用Eigen API
- 模块以及头文件

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（3）

`F3_V03`, `HPCC_PATH`, `HTHPCC`
