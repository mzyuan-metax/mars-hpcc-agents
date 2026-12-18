# X 系列 GPU 驱动安装指南

> 源文档：`X系列_通用计算GPU_驱动安装指南_CN_V02.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

本文档详细描述了 X 系列 GPU 的驱动安装方法，主要包括 GPU 内核驱动安装，以及 GPU 固件升级等内容。
本文档主要适用于以下人员：
服务器管理员
X 系列 GPU 用户

## 文档大纲

- 概述
- 安装与维护
- 用户须知
- 系统支持范围
- 安装包说明
- 物理机上安装驱动和固件
- 确认服务器架构，操作系统和内核版本
- 创建运行用户
- 安装驱动
- 安装环境确认系统兼容性要求
- 环境检查
- 二进制文件直接安装
- 更新固件
- 卸载驱动
- 虚拟化支持
- 虚拟机环境配置选项
- 宿主机 BIOS 配置说明
- 宿主机 Linux 内核虚拟化参数配置
- Hypervisor 支持
- 虚拟机配置建议
- 内核驱动程序
- 驱动安装与反安装
- htgvm 驱动的配置文件和主要参数
- 设备模型
- 物理 GPU 透传
- 固件
- 注意事项
- SRIOV
- Flat 模式
- 驱动安装与反安装
- 驱动加载与卸载
- 固件
- VF 透传
- 驱动安装与反安装
- 驱动加载与卸载
- 固件
- 注意事项
- VF0 显存大小
- Linux DRM 对显卡数量的限制
- 互联模式的限制
- VF 不支持 ATS
- sGPU
- 设备管理
- 资源管理
- 显存配额
- 算力配额
- 调度机制
- 调度策略
- timeslice
- 容器接口
- 获取物理 GPU DRI 设备文件的 minor ID
- 获取 sGPU 设备文件的 minor ID
- 注意事项
- ht-smi 的虚拟化支持
- SRIOV 支持
- 显示 VF
- VF FLR
- sGPU 支持
- 设置 sGPU 设备模型
- 创建和移除 sGPU
- 配置显存配额
- 配置算力配额
- 查看物理 GPU 可用资源
- 配置查看调度策略
- 配置 timeslice
- 查看 sGPU 利用率
- 驱动与固件功能依赖
- 附录
- 术语/缩略语

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（7）

`F3_V02`, `HTSML`, `GRUB_CMDLINE_LINUX`, `GRUB_CMDLINE_LINUX_DEFAULT`, `HTHPCC`, `HPCC_GRAPH_LAUNCH_MODE`, `HPCC_DIRECT_DISPATCH`
