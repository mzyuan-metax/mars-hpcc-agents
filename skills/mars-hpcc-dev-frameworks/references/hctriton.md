# hcTriton 用户指南

> 源文档：`X系列_通用计算GPU_hcTriton用户指南_CN_V02.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

hcTriton 在 Triton 的基础上增加了 HTHPCC 后端，支持使用 HTHPCC 硬件加速 Triton 中各类计算任务。当前发布包含以下版本安装包：
Triton2.1.0 + Python 3.8/3.10
Triton3.0.0 + Python 3.8/3.10
支持x86_64/Arm 架构下 Ubuntu 20/22 以及 CentOS 8/9 系统上运行。hcTriton 的具体支持功能，参见 3 功能支持。

## 文档大纲

- 概述
- 快速安装
- 基于 pip 安装
- 环境准备
- 开始安装
- 验证安装
- 如何卸载
- 功能支持
- 基本功能
- 扩展功能
- triton.Config
- pipeline
- triton.autotune
- 常用环境变量
- TRITON_DISABLE_SWIZZLE

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（6）

`F3_V02`, `HTHPCC`, `TRITON_ENABLE_PERSISTENT_AUTOTUNE_CONFIGS`, `TRITON_AUTOTUNE_CONFIG_PATH`, `USER_DEFINED_PERSISTENT_PATH`, `TRITON_DISABLE_SWIZZLE`
