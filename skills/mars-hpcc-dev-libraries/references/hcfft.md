# hcFFT API 参考

> 源文档：`X系列_通用计算GPU_hcFFT API参考_CN_V04.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

X 系列通用计算GPU
hcFFT API 参考
CSRD‑23025‑020‑F3_V04	2024‑12‑30
三级保密信息	本文档受NDA 管控
更新记录
i
目录
### 介绍	1
安装hcFFT	1
Hello hcFFT	2
| 2 hcFFT 使用方法 | 2 hcFFT 使用方法 | 2 hcFFT 使用方法 | 2 hcFFT 使用方法 | 5 |
|---|---|---|---|---|
| 2.1 傅里叶变换类型 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.1 傅里叶变换类型 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.1 傅里叶变换类型 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.1 傅里叶变换类型 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 5 |
| 2.2 数据布局 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.2 数据布局 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.2 数据布局 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.2 数据布局 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 5 |
| 2.3 多维变换 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2.3 多维变换 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

## 文档大纲

- 介绍 1
- hcFFT 类型
- 参数hcfftType
- 变换方向的参数
- 其他hcFFT 类型
- hcfftHandle
- hcfftReal
- hcfftDoubleReal
- hcfftComplex
- hcfftDoubleComplex
- hcfftLibraryPropertyType
- 常见的类型
- hcComplex
- hcDoubleComplex

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（52）

`hcfftPlan1d`, `hcfftPlan2d`, `hcfftPlan3d`, `hcfftPlanMany`, `hcfftCreate`, `hcfftMakePlan1d`, `hcfftMakePlan2d`, `hcfftMakePlan3d`, `hcfftMakePlanMany`, `hcfftMakePlanMany64`, `hcfftEstimate1d`, `hcfftEstimate2d`, `hcfftEstimate3d`, `hcfftEstimateMany`, `hcfftGetSize1d`, `hcfftGetSize2d`, `hcfftGetSize3d`, `hcfftGetSizeMany`, `hcfftGetSizeMany64`, `hcfftGetSize`, `hcfftSetAutoAllocation`, `hcfftSetWorkArea`, `hcfftDestroy`, `hcfftExecC2C`, `hcfftExecR2C`, `hcfftExecC2R`, `hcfftSetStream`, `hcfftGetVersion`, `hcfftGetProperty`, `hcMalloc`, `hcMemcpy`, `hcfftExecZ2Z`, `hcfftExecD2Z`, `hcfftExecZ2D`, `hcfftPlanMany64`, `hcfftEstimateSizeMany`, `hcfftResult`, `hcfftHandle`, `hcfftComplex`, `hcfftDoubleComplex`, `hcfftReal`, `hcfftDoubleReal`, `hcfftExec`, `hcfftCompplex`, `hcfftResult_t`, `hcfftPlan`, `hcfftMakePlan`, `hcfftEstimate`, `hcfftSet`, `hcfftExecute`, `hcfftType`, `hcfftLibraryPropertyType`

### 环境变量 / 大写常量（29）

`F3_V04`, `HTHPCC`, `HPCC_PATH`, `EXIT_FAILURE`, `HCFFT_C2C`, `HCFFT_FORWARD`, `HCFFT_INVERSE`, `HCFFT_SUCCESS`, `HCFFT_INVALID_PLAN`, `HCFFT_ALLOC_FAILED`, `HCFFT_INVALID_TYPE`, `HCFFT_INVALID_VALUE`, `HCFFT_INTERNAL_ERROR`, `HCFFT_EXEC_FAILED`, `HCFFT_SETUP_FAILED`, `HCFFT_INVALID_SIZE`, `HCFFT_UNALIGNED_DATA`, `HCFFT_INCOMPLETE_PARAMETER_LIST`, `HCFFT_INVALID_DEVICE`, `HCFFT_PARSE_ERROR`, `HCFFT_NO_WORKSPACE`, `HCFFT_NOT_IMPLEMENTED`, `HCFFT_LICENSE_ERROR`, `HCFFT_NOT_SUPPORTED`, `HCFFT_C2R`, `HCFFT_R2C`, `HCFFT_VER_MAJOR`, `HCFFT_VER_MINOR`, `HCFFT_VER_PATCH`
