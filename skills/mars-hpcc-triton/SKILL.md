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
7. **已知缺口：内联汇编浮点约束**（2026-12-20 真机实证；issue
   mzyuan-metax/triton-mars#6；**适配层已修复**：3.6 线 `62f32ba`、main `3c09394`，
   `fix(mars): map f32 inline-asm to mathlib calls`）：`tl.inline_asm_elementwise`
   约束含 `=f`（fp32）时 llir codegen 失败——`lld: couldn't allocate output register
   for constraint 'f'` → htcc link 失败 → 运行时 `device kernel image is invalid`
   （热缓存路径只报后者，llir 错误行仅冷编译打印）。htcc asm 约束仅 32 位整型寄存器
   （=f/=d/=h/=l 全 invalid）；`=r` + f32 指令文本同样被拒（实证）——SDK 侧原生支持仍开放。
   **修复机制**：compiler.py `_rewrite_f32_inline_asm()` 在 llir 阶段（extern-lib 链接前）
   把已知模式重写为 SDK 数学库调用 + declare：mul.rn.f32→`hc_math_func_fmul_rn`、
   div.rn.f32→`hc_math_func_fdiv_rn`、rsqrt.approx.f32→`hc_math_func_rsqrtf_fast`
   （定义于 hpcc_mathlib.bc，经 extern_libs['libdevice'] 链接；与 libdevice 绑定同形）。
   未知 asm 原样放行。真机验证：三模式 vs torch bit-exact（0.0）；sglang MiniMax-H3 VAE
   融合 norm PASS；MiniMax-H3-Image e2e HTTP 200 无消费侧补丁。重打包 wheel
   `triton-3.6.0+triton3.6.0.hpcc3.10.2.6-cp312...whl`（版本段点分隔——wheel 文件名字段禁 `-`）。
   现实案例：sglang `kernels/numerics.py` mul_rn_f32/div_rn_f32/rsqrt_approx_f32 全灭家族，
   波及 35 个 sglang 文件。最小复现：工作区 `triton-f-constraint-repro/`。
   **注意**：仓库 3.6/main 线无 hctle 扩展，但已发布 wheel/本地树含之——仓库线重编前需归一。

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
- **一键 runner（2026-12-25 入库）**：`bash mars/tests/run_all.sh`（flock + env 探针 +
  vector-add + sum-reduction kernel 门禁）；真机终验 **ALL PASS**（fa-venv 3.6 wheel）。
  **坑入档**：`@triton.jit` 不能从 stdin 定义（inspect 源码内省）→ kernel 必须落盘
  .py 文件执行（runner 已固化 /tmp 落盘口径）。
- GPU 纪律：运行前 `ht-smi` 确认目标卡 Available 且 no process found。

## SDK 兼容

版本后缀随 SDK（+mars<SDK版本>）；3.9 线换 LLVM pin 需重验 bridging（24-git↔22-git 文本交接）；
重跑真卡 kernel 冒烟（vector-add/sum/matmul）作门禁。

## 性能优化波次（2026-12-25 轮 #3 已闭环）

- **mars/PERF.md 台账在位**：冷编译时延 0.29–1.18 s/kernel（htcc 链，新鲜缓存）+
  稳态 kernel 时延（vector-add 0.0317 ms / sum-red 0.0210 ms）+ matmul 定位定界
  （triton 朴素 dot 27.5 vs torch/hcBLASLt 196.7 TFLOPS=82% @ peak 240 → triton
  价值 = 融合内核非 raw gemm）。
- 复现：`mars/benchmarks/mars_perf.py`（TRITON_CACHE_DIR 新鲜目录测冷编译）。
- 队列位置：#3 已闭环（队列见 `.norm-work/PERF-OPT-BACKLOG.md`）。

## tl.dot int8/fp8 定界（2026-12-26 探针）

- **int8/fp8 tl.dot = codegen 缺口（已知限制定界）**：3 参累加器形态
  `tl.dot(a, b, acc)` → Python 级 AssertionError；2 参带 constexpr out_dtype →
  MLIR 断言 `FMA.cpp:28 aElem.getType() == tgtTy`（TritonGPUToLLVM/DotOpToLLVM
  FMA 路径）；fp8e4m3 同破。裸 2 参 int8 形态单跑过但矩阵不可靠 → ops 覆盖清单
  fp8/int8 dot 由 ⏳ 转**已知限制**（FMA  lowering 类型映射缺口，codegen 工作项）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
