# hcFaiss 使用手册

> 源文档：`X系列_通用计算GPU_hcFaiss使用手册_CN_V05.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

hcFaiss 是 Faiss 在HTHPCC 框架下的实现，HTHPCC 是X 系列 GPU 的计算框架。hcFaiss 支持 Faiss 的所有功能，包括：
提供多种向量搜索算法，如 IVF、LSH、PQ、HNSW 等
提供多种语言的接口，如 Python、C++等
支持多种向量数据的应用，如图像检索、文本检索、语音检索等
X 系列 GPU 提供了多种平台上的二进制发布包，能够帮助用户实现快速部署；同时也提供了源代码补丁，方便用户在 HTHPCC 上编译 Faiss。
本文档主要用于指导用户在使用X 系列GPU 时，使用hcFaiss 进行向量搜索，并且完成相关的应用部署。

## 文档大纲

- 图目录
- 表目录
- 概述
- 快速入门
- 软件包
- 软件包信息
- 软件包内容
- 安装部署
- 操作系统及依赖
- hcFaiss 安装
- hcFaiss 使用
- 代码示例（C++）
- 注意事项
- 代码示例（Python）
- 常见问题
- OpenBLAS 引起 coredump
- 环境变量设置
- hcFaiss 基本概念
- 向量数据
- 向量索引
- 支持 GPU 加速的索引
- 选择索引的建议
- 向量间的距离
- 浮点向量的距离
- 欧氏距离
- 内积距离
- 余弦距离
- 二值向量的距离
- hcFaiss 编程指南
- hcFaiss 索引接口
- 索引的基本使用
- 创建索引
- 代码示例（C++）
- 代码示例（Python）
- 训练索引
- 代码示例（C++）
- 代码示例（Python）
- 添加向量数据
- 代码示例（C++）
- 代码示例（Python）
- 搜索向量
- 代码示例（C++）
- 代码示例（Python）
- hcFaiss GPU 索引的支持
- GpuIndexFlat
- GpuIndexIVFFlat
- GpuIndexIVFPQ
- GpuIndexIVFScalarQuantizer
- 附录
- 术语/缩略语

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（3）

`faiss`, `hcfaiss`, `hcfaiss发布包会安装`

### 环境变量 / 大写常量（4）

`F3_V05`, `HTHPCC`, `HTMAP`, `HPCC_VISIBLE_DEVICES`
