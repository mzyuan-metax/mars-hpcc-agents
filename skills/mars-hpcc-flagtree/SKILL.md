---
name: mars-hpcc-flagtree
description: 维护 flagtree-mars 仓库（FlagOS FlagTree 0.5.0 + mars codegen 后端 → Mars HTHPCC）：triton-mars 后端三方合并并入 FlagTree 核心、FLAGTREE_BACKEND=mars 插件约定、nvidia/amd 联编但 wheel 只打包 mars、USE_HPCC 条件编译守卫；功能测试闭环（mars/tests 三套件 42 项）、tl.trans 独立 store 缺口（KI-FT-01）、entry point 系统站点包泄漏口径。触发词：flagtree-mars 维护、FlagTree Mars、FlagTree 后端集成、FLAGTREE_BACKEND。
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
| README | main 中英双版（README.md 英文 + README_CN.md 中文互链，十节同口径）；上游 README（一行指针文件）备份于 `mars/README.orig.md`；上游 `README_cn.md` 指针文件已被中文正式版取代（原件并入备份） |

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
| `mars-hpcc-dev-frameworks` | hcTriton 使用侧知识（pipeline/autotune/持久化） |

## 移植经验（集成设计）

1. **目录形态对齐 FlagTree 后端插件约定**：`third_party/mars/`——CMakeLists.txt
   （add_triton_plugin(TritonMars triton_mars.cc) → libtriton 的 mars pybind 子模块）、
   triton_mars.cc（passes 注册/load_dialects(HPCC)/mlir_opt/translate_mlir_to_llir/
   translate_llvmir_to_hcfatbin（调 htcc）/link_extern_libs）、include/lib（TritonMarsGPUToLLVM
   + TritonMarsGPUTransforms）、backend/（compiler.py HPCCBackend + driver.py/.c JIT 驱动
   + logger.py + lib/ext_hpcc_mathlib.bc）。
2. **后端发现**：`FLAGTREE_BACKEND=mars` → setup.py backends=[mars] →
   TRITON_CODEGEN_BACKENDS + entry point `triton.backends: mars = triton.backends.mars`。
3. **联编说明（关键）**：FlagTree 0.5.0 核心（TritonGPU transforms/instrumentation）硬链接
   nvidia/amd 的 NVWS/NVGPU 方言库——setup.py 选中 mars 时把 `nvidia;amd` 一并加入
   TRITON_CODEGEN_BACKENDS（与厂商发布 libtriton 组成一致）；**但 wheel 只打包 mars 后端**
   （运行时 `triton.backends.backends == ['mars']`；nvidia/amd 运行时不可导入=打包边界，
   经测试固化）。
4. **USE_HPCC 条件编译守卫**：hpcc 适配以 `-DUSE_HPCC` 守卫并入核心
   （`TRITON_USE_HPCC` 打开，mars 后端默认开）。**运行时守卫行为（已实证双态）**：
   `knobs.mars.use_hpcc` 随 HPCC_PATH 在/不在 → True/False + htcc/mlir-opt 路径解析/None
   （fail-fast 不静默）；`TRITON_DISABLE_CUDA_CAMPAT=1` 回退 hpcc-cuda 语义混同
   （is_cuda() False / is_hpcc() True）。
5. **对齐证据**：flagtree wheel backends/mars/driver.c 与我方 triton-mars 树
   （python/triton/backends/mars/）三重 md5 byte 级一致；FlagTree 基线 triton 3.6.0
   与 wheel 基线一致；两厂商 wheel compiler.py md5 异（以 flagtree wheel 为对齐目标、
   差异逐项弄清不盲抄）。

## 编译

FlagTree/triton 式构建（cmake + LLVM_SYSPATH=mars_llvm）：`FLAGTREE_BACKEND=mars` +
`FLAGTREE_WHEEL_VERSION=<版本戳>`；长构建 detach + 日志轮询（同 triton-mars 纪律）。
构建期坑（ZLIB/zstd fallback、mlir-opt 拷贝、tle lit 门控）见仓库 AGENTS.md §3。

## 测试与验证（功能测试闭环，2026-12-25 入库）

**套件**：`mars/tests/` 一键 `bash mars/tests/run_all.sh`——三套件 42 项
（test_ops 算子族 13 / test_api 公开 API 面 20 / test_backend_guard 插件约定与守卫 9），
真卡 42/42 PASS。判据：确定性 kernel 与 torch eager 位级一致（或 rel < 1e-5）；
atomic 类宽容差。覆盖类别 = 算子 + 函数 API（无 CLI/服务/Web 面）；四态清单入
`mars/reports/`（ops 12/15=80%、api 23/27=85.2%，初判项不计分母）。

**Runner 可复现门禁落地**：runner 相对路径 `$HERE/../..` 须对仓库结构自检
（根须含 setup.py + python/triton，失败 rc=4——防「多写一层 `..`」前例教训）；
HPCC_PATH 自动 export；GPU 排队锁 flock + 钉卡（CUDA_VISIBLE_DEVICES）；
runner 写完/改动后必须实跑。

**能力缺口定界方法（KI-FT-01 tl.trans 独立 store，范式可复用）**：
- 现象：load→`tl.trans`→store（非 dot 操作数）值不按转置重排（源 layout 顺序落位）。
- 定界三步：① 用**上游规范 kernel**（`test_core.py::test_transpose` 模式）复现，
  排除测试写法问题；② **双安装交叉**（flagtree wheel vs triton-mars wheel，同后端
  血统）失败模式逐位一致 → 后端血统级缺口而非合并回归；③ **对照路径**定界
  （`tl.dot(a, tl.trans(b))` 操作数路径正常 rel~5e-07）→ 缺口限定 ConvertLayout
  dot 管线外重排。
- 跟踪形态：**xfail 跟踪用例**（缺口存在=PASS 跟踪态、缺口消失=FAIL 告警走转支持
  流程）+ 独立诊断脚本（`diag_transpose_gap.py`，不入 run_all）。

**entry point 泄漏口径（KI-FT-02）**：测试 venv 若以 `--system-site-packages` 自兄弟
venv（含 triton-mars 线环境）创建，全局 `importlib.metadata.entry_points()` 扫描会混入
兄弟发行版的 amd/nvidia entry——**非 wheel 缺陷**；打包口径核验用 dist-local
`entry_points.txt`（`importlib.metadata.distribution("flagtree").read_text(...)`，
仅 mars）；运行时后端发现不受影响（防御性跳过仍 `['mars']`）。

**冒烟门禁**（快速回归）：import triton + mars 后端激活 + 最小 kernel JIT 运行
（vector-add 位级一致）。

## SDK 兼容

随 triton-mars 线走（LLVM pin/桥接方案同源）；换 SDK 复核 mars_llvm 开发包版本与
htcc fatbin 链路；重跑真卡最小 kernel 门禁 + `mars/tests/run_all.sh` 全量。

## 待验证 / 已知缺口

- [ ] KI-FT-01 tl.trans 独立 store 缺口修复方向：ConvertLayout 对 dot 管线外转置
  blocked layout 的重排（TritonMarsGPUToLLVM）；验证条件=上游规范 kernel 位级一致 +
  run_all xfail 用例翻正（转支持流程）。跨 triton-mars/flagtree-mars 两项目复现，
  已达 ≥2 晋升条件（平台技能候选，见 mars-hpcc-triton/dev-frameworks 待验证节）。
- [ ] fp4_to_fp_scaled / rtne_no_nan 真卡专项验证（KI-FT-03）：semantic/绑定/lowering
  已并入未验证；验证条件=fp4 量化 kernel 对拍后定四态归属。
- [ ] gluon 执行面（triton.experimental.gluon 可导入，hpcc target 执行未验证）：
  最小 gluon kernel 真卡探针后定态。
- [ ] GEMM 性能优化迭代：基准 kernel 教学式固定 tile（0.16–0.49x vs hcBLAS 同口径），
  autotune/pipeline/dispatch 优化空间已登记 mars/PERF.md（基线不是上限）。
