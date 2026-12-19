---
name: mars-hpcc-triton
description: 维护 triton-mars 仓库（Triton 3.6/3.9 → Mars HTHPCC，mars codegen 后端全源码构建）：ttir→ttgir→MLIR→htcc 编译链、LLVM_SYSPATH=mars_llvm 开发包、3.9 线自 pin LLVM 24-git 方案、真卡 kernel 验证。触发词：triton-mars 维护、triton Mars 构建、mars codegen 后端、libtriton.so 构建、LLVM_SYSPATH、triton 3.9 Mars。
---

# mars-hpcc-triton —— triton-mars 仓库维护

> 维护 `mzyuan-metax/triton-mars`（Triton v3.6.0 + **mars codegen 后端**，面向 Mars HTHPCC GPU
> htcore1000/1500/1600）。**全源码构建**——triton 核心 + mars 后端 C++ 针对 mars_llvm
> （LLVM/MLIR 开发包）编出 `libtriton.so`，无预编译核心依赖。
> 双线：main=3.9.0+mars3.10.2.6（eb78270）、分支 3.6=3.6.0+mars3.10.2.6（ee023bd）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/triton-mars |
| 版本 | `3.6.0+mars3.10.2.6`（setup.py TRITON_VERSION 与 python/triton/__init__.py __version__）；3.9 线 `3.9.0+mars3.10.2.6` |
| 发布 | tag v3.6.0 / v3.9.0 + Release（已核实 GitHub releases 存在） |
| 口径 | 仓库内容零厂商源栈标识，统一 hpcc/mars/ht |

## 依赖关系

**构建依赖**：mars_llvm 开发包（LLVM/MLIR——3.6 线 LLVM/MLIR 19；**3.9 线自 pin LLVM
b010a18d（LLVM 24-git）**经 LLVM_SYSPATH 提供）；CMake；ZLIB/zstd（CMake 内置 fallback
IMPORTED target，缺开发头可 generate；链接器需 -lz 时 libz.so 须在位）。
**运行依赖**：Mars 版 torch（基线 2.13.0+mars）+ htcc JIT；HPCC SDK（htcc、hc_runtime、
hpcc_kernellib.bc）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-frameworks` | hcTriton 使用侧知识（pipeline/autotune） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（mars 后端适配层）

1. **`third_party/mars/backend/`**：compiler.py（stages：make_ttir→make_ttgir→make_mlir→
   make_llir→make_hcfatbin）、driver.py+driver.c（JIT 运行时驱动，对接 hc_runtime）、
   lib/ext_hpcc_mathlib.bc。
2. **lowering/transforms**：TritonMarsGPUToLLVM（LoadStore/Dot(MMA)/Elementwise/Reduce/
   ConvertLayout/Barrier/SPMD/View/TensorPtr/BuiltinFuncExt/Fp4ToFpScaled…）、
   TritonMarsGPUTransforms（pipeline/accelerate-matmul/optimize）。
3. **pybind 模块**：triton_mars.cc（translate_llvmir_to_hcfatbin 调 htcc 产 hcfatbin、
   mlir_opt、translate_mlir_to_llir、link_extern_libs、pass 注册）。
4. **bf16 shim**：HPCCCompat.h——bf16↔fp32 纯整数位操作（精确 widening / RNE narrowing）。
5. **3.9 线关键决策**：§7 闸门初判 FAIL → §8 推翻重建——用 triton 3.9 自 pin LLVM
   （b010a18d）作 LLVM_SYSPATH，核心+nvidia+amd 全编过；HPCC dialect 纯 .td 自包含 10/10
   再生；24-git↔22-git 经子进程文本交接 bridging。
6. **编译链**：ttir→ttgir→mlir（in-process passes）→mlir-opt（bufferization 等，
   backends/mars/bin/mlir-opt）→mlir-translate（LLVM IR：triple "htc-mars-hpcchca"、
   llvm.htc.* intrinsics）→htcc（--fatbin -hpcc-link -input-is-device
   --hpcc-path $HPCC_PATH -mllvm -inputFuncBC=$HPCC_PATH/lib/hpcc_kernellib.bc）→hcfatbin→hc_runtime。

## 编译

- `LLVM_SYSPATH` → mars_llvm 开发包；`TRITON_CODEGEN_BACKENDS=nvidia;amd;mars`；
  `TRITON_BUILD_DISTRIBUTED` 控制 triton_dist。
- **dist 构建**：build_pyhtshmem_project / build_pyhpcc_project 走通用 cmake/make；
  pyhpcc 绑定链接 libhcruntime.so（wrapper 头补 hckl/hc_device_runtime.h + hc_typedef.h +
  hc_runtime_api.h）；pyhtshmem 绑定含 .cu 源（需 CUDA 工具链或等价物）。
- 长构建用 `nohup setsid ... &` detach + 日志轮询（勿用 pgrep 判完成）。

## 测试与验证

离线真卡机（2× Mars GPU，SDK 3.10.2.6）：torch 2.13.0+mars + 源码构建 triton + htcc JIT：
- vector-add（1M 元素）max|diff|=0.0；sum-reduction（loop+mask）rel 1.33e-06 → PASS。
- 3.9 线：真卡 5 kernel 全 PASS（matmul fp16 rel 5.3e-07 与 3.6 基线一致）。
- `import triton` / `from triton._C.libtriton import mars` / HpccDriver 激活 /
  target `backend=hpcc arch=80 warp_size=64` 全部正常。
- GPU 纪律：运行前 `ht-smi` 确认目标卡 Available 且 no process found。

## SDK 兼容

版本后缀随 SDK（+mars<SDK版本>）；3.9 线换 LLVM pin 需重验 bridging（24-git↔22-git 文本交接）；
重跑真卡 kernel 冒烟（vector-add/sum/matmul）作门禁。