# hcPyTorch 用户指南

> 源文档：`X系列_通用计算GPU_hcPyTorch用户指南_CN_V09.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

hcPyTorch 在 PyTorch 的基础上增加了 HTHPCC 后端，支持使用 HTHPCC 硬件加速 PyTorch 中各类计算任务。
当前发布包含以下版本安装包：
PyTorch 2.0.0 + Python 3.8
PyTorch 2.0.0 + Python 3.10
PyTorch 2.1.2 + Python 3.8
PyTorch 2.1.2 + Python 3.10
PyTorch 2.4.0 + Python 3.8
PyTorch 2.4.0 + Python 3.10
PyTorch 2.6.0 + Python 3.10
2.4.0 之前版本的 hcPyTorch 支持x86_64/Arm 架构下 Ubuntu 18/20/22 以及CentOS 8/9 系统上运行。
2.4.0 及之后版本的 hcPyTorch 支持 x86_64/Arm 架构下 Ubuntu 20/22 以及 CentOS 8/9 系统上运行。 hcPyTorch 的具体支持功能，参见 3 功能支持。

## 文档大纲

- 图目录
- 概述
- 快速安装
- 基于 pip 安装
- 环境准备
- 开始安装
- 验证安装
- 如何卸载
- 使用 Docker 运行
- 功能支持
- torch
- torch.nn
- Convolution Layers
- Recurrent Layers
- Dropout Layers
- torch.nn.functional
- torch.Tensor
- Tensor Attributes
- Tensor Views
- torch.amp
- torch.autograd
- torch.library
- torch.cuda
- cuda
- Random Number Generator
- Communication collectives
- Streams and events
- Memory management
- Tools Extension
- Jiterator (beta)
- torch.backends
- torch.backends.cuda
- torch.backends.cudnn
- torch.backends.mps
- torch.backends.mkl
- torch.backends.mkldnn
- torch.backends.openmp
- torch.backends.opt_einsum
- torch.distributed
- torch.distributions
- torch._dynamo
- torch.fft
- torch.fx
- torch.jit
- torch.linalg
- torch.package
- torch.profiler
- torch.nn.init
- torch.onnx
- torch.optim
- Complex Numbers
- DDP Communication Hooks
- torch.random
- torch.masked
- torch.nested
- torch.sparse
- torch.Storage
- torch.testing
- torch.utils.benchmark
- torch.utils.bottleneck
- torch.utils.checkpoint
- torch.utils.cpp_extension
- torch.utils.data
- torch.utils.jit
- torch.utils.model_zoo
- torch.utils.tensorboard
- Type Info
- torch. config
- 常用环境变量
- PYTORCH_DEFAULT_NCHW
- TORCH_ALLOW_TF32_CUBLAS_OVERRIDE
- PYTORCH_ALLOW_CUDA_CUDNN_TF32
- PyTorch 精度对比工具
- 接口介绍
- start_record
- record
- record_switch
- gen_report
- 生成文件介绍
- 使用流程
- 注意事项

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（5）

`F3_V09`, `HTHPCC`, `PYTORCH_DEFAULT_NCHW`, `TORCH_ALLOW_TF32_CUBLAS_OVERRIDE`, `PYTORCH_ALLOW_CUDA_CUDNN_TF32`
