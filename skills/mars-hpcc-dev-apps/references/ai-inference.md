# AI 推理用户手册（HpccRT）

> 源文档：`X系列_通用计算GPU_AI推理用户手册_CN_V11.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

本文档主要用于指导用户如何使用 HpccRT 推理引擎，并快速有效地将训练好的模型部署到 X 系列 GPU上。
## HpccRT 介绍
HpccRT（HPCC Runtime）是 X 系列 GPU 上进行人工智能算法模型部署和执行的推理引擎，它是在 ONNX Runtime 上扩展了Hpcc 后端。在进行推理时，只需指定 HPCC Execution Provider（HpccEP）就可以在X 系列 GPU 上完成模型推理。HpccRT 的使用方法与 ONNX Runtime 完全兼容。
HpccRT 进行模型推理的整体架构，如图 1-1 所示，可以分为以下部分：
解析ONNX 模型，获取模型图和参数信息
对模型图进行处理，包括图优化、图拆分、图编译等
通过HpccEP 在X 系列GPU 上执行模型
图 1-1 HpccRT 的模型推理整体架构
## HpccRT 功能
HpccRT 包含了以下的功能和特性：
HpccRT 提供了 C++和 Python 接口
支持多种模型数据类型，包括 float32、float16、int8、uint8 等
支持动态 Batch 推理
支持多线程调用和多进程调用
支持模型图优化、模型量化等特性
HpccRT  工具链，包括HpccConverter、HpccQuantizer、HpccPrecision

## 文档大纲

- 概述
- HpccRT 介绍
- HpccRT 功能
- 环境依赖及 HpccRT 安装
- 环境依赖
- 安装 HpccRT
- HpccRT C++
- HpccRT Python
- 使用 HpccRT 容器镜像
- HpccRT C++ API
- 部署 ONNX 模型
- 创建 Session
- 获取模型图的输入输出信息
- 构建模型输入 Tensors
- 获取模型输出 Tensors
- 绑定输入输出设备
- 绑定输入输出数据到可分页内存上
- 绑定输入输出数据到固页内存上
- 绑定输入输出数据到显存上
- 动态 Batch 推理
- 推理原理
- 提升 HTX201 推理性能
- 设备 ID
- HpccRT 显存管理
- 自定义算子
- Domain 的定义
- Kernel 输入输出的数据排布
- HpccRT Python API
- 部署 ONNX 模型
- 创建 Session
- 获取模型图的输入输出信息
- 构建模型输入字典
- 获取模型输出
- 绑定输入输出设备
- 绑定输入输出数据到可分页内存上
- 绑定输入输出数据到固页内存上
- 绑定输入输出数据到显存上
- 动态 Batch 推理
- 提升 HTX201 推理性能
- 设备 ID 设置
- HpccRT 工具链
- HpccConverter
- 安装
- 功能列表
- 使用说明
- Caffe 模型转 ONNX 模型
- TensorFlow（H5）模型转 ONNX 模型
- TensorFlow（SavedModel）模型转 ONNX 模型
- TensorFlow（CheckPoint）模型转 ONNX 模型
- TensorFlow（pb）模型转 ONNX 模型
- Pytorch 模型转 ONNX 模型（输入包含模型定义和权重）
- Pytorch 模型转 ONNX 模型（输入仅包含权重）
- Pytorch 模型转 ONNX 模型（输入仅包含权重，且模型定义在 Torchvision 中）
- Darknet 模型转 ONNX 模型
- PaddlePaddle 模型转 ONNX 模型（输入包含权重和定义）
- PaddlePaddle 模型转 ONNX 模型（输入仅包含权重）
- PaddlePaddle 模型转 ONNX 模型（输入仅包含权重，模型在 paddle.vision 中定义）
- 动态 Batch 转换
- ONNX 简化
- FP32 转 FP16
- 子图提取
- op_set 版本转换
- Pad 融合
- Float32 转 Uint8（仅针对模型的 input 数据，非所有算子）
- HpccPrecision
- 安装
- 使用说明
- 常规模型（FP32/FP16）
- 全量模式
- 指定模式
- 量化模型（经过 HpccQuantizer 量化后的模型）
- HpccQuantizer
- 安装
- 使用说明
- 预处理说明
- dataset.txt 文本格式说明
- 注意事项
- HpccRT-LLM
- HpccRT-LLM 介绍
- HpccRT-LLM 功能
- HpccRT-LLM 使用流程
- 模型转换
- 安装
- 转换为 PMX 模型
- 操作步骤（以 llama-7b 为例）
- 模型切分
- 模型合并（可选）
- PMX 模型测试
- 导出为 ONNX 模型
- 本地模型部署精度验证
- we should rearrange the input tensors if the model exporting parameters has been…
- 本地模型部署性能测试
- 操作步骤（以 llama-7b 为例）
- 服务化部署
- 服务端部署
- 操作步骤（以 llama-7b 为例）
- C++客户端部署
- Python 客户端部署
- 服务端输出性能数据解析
- HpccRT-vLLM
- HpccRT-vLLM 介绍
- HpccRT-vLLM 功能与局限性
- HpccRT-vLLM 使用流程
- 环境准备
- 使用 vLLM 镜像
- 安装 wheel 包
- 配置环境变量
- 离线推理
- Create a sampling params object.
- Generate texts from the prompts. The output is a list of RequestOutput objects
- that contain the prompt, generated text, and other information. outputs = llm.ge…
- Print the outputs. for output in outputs:
- 吞吐测试
- Server 服务
- HpccRT-ModelZoo
- HpccRT-ModelZoo 介绍
- 模型评测条件
- 代码目录结构及说明
- 源码、模型和数据集
- 源码镜像获取
- 模型获取
- 数据集获取
- 模型评测步骤
- 启动容器镜像
- 建立数据集的关联
- 执行模型评测
- 附录
- 术语/缩略语

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（33）

`F3_V11`, `HTX201`, `HPCC_QUANTIZER_USING_HTGPU`, `MPI_LOCALRANKID`, `OMPI_COMM_WORLD_RANK`, `PMI_RANK`, `DEVICE_ID`, `MODEL_PATH`, `OUTPUT_DIR`, `TEST_DATA_DIR`, `TOKEN_IDS`, `ATTN_MASK`, `DECODING_BATCHES`, `START_POS`, `MAX_SEQLEN`, `MAX_KVLEN`, `KV_CAHCE`, `KV_SCALE`, `TEST_INPUTS`, `ODING_BATCHES`, `INPUT_DEVICES`, `MODEL_TYPE`, `MODEL_DIR`, `MODEL_PARAM_PATH`, `TENSOR_PARALLEL_SIZE`, `WARMUP_LOOPS`, `BENCHMARK_LOOPS`, `INPUT_FILE_BASE`, `INPUT_LEN`, `GENERATION_LEN`, `BATCH_SIZE_LIST`, `SHOW_PREFILL`, `HPCC_GRAPH_LAUNCH_MODE`
