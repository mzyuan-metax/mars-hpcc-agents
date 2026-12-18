# hcApex 用户指南

> 源文档：`X系列_通用计算GPU_hcApex用户指南_CN_V03.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

hcApex 在Apex 的基础上增加了 HTHPCC 后端，支持使用 HTHPCC 硬件加速Apex 中各类计算任务。当前发布包含以下版本安装包：
基于 hcPyTorch 2.0.0 编译的 Python 3.8 版本 hcApex0.1
基于 hcPyTorch 2.0.0 编译的 Python 3.10 版本 hcApex0.1
基于 hcPyTorch 2.1.2 编译的 Python 3.8 版本 hcApex0.1
基于 hcPyTorch 2.1.2 编译的 Python 3.10 版本 hcApex0.1
基于 hcPyTorch 2.4.0 编译的 Python 3.8 版本 hcApex0.1
基于 hcPyTorch 2.4.0 编译的 Python 3.10 版本 hcApex0.1
基于 hcPyTorch 2.6.0 编译的 Python 3.10 版本 hcApex0.1
基于2.4.0 之前版本hcPyTorch 编译的hcApex 支持在x86_64/Arm 架构下Ubuntu 18/20/22 以及CentOS 8/9 系统上运行。基于 2.4.0 及之后版本 hcPyTorch 编译的 hcApex 支持在 x86_64/Arm 架构下 Ubuntu 20/22 以及 CentOS 8/9 系统上运行。hcApex 的具体支持功能，参见 3 功能支持。

## 文档大纲

- 概述
- 快速安装
- 基于 pip 安装
- 环境准备
- 开始安装
- 验证安装
- 如何卸载
- 使用 Docker 运行
- 功能支持
- apex.fused_dense.FusedDense
- apex.transformer.functional.FusedScaleMaskSof tmax
- apex.normalization.FusedLayerNorm
- apex.normalization.FusedRMSNorm
- apex.normalization.MixedFusedLayerNorm
- apex.normalization.MixedFusedRMSNorm
- apex.contrib.layer_norm.FastLayerNorm

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（6）

`F3_V03`, `HTHPCC`, `APEX_VERSION`, `HPCC_VERSION`, `PYTHON_VERSION`, `N_VERSION`
