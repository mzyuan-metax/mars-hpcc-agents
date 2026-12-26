---
name: mars-hpcc-cv-cuda
description: 维护 cv-cuda-mars 仓库（CV-CUDA 0.7.0-beta GPU 加速计算机视觉算子库 → Mars HTHPCC）：上游 CUDA 源码直移+cu-bridge 编译链适配（纯 CUDA 工程 cmake 构建首个案例）、htcc_coord_compat.h 坐标分量兼容头、全局 PIC+LTO 关口径、warp 32-lane 语义实证保持、厂商 Python 套件 469/472 对拍（pairwise matcher float32 已知缺陷）、功能测试闭环（run_all.sh 六步 + cross_vendor 37 算子 parity + 契约钉死探针）。触发词：cv-cuda-mars 维护、CV-CUDA Mars、GPU 计算机视觉算子 Mars、cvcuda/nvcv 移植。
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
| tag/分支 | tag `v0.7.0-beta`（与上游同名）；分支 main（基线）+ `0.7.0-beta`（版本分支，与 main 树等价） |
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

功能测试闭环（2026-12-25，§5A 五类覆盖，本项目涉及**算子 + 函数 API** 两类；
main 与 `0.7.0-beta` 树等价，测试由 main 覆盖）：

- **一键 runner**：`bash mars/tests/run_all.sh`（六步：env → api_surface →
  ops_numeric → warp → suite → cross_vendor；HPCC_PATH 自动 export；GPU 经
  CUDA_VISIBLE_DEVICES 选择，纪律 GPU1 + flock）。
- **api_surface**：cvcuda 233/233、nvcv 92/92、`*_into` 53/53、53 算子名在位——
  与厂商参考包完全一致（计数漂移 = FAIL 门禁）。
- **ops_numeric**：16 组独立 numpy/CPU 参考对拍全过（首跑 8 项失败全为测试代码
  bug：flip 轴映射/label reshape/gaussian 冲激比较/center_crop 形状/bc 舍入/otsu
  reshape/morphology CONSTANT 边界/resize 形状语义——**库侧零缺陷**，cross_vendor
  parity 佐证）。
- **warp**：OTSU vs numpy 全等 + 确定性；label 连通域划分 + 确定性；5×460×640
  大批量精确（32-lane 语义回归）。
- **上游 Python 套件（472 例）**：469 passed / 3 failed——白名单 3/3 命中：
  match float32 ×2（移植真实缺陷 KI-CVCUDA-01）+ minarearect ×1（厂商参考自身
  失败 parity，oracle 471/1 含此例）。
- **cross_vendor（移植 vs 厂商参考逐算子 dump）**：**37 算子调用全 parity**
  （契约级；SDK 代不同非位级 oracle）——原「受共享机负载制约未跑全量」项闭环。
- **契约钉死记录（真机探针）**：convertto = saturate(v×scale+offset)（F32→U8
  round-half-even：0.5→0、127.5→128）；cvtcolor BGR2GRAY = rint(BT.601)；
  brightness_contrast = shift + b×(center + c×(p−center))；threshold 7 类型语义；
  gaussian = 归一化离散高斯可分离；median_blur = numpy edge-padding 中值逐元素全等；
  morphology CONSTANT 边界 = 形态中性元（erode→max、dilate→min）；histogram 256 bin
  精确；center_crop crop_size=(W,H)；resize NEAREST src=floor(dst×scale)；
  findhomography 点映射重投影（hcsolver syevj，~2e-5）；remap identity 精确；
  `*_into` 流式变体数值一致。
- **四态清单**：算子 53/53=100%、函数 API 325/325=100%（初判不支持 ⏳ 2 项不计
  分母：match float32 路径、rotate 非零角度内容）；摘要 `mars/reports/`、明细
  `mars/docs/`。

## 已知限制 / 边界

- **KI-CVCUDA-01 pairwise matcher（match）float32 缺陷**：float32 特征距离计算产出
  NaN（输出为哨兵值 FLT_MAX / sqrt(FLT_MAX)），L1/L2 范数均受影响、与样本数无关；
  uint8 特征全正常（含缓存/直接两条分发路径）。定位点缓存分发路径的 float32 形态
  （PointT<float,NB> load/operator[] 重解释嫌疑未闭环）；套件 2/472 用例失败即此；
  修复属后续迭代（初判不支持 ⏳，待深挖）；
- **KI-CVCUDA-02 rotate 非零角度（2026-12-26 闭环：vendor 同行为定界）**：内容对拍（提取路 = `out.cuda()` → nvcv.ExternalBuffer → `torch.as_tensor`）ours 90/180/270° 与 vendor **逐位一致**（含「仅首行有值」模式）→ 非移植缺陷 = vendor 同行为（rotate 内容语义含平移出框效应，非内容缺陷）；初判⏳ 转 parity 确认。套件契约层 9/9 双 venv 过。探针：
- **KI-CVCUDA-02 原登记（2026-12-25，已被上条闭环取代）**：
  探针 90/180/270° 输出仅首行有值（4×4 ramp：row0=[0,4,8,12] 其余全零）；0° 恒等
  已实证；厂商 parity 定界中（cross_vendor 含 rotate_0/90/180 dump）；上游套件
  rotate 为 API 契约测试无内容 oracle；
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

- [x] **cross_vendor 全量 parity（2026-12-25 闭环）**：37 算子调用移植 vs 厂商参考
  全 parity（此前受共享机负载制约未跑全量）；runner 化后 `mars/tests/cross_vendor.sh`
  + `dump_ops.py` 可复现。
- [ ] **KI-CVCUDA-01 match float32 根因闭环**：PointT<float,NB> 缓存分发路径重解释
  嫌疑未定论；验证条件=构造 float32 特征最小复现 + 缓存/直接双路径对照。
- [ ] **KI-CVCUDA-02 rotate 非零角度**：90/180/270° 输出仅首行有值是真缺陷还是
  探针输入布局问题（HWC/CHW、stride）；厂商 dump 对照定界中。
- [ ] **warp 32-lane 子组语义复验**：mask=0xffffffff → 独立 32-lane 组为真机实证；
  硬件/运行时（SDK）变更须复验（threshold/label/reduce 工具链依赖此语义）。
- [ ] 跨项目晋升候选观察：「测试代码 bug 与库缺陷的区分须靠交叉 oracle 佐证」
  （ops_numeric 首跑 8 失败全为测试侧，cross_vendor parity 定性）——计数观察中。
