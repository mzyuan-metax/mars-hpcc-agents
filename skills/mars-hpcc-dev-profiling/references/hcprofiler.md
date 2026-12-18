# hcProfiler 使用手册

> 源文档：`X系列_通用计算GPU_hcProfiler使用手册_CN_V04.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

本文描述了 HTHPCC 软件栈中 hcProfiler 工具的使用方法。
hcProfiler 是一个可视化的 GPU 性能指标分析工具，提供了一个可定制的、数据驱动的用户界面和度量集合，为开发人员提供 GPU 核函数详细的性能视图。该工具包含以下功能：
全局视角，包括 SOL 视角和各个子模块的 RoofLine 视图
不同分类的性能指标，包括 Memory、Computing、Scheduling 角度的性能指标
为每个类别进行深层次分析，包括相关模块资源使用情况和详细性能指标等

## 文档大纲

- 概述
- hcProfiler
- 安装
- 使用
- 前置要求
- 创建度量任务
- 执行度量任务
- 分析度量结果
- 卸载

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（3）

`F3_V04`, `HTHPCC`, `HPCC_PATH`
