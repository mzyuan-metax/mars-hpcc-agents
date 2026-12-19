---
name: mars-hpcc-tilelang
description: 维护 tilelang-mars 仓库（TileLang 0.1.13 → Mars HTHPCC，tilelang.hpcc 后端：DSL→TVM TIR→htcc 设备代码）：VERSION 文件版本口径、scikit-build 无 .git 干净版本、libmpi.so.40 运行依赖、禁止从预编译 wheel 回填 backend.py。触发词：tilelang-mars 维护、tilelang hpcc 后端、TileLang Mars 构建、register_device_codegen。
---

# mars-hpcc-tilelang —— tilelang-mars 仓库维护

> 维护 `mzyuan-metax/tilelang-mars`（tile-ai/tilelang 0.1.13 → Mars HTHPCC）。
> 提供 `tilelang.hpcc` 后端：TileLang DSL → TVM TIR → HPCC 设备代码，经 htcc 编译为
> Mars GPU kernel。编译链口径：htcc（SDK htgpu_llvm）+ hc_runtime（libhcruntime.so）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/tilelang-mars（main + tag v0.1.13 + Release，已核实） |
| 版本 | **VERSION 文件原文**：`0.1.13+mars3.10.2.6`（对应 SDK 3.10.2.x） |
| 版本机制 | version_provider.py（scikit-build metadata.version.provider）：**构建树无 .git 时不追加后缀**，wheel 版本即 VERSION 原文；git 检出内构建且未设 NO_VERSION_LABEL=1 会追加标签——**离线构建一律用无 .git 的源码导出**（rsync/解包） |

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
   （其依赖的 tilelang.backend.module 在本树不存在）。
3. **下游配对**：tileops-mars pin `tilelang==0.1.13+mars3.10.2.6`（见 mars-hpcc-tileops）。

## 编译

scikit-build-core 构建（cmake/ninja 驱动）；离线：无 .git 源码导出 + 预装构建依赖 +
--no-isolation。产物 wheel 版本=VERSION 原文。

## 测试与验证

- 支撑 tileops 全套真卡测试（271 passed，见 mars-hpcc-tileops）。
- 冒烟：tilelang.hpcc 后端编译最小 kernel 并真卡运行。

## SDK 兼容

版本随 SDK（VERSION 文件 +mars<SDK版本>）；换 SDK 复核：hpccinfo 探测架构名、
htcc 设备编译、libhcruntime ABI、apache-tvm-ffi 配对区间；重跑 tileops 套件作门禁。