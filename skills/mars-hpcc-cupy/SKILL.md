---
name: mars-hpcc-cupy
description: 维护 cupy-mars 仓库（CuPy GPU NumPy/SciPy 库 → Mars HTHPCC，main=v14.3.0 主线 + 12.0 厂商对齐线，双线均构建验证完成）：use_cuda_python=False 保留 Cython 直绑层 + cu-bridge 编译期符号改名 + 运行时 SoftLink hpcc 分支（nvrtc→wnvrtc、driver/runtime→libsymbol_cu、cufft→libhcfft、cusparse→libhcsparse）+ AOT/JIT cub/thrust 用 SDK 移植头；26 文件（main）/18 文件（12.0）最小侵入补丁；numpy 对拍 21/21、JIT 9/9（双线）；功能测试闭环 mars/tests/run_all.sh 五步 runner + 四态覆盖率清单。触发词：cupy-mars 维护、CuPy Mars、hcpy、GPU NumPy Mars、cupy cu-bridge。
---

# mars-hpcc-cupy —— cupy-mars 仓库维护

> 维护 `mzyuan-metax/cupy-mars`——CuPy（NumPy & SciPy for GPU）→ Mars HTHPCC 平台源码移植。
> `import cupy` 命名空间与 API 使用方式与上游零差异。双版本线：**main = 上游 v14.3.0**
> （主线稳定线）+ **12.0 分支 = 上游 v12.0.0**（厂商对齐线，hcpy 代际）。
> **双线构建验证均已完成**（2026-12-23；2026-12-25 功能测试闭环复核全绿）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/cupy-mars |
| 上游 | cupy/cupy（v14.3.0 主线 / v12.0.0 对齐线） |
| Mars 版本标识 | `cupy14.3.0-hpcc3.10.2.6` / `cupy12.0.0-hpcc3.10.2.6`；wheel 本地版本段 `+cupy14.3.0.hpcc3.10.2.6` / `+cupy12.0.0.hpcc3.10.2.6` |
| tag | v14.3.0、v12.0.0（各 1 Release，含 wheel 附件） |
| 工作树 | dsh-space `cupy-mars/`（main 线）+ `cupy-mars-12/`（12.0 线，独立克隆同 remote）+ cupy-mars-work/（工作物料） |
| README | main 中英双版（README.md 英文 + README_CN.md，十节同口径）；12.0 线单版英文按版本裁剪 |

## 依赖关系

**构建依赖**：Mars HTHPCC SDK 3.10.2.6 + cu-bridge（fa-cudir 包装目录）+
main 线 numpy≥2.0（cp312）+ Cython≥3.2,<3.3 + setuptools≥77 + cuda-pathfinder；
**12.0 线** numpy 1.26.4 + Cython 0.29.37（<3，py3.12 需 setuptools `_distutils_hack`
shim——venv 必装 setuptools）+ fastrlock≥0.5；third_party 子模块必须拉取
（cccl/dlpack/jitify/xsf；12.0 无 third_party/，子模块在 cupy/_core/include/cupy/{cub,jitify}）。
**关键事实**（勘察实证）：cu-bridge 报 CUDA_VERSION=11060（11.6 代际 API 面）；
libsymbol_cu.so 733 符号（cu*/cuda* 命名 shim）+ libruntime_cu.so 756 w* 符号
（NEEDED libhcruntime.so）；CuPy 所需 96 个运行时函数 100% 被 bridge 适配器覆盖；
warpSize=64；wnvrtc 支持 arch [80,75,70]。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡构建方法论（本仓构建环境即其实践） |
| `mars-hpcc-dev-libraries` | hcBLAS/hcRAND/hcSOLVER/hcSPARSE/hcFFT/hcCL API 参照 |
| `mars-hpcc-dev-runtime` | hc_runtime API 参照 |
| `mars-hpcc-gpu-specs` | warp 64/编译口径/踩坑清单 |
| `mars-hpcc-github` | 发布规范（审计/Projects 回写/README 十节/mars 目录） |

## 移植经验（核心资产）

1. **路线**：`use_cuda_python=False`（保留上游 Cython 直绑层 cupy_backends/cuda/libs/*.pyx）
   + cu-bridge 编译期符号改名 + 运行时 SoftLink hpcc 分支 + AOT/JIT cub/thrust 用 SDK
   移植头。**无符号盲替换**——上游源码原样，适配全在构建配置层
   （`CUPY_INSTALL_USE_HPCC` 开关）与最小侵入补丁（main 26 文件 +346/-64；
   12.0 18 文件——构建面更小；逐文件清单见仓内 AGENTS.md §2 / PORT-DIFF.md）。
2. **SoftLink hpcc 分支四后端口径**（运行时形态，2026-12-25 双线冒烟实证）：
   nvrtc→libruntime_cu.so+prefix wnvrtc；driver/runtime→libsymbol_cu.so（**12.0 线
   runtime 为编译期链接形态**——NEEDED libruntime_cu.so，冒烟断言须兼容两形态）；
   cufft→libhcfft.so+prefix hcfft；cusparse→libhcsparse.so+prefix hcsparse。
   12.0 nvrtc 主函数为编译期绑定 → compat 头方案（typedef hcrtcResult/nvrtcResult +
   13 个 `#define nvrtcX wnvrtcX`；bridge nvrtc_wrapper 仅声明 wnvrtc* 无改名宏）。
3. **SDK cub/thrust 移植头替代树内 CCCL**：SDK /opt/hpcc/include/{cub,thrust}（legacy
   CUB_VERSION 101700、自包含；thrust 设备后端=thrust::hc；12.0 策略
   `thrust::hc::par` vs 14.3 `par_nosync`——代际差异）。树内 CCCL 的 libcudacxx 与
   cu-bridge 头在 __nv_* typedef 冲突 + 64 位 asm 约束 'l'（htcc 拒）→ AOT/JIT 一律用 SDK。
4. **宿主 g++ include 白名单制**：SDK include 子目录含标准名头文件——thrust/limits.h 会
   劫持 `<limits.h>` 致 UINT_MAX 未定义（hctlass/complex.h 同族风险）→ CUPY_INCLUDE_PATH
   显式排除 thrust/hctlass/hctlassEx/cub/cute/hccub + `-include climits` 兜底。
5. **nccl/cub 特性 hpcc 排除**：bridge nccl.h 新 API（window/scalable/shrink）超 SDK
   libhccl → nccl 排除（available=False 优雅降级；14.3 线属性访问直接 AttributeError，
   降级断言须兼容两形态）；SDK cub 派发头 dispatch_reduce.cuh htcc 编译错 → cub 排除
   （12.0 以 pure-Python stub 交付——_runtime/_csr 运行时调用点需 get_build_version）。
6. **hcsparse legacy API 门控扩展**：gthr/csrmv/CooAoS 在 `IF CUPY_CUDA_VERSION == 0`
   块——hpcc（11060）需门控扩展（pyx+pxd 同改）；DenseToSparse 要求 analysis/convert
   同描述符（hcsparse 不容忍空描述符 analysis）→ convert 前重跑 analysis。
7. **warp>32 full_mask**：_kernel.pyx 设备 full_mask=(1<<warp_size)-1 + ULL 后缀
   （64-lane shuffle 语义；32 位掩码/width=32 独立 32 组与 64 位掩码/width=64 双模式实证）。
8. **`__global__` 调 `__global__` 模板 = 动态并行**：htcc 拒；`__device__` 模板 +
   `__global__` wrapper 正常（spike 实证）。
9. **共享机纪律**：ht-smi 查空闲卡；GPU 测试 flock/gpu-run 排队；毕按 PID 精确 kill
   （禁 pkill -f）；编译限核降 priority（taskset -c 0-7 nice -n 10，CUPY_NUM_BUILD_JOBS=4）。

## 编译

```bash
export CUPY_INSTALL_USE_HPCC=1 CUPY_USE_CUDA_PYTHON=0
export CUPY_INCLUDE_PATH=<SDK hc 头白名单集>   # 排除 thrust/hctlass 等
export CXXFLAGS="-include climits -fpermissive"
export CUPY_HPCC_INCLUDE_PATH=$CUDA_HOME/include   # JIT 运行时头定位
taskset -c 0-7 nice -n 10 bash build_mars.sh
```

## 测试与验证（功能测试闭环口径，2026-12-25 确立）

**一键 runner**：`bash mars/tests/run_all.sh`（版本线自动探测 cupy/_version.py →
venv 自动选择；flock 排队；分步超时）。五步：
S0 补丁面回归（静态，test_patch_regression.py——26/18 文件 hpcc 标记核查）→
S1 SoftLink 后端冒烟（test_backends_smoke.py 8 项：四后端逐路 /proc/self/maps +
符号 + 数值 + cub/nccl 降级断言）→ S2 numpy 对拍（validate_numpy_parity.py 21 项）→
S3 JIT 内核（validate_jit_kernel.py 9 项）→ S4 API 采集（dump_api_surface.py →
coverage_api*.json）。**Runner 可复现门禁**：AGENTS §6 宣称必须能被 runner 复现；
runner 改动后实跑；验证脚本必须在仓库根之外运行（sys.path[0] 陷阱，见下）。

- **双线验证结论（2026-12-25 复核全绿；首验 2026-12-23）**：
  - numpy 对拍 **21 PASS / 0 FAIL**（双线）：ndarray 全操作/dtype 全谱/complex/
    28 ufuncs/归约（warp64）/linalg/FFT 全族（hcFFT）/sparse csr 族（hcSPARSE+gthr）/
    random/sorting（thrust hc）/einsum。
  - JIT 内核 **9 PASS / 0 FAIL**（双线）：nvrtc surface/RawKernel atomicAdd/模板
    name_expressions（12.0 需显式 --std tuple）/RawModule 64-lane shuffle/
    ElementwiseKernel/ReductionKernel/编译选项/缓存。
  - SoftLink 后端冒烟 **8/8**（双线）；补丁面回归 26/26（main）/18/18（12.0）。
- **API surface**（dump_api_surface.py）：顶层 main 485 / 12.0 454；四态清单
  mars/reports/（main API 113/116=97.4%；12.0 102/104=98.1% + 9 项初判 ⏳）。
- **性能基线**（mars/PERF.md）：SDK hcBLAS/hcFFT 同口径直调为第一基线
  （SGEMM 4096³ ~27–29 TFLOPS；CuPy matmul 28.5–28.6 TFLOPS——桥接无 measurable
  损失）；benchmarks/ 存脚本+原始数据。

## 已知限制 / 边界（2026-12-25 复核后口径）

- NCCL 多 GPU、CUB 加速器、cuTENSOR、cuSPARSELt、jitify 模式、LTOIR、RDC、
  cuda.compute 加速路径不可用（逐项原因+替代见仓内 COVERAGE.md §3）。
- **fp32 GEMM 为 TF32 级精度**（KI-CUPY-01，平台库行为）：64³ max rel ~1e-4、
  512³ ~6.6e-3；fp64 rtol=1e-10 全绿——对拍/严格计算用 fp64 口径。
- **12.0 特有**：COO→CSR 重复项构造触发 hcspCoo2CsrKernel ATU trap（KI-CUPY-06，
  隔离取证：含重复 trap/无重复 OK/main 同输入 OK；规避=构造前去重）；ndimage
  filter 族 9 项 jitify 缺口（KI-CUPY-03，⏳ 转支持候选=jitify compat 头）。
- linalg eig/eigvals 不可用（hcsolver 无 geev；对称 eigvalsh/eigh 可用）；
  12.0 无 linalg.cross（上游版本面）。
- bfloat16 经 ml_dtypes 暴露（离线未装未验证，⏳）；hpcc 浮点排序 NaN 排尾不保证
  （无 NaN 输入语义与上游一致）；FFT 回调（cufftXt JIT callback）受限。
- cupy↔numpy 隐式混算拒绝（上游设计，非缺陷）；wheel 不含 SDK 库（LD_LIBRARY_PATH 提供）。

## 已知坑（运行/测试侧，2026-12-25 新增）

- **B-9 sys.path[0] 遮蔽**：验证脚本在仓库根运行 → 脚本目录进 sys.path[0]，仓库根
  `cupy/` 源码目录遮蔽已装 wheel → 循环导入 ImportError。runner 已内置拷出运行；
  分项运行也须在仓库根之外。
- **覆盖率数据卫生**：提交前核对 coverage JSON 与文档口径一致（旧 JSON 陈旧数据
  曾致 ndimage 5/16 假象，实跑 13/16——KI-CUPY-02）。
- **fp32 matmul 冒烟容差**：平台 TF32 级精度 → 严格对拍 fp64（rtol=1e-10），
  fp32 功能冒烟宽容差（rtol=1e-2）。
- **cub/nccl 降级断言双形态**：14.3 nccl 属性访问 AttributeError；12.0 cub 为 stub
  无 available 属性——冒烟断言须兼容（hasattr 分支）。
- **12.0 模板内核**：name_expressions 需 `options=('--std=...',)`（tuple，12.x 类型严格）。

## 更新说明

- 2026-12-23：v14.3.0（main）+ v12.0.0（对齐线，路线 A：py3.12 + Cython 0.29.37，
  7 轮构建迭代）双 tag/Release 发布；维护技能建立。
- 2026-12-25：**功能测试闭环**——mars/tests/run_all.sh 五步 runner 双线实跑全绿；
  四态覆盖率清单（mars/reports/）；mars/ 目录规范落地（docs/PERF/benchmarks/
  QUICK_START/ENV/PROMPT/双 README）；性能基线建立（SDK 同口径）；新发现三则
  （KI-CUPY-01 TF32 精度 / KI-CUPY-06 12.0 COO2CSR trap / B-9 sys.path 遮蔽）+
  陈旧 coverage 数据刷新（KI-CUPY-02）；12.0 线状态由「排期待定」更新为
  「构建验证完成」。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（cu-bridge 11060 API 面 + libsymbol_cu/libruntime_cu 符号面）；
SDK 升级须复验 bridge 符号覆盖（96 函数口径）与 spike 三轮门禁。

## 待验证 / 已知缺口

- [x] ~~12.0 线构建验证~~：2026-12-23 路线 A 完成（parity 21/21 + JIT 9/9），
      2026-12-25 runner 复核全绿——已闭环。
- [x] ~~SoftLink 四后端运行时形态~~：2026-12-25 双线冒烟实证（含 12.0 编译期
      链接形态差异）——已闭环。
- [ ] **12.0 ndimage jitify 转支持**（KI-CUPY-03）：jitify compat 头机制（同 nvrtc
      compat 头已实证路径）——待适配验证（验证条件：filter 族 9 项 JitifyException
      转 PASS；涉及版本 12.0 线）。
- [ ] **12.0 COO→CSR 重复项转支持**（KI-CUPY-06）：14.3 式自研转换路径重放或
      hcsparse 调用序列修正——待调研（验证条件：含重复 COO 构造不 trap 且 nnz
      合并语义与 main 一致）。
- [ ] **bfloat16 验证**：ml_dtypes 环境补齐后验证（涉及 main 线；C++ 头在树内）。
- [ ] **fp32 GEMM TF32 级精度**是否可经 hcBLAS math mode 切换提升（待 SDK 侧调研；
      当前按平台行为记录，回退条件=切换后精度/性能权衡）。
- [ ] 跨项目晋升候选：B-9 sys.path 遮蔽陷阱（若 ≥2 项目复现晋升 offline-build）；
      hcsparse legacy 路径重复项缺陷（若 ≥2 项目复现晋升 dev-libraries）。