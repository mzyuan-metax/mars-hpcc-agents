---
name: mars-hpcc-raft
description: 维护 raft-mars 仓库（RAPIDS raft 共享算法库 26.12.00 → Mars HTHPCC，cuML/cuGraph 算法层依赖）：上游源码直移 + 17 项可审计手术 S1-S17（asm 'l' 约束/laneid/94 处 shared/global 存取 C++ 重生成/自包含 Random123 Philox/match_any_sync 64-lane 语义）+ staged CCCL 3.6 墙补丁 15 族；上游 pytest 53/0、API surface 100%、svds TN 诚实定界。触发词：raft-mars 维护、RAPIDS raft Mars、共享算法库 Mars、S 手术集、philox Mars。
---

# mars-hpcc-raft —— raft-mars 仓库维护

> 维护 `mzyuan-metax/raft-mars`（tag/Release v26.12.00）——RAPIDS raft（RAPIDS 共享算法
> 库——cuML/cuGraph 的算法层依赖）→ Mars HTHPCC。**上游源码直移 + 17 项可审计手术
> （S1–S17）** + 构建编排层平台适配；非符号重写、非 fork 维护——`import raft`/
> `import pylibraft` 命名空间与 API 不变。基线 = 26.12.00 稳定线（避开 27.02 alpha，用户拍板）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/raft-mars |
| 上游基线 | rapidsai/raft 26.12.00（VERSION 文件） |
| Mars 版本标识 | `raft26.12.00-hpcc3.10.2.6`（wheel 本地段下划线式 `+raft26.12.00_hpcc3.10.2.6`） |
| 分支 | main（基线）+ 26.12（版本分支） |
| wheel | 单合并 wheel（分发名 `raft`，libraft/ + pylibraft/ 双 import 命名空间；2.77MB，497 records）；下游 pyproject 声明 pylibraft/libraft==26.12.* 者消费走 --no-deps/本地 wheelhouse（cupy→hcpy 先例同构） |
| 工作树 | dsh-space `raft-mars-work/`（build_raft.sh/diag_*/gpu_phase_raft.sh/patches/platform/） |

## 依赖关系

**硬依赖**：rmm-mars wheel（26.12.00：头 + librmm.so + cuda.bindings 替身层 + cu 驱动
外观库同源复用）。第三方头：CCCL 3.6.0（commit 084c5e66，staged + 墙补丁）、
rapids-logger 0.3.0、spdlog 1.14.1（rmm-mars deps 同款树复用）。**raft 无 cuco 依赖**
（grep 零命中）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-rmm` | 硬依赖先例资产（CCCL 墙补丁/cuda.bindings 替身/cu 驱动外观库同源） |
| `mars-hpcc-offline-build` | 真机离线构建方法论 |
| `mars-hpcc-cugraph` / `mars-hpcc-cuml` | 下游消费方（D2/D3 spike 门控钥匙） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（核心资产——17 项手术 S1-S17，apply_mars_patches.sh 幂等落盘、逐项 MARS-PATCH-Sn 标记、回退=上游原件覆盖）

1. **S1** integer_utils wmul_64bit `mul.hi/lo.u64` asm 'l' 约束全拒 → 走上游自带 32-bit
   分块乘 emulation（逐位等价）；消费 = rng_device philox（cugraph/cuml rng 关键路径）。
2. **S2** `mov.s32 %%laneid` 特殊寄存器 PTX 拒 → `threadIdx.x & 31`（width-32 shuffle
   双 32-group 硬件行为严格等价）。
3. **S3/S3b** device_loads_stores 94 处 st/ld.shared/global asm 'l'/'h'/'f'/'d' 全拒 →
   91+ 函数体 C++ 重生成（签名保留体替换；cvta+asm 纯优化路径值语义逐位等价；**ldg
   只读缓存提示丢失——性能微损记录在案**）。
4. **S14** curand 内部头无 hc 对应、桥映射 hcrandStatePhilox4_32_10_t 布局不同构 →
   **自包含 Random123 Philox4x32-10**（MarsPhiloxState + mars_philox4x32_10/state_incr；
   4 调用点重命名；RngState 仅序列化 seed/base_subsequence——流值实现定义无上游位级契约）。
5. **S16** `__match_any_sync` 双族对 auto(ull) 全等 rank 平局 ambiguous + htcc 非宽度
   原语 64-lane 语义 → amask 显式 hpcc_uint64_t + binId→unsigned + __ffs/__popc→
   __builtin_ctzll/__builtin_popcountll + lane==leader→(threadIdx.x&63)==leader。
6. **S10** GCC 11 libstdc++ 无 atomic<shared_ptr> 特化 → mutex 守护 atomic_shared_ptr_cell
   （消费面封闭；锁内 CAS 强于上游逐操作原子语义）。S11 __dp4a #if 0 portable（树内零
   调用方）。S12 cudaKernel_t（CUDA 13 代）桥无 → typedef HCKernel。S13 __isConstant→false
   （raft 零 __constant__ 使用）。S15/S15b CUgreenCtx→HCcontext 整型解析到 deleted 重载 →
   green-ctx ctor #if 0 + from_native_handle 回退主 ctx（平台无 green ctx）。
7. **S17** mars_compat.hpp（生成段）：CUDA_VERSION=12020 → myInf 走 CUDART_INF_FP16/BF16
   分支（桥 11.6 代头无此常量）→ __ushort_as_half/bfloat16(0x7C00/0x7F80) 宏；CCCL
   invoke_result 宿主路径引用 CUDA 12.3+ 内部探测函数（桥无）→ extended-lambda 探测桩
   →false（htcc 扩展 lambda 经 --expt-extended-lambda 正常）。
8. **S5/S6/S7 定界为结构无需**：fa-cudir 兼容层 `namespace cuda = hc` / `cuda_cub = hc_cub`
   别名 → raft 4 处 thrust::cuda 消费点经别名解析到 hcThrust hc 后端（D2/D3 spike 0 错
   实证）；S7 zip for_each 输入侧双 device_pointer 解析期无缺口（hcThrust tuple 缺口
   先例 = 输出侧 sort_by_key 双输出）。S8 伞形头无需增补（staged CCCL 3.6 真伞形覆盖）。
9. **CCCL 墙补丁库** patch_cccl_walls.py（cudf-port2 复用，15 族）：atomic=700（PTX
   fence→native builtin）/p12=11（int128 mul_hi 族）/attrs=58/fences=12/address_space=6/
   bfind=4/integral=5/f128=2/assert_wall=1 等。

## 编译

```bash
bash mars/scripts/apply_mars_patches.sh    # 17 项手术（幂等）
JOBS=5 bash mars/scripts/build_raft.sh     # 生成头 → libraft.so（13 TU）→ pylibraft 7 扩展 → wheel
```

include 栈（spike run7 固化）：gen → cpp/include → shim2（影子 __cuda_runtime.h）→ shim
→ **staged CCCL 3.6 真头** → rapids-logger → spdlog → rmm 头/gen → fa-cudir（桥）→
/opt/hpcc/include。铁律：fa-cudir 旧树 detail/libcxx/include 禁上 -I。旗标：
`-std=c++20 -DCUDA_VERSION=12020 -DCCCL_DISABLE_BF16_SUPPORT -DCCCL_DISABLE_NVFP8_SUPPORT
-DRAFT_SYSTEM_LITTLE_ENDIAN=1` + force-include mars_compat.hpp。CPU 限核
taskset -c 0-7 nice -n 10 -j 5；构建 detached + 轮询。

## 测试与验证

- **上游 pytest 53 passed / 0 failed**（诚实门控排除 test_sparse/test_doctests——scipy
  依赖 + svds 墙）；
- **C++ 数值 harness 9/0**：add 位级一致；mean 3.3e-9/sum 1.7e-6/stddev 4.5e-8；
  histogram gmem 131072 计数 0 失配（S16 warp64 路径）；philox 4 项（S14 自包含）；
- **verify_raft.py 双轨 10/1**：rmat 5 项 + device_ndarray/Handle/Stream 3 项 + lanczos
  eigsh vs numpy eigh 2 项（特征值 max rel=2.71e-06）；唯一 FAIL = svds randomized
  （hcsparseSpMM TN status=10 诚实缺口）；
- **编译 spike 5/5 OK 0 errors**（spike_include.sh）：H1/H2 host 面 + D1 最小内核 +
  **D2 cugraph 198 文件消费面 20 头（libcugraph sg 子集门控钥匙）** + **D3 cuml 首批
  消费面 52 头**；
- **边界探针**：hcsparseSpMM NN✓/NT✓/TN✗/TT✗ 全算法 + eigsh f32 1.11e-03/f64 4.50e-15 OK
  + cupy-mars 交叉验证（NN f32 6.29e-08）；stderr 零 HCR；
- **API surface introspection**：pylibraft 52/52 函数 + 10/10 类 + 2/2 常量 + 24/24 模块
  （diff=0，支持率 100%）；C++ 普查 420 文件/~8839 声明。

## 已知限制 / 边界

- **pylibraft.svds（randomized/lanczos，f32/f64 全组合）运行时不可用**——根因 =
  hcsparseSpMM transa=T（TN/TT）全算法 status=10 NOT_SUPPORTED（真机探针实证）；NN/NT
  正常。CSC 绕行（A^T 作 CSC 描述符）API 层通但设备侧 CUB DeviceRadixSort ATU trap =
  死路。**eigsh 不受累**（对称仅 NN 路径）；cugraph M2 不受累；cuml 仅 TSVD/pylibraft-svds
  路径受累（NMF/kmeans/dbscan/kNN/metrics/linear_model/preprocessing 不经 raft svds）。
  替代：eigsh（对称）/scipy.sparse.linalg.svds（CPU）/cupyx SVD；
- raft-dask 未移植（dask 离线不可得 + 分布式多卡语义运行时死路）；
- raft/comms/（std_comms/mpi_comms）与 device_resources_snmg——NCCL/UCX/ucxx 平台能力
  缺口；头文件**惰性安装**（wheel 内 8 comms 头 + SNMG 头不编译——include 即失败 = 与
  缺头同语义；全装 = 下游零缺头风险）；cugraph 单卡零消费（D2 实证）；
- 多卡通信语义 = HCCL 等价层平台工作线（deep-ep-mars 编排式等价先例）；
- spectral 运行时数值验证分层（D2 解析期 0 错全闭包；运行时实例化 = cugraph M2 集成范畴）；
- ldg 只读缓存提示丢失（S3 副作用，性能微损值语义等价）；pytest 诚实门控 2 文件非移植缺陷。

## 更新说明

- 2026-12-24：v26.12.00 发布（main + 26.12 双分支，单合并 wheel）；维护技能建立。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（htcore1000 + cu-bridge 11.6 代头 + staged CCCL 3.6）；S 手术集
逐项绑定 htcc 工具链特性（asm 约束/laneid/match_any_sync 语义）——工具链升级须重跑
apply_mars_patches 幂等落盘 + spike 5 案 + pytest/harness 双轨。