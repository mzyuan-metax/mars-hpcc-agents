# hcJPEG 编程指南

> 源文档：`X系列_通用计算GPU_hcJPEG编程指南_CN_V02.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

本文档主要用于指导用户如何在 X 系列 GPU 上进行 hcJPEG 解码和编码。
## hcJPEG 解码器
hcJPEG 库提供了面向深度学习和超大规模多媒体应用常用图像格式的高性能、GPU 加速的 JPEG 解码功能。可有效利用可用的 GPU 资源以实现最佳性能。
hcJPEG 库支持以下功能：
使用JPEG 图像数据流作为输入
从数据流中解析出图像的宽度和高度，并使用获取到的信息管理 GPU 内存分配和解码
提供了专用的 API，用于从原始 JPEG 图像数据流中获取图像信息
##### JPEG 选项
hcJPEG 库支持：
Baseline 和Progressive JPEG 编解码
针对 3 个颜色通道 Y，Cb，Cr（Y，U，V），支持以下色度子采样：4:4:4；4:2:2；4:2:0；4:4:0； 4:1:1；4:1:0
##### 特性
hcJPEG 库支持：
在支持的平台上进行 Baseline JPEG 编解码的硬件加速
解码时，输入数据位于主机内存中，输出位于 GPU 内存中
色彩空间转换
支持用户提供内存管理接口进行设备内存和主机固页内存（pinned host memory）分配
## hcJPEG 编码器
通过 hcJPEG 库的编码函数，可以对用户的图像数据进行 GPU 加速压缩，并将其转换为 JPEG 比特流。支持多种格式和色彩空间的输入数据，且可使用参数控制编码过程。
在调用编码函数之前，用户应该使用 3.3 hcJPEG 编码 API 中的辅助函数执行一些先决步骤。
## 多 GPU 支持
hcJPEG 的状态和句柄是与在创建时设置的当前设备绑定的。将这些状态和句柄与另一个当前设备一起使用是未定义行为。用户负责跟踪当前设备。

## 文档大纲

- 表目录
- 概述
- hcJPEG 解码器
- JPEG 选项
- 特性
- hcJPEG 编码器
- 多 GPU 支持
- JPEG 解码
- 使用 JPEG 解码
- hcJPEG 类型声明
- hcJPEG 解码后端
- hcJPEG 主机固页内存分配器接口
- hcJPEG 图像
- hcJPEG 设备内存分配器接口
- hcJPEG 解码状态句柄
- hcJPEG 库句柄
- hcJPEG API 返回码
- hcJPEG 色度子采样
- hcJPEG 解码 API
- hcjpegGetProperty()
- 签名
- hcjpegGetHpccrtProperty()
- 签名
- hcjpegCreateSimple()
- 签名
- hcjpegCreateEx()
- 签名
- hcjpegDestroy()
- 签名
- hcjpegGetHardwareDecoderInfo()
- 签名
- hcjpegJpegStateCreate()
- 签名
- hcjpegJpegStateDestroy()
- 签名
- hcjpegGetImageInfo()
- 签名
- hcJPEG 解码示例
- JPEG 编码
- 使用编码器
- 编码参数配置
- 创建编码状态结构
- 对图像进行编码
- hcjpegEncodeYUV
- hcjpegEncodeImage
- 获取压缩流
- hcJPEG 编码示例
- hcJPEG 编码类型声明
- hcjpegInputFormat_t
- hcjpegEncoderState_t
- hcjpegEncoderParams_t
- hcJPEG 编码 API
- hcjpegEncoderStateCreate()
- 签名
- hcjpegEncoderStateDestroy()
- 签名
- hcjpegEncoderParamsCreate()
- 签名
- hcjpegEncoderParamsDestroy()
- 签名
- hcjpegEncoderParamsSetEncoding()
- 签名
- hcjpegEncoderParamsSetQuality()
- 签名
- hcjpegEncoderParamsSetSamplingFactors()
- 签名
- hcjpegEncodeGetBufferSize()
- 签名
- hcjpegEncodeYUV()
- 签名
- hcjpegEncodeImage()
- 签名
- hcjpegEncodeRetrieveBitstream()
- 签名
- hcjpegEncodeRetrieveBitstreamDevice()
- 签名

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（50）

`hcjpegCreateEx`, `hcjpegGetProperty`, `hcjpegCreate`, `hcjpegCreateSimple`, `hcjpegDestroy`, `hcjpegJpegStateCreate`, `hcjpegJpegStateDestroy`, `hcjpegGetImageInfo`, `hcjpegDecode`, `hcMallocHost`, `hcFreeHost`, `hcMalloc`, `hcFree`, `hcjpegGetHpccrtProperty`, `hcjpegGetHardwareDecoderInfo`, `hcSetDevice`, `hcStreamCreateWithFlags`, `hcjpegEncoderParamsCreate`, `hcjpegEncoderParamsSetQuality`, `hcjpegEncoderStateCreate`, `hcjpegEncodeRetrieveBitstream`, `hcjpegEncoderStateDestroy`, `hcjpegEncoderParamsDestroy`, `hcjpegEncoderParamsSetEncoding`, `hcjpegEncoderParamsSetSamplingFactors`, `hcjpegEncodeGetBufferSize`, `hcjpegEncodeYUV`, `hcjpegEncodeImage`, `hcjpegEncodeRetrieveBitstreamDevice`, `hcjpegOutputFormat_t`, `hcjpegInputFormat_t`, `hcjpegStatus_t`, `hcjpegBackend_t`, `hcjpegHandle_t`, `hcjpeg_dev_allocator`, `hcjpegDevAllocator_t`, `hcjpegPinnedAllocator_t`, `hcjpegJpegState_t`, `hcjpegJpegState`, `hcjpegSet`, `hcjpegGet`, `hcjpegChromaSubsampling_t`, `hcjpegImage_t`, `hcjpegPinnedAllocator_t结构体说明`, `hcjpeg`, `hcjpegHandle`, `hcjpegState`, `hcjpegEncoderParamsSet`, `hcjpegEncoderState_t`, `hcjpegEncoderParams_t`

### 环境变量 / 大写常量（23）

`F3_V02`, `HCJPEG_MAX_COMPONENT`, `HCJPEG_STATUS_SUCCESS`, `HCJPEG_STATUS_NOT_INITIALIZED`, `HCJPEG_STATUS_INVALID_PARAMETER`, `HCJPEG_STATUS_BAD_JPEG`, `HCJPEG_STATUS_JPEG_NOT_SUPPORTED`, `HCJPEG_STATUS_ALLOCATOR_FAILURE`, `HCJPEG_STATUS_EXECUTION_FAILED`, `HCJPEG_STATUS_ARCH_MISMATCH`, `HCJPEG_STATUS_INTERNAL_ERROR`, `HCJPEG_STATUS_IMPLEMENTATION_NOT_SUPPORTED`, `HCJPEG_STATUS_INCOMPLETE_BITSTREAM`, `MAJOR_VERSION`, `MINOR_VERSION`, `PATCH_LEVEL`, `HTHPCC`, `HCJPEG_FLAGS_DEFAULT`, `HCJPEG_CSS_410`, `HCJPEG_INPUT_RGB`, `HCJPEG_INPUT_BGR`, `HCJPEG_INPUT_RGBI`, `HCJPEG_INPUT_BGRI`
