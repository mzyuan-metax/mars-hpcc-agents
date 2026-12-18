# hcRAND API 参考

> 源文档：`X系列_通用计算GPU_hcRAND API参考_CN_V03.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

hcRAND 库提供的功能侧重于简单高效地生成高质量的伪随机数和准随机数。
伪随机数序列满足大部分真随机序列的统计特性，但是它是由确定性算法生成的。
n 维点的准随机数序列是由一种确定性算法生成的，该算法旨在均匀地填充一个n 维空间。
## 安装
安装HTHPCC 工具包将会把RAND 头文件(hcrand.h 和hcrand_kernel.h) 以及库文件(libhcrand.so 和 libhcrand_static.a) 复制到您系统的标准HTHPCC 包含目录中。HTHPCC 工具包的安装，参见《X 系列通用计算GPU 快速上手指南》。安装后，确保设置了环境变量 HPCC_PATH。
这里的 /opt/hpcc 路径为 HTHPCC 工具包的默认安装路径。如果安装时选择了其它路径， 则将 HPCC_PATH 设置为该路径。以下是与RAND API 相关的文件列表。
hcRAND 由两部分组成：主机（CPU）端的库和设备（GPU）端的头文件。
主机端的库类似于其他CPU 库：用户需要包含头文件${HPCC_PATH}/include/hcrand/hcrand.h 以获取函数声明，并链接到库文件。随机数可以在设备端或主机CPU 上生成。
对于device generation ，库的调用发生在主机上，但随机数生成的实际工作发生在设备上。生成的随机数存储在设备的全局内存中。用户可以调用自己的内核来使用这些随机数，或者将随机数复制回主机进行进一步处理。
对于host CPU generation ，所有的工作都在主机上完成，随机数存储在主机内存中。 hcRAND 的第二部分是设备端的头文件${HPCC_PATH}/include/hcrand/hcrand_kernel.h 。
该文件定义了用于设置随机数生成器状态和生成随机数序列的设备函数。用户代码可以包含这个头文件，并且用户编写的内核可以调用头文件中定义的设备函数。这使得随机数可以被生成并立即被用户内核使用，而不需要将随机数写入全局内存然后再读取。
## Hello hcRAND
以下是一个使用hcRAND API 的简单示例：
#### 1
/*
这个程序使用主机 HCRAND API 生成 100 个随机数。
伪随机浮点数。
*/
#include <cstdio> #include <cstdlib> #include <cstring> #include <stdexcept> #include <vector> #include <hc_runtime.h> #include <hcrand.h>
int main(int argc, char *argv[]) {
hcStream_t stream = NULL; hcrandGenerator_t gen = NULL;
hcrandOrdering_t order = HCRAND_ORDERING_PSEUDO_BEST;
const int n = 10;
const unsigned long long offset = 0ULL; const unsigned long long seed = 1234ULL; const float mean = 1.0f;
const float stddev = 2.0f; hcStreamCreateWithFlags(&stream, hcStreamNonBlocking);
std::vector<float> h_data(n, 0); float *d_data = nullptr;
hcMalloc(reinterpret_cast<void **>(&d_data), sizeof(float) * h_data.size());

## 文档大纲

- i
- ii
- 介绍
- 安装
- Hello hcRAND
- include <cstdio> #include <cstdlib> #include <cstring> #include <stdexcept> #inc…
- Seed
- Offset
- Order
- 使用XORWOW 和MRG32k3a 的位生成
- 使用MTGP32 生成器的位生成
- 使用Philox_4x32_10 生成器的位生成
- 分布
- include <thrust/iterator/counting_iterator.h> #include <thrust/functional.h>
- include <thrust/transform_reduce.h> #include <hcrand_kernel.h>
- include <iostream> #include <iomanip>
- include <stdio.h> #include <stdlib.h> #include <hc_runtime.h> #include <hcrand_k…
- define HC_CALL(x) do { if((x) != hcSuccess) { \ printf("Error at %s:%d\n", FILE …
- define HCRAND_CALL(x) do { if((x)!=HCRAND_STATUS_SUCCESS) { \
- define HOURS 16
- define OPENING_HOUR 7
- define CLOSING_HOUR (OPENING_HOUR + HOURS)
- define access_2D(type, ptr, row, column, pitch)\
- 函数列表
- 枚举
- 值
- 函数
- 描述
- 命名空间
- 函数列表
- 函数
- 描述
- 注解:
- 描述

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（73）

`hcStreamCreateWithFlags`, `hcMalloc`, `hcrandCreateGenerator`, `hcrandSetStream`, `hcrandSetGeneratorOffset`, `hcrandSetGeneratorOrdering`, `hcrandSetPseudoRandomGeneratorSeed`, `hcrandGenerateLogNormal`, `hcMemcpyAsync`, `hcStreamSynchronize`, `hcFree`, `hcrandDestroyGenerator`, `hcStreamDestroy`, `hcDeviceReset`, `hcrandCreateGeneratorHost`, `hcrandSetQuasiRandomGeneratorDimensions`, `hcrandGenerate`, `hcrandGenerateUniform`, `hcrandGenerateNormal`, `hcrandGeneratePoisson`, `hcrandGenerateUniformDouble`, `hcrandGenerateNormalDouble`, `hcrandGenerateLogNormalDouble`, `hcrand`, `hcrand_init`, `hcrand_normal`, `hcrand_log_normal`, `hcrandGetDirectionVectors32`, `hcrandGetDirectionVectors64`, `hcrandCreatePoissonDistribution`, `hcrandDestroyDistribution`, `hcrand_uniform`, `hcrand_normal2`, `hcrand_uniform_double`, `hcrand_normal2_double`, `hcGetDevice`, `hcGetDeviceProperties`, `hcMemset`, `hcMemcpy`, `hcrandMakeMTGP32Constants`, `hcrandMakeMTGP32KernelState`, `hcrandGetScrambleConstants64`, `hcrand_poisson`, `hcrand_discrete`, `hcMemcpyToSymbol`, `hcMallocPitch`, `hcMemcpy2D`, `hcrand_kernel`, `hcrand_static`, `hcrandGenerator_t`, `hcrandOrdering_t`, `hcrandCre`, `hcrandStatus_t`, `hcrandGenerateLon`, `hcrand_mtgp32_specific`, `hcrandStateSobol32_t`, `hcrandStateScrambledSobol32_t`, `hcrandStateSobol64_t`, `hcrandStateScrambledSobol64_t`, `hcrandStateMRG32k3a`, `hcrandState`, `hcrandStatePhilox4_32_10_t`, `hcrandStateMtgp32`, `hcrandStateScrambledSobol64`, `hcrandDirectionVectors64_t`, `hcrandDiscreteDistribution_t`, `hcrandGenerateLongLong`, `hcrandCreateGenera`, `hcrandGenerateUni`, `hcrand_detail`, `hcrand_log_normal2`, `hcrand_log_normal2_double`, `hcrand_uniform2_double`

### 环境变量 / 大写常量（44）

`F3_V03`, `HTHPCC`, `HPCC_PATH`, `HCRAND_ORDERING_PSEUDO_BEST`, `HCRAND_RNG_PSEUDO_XORWOW`, `EXIT_SUCCESS`, `HCRAND_RNG_PSEUDO_MRG32K3A`, `HCRAND_RNG_PSEUDO_MTGP32`, `HCRAND_RNG_PSEUDO_PHILOX4_32_10`, `HCRAND_RNG_PSEUDO_MT19937`, `HCRAND_RNG_PHILOX4_32_10`, `HCRAND_RNG_QUASI_SOBOL32`, `HCRAND_RNG_QUASI_SCRAMBLED_SOBOL32`, `HCRAND_RNG_QUASI_SOBOL64`, `HCRAND_RNG_QUASI_SCRAMBLED_SOBOL64`, `HCRAND_ORDERING_PSEUDO_DEFAULT`, `HCRAND_ORDERING_PSEUDO_LEGACY`, `HCRAND_ORDERING_PSEUDO_SEEDED`, `HCRAND_ORDERING_QUASI_DEFAULT`, `HCRAND_ORDERING_PSEUDO_DYNAMIC`, `HCRAND_STATUS_SUCCESS`, `HC_CALL`, `HCRAND_CALL`, `THREADS_PER_BLOCK`, `VECTOR_SIZE`, `TOTAL_THREADS`, `HCRAND_SCRAMBLED_DIRECTION_`, `VECTORS_64_JOEKUO6`, `EXIT_FAILURE`, `OPENING_HOUR`, `CLOSING_HOUR`, `API_TYPE`, `HOST_API`, `SIMPLE_DEVICE_API`, `ROBUST_DEVICE_API`, `HCRAND_RNG_PSEUDO_DEFAULT`, `HCRAND_RNG_QUASI_DEFAULT`, `HCRAND_RNG_QUASI_SCRAMBBLED_SOBOL32`, `HCRAND_STATUS_LENGTH_NOT_MULTIPLE`, `HCRAND_DIRECTION_VECTORS_32_JOEKUO6`, `HCRAND_SCRAMBLED_DIRECTION_VECTORS_32_JOEKUO6`, `HCRAND_DIRECTION_VECTORS_64_JOEKUO6`, `HCRAND_SCRAMBLED_DIRECTION_VECTORS_64_JOEKUO6`, `HCRAND_NUM_MTGP32_PARAMS`
