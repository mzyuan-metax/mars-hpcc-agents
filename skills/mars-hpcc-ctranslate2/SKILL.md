---
name: mars-hpcc-ctranslate2
description: 维护 ctranslate2-mars 仓库（CTranslate2 Transformer 推理库 4.9.4 → Mars HTHPCC）：上游 CUDA/C++ 源码直移 + cu-bridge 编译链适配（cv-cuda 同路线）、thrust::hc 后端适配与 __device__-only functor __host__ 修复、__dp4a→__hckl_sdot4、cuDNN conv1d 经 bridge hcDNN、AWQ portable dequant 路由、Qwen3-0.6B 真实 LLM 端到端实证、FA2 四后端评估定界。触发词：ctranslate2-mars 维护、CTranslate2 Mars、ct2-translator Mars、whisper CT2 Mars、AWQ dequant Mars。
---

# mars-hpcc-ctranslate2 —— ctranslate2-mars 仓库维护

> 维护 `mzyuan-metax/ctranslate2-mars`（tag/Release v4.9.4）——CTranslate2（OpenNMT 的
> C++/Python Transformer 高效推理库）→ Mars HTHPCC。上游 CUDA/C++ 源码直移 + cu-bridge
> 编译链适配（nvcc→cucc→htcc，非符号重写；与 cv-cuda-mars 同路线）。产物 = Python wheel
> （捆绑 libctranslate2.so.4 + libopenblas.so.0）+ CLI ct2-translator + C++ 测试。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/ctranslate2-mars |
| 上游 | OpenNMT/CTranslate2 v4.9.4 |
| Mars 版本标识 | `ctranslate24.9.4-hpcc3.10.2.6`（wheel 本地段经 PEP 440 规范化为点分形态） |
| 分支 | main（基线）+ 4.9.4（版本分支） |
| wheel | cp312-linux_x86_64（10.6 MB，捆绑 libctranslate2.so.4 **SONAME 名** + libopenblas.so.0；SDK 库走环境） |
| 工作树 | dsh-space `ct2-mars-work/ctranslate2-mars/`（+ upstream-ct2/） |

## 依赖关系

**构建依赖**：Mars HTHPCC SDK 3.10.2.6（cu-bridge）+ gcc≥9.4 + **cmake<4（pin 3.31.10**，
4.x 不兼容 cpu_features 等老子模块）+ ninja + Python 3.12 + OpenBLAS（复用 faiss-mars 的
0.3.34 HASWELL 构建）。**配置口径**：`WITH_CUDA=ON WITH_CUDNN=ON（显式 libhcdnn.so）
WITH_FLASH_ATTN=OFF WITH_TENSOR_PARALLEL=OFF（构建级已验证）WITH_AWQ_GPU=OFF
（portable dequant 路由）WITH_MKL=OFF WITH_OPENBLAS=ON`。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡构建方法论（§7.2 cu-bridge CMake 案例） |
| `mars-hpcc-cv-cuda` | 同路线先例（私有 toolkit root / htcc 前端处置） |
| `mars-hpcc-dev-libraries` / `mars-hpcc-dev-runtime` | hcBLAS/hcDNN/hcrand/hc_runtime 参照 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（核心资产）

1. **私有 toolkit root（ct2-cudir）**：CMake CUDA 检测要求 `<root>/nvvm/libdevice`——
   构造私有 root（fa-cudir bin 复制 + include/lib64 软链），不污染共享 fa-cudir。
2. **find_package(CUDAToolkit) 失败**（nvcc 报 "htcc version 1.0.0" 非 CUDA x.y.z）→
   QUIET 探测 + 手工声明 CUDA 11 兼容面（CUDA::cudart→fa-cudir libcudart.so→libhcruntime.so、
   CUDA::cublas→libhcblas.so）。
3. **thrust 厂商改造版**：无 `thrust::cuda`、后端改名 `thrust::hc` → THRUST_CALL 宏加
   CT2_THRUST_HC_BACKEND 分支（thrust::hc::par_nosync）；CUB 仍标准 namespace 无碍。
4. **thrust 迭代器拒绝 `__device__`-only functor**（std::invoke_result 要求 host 可调用，
   级联失败）→ 流入 thrust 的自定义 functor `operator()` 加 `__host__`（保留 __device__）：
   helpers.h 37 处 + 8 个 half/bf16 math 特化加 `#ifdef __CUDA_ARCH__` 守卫（设备走
   hsin/hcos/hexp/hlog，host 回退 __half(sinf(float(x))) 仅参与类型萃取）；primitives.cu
   5 处 + gather/tile/concat/bias_add 若干。
5. **`__dp4a` 未声明**（htcc 无，但 -D__CUDA_ARCH__=800 触发分支）→ `__HPCCCC__` 分支改
   SDK hckl 原生 `__hckl_sdot4(char4, char4, int, false)`（探针实证设备期可用、免 include；
   s=false 即 __dp4a 有符号语义）。
6. **PIC 墙**：SDK CMakeCUDAInformation 不传播 POSITION_INDEPENDENT_CODE → CMAKE_CUDA_FLAGS
   加 `-Xcompiler=-fPIC`（探针实证 cu-bridge 接受）。
7. **OpenBLAS C++ 兼容头**：common.h 的 stdatomic.h（_Atomic C-only）+ weak OpenMP 与
   <omp.h> noexcept 冲突 → 构建时生成私有兼容头目录（C++ TU 下 #undef HAVE_C11 回退
   __sync 锁 + 移除 weak omp 声明）。
8. **wheel 捆绑必须用 SONAME**：_ext.so 的 DT_NEEDED 是 libctranslate2.so.4——以无版本名
   捆绑会在干净机器 $ORIGIN 解析失败（构建机 RPATH 恰含 install/lib 时掩盖问题）。
9. **cuDNN conv1d 经 bridge hcDNN**：平台无 libcudnn.so（真库 libhcdnn.so，290 hcdnn*
   符号）→ 显式 `-DCUDNN_LIBRARIES=$SDK/lib/libhcdnn.so -DCUDNN_INCLUDE_DIR=$SDK/tools/cu-bridge/include`
   （bridge cudnn.h 映射 cudnn*→hcdnn*，conv1d 所用 17 API + 9 类型全覆盖）；CMake WITH_CUDNN=ON
   时以 conv1d_cudnn_gpu.cu 替换 conv1d_gpu.cu（互斥）。
10. **AWQ portable dequant 路由**（WITH_AWQ_GPU=OFF）：上游内联 PTX（mma.sync/lop3.b32/
    sub.f16x2）cu-bridge 无指令级翻译 → dequantize 改纯 C 位运算 + __hsub2/__hfma2（fp16x2
    intrinsic）；spike 真卡 20000 随机 int4 → mismatches=0/maxerr=0（DEQ_PASS）；gemm/gemv
    的 CT2_WITHOUT_AWQ_GPU 分支由 throw 改 DequantizeAwq + hcblas Gemm 路由。**构建级已验证，
    端到端待 dense AWQ 模型**（现有 AWQ 模型均 Qwen3Moe——CT2 无 MoE 转换器）。
11. **FA2 四后端评估定界（全部阻塞或中重量）**：① SDK libhcFlashAttn.so 真卡 spike 实证
    **不可靠**（近同配置一致全 NaN——内核内部脆弱，不宜生产推理后端）；② hcflashinfer 可
    编译但 FlashInfer 内部模板深坑（KernelTraits 缺成员/签名不匹配）+ 无高层 wrapper，
    工作量与收益不成比例；③ flash-attention-mars 产物为 PyTorch C 扩展，CT2 独立 C++
    引擎无法加载；④ vendored FA2 cutlass::→hctlass:: 源码级适配 = 重量级高不确定性研究
    移植（hctlass 纯 namespace hctlass、473 头 0 兼容层，无 shim 捷径）。**集成 chokepoint
    已探明**：run_mha_fwd（flash_attention_gpu.cu:354 单点）。发布 WITH_FLASH_ATTN=OFF，
    回退通用注意力（whisperX 端到端结果一致）。
12. **张量并行（A2 构建级已验证）**：nccl.h 类型 shim + 35 静态 wrapper 直转 hccl*；
    TP=ON + bridge include + libhccl.so + MPI 全构建链接可行（nccl_ops*.cu 编译、.so +35KB）；
    但 **whisper 不 TP-aware**（whisper.cc 不用 ScopedMPISetter）→ 发布保持 OFF；Python API
    确实暴露 tensor_parallel（此前"未暴露"判断有误）；双卡对拍 harness 预置（test_tp_dual_gpu.py）
    待将来开放双卡执行。

## 编译

```bash
DEPS_DIR=~/ct2-mars-deps bash mars/scripts/build_mars.sh
# 编排：venv 离线装依赖 → 私有 toolkit root → OpenBLAS C++ 兼容头 → cmake（口径见上）
# → cmake --build -j 8（共享机安全上限）→ install → wheel（捆绑 so + $ORIGIN rpath）
```

## 测试与验证

- **API 表面 6/6 PASS**（imports/enums/device queries/StorageView 往返/Whisper 接口/Translator 类型）；
- **whisper 对拍**：CUDA float16/float32 转写与 CPU float32 **完全一致**（经 cuDNN conv1d +
  hcblas）；CPU int8 weight-only（tiny.en 关键词一致）；
- **whisperX 3.8.6 消费侧端到端**：transcribe（cuda，load 9.5s + 转写 0.98s）/ alignment /
  CLI 五格式全 PASS；
- **Qwen3-0.6B 真实 LLM 端到端**（2026-12-24）：TransformersConverter 转换（Qwen3Loader，
  fp16 model.bin 1.19GB）+ 单卡 CUDA 生成（float16 greedy）——连贯输出 **QWEN3_CUDA_INFER_PASS**
  （验证转换→加载→CUDA 生成→分词解码全链路）；**qwen3_moe 不可转换**（实测 ValueError，
  支持列表含 Qwen2/Qwen3Config dense 无 MoE）；
- 覆盖清单：算子（38 CUDA_SOURCES/33 编译）+ 函数 API + 8 转换 CLI（mars/reports/）。

## 已知限制 / 边界

- CPU int8 为 **weight-only 回退**（OpenBLAS 无 s8s8s32 精确 int8 GEMM；权重 int8 内存 +
  激活 float32；conv 权重 CPU 转 float32）；int8_float16/int8_bfloat16（CPU）未开放；
- AWQ GPU 端到端待 dense AWQ 模型（如 Qwen2.5-7B-Instruct-AWQ → Qwen2Config ✓）；
- FlashAttention-2 禁用（定界见移植经验 11）；TP 发布 OFF（whisper 不 TP-aware）；
- Drama3/fish_dac（TTS 实验模型）内核已编译但未做模型级验证（如实记录未验证面）；
- SDK 库依赖走环境（RUNPATH 含 /opt/hpcc/lib{,64}，非 wheel 捆绑）。

## 更新说明

- 2026-12-24：v4.9.4 发布（main + 4.9.4 双分支，wheel 含 A4 CPU int8 + A1 cuDNN conv1d）；
  维护技能建立。AWQ portable 路由构建级验证 + Qwen3-0.6B 端到端为当日增量。

## 性能优化波次（2026-12-26 轮 #20 闭环）

- **mars/PERF.md 在位**：Qwen3-0.6B fp16 GPU decode 基线——单流 **110.0 tok/s**
  （590.8 ms/65 tok 中位）、batch8 **778.7 tok/s**（7.1× 单流扩展兑现）。
- API 口径入档：decoder-only = `Generator.generate_batch(start_tokens: list[list[str]])`
  字符串序列口径；`Translator` 对 decoder-only 资产抛 seq2seq 错（契约面分列）。
- 复现：`CUDA_VISIBLE_DEVICES=<gpu> python mars/benchmarks/mars_perf.py`。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（cu-bridge + libhcdnn/libhcblas/libhccompiler/libruntime_cu）；
SDK 升级须复验 spike 门禁（PIC/dequant/tp 构建口径）与 whisper 对拍。