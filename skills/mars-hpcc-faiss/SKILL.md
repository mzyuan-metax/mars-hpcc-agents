---
name: mars-hpcc-faiss
description: 维护 faiss-mars 仓库（facebookresearch/faiss 相似度搜索库 1.16.1/1.10.0 → Mars HTHPCC，CPU + GPU 源码自建双路线）：CPU 路线零源码语义改动（唯一适配=dd 块 -mavx512fp16 能力探测剥离）、FAISS_ENABLE_GPU=OFF + dd 运行时 SIMD dispatch + OpenBLAS 捆绑自足 wheel、官方 oracle 对拍 labels 100% 全等距离逐位一致、API 覆盖 100%（751/751）、索引 108/108；GPU 路线 warp-64 + cooperative_groups 源码自建（GpuIndexFlatL2/IVFFlat 真机对拍 PASS，v1.16.1-gpu/v1.10.0 双 Release）；mars/tests/ 一键功能测试闭环（六步 runner + dd dispatch 专项）。触发词：faiss-mars 维护、Faiss Mars、相似度搜索 Mars、向量检索 Mars、faiss oracle 对拍、faiss dd dispatch、faiss GPU 源码自建、GpuIndex Mars、warp-64 faiss。
---

# mars-hpcc-faiss —— faiss-mars 仓库维护

> 维护 `mzyuan-metax/faiss-mars`（tag/Release v1.16.1 + GPU 线 v1.16.1-gpu / v1.10.0）
> ——facebookresearch/faiss（高效相似度搜索与稠密向量聚类库，C++ 核心 + SWIG Python
> 绑定）→ Mars HTHPCC。
> **CPU 路线**（g++ 直编，无 CUDA 依赖面）；**零源码语义改动**——唯一树内适配 =
> `faiss/CMakeLists.txt` dd 块 `-mavx512fp16` 编译器能力探测剥离（GCC<12 无此 flag；
> SPR SQ kernel 实证仅用 VNNI+BF16 内禀、零 FP16 内禀）。
> **GPU 源码自建路线**（warp-64 + cooperative_groups，版本分支 `1.16.1-gpu` / `1.10.0`，
> GpuIndexFlatL2 + IVFFlat 真机对拍 PASS——移植经验第 11 条与仓内 `mars/GPU.md`）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/faiss-mars |
| 上游 | facebookresearch/faiss v1.16.1（commit 44f29b1；版本单一事实源=CMakeLists project(VERSION)） |
| Mars 版本标识 | `faiss1.16.1.hpcc3.10.2.6`；wheel 本地版本段 **点分形态** `1.16.1+faiss1.16.1.hpcc3.10.2.6`（连字符形态在 PEP 427 wheel 文件名有分隔歧义，故不取） |
| 分支 | main（基线）+ 1.16.1（版本分支，与上游 tag 字面对齐；树一致——diff 零差异实证） |
| wheel | cp312-cp312-manylinux_2_35_x86_64（~14 MB 自足：捆绑 OpenBLAS，RUNPATH=$ORIGIN；未启用 abi3） |
| 工作树 | dsh-space `faiss-mars-work/faiss-mars/` |

## 依赖关系

**构建依赖**（离线 wheels，DEPS_DIR）：cmake(<4)/ninja/swig(≥4.2)/numpy(cp312)/packaging/
setuptools/wheel/pip + OpenBLAS 源码树（v0.3.34 实证——真机无系统 BLAS/LAPACK，
faiss find_package(BLAS REQUIRED) 硬依赖）；g++ 11.4（C++20 + `<bit>` 支持，脚本内置探针门禁）。
**运行依赖**：numpy≥1.25 + packaging。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机 venv 编译运行方法论（本包构建口径来源） |
| `mars-hpcc-dev-libraries` | hcFaiss 手册语境（GPU 加速面替代路线参照） |
| `mars-hpcc-github` | 发布规范（审计/孤儿提交/Projects 回写） |

## 移植经验（核心资产）

1. **构建编排 build_mars.sh 六步**：探针（g++ C++20 `<bit>`）→ venv 离线装 → OpenBLAS
   （TARGET=HASWELL 广基线，SONAME=libopenblas.so.0）→ cmake（FAISS_ENABLE_GPU=OFF +
   FAISS_OPT_LEVEL=dd + BLAS/LAPACK 指向 OpenBLAS）→ install staging → **捆绑**（OpenBLAS
   实体库按 SONAME 拷入包树，libfaiss.so RUNPATH=$ORIGIN 就地解析——免 auditwheel 自足
   wheel）→ wheel（重 stamp cp312 tag：setuptools 无 build_ext 会误判 py3-none-any）。
2. **OpenBLAS 产物位置坑**：实体库在源码根（非 lib/），libopenblas.so(.0) 为软链——
   捆绑文件必须按 SONAME 命名（DT_NEEDED 匹配）。
3. **package-data 显式清单**：libopenblas.so.0 不被 `*.so` 匹配（须 `*.so.*`）；contrib
   数据文件（torch/README.md、e_means/figure 等）需显式 package-data（68/68 对齐官方）。
4. **faiss 1.16.1 API 坑集**（验证脚本实证）：METRIC_INNER_PRODUCT 返回原始点积降序；
   nprobe/efSearch 为搜索时参数不序列化（read_index 后须重设）；IndexHNSW 为抽象基类
   （用 IndexHNSWFlat）；IndexScalarQuantizer 参数序 qtype 在前；Kmeans 无 assignments
   属性（用 km.assign）；二值向量须 np.packbits。
5. **召回到数据分布**：各向同性高斯 = IVF 最坏情况（nprobe=16/100 召回 ~0.005，官方
   wheel 对照三方一致）→ 召回门禁设在聚类（mixture-of-gaussians、查询点同簇）数据上；
   IVF 机制门禁用全扫描==精确（nprobe=nlist）。IVFPQ 紧聚类召回可为 0（簇内 top-k 间隙
   < PQ 近似误差，官方同值）→ MEASURED 无门禁项，语义等价由 oracle 覆盖。
6. **SWIG 资源画像**：swigfaiss_wrap.cxx ~12.4 MB 单编译单元，峰值内存数 GB；
   dd 全量 -j5 限核约 10-15 min；SWIG 4.5.1 × faiss 1.16.1 实证兼容。
7. **SDK Version.txt 带 `Version:` 前缀** → 版本探测需 sed 剥离。
8. **dd 运行时 dispatch 可观测面（2026-12-25 实证）**：`faiss/utils/simd_levels.h` 经
   swigfaiss.swig `%include` 暴露 → Python 可直接查 `faiss.SIMDConfig`：
   `has_dynamic_dispatch()`（dd 构建=True）/ `get_level_name()`（运行时分派级，
   SPR 级宿主机=AVX512_SPR）/ `get_dispatched_level()==get_level()` 一致性 /
   `set_level()` 降级回退（回退级下搜索仍逐位精确）/ `is_simd_level_available()` 逐层
   查询 / 非法层级 set_level 抛 FaissException。**坑**：`supported_simd_levels` 静态
   成员被 SWIG 包装为 property 对象，不能直接 `int()` 取值——用
   `is_simd_level_available()` 逐层查或 `property.__get__`。dd 构建加载单一通用
   SWIG 模块（`faiss.swigfaiss`），per-ISA 模块不构建（分派在 C++ 内部）。
9. **功能测试闭环 runner 模式（2026-12-25 落地）**：`mars/tests/run_all.sh` 六步
   （env probe / dd dispatch 专项 / Track A / Track B oracle / API surface diff vs
   入库官方参照 / 索引面 recompute），相对路径自检（`$HERE/../..` 须为仓库根）、
   条件步骤（oracle 需参照 venv，缺失 SKIP 注明）、日志落 `mars/tests/results/`
   （.gitignore，可再生）。API/索引复核**无需参照 venv**——入库
   `coverage/surface_official.json` 等参照 surface 即可 diff（可复现性强）。
10. **基准口径（CPU 路线）**：SDK 同口径基线不适用（faiss=完整搜索库，无 SDK 细粒度
    算子对照项）→ 记绝对值+完整测试条件（索引/规模/参数/线程/核绑定），原始 JSON 入
    `mars/benchmarks/results/`；基线不是上限——OpenBLAS TARGET 本机调优为候选项
    （广谱分发约束下暂缓）。

11. **faiss GPU 源码自建（warp-64 + cooperative_groups，2026-12-25 真机突破；
    1.10.0 / 1.16.1 双版本线）**：
    Mars htcore warp=64 lane，上游 faiss/gpu 按 32-lane warp 写死 lane 索引/归约/掩码。
    破解四件套——① `DeviceDefs.cuh` 置 `kWarpSize=64`（激活 faiss 自带 64-lane merge
    network 分支）；② **warp shuffle 必须改走 cooperative_groups**：原始
    `__shfl_*_sync(0xffffffff,...)` 掩码是 32 位 `unsigned int`、无法命名 64 lane（真机
    双探针实证：原始败 64 / CG 胜 2080），改 `cg::tiled_partition<64>` 的 shfl 族——
    `WarpShuffles.cuh` 单点改写全局生效；③ global 访存 asm/PTX 走上游自带 ROCm C++
    路径（`LoadStoreOperators`/`PQCodeLoad` 的 `USE_AMD_ROCM` 分支：
    `__builtin_nontemporal_load`+`ext_vector_type` htcc 支持）+ `PtxUtils.cuh` 位运算/
    lane 原语 C++ 化（htcc 内联汇编仅 `r` 约束，GAPS #6）；④ `StandardGpuResources`
    warpSize 断言放行 64。验证：**Flat/IVFFlat/IVFPQ/IVFSQ 四族真卡对拍 CPU 全 PASS**
    （2026-12-26；FlatL2 5.7e-6 / IVFPQ 随机数据严格有序门禁 7.2e-7 / IVFSQ 5.7e-6，
    均 0 不匹配，双版本一致）；双 Release 已发布（`v1.16.1-gpu` / `v1.10.0`，
    wheel 本地版本段 `+faiss<版本>.hpcc<SDK>`）。
    **PQ 平局口径（KI-08）**：结构化数据（sin 滑窗）PQ 距离精确平局 → top-k 成员选取
    实现相关（距离门禁仍成立 3.8e-6；随机数据严格有序门禁 PASS 证非计算错误）——
    IVFPQ 验证用随机数据。对拍测试入库 `mars/tests/gpu/`（C++ 对拍 + 排队 runner）。
    遗留 = 性能调优。
    **坑**：`FAISS_ENABLE_ROCM=ON` 强制 `find_package(HIP)`（Mars 无 ROCm）→ 只能
    `-DUSE_AMD_ROCM` 走预处理器宏、勿启用 CMake ROCm 选项；`tiled_partition<64>` 要求
    block 为 64 倍数。RAPIDS/cuGraph 等 warp kernel 移植同理（sdk-patches recipe
    `htcc-warp64-cooperative-groups.md`）。
    **1.16.1 线补遗**：optimal_kmeans 模块 `cp.async` PTX（sm_80、`l` 约束）经
    `FAISS_MARS_NO_CP_ASYNC` 构建宏走源码自带可移植拷贝分支；`__vimin3_u32`（CUDA SIMD
    内禀，htcc 无）→ 可移植标量 3-way min；.cu 翻译单元需 C++17（htcc 默认 C++14 →
    `CMAKE_CUDA_FLAGS=-std=c++17`）。

## 编译

```bash
taskset -c 0-7 nice -n 10 bash build_mars.sh                    # 全量首建
SKIP_OPENBLAS=1 CLEAN_BUILD=0 taskset -c 0-7 nice -n 10 bash build_mars.sh   # 增量
```

## 测试与验证

- **一键 runner**：`bash mars/tests/run_all.sh`（真机，测试 venv + 可选参照 venv；
  2026-12-25 实跑 PASS=10 FAIL=0 SKIP=0）；
- **Track A（绝对验证）12/12 PASS，stderr 0 字节（零 HCR 门禁）**：FlatL2/FlatIP 精确
  （rel ~3e-7）、BinaryFlat 排序距离逐位一致、IVFFlat 全扫描==精确、HNSW efSearch 单调、
  序列化 round-trip、聚类召回 IVFFlat=1.0000 / HNSW=0.9910 / SQ(fp16)=0.9440 /
  factory=1.0000（IVFPQ=MEASURED）；
- **Track B（官方 oracle）4/4 PASS**：vs 官方 faiss-cpu 1.16.1 wheel（独立 venv）——
  flat/ivfflat/hnsw/ivfpq labels 100% 全等；ivfflat/hnsw/ivfpq 距离**逐位一致**；
  flat rel 3.7e-7（OpenBLAS 版本差）→ 语义等价实证；
- **dd dispatch 专项 7/7 PASS**（`mars/tests/test_dd_dispatch.py`）：dd 构建 True、
  分派级与 CPU 能力一致、dispatched==configured、四级编译在库、AVX2 降级回退精确、
  非法层级抛错、单一通用 SWIG 模块——**-mavx512fp16 剥离后运行时分派正确性实证**；
- **覆盖率**：API 100.0%（751/751 vs 官方 faiss-cpu，成员级 0 不匹配）；vs 上游全集
  94.11%（缺 47=GPU 面）；索引 108/108；四态清单 `mars/reports/`（初判 0/转支持 0）；
  详见仓内 COVERAGE.md。

## 已知限制 / 边界

- **GPU 源码自建双版本线跑通（1.10.0 + 1.16.1，真机实证）**：**faiss 1.10.0 与 1.16.1
  GPU 源码自建均跑通**（分支 `1.10.0` + `1.16.1-gpu`，双仓已推；1.16.1 特有 .cu C++17 +
  optimal_kmeans 可移植化，详见更新说明 2026-12-26）——核心钥匙相同：
  `kWarpSize=64` + warp shuffle 改走 `cooperative_groups::tiled_partition<64>`（原始 CUDA
  `__shfl_*_sync` 32 位掩码在 64-lane warp 失效，双探针实证：原始败 64 / CG 胜 2080）+
  LoadStore/PQCodeLoad 走上游自带 ROCm C++ 路径 + PtxUtils 位运算/lane 原语 C++ 化
  （GAPS #6 PTX→ROCm C++ 替代规模化验证）→ `libfaiss_gpu.a` 源码构建（162 CUDA 对象 /
  全索引族符号）+ **GpuIndexFlatL2 真机对拍 PASS（maxdist_err 5.7e-6 / 0 不匹配）**。
  详见 sdk-patches GAPS #23（⬆️ 转支持）+ recipe `htcc-warp64-cooperative-groups.md`；
  适配集真机 `~/faiss-mars-gpu-adaptations/`（6 文件）。厂商包 hcFaiss 仍为即刻可用
  GPU 替代（GAPS #13）；早期「GPU 架构性不兼容/重写=项目级」定界被此突破部分推翻；
- **optimal_kmeans GPU 硬件级不支持（1.16.x 新增模块）**：其 GPU kernel 需 **~85KB
  shared memory/block** + compute capability ≥ 8.0（sm_80+ 可配 100–228KB），Mars htcore
  每 block shared memory < 85KB → `GpuOptimalKMeansCombiner` 构造硬件门禁拒绝（真机实证
  `gpu_optimal_kmeans_supported` 失败）。模块在 Mars **可完整编译**（min3 标量替代 +
  cp.async 经构建宏走可移植拷贝），仅运行期受硬件容量门禁；CPU 参照路径（`version="py"`）
  可用。降 smem 需重写 kernel = 项目级。详见 repo `mars/docs/KNOWN-ISSUES.md` KI-07；
- cuVS Cagra 族（GPU 侧）未构建；CPU 侧 IndexHNSWCagra 已支持；cuvs 特有索引
  （VAMANA/SCANN/tiered 等）无 faiss 对应；
- cp312-only wheel；BLAS=OpenBLAS HASWELL 基线（广谱可运行，非本机最优）；
  IndexIVFRaBitQSSD 磁盘 IVF 未绑定（上游 CPU wheel 同态）；C API/demo/benchs 不构建。

## 更新说明

- 2026-12-23：v1.16.1 发布（main + 1.16.1 双分支，wheel 自足含 OpenBLAS）；
  维护技能建立。
- 2026-12-25：功能测试闭环（mars/tests/ 六步 runner 实跑 PASS=10）+ dd dispatch
  专项 7/7 + mars/ §6A 目录体系 + README 中英双版十节 + 基准绝对值台账；
  2026-12-23 全部结论复核通过（零源码改动）。
- 2026-12-25（GPU 突破）：**faiss 1.10.0 GPU 源码自建跑通**——warp-64（`kWarpSize=64`）
  + warp shuffle 改走 cooperative_groups + global 访存走上游 ROCm C++ 路径 + PtxUtils
  C++ 化；`libfaiss_gpu.a` 源码构建（162 CUDA 对象/全索引族符号）+ **GpuIndexFlatL2
  真机对拍 PASS（5.7e-6 / 0 不匹配）**。sdk-patches GAPS #23 ⬆️ 转支持 + recipe
  `htcc-warp64-cooperative-groups.md`；适配集真机 `~/faiss-mars-gpu-adaptations/`（6 文件）。
  IVF 族对拍排队中（GPU 外部负载，排队脚本空闲自动续跑）。移植经验 §11。
- 2026-12-26（GPU 1.16.1 线打通）：**faiss 1.16.1 GPU 源码自建跑通**（`1.16.1-gpu`
  分支，双仓已推）——同一 warp-64/CG 钥匙 + 1.16.1 特有适配：① .cu 需 `-std=c++17`
  （`platform_macros.h` 用 `std::is_floating_point_v`，htcc 对 .cu 默认 C++14）；
  ② 新增 optimal_kmeans 模块——`cp.async` PTX（sm_80、`l` 约束）经 `FAISS_MARS_NO_CP_ASYNC`
  构建宏走源码自带 `#else` 可移植拷贝、`__vimin3_u32`（CUDA SIMD 内禀，htcc 无）→ 标量
  3-way min（与同组 `min2=min(a,b)` 一致）；③ 结构变更 `faiss_gpu_objs`（OBJECT 库）并入
  `libfaiss.a`（无独立 libfaiss_gpu.a）。**GpuIndexFlatL2 真机对拍 PASS（3.8e-6 / 0
  不匹配）**。OptimalKMeans 索引数值对拍为后续项（Flat/IVF 不经该模块）。

## SDK 兼容

CPU 路线无 cu-bridge 编译耦合；SDK 仅用于版本探测（Version.txt）。上游新版本升级按
build_mars.sh 口径重跑双轨验证（Track A/B 为回归门禁）+ runner 全量。

## 待验证 / 已知缺口

- [x] dd 运行时 SIMD dispatch 行为（-mavx512fp16 剥离后）：2026-12-25 真机实证
  7/7 PASS（SPR 级宿主机分派 AVX512_SPR 与 CPU 能力一致；AVX2 降级回退逐位精确；
  SIMDConfig SWIG 可观测面 + supported_simd_levels property 坑已记录——移植经验 §8）
- [x] 既有结论复核（oracle 对拍/API/索引）：2026-12-25 runner 全量复核通过
  （Track A 12/12、oracle 4/4 labels 100% 全等距离逐位一致、API 751/751、索引 108/108）
- [ ] faiss-gpu 参照 wheel（~139 MB）获取后交叉复核 GPU 面静态提取（网络受限暂缓；
  获取后解包 swigfaiss.py → extract-swigpy 同口径一步复核）
- [ ] hcFaiss 厂商包获取渠道确认（GPU 加速面替代路线，待决策）
- [ ] OpenBLAS TARGET 本机微架构调优评估（收益面=训练/Flat GEMM 路径；广谱分发
  约束下暂缓——回退条件：wheel 需跨微架构分发时回 HASWELL）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：「SIMDConfig/SWIG property 可观测面
  + 降级回退精确性」dd 验证模式（来源 faiss-mars；≥2 项目复现后晋升
  mars-hpcc-offline-build / dev-cpp，见 mars-hpcc-github §0.11）