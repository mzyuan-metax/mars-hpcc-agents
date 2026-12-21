---
name: mars-hpcc-tvm-ffi
description: 维护 tvm-ffi-mars 仓库（Apache TVM FFI 0.1.11 → Mars HTHPCC）：新增一等 hpcc 设备类型（Device('hpcc')/DLDeviceType.kDLHPCC）、注入式适配（CMake configure hook 注入 dlpack 子模块、子模块保持上游原样）、abi3 wheel 分发、流 API kDLCUDA→kDLHPCC 重映射、与 tilelang-mars ABI 配对。触发词：tvm-ffi-mars 维护、TVM FFI Mars、kDLHPCC、DLPack 设备类型、hpcc 张量交换。
---

# mars-hpcc-tvm-ffi —— tvm-ffi-mars 仓库维护

> 维护 `mzyuan-metax/tvm-ffi-mars`（tag/Release v0.1.11）——Apache TVM FFI
> （TVM 生态 Python/C++ FFI 与 DLPack 张量交换层：稳定 C ABI、C++17 API、
> Python/Rust 绑定、类型擦除值/引用计数对象/打包函数）→ Mars HTHPCC。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/tvm-ffi-mars（main 唯一版本线） |
| 上游 | apache/tvm-ffi 0.1.11（Apache-2.0） |
| Mars 版本标识 | `tvm-ffi0.1.11-hpcc3.10.2.6` |
| 分发 | abi3 wheel |
| 工作树 | dsh-space `tvm-ffi-mars-work/tvm-ffi/` |

## 依赖关系

**构建依赖**：C++17 编译器 + CMake ≥ 3.18 + Ninja + cython ≥ 3.0（构建不需 GPU）；
子模块仅 `3rdparty/dlpack` 与 `3rdparty/libbacktrace`。
**下游配对**：tilelang-mars / flashinfer-mars 等经 tvm-ffi 做 FFI（ABI 配对版本约束
见仓库 AGENTS.md）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-tilelang` | 直接下游（tilelang hpcc 后端经 tvm-ffi 交换张量） |
| `mars-hpcc-flashinfer` | 下游（FFI 加载 AOT/JIT 产物） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **一等 hpcc 设备类型**：`Device('hpcc')` / `DLDeviceType.kDLHPCC` 正确接入设备枚举
   与 DLPack 交换——FFI/DLPack 层可表示与交换 Mars GPU 张量。
2. **注入式适配（关键设计）**：hpcc 枚举经 **CMake configure hook 注入上游 dlpack
   子模块**——子模块保持上游原样（零 fork 维护成本）。
3. **流 API 重映射**：`kDLCUDA` → `kDLHPCC`（hpcc 栈无 CUDA 运行时语义）。
4. **Python / C++ 两侧名字映射**一致适配。

## 编译

```bash
git submodule update --init --recursive --depth 1 3rdparty/dlpack 3rdparty/libbacktrace
SETUPTOOLS_SCM_PRETEND_VERSION=<version> pip wheel . --no-deps --no-build-isolation -w dist
```

## 测试与验证

```bash
python -c "import tvm_ffi; print(tvm_ffi.Device('hpcc', 0)); print(tvm_ffi.DLDeviceType.kDLHPCC)"
```

- 真机验证：hpcc 设备枚举 + DLPack 张量交换往返；与 tilelang-mars 配对集成验证。

## 已知限制

- hpcc 设备类型为对上游 DLPack 的**本地扩展**，与上游官方设备枚举不互通；
- 本包为 FFI/DLPack 类型层，**不含计算 kernel、无量化路径**（dtype/量化能力由使用方
  在其 kernel 层决定）。

## SDK 兼容

纯类型层不直接绑 SDK；换 SDK 影响面在使用方（tilelang/flashinfer）；
本包升级跟随上游 tvm-ffi 版本（注意 ABI 配对约束同步更新）。