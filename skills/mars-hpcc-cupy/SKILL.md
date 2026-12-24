---
name: mars-hpcc-cupy
description: 维护 cupy-mars 仓库（CuPy GPU NumPy/SciPy 库 → Mars HTHPCC，main=v14.3.0 主线 + 12.0 厂商对齐线）：use_cuda_python=False 保留 Cython 直绑层 + cu-bridge 编译期符号改名 + 运行时 SoftLink hpcc 分支（nvrtc→wnvrtc、driver/runtime→libsymbol_cu、cufft→libhcfft、cusparse→libhcsparse）+ AOT/JIT cub/thrust 用 SDK 移植头；26 文件最小侵入补丁；numpy 对拍 21/21、JIT 9/9。触发词：cupy-mars 维护、CuPy Mars、hcpy、GPU NumPy Mars、cupy cu-bridge。
---

# mars-hpcc-cupy —— cupy-mars 仓库维护

> 维护 `mzyuan-metax/cupy-mars`——CuPy（NumPy & SciPy for GPU）→ Mars HTHPCC 平台源码移植。
> `import cupy` 命名空间与 API 使用方式与上游零差异。双版本线：**main = 上游 v14.3.0**
> （主线稳定线）+ **12.0 分支 = 上游 v12.0.0**（厂商对齐线，hcpy 代际；差距分析见
> 仓内 12.0-gap-analysis.md，构建验证排期待定）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/cupy-mars |
| 上游 | cupy/cupy（v14.3.0 主线 / v12.0.0 对齐线） |
| Mars 版本标识 | `cupy14.3.0-hpcc3.10.2.6`；wheel 本地版本段 `+cupy14.3.0.hpcc3.10.2.6` |
| tag | v14.3.0、v12.0.0（各 1 Release） |
| 工作树 | dsh-space `cupy-mars/`（+ cupy-mars-work/ 工作物料） |

## 依赖关系

**构建依赖**：Mars HTHPCC SDK 3.10.2.6 + cu-bridge（fa-cudir 包装目录）+ numpy≥2.0（cp312）
+ Cython≥3.2,<3.3 + setuptools≥77 + cuda-pathfinder（setup.py 无条件 install_requires，
hpcc 运行时分支不实际使用其加载路径）；third_party 子模块必须拉取（cccl/dlpack/jitify/xsf）。
**关键事实**（勘察实证）：cu-bridge 报 CUDA_VERSION=11060（11.6 代际 API 面）；
libsymbol_cu.so 733 符号（cu*/cuda* 命名 shim）+ libruntime_cu.so 756 wcuda* 符号
（NEEDED libhcruntime.so）；CuPy 所需 96 个运行时函数 100% 被 bridge 适配器覆盖；
warpSize=64；wnvrtc 支持 arch [80,75,70]。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡构建方法论（本仓构建环境即其实践） |
| `mars-hpcc-dev-libraries` | hcBLAS/hcRAND/hcSOLVER/hcSPARSE/hcFFT/hcCL API 参照 |
| `mars-hpcc-dev-runtime` | hc_runtime API 参照 |
| `mars-hpcc-gpu-specs` | warp 64/编译口径/踩坑清单 |
| `mars-hpcc-github` | 发布规范（审计/Projects 回写） |

## 移植经验（核心资产）

1. **路线**：`use_cuda_python=False`（保留上游 Cython 直绑层 cupy_backends/cuda/libs/*.pyx）
   + cu-bridge 编译期符号改名 + 运行时 SoftLink hpcc 分支 + AOT/JIT cub/thrust 用 SDK 移植头。
   **无符号盲替换**——上游源码原样，适配全在构建配置层（`CUPY_INSTALL_USE_HPCC` 开关）
   与最小侵入补丁（26 文件 +346/-64：构建系统 6 / 运行时绑定 5 / 库绑定 2 / 核心 kernel 3 /
   头文件.cu 5 / Python 层 3 / 版本 1，逐文件清单见仓库 AGENTS.md §2）。
2. **SDK cub/thrust 移植头替代树内 CCCL**：SDK /opt/hpcc/include/{cub,thrust}（legacy
   CUB_VERSION 101700、自包含；thrust 设备后端=thrust::hc）。树内 CCCL 的 libcudacxx 与
   cu-bridge 头在 __nv_* typedef 冲突 + 64 位 asm 约束 'l'（htcc 拒）→ AOT/JIT 一律用 SDK。
3. **宿主 g++ include 白名单制**：SDK include 子目录含标准名头文件——thrust/limits.h 会
   劫持 `<limits.h>` 致 UINT_MAX 未定义（hctlass/complex.h 同族风险）→ CUPY_INCLUDE_PATH
   显式排除 thrust/hctlass/hctlassEx/cub/cute/hccub + `-include climits` 兜底。
4. **nccl/cub 特性 hpcc 排除**：bridge nccl.h 新 API（window/scalable/shrink）超 SDK
   libhccl → nccl 排除（available=False 优雅降级）；SDK cub 派发头 dispatch_reduce.cuh
   htcc 编译错 → cub 排除（通用归约内核服务）。
5. **hcsparse legacy API 门控扩展**：gthr/csrmv/CooAoS 在 `IF CUPY_CUDA_VERSION == 0`
   块——hpcc（11060）需门控扩展（pyx+pxd 同改），否则 check_availability=True 而符号缺失；
   DenseToSparse 要求 analysis/convert 同描述符（hcsparse 不容忍空描述符 analysis）→
   convert 前重跑 analysis。
6. **warp>32 full_mask**：_kernel.pyx 设备 full_mask=(1<<warp_size)-1 + ULL 后缀
   （64-lane shuffle 语义；32 位掩码/width=32 独立 32 组与 64 位掩码/width=64 双模式实证）。
7. **`__global__` 调 `__global__` 模板 = 动态并行**：htcc 拒；`__device__` 模板 +
   `__global__` wrapper 正常（spike 实证）。
8. **共享机纪律**：ht-smi 查空闲卡；GPU 测试 gpu-run.sh 排队；毕按 PID 精确 kill（禁
   pkill -f）；编译限核降 priority（taskset -c 0-7 nice -n 10，CUPY_NUM_BUILD_JOBS=4）。

## 编译

```bash
export CUPY_INSTALL_USE_HPCC=1 CUPY_USE_CUDA_PYTHON=0
export CUPY_INCLUDE_PATH=<SDK hc 头白名单集>   # 排除 thrust/hctlass 等
export CXXFLAGS="-include climits -fpermissive"
export CUPY_HPCC_INCLUDE_PATH=$CUDA_HOME/include   # JIT 运行时头定位
taskset -c 0-7 nice -n 10 bash build_mars.sh
```

## 测试与验证

- **命门 spike 三轮全绿**：hcrtc/wnvrtc JIT 编译→LLVM bitcode→module load→launch 数值
  0 错；模板内核 name expression；warp64 shuffle 双模式数值正确；
- **numpy 对拍 21 PASS / 0 FAIL**（validate_numpy_parity.py）：ndarray 全操作/dtype 全谱/
  complex/28 ufuncs/归约（warp64 路径）/linalg/FFT 全族（hcFFT）/sparse csr 族（hcSPARSE+gthr）/
  random/sorting（thrust hc）/einsum；
- **JIT 内核 9 PASS / 0 FAIL**（validate_jit_kernel.py）：nvrtc surface/RawKernel atomicAdd/
  模板 name_expressions/RawModule 64-lane shuffle 归约/ElementwiseKernel/ReductionKernel/缓存；
- **API surface**（dump_api_surface.py）：顶层 485；ufuncs 25/25、fft 18/18、linalg 21/24
  （eig/eigvals=hcsolver 无 geev 真缺口）、random 19/19、sparse 11/14、ndimage 13/16。

## 已知限制 / 边界

- NCCL 多 GPU、CUB 加速器、cuTENSOR、cuSPARSELt、jitify 模式、LTOIR、RDC、cuda.compute
  加速路径不可用（逐项原因+替代见仓内 COVERAGE.md §3）；
- linalg eig/eigvals 不可用（hcsolver 无 geev；对称 eigvalsh/eigh 可用）；
- bfloat16 经 ml_dtypes 暴露（离线未装未验证）；hpcc 浮点排序 NaN 排尾不保证（无 NaN
  输入语义与上游一致）；FFT 回调（cufftXt JIT callback）受限；
- cupy↔numpy 隐式混算拒绝（上游设计，非缺陷）；wheel 不含 SDK 库（LD_LIBRARY_PATH 提供）。

## 更新说明

- 2026-12-23：v14.3.0（main）+ v12.0.0（对齐线）双 tag/Release 发布；维护技能建立。
  12.0 线差距分析交付（12.0-gap-analysis.md），构建验证排期待定。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（cu-bridge 11060 API 面 + libsymbol_cu/libruntime_cu 符号面）；
SDK 升级须复验 bridge 符号覆盖（96 函数口径）与 spike 三轮门禁。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
