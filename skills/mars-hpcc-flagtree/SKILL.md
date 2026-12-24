---
name: mars-hpcc-flagtree
description: 维护 flagtree-mars 仓库（FlagOS FlagTree 0.5.0 + mars codegen 后端 → Mars HTHPCC）：triton-mars 后端三方合并并入 FlagTree 核心、FLAGTREE_BACKEND=mars 插件约定、nvidia/amd 联编但 wheel 只打包 mars、USE_HPCC 条件编译守卫。触发词：flagtree-mars 维护、FlagTree Mars、FlagTree 后端集成、FLAGTREE_BACKEND。
---

# mars-hpcc-flagtree —— flagtree-mars 仓库维护

> 维护 `mzyuan-metax/flagtree-mars`（tag v0.5.0）——FlagOS/FlagTree 0.5.0 基线
> （triton 3.6.0 血统）+ **mars codegen 后端**，面向 Mars HTHPCC GPU
> （htcore1000/1500/1600）。仓库内容零厂商源栈标识，统一 hpcc/mars/ht 口径。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flagtree-mars（tag v0.5.0，12-19 已发布） |
| 上游 | flagos-ai/FlagTree tag 0.5.0（MIT；"forked from triton-lang/triton" 多芯片统一编译器） |
| 产物版本 | `flagtree-0.5.0+mars<SDK版本>`（构建时经 `FLAGTREE_WHEEL_VERSION` 注入） |
| 工作树 | dsh-space `flagtree-mars-work/`（AGENTS.md 为权威详情；侦察史在 flagtree-recon/） |

## 依赖关系

**构建依赖**：mars_llvm 开发包（LLVM/MLIR——与 triton-mars 同源，LLVM_SYSPATH）；
CMake；FlagTree 0.5.0 核心依赖。
**来源关系**：mars 后端 = triton-mars 成果（triton 3.6.0 + mars 后端全源码移植线，
hpcc 口径），以**三方合并**方式并入 FlagTree 0.5.0 核心
（vanilla triton 3.6.0 / FlagTree 0.5.0 / triton-mars 线三方）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-triton` | mars 后端来源（compiler/driver/lowering 全链） |
| `mars-hpcc-offline-build` | 离线真卡机构建底座 |

## 移植经验（集成设计）

1. **目录形态对齐 FlagTree 后端插件约定**：`third_party/mars/`——CMakeLists.txt
   （add_triton_plugin(TritonMars triton_mars.cc) → libtriton 的 mars pybind 子模块）、
   triton_mars.cc（passes 注册/load_dialects(HPCC)/mlir_opt/translate_mlir_to_llir/
   translate_llvmir_to_hcfatbin（调 htcc）/link_extern_libs）、include/lib（TritonMarsGPUToLLVM
   + TritonMarsGPUTransforms）、backend/（compiler.py HPCCBackend + driver.py/.c JIT 驱动 +
   logger.py + lib/ext_hpcc_mathlib.bc）。
2. **后端发现**：`FLAGTREE_BACKEND=mars` → setup.py backends=[mars] →
   TRITON_CODEGEN_BACKENDS + entry point `triton.backends: mars = triton.backends.mars`。
3. **联编说明（关键）**：FlagTree 0.5.0 核心（TritonGPU transforms/instrumentation）硬链接
   nvidia/amd 的 NVWS/NVGPU 方言库——setup.py 选中 mars 时把 `nvidia;amd` 一并加入
   TRITON_CODEGEN_BACKENDS（与厂商发布 libtriton 组成一致）；**但 wheel 只打包 mars 后端**。
4. **USE_HPCC 条件编译守卫**：hpcc 适配以 `-DUSE_HPCC` 守卫并入核心
   （`TRITON_USE_HPCC` 打开，mars 后端默认开）。
5. **对齐证据**：flagtree wheel backends/mars/driver.c 与我方 triton-mars 树
   （python/triton/backends/mars/）三重 md5 byte 级一致；FlagTree 基线 triton 3.6.0
   与 wheel 基线一致；两厂商 wheel compiler.py md5 异（以 flagtree wheel 为对齐目标、
   差异逐项弄清不盲抄）。

## 编译

FlagTree/triton 式构建（cmake + LLVM_SYSPATH=mars_llvm）：`FLAGTREE_BACKEND=mars` +
`FLAGTREE_WHEEL_VERSION=<版本戳>`；长构建 detach + 日志轮询（同 triton-mars 纪律）。

## 测试与验证

- 真卡最小 kernel 验证（X201，LLVM_SYSPATH=mars_llvm，以 triton-mars-build 残留核对）。
- 冒烟门禁：import triton + mars 后端激活 + 最小 kernel JIT 运行。

## SDK 兼容

随 triton-mars 线走（LLVM pin/桥接方案同源）；换 SDK 复核 mars_llvm 开发包版本与
htcc fatbin 链路；重跑真卡最小 kernel 门禁。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
