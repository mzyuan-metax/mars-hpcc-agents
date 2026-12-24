---
name: mars-hpcc-cv-cuda
description: 维护 cv-cuda-mars 仓库（CV-CUDA 0.7.0-beta GPU 加速计算机视觉算子库 → Mars HTHPCC）：上游 CUDA 源码直移+cu-bridge 编译链适配（纯 CUDA 工程 cmake 构建首个案例）、htcc_coord_compat.h 坐标分量兼容头、全局 PIC+LTO 关口径、warp 32-lane 语义实证保持、厂商 Python 套件 469/472 对拍（pairwise matcher float32 已知缺陷）。触发词：cv-cuda-mars 维护、CV-CUDA Mars、GPU 计算机视觉算子 Mars、cvcuda/nvcv 移植。
---

# mars-hpcc-cv-cuda —— cv-cuda-mars 仓库维护

> 维护 `mzyuan-metax/cv-cuda-mars`（tag/Release v0.7.0-beta）——CV-CUDA
> （GPU 加速计算机视觉算子库：55 算子 + cvcuda/nvcv Python 模块面）→ Mars HTHPCC。
> 上游 CUDA 源码直移 + cu-bridge 编译链适配（非符号重写）；纯 CUDA 工程
> cmake 构建的首个案例（方法论沉淀在 mars-hpcc-offline-build §7.2）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/cv-cuda-mars |
| 上游 | CVCUDA/CV-CUDA 0.7.0-beta |
| Mars 版本标识 | `cv-cuda0.7.0-hpcc3.10.2.6` |
| tag/分支 | v0.7.0-beta（与上游同名）；main（基线）+ v0.7.0-beta（版本分支） |
| 产物 | wheel `cvcuda_cu11-0.7.0+cv.cuda0.7.0.hpcc3.10.2.6-cp312`（本地版本段经 setuptools 规范化为点分形态，以 pip install 实测为准）；模块 cvcuda（233 API）+ nvcv（92 API）+ 53 个 `*_into`；libcvcuda.so.0 + libnvcv_types.so.0 随 wheel 携带于 cvcuda.libs/ |
| 工作树 | dsh-space `cv-cuda-mars-work/cv-cuda-mars/` |

## 依赖关系

**构建依赖**：Mars HTHPCC SDK（/opt/hpcc，含 cu-bridge）+ gcc ≥ 9.4 + cmake ≥ 3.20 +
Ninja + patchelf + Python 3.12；子模块 pybind11/dlpack 已物化于 3rdparty/
（cuOSD 仅上游系统测试参考，库构建不使用；googletest/nvbench 空占位）。
**运行依赖**：无（纯 C++/pybind11）；验证时 torch 仅作数据面桥接（测试用）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡构建方法论（纯 CUDA cmake 案例出处） |
| `mars-hpcc-github` | 仓库/发布规范 |
| `mars-hpcc-dev-libraries` | hcCUB/hcRAND 等 SDK 库参照 |

## 移植经验（核心资产）

1. **cu-bridge 纯 CUDA cmake 构建**（首个案例）：`CMAKE_MODULE_PATH` 前置 SDK cu-bridge
   cmake 模块集（CMakeDetermineCUDACompiler 等 hpcc 适配版）；`CMAKE_CUDA_ARCHITECTURES=80-real`
   在根 CMakeLists 钉死单架构（SDK 模块在 enable_language 时注入多架构默认值，须在其后覆盖）；
   `-std=c++17` 必须显式给 CUDA 编译（SDK 模块不传播 CMAKE_CUDA_STANDARD，htcc 默认标准低于 C++17）。
2. **私有 toolkit root**：CMake CUDA 语言检测要求 `<root>/nvvm/libdevice`（fa-cudir 无此目录）
   → 构造私有 root（bin/nvcc+gnu 复制、include/lib64 符号链接、补 nvvm/libdevice），不污染共享 fa-cudir。
3. **htcc_coord_compat.h**（移植新增，强制包含进所有 CUDA 编译）：htcc 内建坐标变量与 dim3
   均无分量运算符（`blockIdx * blockDim + threadIdx` 报错）→ 模板分量运算兼容头（返回 dim3）。
4. **严格前端合规替换**（均不改算法语义）：内联 PTX cvt.sat.* → 纯 C++ BaseSaturateCastImpl；
   asm("trap;") → `__trap()`；静态 constexpr 循环构造对象（ActiveMap/kMap）→ constexpr 函数
   `MapFrom(i)`；依赖表达式作显式模板实参 → 尾随默认函数参数（-O3 折叠）；`__device__`-only
   函数 decltype 中 std::declval → PortDeclval 兼容头；CudaFwd.h 前向 typedef 与 bridge 宏
   失同步 → 改 `#include <driver_types.h>`；依赖基类成员补 `Base::` 限定。
5. **链接口径**：`-L/opt/hpcc/lib -Wl,--no-as-needed -lruntime_cu -lhccompiler -lhpcc_mathlib_host`
   ——Ubuntu 默认 --as-needed 会因链接顺序丢库；wcuda* 符号由 libruntime_cu.so 提供、
   `<<<>>>` 启动支撑（__hcPushCallConfiguration）由 libhccompiler.so 提供、宿主侧 min/max
   运行时支撑由 libhpcc_mathlib_host.so 提供。
6. **全局 PIC 必须开启**（`-DCMAKE_POSITION_INDEPENDENT_CODE=ON`）：htcc 编译的 .cu.o 默认
   非 PIC，隐藏符号 vtable 产生 R_X86_64_32S 重定位，链入共享库失败。
7. **LTO 必须关闭**：gcc-11 LTO 在 libcvcuda 大链接 ICE（上游注释记载 gcc-9.4 同型 ICE）。
8. **warp 语义（重要实证）**：Mars 硬件保持 32-lane shuffle 子组语义（mask=0xffffffff →
   独立 32-lane 组，shfl_up/down/xor 与 NVIDIA 32-lane warp 一致；warpSize=64 仅为报告值）
   → 上游 32-lane warp 代码（threshold/label/reduce 工具）**无需重写**，真卡数值验证通过。

## 编译

```bash
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_PYTHON=ON \
  -DPython_EXECUTABLE=<venv>/bin/python \
  -DCMAKE_MODULE_PATH=/opt/hpcc/tools/cu-bridge/cmake_module/hpcc \
  -DCUDA_TOOLKIT_ROOT_DIR=<私有 toolkit root> \
  -DCMAKE_CUDA_FLAGS="-std=c++17" -DENABLE_LTO=OFF \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
  -DCMAKE_SHARED_LINKER_FLAGS="-L/opt/hpcc/lib -Wl,--no-as-needed -lruntime_cu"
cmake --build build -- -j 16
```

宿主编译需 SDK include 目录组（bridge 头扁平包含 hc_runtime_types.h / __clang_hpcc_common_define.h /
hcrand_kernel.h / hcsolver_common.h / hcblas.h）；完整 export 块见仓库 AGENTS.md §4。

## 测试与验证

- 导入探针：cvcuda 233 API / nvcv 92 API / 53 个 `*_into` —— 与厂商参考包完全一致；
- 真卡边缘探针：flip（水平/垂直精确）/ convertto / cvtcolor / resize / threshold（warp 敏感，
  数值精确）/ findhomography（hcsolver syevj 路径）/ osd —— 全过；
- **厂商 Python 套件（59 文件）对拍：469 passed / 3 failed** —— 1 例厂商参考自身亦失败
  （oracle 471/1 含此例）→ parity；2 例为移植真实缺陷（pairwise matcher float32，见下）；
- 交叉对拍脚本 cross_check.py 就绪（受共享机负载影响未跑全量；探针+套件已覆盖契约面）。

## 已知限制 / 边界

- **pairwise matcher（match）float32 缺陷**：float32 特征距离计算产出 NaN（输出为哨兵值
  FLT_MAX / sqrt(FLT_MAX)），L1/L2 范数均受影响、与样本数无关；uint8 特征全正常（含缓存/
  直接两条分发路径）。定位点缓存分发路径的 float32 形态（PointT<float,NB> load/operator[]
  重解释嫌疑未闭环）；套件 2/472 用例失败即此；修复属后续迭代；
- Python 3.12 only（cp312，上游 Requires-Python ==3.12.*）；
- 测试/基准未启用（BUILD_TESTS/BUILD_BENCH=OFF，验证走厂商 Python 套件）；
- 量化面：图像域以 U8/U16/F32 为主；INT8/FP16/BF16 规格内，INT4 可用，FP8/FP4 非硬件支持；
- warp 32-lane 子组语义为真机实证行为，硬件/运行时变更需复验。

## 更新说明

- 2026-12-22：v0.7.0-beta 发布（tag + Release + wheel 附件）；维护技能建立。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（cu-bridge + htcc + hcsolver/hcrand 兼容面）；wheel 本地版本段
携带 SDK 版本——SDK 升级须复验构建链、链接口径与真卡探针。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
