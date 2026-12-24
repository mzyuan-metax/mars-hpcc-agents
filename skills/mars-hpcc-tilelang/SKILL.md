---
name: mars-hpcc-tilelang
description: 维护 tilelang-mars 仓库（TileLang 0.1.13 → Mars HTHPCC，tilelang.hpcc 后端：DSL→TVM TIR→htcc 设备代码）：VERSION 文件版本口径、scikit-build 无 .git 干净版本、libmpi.so.40 运行依赖、禁止从预编译 wheel 回填 backend.py、hcrtc 模板包含路径双布局、f32 GEMM TF32 路径。触发词：tilelang-mars 维护、tilelang hpcc 后端、TileLang Mars 构建、register_device_codegen。
---

# mars-hpcc-tilelang —— tilelang-mars 仓库维护

> 维护 `mzyuan-metax/tilelang-mars`（tile-ai/tilelang 0.1.13 → Mars HTHPCC）。
> 提供 `tilelang.hpcc` 后端：TileLang DSL → TVM TIR → HPCC 设备代码，经 htcc 编译为
> Mars GPU kernel。编译链口径：htcc（SDK htgpu_llvm）+ hc_runtime（libhcruntime.so）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/tilelang-mars（main + tag v0.1.13 + Release，已核实；GitHub + Gitee 双仓） |
| 版本 | **VERSION 文件原文**：`0.1.13+mars3.10.2.6`（对应 SDK 3.10.2.x） |
| 版本机制 | version_provider.py（scikit-build metadata.version.provider）：**构建树无 .git 时不追加后缀**，wheel 版本即 VERSION 原文；git 检出内构建且未设 NO_VERSION_LABEL=1 会追加标签——**离线构建一律用无 .git 的源码导出**（rsync/解包） |
| 分支拓扑 | main = 孤儿单提交基线（`Port TileLang to Mars HTHPCC`）+ 增量提交（Conventional，fix/test/docs…）；功能测试闭环批次（2026-12-24）已落 fix/test/docs 三笔增量提交 |

## 依赖关系

**构建依赖**：Linux x86_64；Python ≥3.10（实测 3.12）；CMake ≥3.26.1、Ninja、gcc ≥11；
HPCC SDK（HPCC_PATH，默认 /opt/hpcc）：`bin/hpccinfo`（设备探测，Name: HTCORE1000/1500/1600）、
`htgpu_llvm/bin/htcc`、`lib/libhcruntime.so`、`ompi/lib`；构建期 Python 依赖（wheel 打包，
--no-isolation 离线需预装）：scikit-build-core、cmake、ninja、wheel、packaging。
**运行依赖**：torch；**apache-tvm-ffi（与 tilelang ABI 配对，元数据要求 >=0.1.11,<0.1.13）**；
cloudpickle、ml-dtypes、numpy、psutil、tqdm、typing-extensions、z3-solver（>=4.13,<4.15.5）、
torch-c-dlpack-ext。
**关键运行依赖**：`LD_LIBRARY_PATH` 须含 `$HPCC_PATH/ompi/lib`——**tilelang import 依赖
libmpi.so.40**。
**子模块**：3rdparty/tvm → TileLang/tvm、3rdparty/cutlass → NVIDIA/cutlass（源码构建需初始化）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-cpp` | 设备代码生成目标侧知识 |

## 移植经验

1. **谱系**：由上游 TileLang 0.1.13 厂商适配分支做边界感知转换（命名全部对齐目标栈口径；
   转换规则明细属运维知识，只留本地迁移技能，不随仓库分发）。
2. **⚠️ 禁止回填**：SDK 随附预编译 wheel（tilelang-0.1.13+hpcc）出自**更晚的内部状态**——
   其 backend.py + tilelang/backend/module.py 属新的 backend 注册重构；本仓库（公开 0.1.13
   谱系）用 `tilelang/hpcc/codegen.py` 的 `register_device_codegen("hpcc", ...)` 机制
   （与 cuda/rocm/metal 后端同款），功能自洽——**不要**从预编译 wheel 回填 backend.py
   （其依赖的 tilelang.backend.module 在本树不存在）。核实方法：安装树 `tilelang/backend/`
   无 `module.py` 且 `tilelang/hpcc/codegen.py` 在位。
3. **下游配对**：tileops-mars pin `tilelang==0.1.13+mars3.10.2.6`（见 mars-hpcc-tileops）。
4. **HPCC_PATH 时序**：mars 版 torch `USE_HPCC = bool(os.getenv("HPCC_PATH"))`——测试脚本
   必须**先 export HPCC_PATH 再 import torch**（`mars/tests/run_all.sh` 在进程启动前 export，
   各测试文件头部 setdefault 兜底）。

## 编译

scikit-build-core 构建（cmake/ninja 驱动）；离线：无 .git 源码导出 + 预装构建依赖 +
--no-isolation。产物 wheel 版本=VERSION 原文。
**wheel 布局注意**：pyproject scikit-build 映射把源码树 `src/` 装到
`site-packages/tilelang/src/`（**不是** site-packages/src）——凡按 `__file__` 相对路径
解析模板/头文件目录的代码必须兼容两种布局（源码检出 = 仓库根 src/；wheel = 包内 src/）。

## 测试与验证（功能测试闭环，2026-12-24 批次完成）

- **测试代码**：`mars/tests/`（test_01 import/版本/目标/架构探测、test_02 编译链
  tvm_ffi+hcrtc 双后端、test_03 五个代表性 kernel 全链对拍）；一键
  `bash mars/tests/run_all.sh`（自动 export HPCC_PATH/LD_LIBRARY_PATH，GPU 锁排队外层 flock）。
- **实测结果**（真卡）：mars/tests **13/13 passed**；上游测试套件 hpcc 可跑面
  **384 passed / 1 skipped**（host 侧 version_provider+arith+utils 96、layout 270+1skip、
  gemm kernel 套件 17/17——f16/bf16/f32/i8/f64 × 布局全过）；tileops-mars 下游套件复跑
  **271 passed / 1 xfailed / 1 xpassed**（回归门禁，与既有实测一致）。
- **覆盖率**：算子/编译链端到端矩阵 7/7（100%）；函数 API 25/28（89.3%，不支持 3 项：
  nvrtc/cutedsl 执行后端、cuda/rocm 语言扩展——有意裁剪）。清单：`mars/reports/`。
- **上游测试可跑面口径**：`tilelang.testing.requires_cuda` 把 hpcc 视为 CUDA-like 目标
  （testing/__init__.py），故上游 kernel/gemm 套件在 hpcc 真卡可跑；host 侧
  arith/utils/layout/version_provider 无需 GPU。坑：test_version_provider 需仓库根
  `version_provider.py` 在位；testing/python/utils 需 `examples/` 目录（import 依赖）。
- 冒烟：tilelang.hpcc 后端编译最小 kernel 并真卡运行（见 mars/tests/）。

## 已知坑（批次实证）

1. **hcrtc 模板包含路径（已修复）**：`execution_backend="hcrtc"` 在已安装 wheel 下报
   `tl_templates/hpcc/reduce.h file not found`——wheel 把 src/ 装到 tilelang/src/，而
   hcrtc.py 原按源码检出布局取 `parents[2]/src`（=site-packages/src，不存在）。
   修复=双布局解析（包内 tilelang/src 优先、回落仓库根 src），已入仓；源码检出行为不变。
2. **f32 T.gemm 精度 = TF32 级**：hpcc 后端仅注册 `"hpcc.mma"` 一种 gemm 实现
   （tilelang/hpcc/op/gemm/__init__.py），float32 一律走 Tensor Core TF32 路径，
   **无 SIMT f32 回退**（上游未实现）。实测 K=256 vs CPU fp64 最大绝对偏差 ~0.057。
   测试口径：fp64 参考 + TF32 级容差（rtol 1e-2 / atol 1e-1）；torch oracle 侧
   `allow_tf32=False` 防伪差。GPU fp64 matmul 本身精确（vs CPU fp64 偏差 0）。
3. **have_* 探测族需带参**：have_fp16/bf16/int8(compute_version)、have_tma(target)、
   have_pdl(target)；hpcc 语义：have_tma 恒 False（TMA 未暴露）、have_pdl 恒 True、
   have_tensorcore()/have_hpccgraph() 无参可用。
4. **目标解析**：`determine_target("auto")` 在 hpcc 环境返回
   `{kind:hpcc, mcpu:htcore1000, mtriple:htc-mars-hpcchca, thread_warp_size:64}`；
   架构探测走 `$HPCC_PATH/bin/hpccinfo` 正则 `Name:\s+(HTCORE\d+)`，失败回落 htcore1000。
5. **工作区→GitHub 网络**：本工作区 `git fetch` 对 github.com 偶发挂起（ls-remote/clone
   正常）——对齐远端用「临时 clone（可 --depth 1 + --unshallow）→ 本地路径 fetch 强更
   remote-tracking ref」绕行；Gitee 侧 sync-gitee.sh 正常（SSH id_rsa）。

## SDK 兼容

版本随 SDK（VERSION 文件 +mars<SDK版本>）；换 SDK 复核：hpccinfo 探测架构名、
htcc 设备编译、libhcruntime ABI、apache-tvm-ffi 配对区间；重跑 tileops 套件作门禁
（271 项），并跑 mars/tests/run_all.sh（13 项）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
