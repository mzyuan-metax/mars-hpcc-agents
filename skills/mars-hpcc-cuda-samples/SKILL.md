---
name: mars-hpcc-cuda-samples
description: 维护 cuda-samples-mars 仓库（NVIDIA cuda-samples 官方示例集 → Mars HTHPCC 适配与全 case 覆盖测试）：8 分支=4 上游版本（11.6/12.8/13.2/main）×官方原样/适配两态、逐 case 编译与真机运行覆盖率报告、warp 64-lane 适配原则、harness 四阶段测试工具、图形互操作/CDP/cuSolver 稀疏等已知缺口。触发词：cuda-samples-mars 维护、CUDA samples Mars、示例集覆盖率、vectorAdd Mars。
---

# mars-hpcc-cuda-samples —— cuda-samples-mars 仓库维护

> 维护 `mzyuan-metax/cuda-samples-mars`——NVIDIA cuda-samples 官方示例集适配到
> Mars HTHPCC（htcc + cu-bridge CUDA 兼容层 + Mars GPU）：对全部示例逐 case 执行编译与
> 真机运行测试，在各分支 README 记录覆盖率与不支持清单。
> **8 分支 = 4 上游版本（11.6 / 12.8 / 13.2 / main）× 官方原样 / 适配两态**；
> 原样分支上游源码零修改（仅 README/AGENTS 重写为覆盖率报告），作基线对照。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/cuda-samples-mars |
| 上游 | NVIDIA/cuda-samples（BSD 3-Clause） |
| Mars 版本标识 | `cuda-samples-main-hpcc3.10.2.6` |
| tag/分支 | 每版本两分支：`<ver>`（官方原样）与 `<ver>-mars`（适配修复）；tag 同名（11.6 / 12.8 / 13.2 / main 及各 -mars）；main 为上游 master 原样 + 全分支覆盖率汇总 |
| 发布 | 每版本 tag + GitHub Release 各一（8 tag / 8 Release 在位） |

## 依赖关系

**构建依赖**：Mars HTHPCC SDK（对应版本线）+ cu-bridge 编译链（nvcc/gnu→cucc→htcc）+
兼容工具包（CUDA_PATH 指向含 bin/nvcc + include + lib64 的目录）；示例逐 case 编译
（make 树逐目录 make，cmake 树逐 sample 独立 configure+build）。
**测试工具**：`harness/harness.py`（enumerate/build/run/agg 四阶段，失败隔离）+
`harness/gen_readme.py`（结果 JSONL + reasons.json → README 覆盖率章节）；
13.2+ 线读上游自带 `run_tests.py` / `test_args.json`（skip/args/runs）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-dev-cpp` | 设备端语言扩展（示例源码阅读基准） |
| `mars-hpcc-dev-libraries` | hcBLAS/hcFFT/hcRAND 等库示例后端映射 |
| `mars-hpcc-github` | 分支/tag/Release 规范 |

## 移植经验（核心资产——适配五原则，`<ver>-mars` 分支最小侵入）

1. **warp 宽度**：目标栈 warp=64 lane。凡硬编码 32-lane 假设（`__shfl_*_sync` 32 位掩码、
   `warpSize==32` 常量、tiled_partition 之外的 warp 归约）须改为设备属性查询或
   cooperative_groups `tiled_partition<32>` 等价重写。
2. **头文件守卫顺序**：`helper_cuda.h` 的 checkCudaErrors/findCudaDevice 受
   `__DRIVER_TYPES_H__` 守卫，使用方须先包含 `cuda_runtime.h`/`cuda.h`。
3. **SDK 头文件声明缺口**：如 curandCreateGeneratorHost 未随 SDK curand 头发布——样例内补
   extern 声明（符号经 cu-bridge 重命名至 hcrand*，libhcrand 导出）。
4. **内联 PTX/汇编**：`%%laneid`、vabsdiff4、system-scope ld.acquire.sys/st.release.sys 等
   不被 htcc 支持——改可移植 C++ 等价实现（语义不变处）或记录不支持。
5. **编译/链接标志**：`-ewp` 等不被 htcc 接受的标志移除；cu-bridge 编译对象引用 hc* 运行时
   入口（__hcRegisterVar、wcuda* 等），绕过 nvcc 的链接（mpicxx 直链）须补
   `-lhccompiler -lruntime_cu -lsymbol_cu -lToolsExt_cu -L$(HPCC_PATH)/lib64` 与 `-no-pie`
   （cu-bridge device stub 非 PIC）。
6. **符号重写机制**：cu-bridge 在对象级将 CUDA 库 API 名重写为 hc* 名（cublas*→hcblas*、
   curand*→hcrand* 等；libhcblas/libhcrand 等导出对应 hc* 符号）；**源码保持 CUDA 命名**。

## 测试与验证

- 逐 case 编译 + 真机运行；覆盖率与不支持清单记录在各分支 README（全分支汇总见 main
  分支 README，新版本在前）；
- 支持面：CUDA 运行时 API 核心面（设备/流/事件/内存/内核启动）经 cu-bridge 运行；
  库示例 cuBLAS→hcBLAS / cuRAND→hcRAND / cuFFT→hcFFT / cuSolver 稠密→hcSolver /
  NPP→兼容库；shared memory、warp 级原语（64-lane 适配）、cooperative groups
  （tiled_partition）、纹理/表面、UM/zero-copy、streams/events、C++11/14/17。

## 已知限制 / 边界

- 图形 API 互操作（Direct3D*/OpenGL*/GLES/EGL/Vulkan）：平台无显示环境/相应栈；
- 动态并行（CDP）、PTX JIT / NVRTC 驱动模块加载、`-ptx` 生成：目标工具链缺口；
- cuSolver 稀疏（cusolverSp*）、libNVVM 系列：SDK 兼容层缺口；
- 依赖第三方库的示例（FreeImage、NvSci、Vulkan loader）：平台未提供；
- cuDLA（无 DLA 硬件）、cuHook（上游 glibc 约束）、压缩内存/持久 L2/内存池 P2P 样例
  自行豁免——逐 case 清单与原因见各分支 README。

## 更新说明

- 2026-12-22：8 分支 tag 与 Release 全部就位（各分支 README 含覆盖率报告）；
  从 Features「无 tag」升级为 Release 登记；维护技能建立。

## SDK 兼容

各版本线（11.6/12.8/13.2/main）按对应 SDK 的 cu-bridge 兼容面校准；新 SDK 发布须重跑
harness 覆盖测试并更新分支 README 覆盖率章节。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
