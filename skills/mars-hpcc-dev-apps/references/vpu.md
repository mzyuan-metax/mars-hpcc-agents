# 视频编解码 VPU 编程指南

> 源文档：`X系列_通用计算GPU_视频编解码VPU编程指南_CN_V05.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

本文档详细描述了使用 X 系列 GPU 视频编解码 VPU 进行硬件加速的软件开发方法，旨在帮助开发人员利用X 系列 GPU 提供的计算资源，快速构建自己的应用。
本文档主要适用于利用X 系列 GPU 视频编解码 VPU 进行开发的软件开发人员。

## 文档大纲

- 更新记录
- 概述
- 简介
- 系统架构
- 编程模型
- 设备管理
- 查询设备信息
- 选择运行设备
- 设备初始化
- 内存管理
- 内存申请与释放
- 内存拷贝
- 视频编解码
- 视频编码
- 支持编码标准
- 编码流程
- 编码输入内存类型
- 编码高级配置
- 示例 1
- 示例 2
- include <sys/types.h> #include <sys/stat.h> #include <fcntl.h> #include <unistd.…
- include "hcr/hc_type.h" #include "hcr/hc_vpu_api.h" #include "hcr/hc_runtime_api…
- 示例 3
- 视频解码
- 支持解码标准
- 解码流程
- 解码输入内存类型
- include "hcr/hc_type.h" #include "hcr/hc_vpu_api.h" #include "hcr/hc_runtime_api…
- 多进程编解码
- 框架集成
- FFmpeg
- FFmpeg 编码流程
- FFmpeg 解码流程
- 附录
- 调试信息
- 术语/缩略语

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（29）

`hcGetDeviceCount`, `hcGetDeviceProperties`, `hcSetDevice`, `hcDeviceReset`, `hcMalloc`, `hcFreeHost`, `hcFree`, `hcMemcpy`, `hcMemcpyAsync`, `hcVpueOpen`, `hcVpueCtrl`, `hcVpuePutFrame`, `hcVpueGetFrame`, `hcVpueClose`, `hcDeviceDestroy`, `hcInit`, `hcVpudOpen`, `hcVpudCtrl`, `hcVpudPutFrame`, `hcVpudGetFrame`, `hcVpuFrameInfo`, `hcVpuMemType`, `hcVpuH264`, `hcVpudClose`, `hcVpuHevc`, `hcVpuAv1`, `hcVpuAvs2`, `hcVpuJpeg`, `hcVpuTaskEnd`

### 环境变量 / 大写常量（19）

`F3_V05`, `HTCOMPUTE`, `O_RDWR`, `O_CREAT`, `O_TRUNC`, `BUFFER_SIZE`, `O_RDONLY`, `LOCK_SH`, `TASK_STOP`, `AV_PIX_FMT_NONE`, `AVERROR_EOF`, `AV_HWDEVICE_TYPE_NONE`, `AVMEDIA_TYPE_VIDEO`, `AV_CODEC_ID_H264`, `AV_CODEC_ID_HEVC`, `AV_CODEC_ID_MJPEG`, `AV_CODEC_ID_AVS2`, `AV_CODEC_ID_AV1`, `AV_CODEC_HW_CONFIG_METHOD_HW_DEVICE_CTX`
