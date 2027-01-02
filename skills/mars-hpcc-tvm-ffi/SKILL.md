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
| 分支形态 | main = 规范化孤儿单提交基线（`Port TVM FFI to Mars HTHPCC`）+ 增量提交（Conventional：style/test/docs…） |

## 依赖关系

**构建依赖**：C++17 编译器 + CMake ≥ 3.18 + Ninja + cython ≥ 3.0（构建不需 GPU）；
子模块仅 `3rdparty/dlpack` 与 `3rdparty/libbacktrace`。
**下游配对**：tilelang-mars / flashinfer-mars 等经 tvm-ffi 做 FFI（ABI 配对版本约束
见仓库 AGENTS.md）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-tilelang` | 直接下游（tilelang hpcc 后端经 tvm_ffi 交换张量） |
| `mars-hpcc-flashinfer` | 下游（FFI 加载 AOT/JIT 产物） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **一等 hpcc 设备类型**：`Device('hpcc')` / `DLDeviceType.kDLHPCC` 正确接入设备枚举
   与 DLPack 交换——FFI/DLPack 层可表示与交换 Mars GPU 张量。
2. **注入式适配（关键设计）**：hpcc 枚举经 **CMake configure hook 注入上游 dlpack
   子模块**——子模块保持上游原样（零 fork 维护成本）。
   ⚠️ **构建副作用**：configure 时注入会改写子模块工作树的 `dlpack.h`（git 显示
   submodule modified content）——这是构建产物不是源码改动，**不得提交**；
   构建后 `git -C 3rdparty/dlpack checkout -- .` 复原即回到上游原样（红线核验口径）。
3. **流 API 重映射**：`kDLCUDA` → `kDLHPCC`（hpcc 栈无 CUDA 运行时语义），
   位于 `src/ffi/extra/env_context.cc` 的 `TVMFFIEnvSetStream`/`TVMFFIEnvGetStream`
   （C API 层；Python `_env_set_current_stream`/`_env_get_current_stream` 经此入口）。
4. **Python / C++ 两侧名字映射**一致适配（`device.pxi` 类型↔名字表、
   `tensor.h` `IsDirectAddressDevice` 同认 kDLHPCC/kDLCUDA 族）。

## 编译

```bash
git submodule update --init --recursive --depth 1 3rdparty/dlpack 3rdparty/libbacktrace
SETUPTOOLS_SCM_PRETEND_VERSION=<version> pip wheel . --no-deps --no-build-isolation -w dist
```

## 测试与验证（功能测试闭环，2026-12-24 批次完成）

- **测试代码**：`mars/tests/`（test_01 设备类型枚举/属性、test_02 流重映射、
  test_03 DLPack 交换（torch，CPU+GPU）、test_04 FFI 调用链、test_05 tilelang
  ABI 配对——`execution_backend="tvm_ffi"` hpcc kernel 真卡对拍）；一键
  `bash mars/tests/run_all.sh`（自动 export HPCC_PATH/LD_LIBRARY_PATH，
  GPU 锁外层 flock，测试用 GPU1；双 venv：tvmffi-test-venv 跑 01/02/04，
  tileops-venv 跑 03/05）。
- **实测结果**（真卡）：5/5 文件 PASS（18+11+7+13+7 = 56 项断言）；
  函数 API 覆盖率 **31/36（86.1%）**，清单 `mars/reports/api-coverage.md`
  （本项目仅涉及函数 API 一类——FFI/DLPack 类型层，无算子/CLI/服务/Web）。
- **安装物与 HEAD 对应性核实口径**：从 HEAD 源码树真机构建 wheel
  （`SETUPTOOLS_SCM_PRETEND_VERSION=0.1.11+mars3.10.2.6`，abi3）重装测试 venv；
  注入的 kDLHPCC/kDLHPCCHost 见于安装物 `tvm_ffi/include/dlpack/dlpack.h`。
- 冒烟：`python -c "import tvm_ffi; print(tvm_ffi.Device('hpcc', 0)); print(tvm_ffi.DLDeviceType.kDLHPCC)"`
  → `hpcc:0` 与 `19`。

## 已知坑（批次实证，2026-12-24）

1. **DLPack 枚举口径 kDLCPU=1 / kDLCUDA=2**——测试常量勿混淆（曾以 kDLCUDA=1
   误测流重映射导致假失败；反汇编 `cmp $0x2 → mov $0x13(kDLHPCC)` 证实重映射
   代码正确）。验证流重映射用「set(kDLCUDA) → get(kDLHPCC) 可见」双向口径，
   并加 kDLCPU 不重映射守卫。
2. **torch DLPack 导出口径为 kDLCUDA=2（非 kDLHPCC）**：torch 张量经 from_dlpack
   进入 FFI 后设备类型为 cuda 族；kDLHPCC 用于显式设备表示与 tilelang hpcc 链路。
   **ABI 配对证据**：tilelang `src/transform/tvm_ffi_binder.cc` 运行期断言显式
   接受 `expected=kDLHPCC && actual=kDLCUDA`——tilelang hpcc codegen 产出
   kDLHPCC 设备类型，torch 侧 kDLCUDA 张量经兼容断言进入 kernel。
3. **Rust 绑定未扩展 hpcc 枚举**：`rust/tvm-ffi-sys/src/dlpack.rs` 枚举止于
   kDLTrn=18（移植面为 C++/Python 两侧）；Rust 侧可经整数 device_type 走 C ABI，
   仅名字映射缺失——如需 Rust 一等支持属后续增量（已记 Projects「已知问题」Draft item）。
4. **`Device('hpcc_host')` 名字构造不支持**：与上游一致（name→type 表无
   `cuda_host`/`rocm_host` 等 host 变体）；经 `Device(int(kDLHPCCHost), i)`
   或类型→名字方向可达。
5. **tilelang 侧运行依赖**：tileops-venv 的 tilelang import 需
   `LD_LIBRARY_PATH` 含 `$HPCC_PATH/ompi/lib`（libmpi.so.40）；f32 gemm 走
   TF32 路径（无 SIMT f32 回退），对拍用 fp64 参考 + TF32 级容差
   （rtol 1e-2/atol 1e-1）——与 mars-hpcc-tilelang 技能口径一致。

## 已知限制

- hpcc 设备类型为对上游 DLPack 的**本地扩展**，与上游官方设备枚举不互通；
- 本包为 FFI/DLPack 类型层，**不含计算 kernel、无量化路径**（dtype/量化能力由使用方
  在其 kernel 层决定）。

## SDK 兼容

纯类型层不直接绑 SDK；换 SDK 影响面在使用方（tilelang/flashinfer）；
本包升级跟随上游 tvm-ffi 版本（注意 ABI 配对约束同步更新）。
换 SDK 复核：重跑 `mars/tests/run_all.sh`（5 文件）作门禁。

## 性能优化波次（2026-12-26 轮 #9 续仓闭环）

- **tvm-ffi-mars PERF.md FFI 开销面（import 5.4 s 冷 / device 0.33 µs / dlpack 0.22 µs；packed call N/A 诚实定界）**；适配层无性能税（枚举注入式零额外开销结论入档）。
- 复现：`mars/benchmarks/mars_perf.py`。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
