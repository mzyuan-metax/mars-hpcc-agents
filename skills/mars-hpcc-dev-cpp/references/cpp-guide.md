# HTHPCC C++ 编程指南

> 源文档：`X系列_通用计算GPU_HTHPCC C++编程指南_CN_V04.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

X 系列通用计算GPU
HTHPCC C++ 编程指南
CSPG‑23007‑020‑F3_V04	2025‑03‑21
三级保密信息	本文档受NDA 管控
更新记录
目录
| 1 | C++ 语言扩展 | 1 |
|---|---|---|
|  | 1.1 函数执行空间标识符 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 1 |
|  | 1.1.1 global . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 1 |
|  | 1.1.2 device . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 1 |
|  | 1.1.3 host . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 1 |
|  | 1.1.4 未定义的行为 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2 |
|  | 1.1.5 noinline 与 forceinline . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2 |
|  | 1.2 变量存储空间标识符 . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2 |
|  | 1.2.1 device . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 2 |
|  | 1.2.2 constant . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 3 |
|  | 1.2.3 shared . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . | 3 |
|  | 1.2.4 managed . . . . . . . . . . . . . . . . . . . . . . .

## 文档大纲

- 单精度数学函数
- 双精度数学函数
- 整数型度数学函数
- 单精度intrinsic
- 双精度intrinsic
- 整数型intrinsic
- 类型转换intrinsic
- SIMD intrinsic
- Texture 函数
- Texture Object API
- tex1Dfetch()
- tex1D()
- Texture Reference API
- tex1Dfetch()
- tex1D()
- 只读数据缓存区加载函数
- 使用缓存提示的加载函数
- 使用缓存提示的存储函数
- 时间函数
- Atomic 函数
- 算术函数
- atomicAdd()
- atomicSub()
- atomicExch()
- atomicMin()
- atomicMax()
- atomicInc()
- atomicDec()
- atomicCAS()
- 位运算函数
- atomicAnd()
- atomicOr()
- atomicXor()
- 地址空间谓词函数
- isGlobal()
- isShared()
- isLocal()
- 地址空间转换函数
- cvta_generic_to_global()
- cvta_generic_to_shared()
- cvta_generic_to_constant()
- cvta_generic_to_local()
- cvta_global_to_generic()
- cvta_shared_to_generic()
- cvta_constant_to_generic()
- cvta_local_to_generic()
- Alloca 函数
- alloca()
- 编译器优化提示函数
- builtin_assume_aligned()
- builtin_assume()
- assume()
- builtin_expect()
- builtin_unreachable()
- 限制
- Warp Vote 函数
- Warp Match 函数
- 提要
- pragma unroll
- sync
- 数据移动
- memcpy_async
- Grid 同步
- 多设备同步
- C++ 语言支持
- C++98 支持状态
- C++11 支持状态
- C++14 支持状态
- C++17 以及之后标准支持状态

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（2）

`hcDeviceGetLimit`, `hcDeviceSetLimit`

### 环境变量 / 大写常量（5）

`HTHPCC`, `F3_V04`, `HPCC_ARCH`, `FP_ILOGBNAN`, `MAX_NORM`
