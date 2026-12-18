# hcTracer 使用手册

> 源文档：`X系列_通用计算GPU_hcTracer使用手册_CN_V04.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

本文描述了 HTHPCC 软件栈中 hcTracer 工具的使用方法。
hcTracer 主要抓取HTHPCC 应用程序的活动事件，并将活动事件按照时间序列进行展示。
hcTracer 分为两部分，分别是用于采集数据的采样端程序 hcTracer ，以及用于显示活动序列的 hcTracer-Viewer。
支持抓取的数据类型包括：
HTHPCC Runtime API，主要是 HTHPCC 软件栈提供的API 活动
HTHPCC Kernel，运行在 X 系列 GPU 上的核函数
HCTX，自定义标签段数据

## 文档大纲

- 概述
- hcTracer
- 安装
- 使用
- 卸载
- hcTracer-Viewer
- 安装
- 使用
- 卸载

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（2）

`F3_V04`, `HTHPCC`
