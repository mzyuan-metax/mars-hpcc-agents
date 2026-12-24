---
name: mars-hpcc-rmm
description: 维护 rmm-mars 仓库（RAPIDS rmm CUDA 内存管理库 26.12.00 → Mars HTHPCC）：上游源码直移零删改 + CUDA 兼容运行时头文件链（g++ 直编无设备代码）+ CCCL 3.6 声明级兼容 shim + cuda.bindings 平台替身层随 wheel 发布；-DCUDA_VERSION=12020 三重作用、cu 驱动外观库 libcuda.so.1、CU_GET_PROC_ADDRESS_SUCCESS 平台值=0；上游 pytest 123/0、双轨 23/23。触发词：rmm-mars 维护、RAPIDS rmm Mars、GPU 内存管理 Mars、cuda.bindings 替身、memory_resource Mars。
---

# mars-hpcc-rmm —— rmm-mars 仓库维护

> 维护 `mzyuan-metax/rmm-mars`（tag/Release v26.12.00）——RAPIDS rmm（CUDA 内存管理库：
> device buffer/内存资源族/流序异步分配器/流管理）→ Mars HTHPCC。`import rmm` 命名空间
> 与 API 使用方式与上游一致。**上游源码直移 + 构建系统适配（非符号重写）**路线（同
> mooncake-mars/bitsandbytes-mars 先例）：C++ core 与 Python/Cython 层**零源码删改**，
> 适配全在构建编排层与随 wheel 发布的替身层。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/rmm-mars |
| 上游基线 | RAPIDS rmm tag `v26.12.00`（26.12 稳定线；避开 27.02 alpha） |
| Mars 版本标识 | `rmm26.12.00-hpcc3.10.2.6`；wheel 本地段 `+rmm26.12.00_hpcc3.10.2.6`（**文件名以 `_` 分隔**——PEP 427 文件名解析器拒绝本地段内 `-`；PEP 440 归一化等价） |
| 分支 | main（基线 26.12.00）+ v26.12.00（版本分支，同提交） |
| 工作树 | dsh-space `rmm-mars-work/`（PROGRESS.md 勘察记录 + upstream-rmm/ 树） |

## 依赖关系

**构建依赖**（构建环境预置，版本钉死 + sha256 校验，不随 wheel 发布、不 vendor）：
CCCL 3.6.0（libcudacxx+thrust+cub 头，rapids-cmake versions.json 钉死）、rapids-logger
0.3.0、spdlog 1.14.1；NVTX3 不需要（库体零引用）。构建链**不移植** rapids-build-backend/
scikit-build-core/CMake 4.x——改自定义 build_rmm.sh（g++ 直编 + cythonize + make_wheel.py
手工 PEP 427 装配）。
**关键依赖缺口**：pyproject 依赖 `cuda-bindings>=13.0.2`（NVIDIA 官方 wheel，无 hc 对应）
→ **平台替身层** `shim/cuda/bindings/`（随 wheel 发布）：cyruntime.pxd（Cython 编译期声明）
+ runtime.py/driver.py（ctypes 直绑平台运行时）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机编译运行方法论 |
| `mars-hpcc-dev-runtime` | hc_runtime 181 API（hcMemPool* 流序分配器族映射依据） |
| `mars-hpcc-pynvml` | 替身层先例（cuda.bindings 替身策略参照） |
| `mars-hpcc-torch` | 版本命名/验证门禁参照 |
| `mars-hpcc-github` | 发布规范（审计/Projects 回写） |

## 移植经验（核心资产）

1. **`-DCUDA_VERSION=12020` 三重作用（勿删）**：① 桥接 `#if CUDA_VERSION >= 12000` 分支
   启用 → cuGetProcAddress→wcuGetProcAddress_v2（CCCL 3.6 entry_point 5 参调用必需，
   不定义则 4 参映射编译错）；② rmm 三处 CUDA≥13 缺口路径编译期排除（cudaMemcpyBatchAsync/
   硬件解压池/流序托管池——平台无对应物）；③ CCCL `_CCCL_CTK()`=(12,2) → green-ctx(12.5)/
   logical-endpoint(13.3) 驱动包装段不解析。经桥接 WCUDART 链 CUDART_VERSION 亦=12020（自洽）。
2. **CCCL compat shim**（deps/shim2/bridge/runtime/hpcc_cccl36_compat.h，经影子
   `__cuda_runtime.h` 尾部注入，共享桥树零改动）：声明级 extern "C"（cuKernelGetFunction/
   cuKernelGetAttribute/cuLibraryGetGlobal/cuLibraryGetManaged/cuTensorMapEncodeTiled——
   rmm 路径从不调用，纯 decltype 编译期符号提取）；TMA `CUtensorMap_st` 完整定义 + 16 枚举；
   `#undef CUgreenCtx`（桥映射与 CCCL logical_device_ref forward-decl 冲突）；
   **cyruntime.pxd 结构体标签必须与 SDK 真实底层类型同型**（hcStream_t=struct HCstream_st*、
   hcMemPool_t=**struct ihcMemPool_t***——异型即冲突）。
3. **cu 驱动外观库**（platform/cu-driver-facade/ → libcuda.so.1）：CCCL cuda::__driver
   经 dlopen 加载 libcuda.so.1 取驱动入口点——facade 导出 cuGetProcAddress_v2，候选链
   N→wN→wcuda+N[2:]→hc+N[2:]（dlsym RTLD_DEFAULT + 显式句柄兜底——Python dlopen 扩展
   不带 RTLD_GLOBAL，hc* 符号可能不在全局作用域）；测试/运行 LD_LIBRARY_PATH 追加
   platform-build/。
4. **CU_GET_PROC_ADDRESS_SUCCESS 平台值=0**（hcDrvProcAddressQueryResult：SUCCESS=0/
   SYMBOL_NOT_FOUND=1/VERSION_NOT_SUFFICIENT——与 NVIDIA 的 SUCCESS=1 不同）；facade
   必须返回 0（CCCL 经桥映射比较平台值，初版返回 1 致 "cuInit unknown error(999)"）。
5. **wheel 装配三坑**：① 顶层裸 librmm.so 被 `import librmm` 探针误拾 → C++ 库置
   `rmm/_librmm.so`（包内下划线名不可 import）；② 扩展后缀必须
   `cpython-312-x86_64-linux-gnu.so`（EXTENSION_SUFFIXES；cp312 仅 wheel 文件名 tag）；
   ③ rpath 深度按模块层级（pylibrmm 顶层 2 层/memory_resource 子包 3 层 → 双 rpath）。
6. **扩展链接显式 -lruntime_cu**：utils.so undefined `__wcuda_version_internal__`（桥
   extern 符号，libruntime_cu.so 导出）——勿依赖 NEEDED 传递。
7. **`__nv_bfloat16` conflicting declaration**：桥 cuda_bf16.h typedef 与 CCCL
   forward-decl 冲突 → `CCCL_DISABLE_{FP16,BF16,NVFP8}_SUPPORT`（rmm/thrust 内存路径
   不用 fp 类型，实证安全）。
8. **C++ 注释内通配写法坑**：注释内 `wcu*/wcuda*/hc*` 的 `*/` 序列会提前终止注释块
   → 用逗号分隔写法。build 脚本 `$CXXFLAGS` 一律 `${CXXFLAGS[@]}`（xargs sh -c 内层
   变量禁包单引号）。
9. **SystemMemoryResource 硬件门控**：真机实证 cudaDevAttrPageableMemoryAccess=**0**
   （Mars GPU 硬件门控，非移植缺陷）→ 上游 RMM_EXPECTS 干净拒绝；替代
   PinnedHostMemoryResource（已实证）/ManagedMemoryResource。

## 编译

```bash
JOBS=8 bash build_rmm.sh    # detached 运行 + 轮询 build.log（避免长连接中断）
~/venv-rmm/bin/pip install --no-index --no-deps dist/rmm-*.whl
```

编译口径：`g++ -std=c++20 -O2 -fPIC -w -DCUDA_VERSION=12020 -DCCCL_DISABLE_*` +
顺序敏感 include（shim2 先于 fa-cudir/include）；链接 -lruntime_cu；librmm soname=
_librmm.so + 双 rpath。生成文件 version_config.hpp/logger_macros.hpp 由 build_rmm.sh
等效生成（上游 CMake 流程生成物的替代）。

## 测试与验证

- **verify_rmm.py 双轨 23/23 PASS**（真卡单卡，gpu-run.sh 排队）：DeviceBuffer 5 dtype
  位级往返、copy/__cuda_array_interface__、CudaAsyncMemoryResource 池分配+2000 次压力、
  Managed/PinnedHost/Arena/Binning/FixedSize/Pool、Tracking/Statistics/Limiting 适配器、
  SystemMR 门控行为、Stream/StreamPool、logging、available_device_memory、
  _torch_allocator.so dlopen 探针；
- **真机属性实证**：PageableMemoryAccess=0 / Integrated=0 / ConcurrentManagedAccess=1 /
  MemoryPoolsSupported=1 / runtime version=3100（<13000 → CudaAsyncManagedMemoryResource
  运行时门控干净拒绝，符合设计）；
- **上游 pytest 套件 123 passed / 0 failed / 1483 skipped**（skip 全为诚实门控：numba
  集成空参数化 + 上游自身 skipif）；stderr 零 HCR；
- GPU 周期闭环：gpu-run.sh timeout 包裹，毕复核 no process found。

## 已知限制 / 边界

- CudaAsyncManagedMemoryResource 功能不可用（CUDA 13 流序托管池平台无对应；API 存在，
  构造时上游门控干净报错）→ 替代 ManagedMemoryResource；
- cupy/numba 分配器集成不可用（上游依赖不可移植；守护导入保留）；
- thrust 设备执行端到端不在本交付（host-only 构建；exec_policy 头编译实证；kernel 设备
  编译属下游/SDK hcThrust 范畴）；
- IPC/多 GPU 路径未实证（桥 API 在；export_handle_type 运行时门控值待实测）；
- wheel 为 cp312/Linux x86_64 单平台产物；librmm 单 wheel 内聚（无独立 librmm 包）；
- 高负载卡上队列创建可能挂起（htkwCreateQueueBlock ioctl timeout）——部署前 ht-smi
  查 Process 段避让，瞬态竞争 ~5min 自愈可错峰重试。

## 更新说明

- 2026-12-23：v26.12.00 发布（main + v26.12.00 双分支）；维护技能建立。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（runtime version=3100 门控口径）；CCCL 3.6 声明级兼容 shim
与桥 CUDA_VERSION 代映射绑定——SDK/桥升级须复验 -DCUDA_VERSION 三重作用与 facade
候选链。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
