---
name: mars-hpcc-cugraph
description: 维护 cugraph-mars 仓库（rapidsai/cugraph 单 GPU 经典算法子集 26.12.00 → Mars HTHPCC）：六算法 GO 子集（pagerank/hits/katz/bfs/topological_sort/MIS）+ pylibcugraph 契约绑定 + 自定义构建 harness（非上游 CMake）+ hcThrust tuple 代际墙 87/191 TU 定界 + RTLD_LAZY 预载兼容 259 raw 未定义符号；双通道 21 PASS vs networkx。触发词：cugraph-mars 维护、cuGraph Mars、图算法 Mars、pagerank Mars、pylibcugraph Mars。
---

# mars-hpcc-cugraph —— cugraph-mars 仓库维护

> 维护 `mzyuan-metax/cugraph-mars`（tag/Release v26.12.00）——rapidsai/cugraph 单 GPU
> 经典算法子集 → Mars HTHPCC。交付面 = **六算法 GO 子集**（pagerank/hits/katz/bfs/
> topological_sort/maximal_independent_set）+ pylibcugraph 契约绑定（8 Cython 模块）+
> cugraph 高层 shim + 单 wheel 自足打包；不支持面逐项定界（COVERAGE.md）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/cugraph-mars |
| 上游基线 | rapidsai/cugraph 26.12.00（release/26.12，tag v26.12.00） |
| Mars 版本标识 | `cugraph26.12.00-hpcc3.10.2.6`（wheel 本地段 26.12.00+cugraph26.12.00.hpcc3.10.2.6） |
| 分支 | main（基线）+ 26.12.00（版本分支）；孤儿单提交 `Port cuGraph to Mars HTHPCC` |
| 工作树 | dsh-space `cugraph-mars-work/`（+ cugraph-src/cuco-src/rapids-cmake-src 物料） |

## 依赖关系

**依赖栈（编译期 include，仓外资产）**：CCCL 3.6（cccl-staged）、**raft-mars 头+gen**、
**rmm-mars 头+gen**、cuco 手术树（NVIDIA/cuCollections 钉版 + M1 手术包 overlay）、
rapids-logger/spdlog——路径经 build 脚本头部环境变量覆盖（DEPS_ROOT/CCCL_DIR/RMM_REPO/
RAFT_REPO 等）。**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-rmm` / `mars-hpcc-cupy` | 依赖栈仓库（rmm 内存/驱动外观库、cupy 数据通道） |
| `mars-hpcc-offline-build` | air-gapped 真机编译方法论 |
| `mars-hpcc-dev-cpp` / `mars-hpcc-gpu-specs` | 设备侧编程与移植口径 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（核心资产）

1. **源码手术集（8 文件，幂等脚本在 mars/scripts/）**：key_store/kv_store.cuh 依赖模板名
   `template` 关键字 ×3（EDG 宽/htcc 严）+ rmm::exec_policy() 无参→传作用域 stream；
   property_op_utils/transform_reduce_v `std::invoke_result`→`device_invoke_result` trait
   （std::invoke×__device__ 失效）；sssp_impl lambda 捕获补全；error_check_utils
   is_invalid_input_vertex_pair_t operator() 值参→模板参（hcThrust zip-ref 消费链）；
   sort/unique.cu zip 实例化行剔除（`// M3-ZIP-WALL:` ×24×2，裸指针实例化保留）。
2. **vendored 兼容头（mars/native/，force-include）**：mars_compat.hpp（CUDART_INF 宏 +
   extended-lambda probe 桩 + __fns vendoring）+ cugraph_hczip_tuple_compat.h（hcThrust
   zip-ref/thrust::tuple 的 std/cuda::std tuple 协议 shim + device invoke trait）。
3. **自定义构建 harness（非上游 CMake）**：上游需 CMake≥4.0 + rapids-cmake + CPM 网络拉取
   + 真实 nvcc——air-gapped + cu-bridge 语境不可行。五步：build_libcugraph.sh all（sg 子集
   191 TU 清单 sg_subset.txt；编译通过 104/191=54.5%；libcugraph.so 90MB + libcugraph_sg.a
   127MB，rpath $ORIGIN 烧入）→ build_m4_capi.sh（C ABI shim，extern template 调已编译符号；
   纯宿主代码但经 cu-bridge nvcc 链）→ build_m4_venv.sh → build_m4_python.sh（Cython 宿主
   编译）→ build_m4_wheel.py（手动 zip 组装）。
4. **include 栈 13 层顺序即优先级**：build/gen → shim2/shim → cccl-atomic-overlay →
   cccl-staged → cuco overlay → cuco 手术树 → raft-span-overlay → raft 头+gen →
   rapids-logger/spdlog → rmm 头+gen → cugraph include/src → fa-cudir → /opt/hpcc include 族。
   fa-cudir 旧树后端目录（detail/libcxx/include）禁上 -I（M1 固化）。
5. **编译旗标**：`nvcc -std=c++20 --expt-relaxed-constexpr --expt-extended-lambda -O1 -fPIC -w`
   + `-DCUDA_VERSION=12020 -DCUDA_API_PER_THREAD_DEFAULT_STREAM -DCCCL_DISABLE_BF16_SUPPORT
   -DCCCL_DISABLE_NVFP8_SUPPORT -DRAFT_SYSTEM_LITTLE_ENDIAN=1` 等。
6. **rpath 旗标必须命令行内联单引号 `'$ORIGIN'`**（bash 剥引号保留字面 $ORIGIN）——勿放
   双引号变量（产生坏 RUNPATH，M3 harness 即此坑）。
7. **wheel `_libs/` 打包**：libcugraph.so + libcugraph_mars_capi.so + _librmm.so（RAPIDS
   SONAME 约定带下划线）+ **libcuda.so.1**（cu driver API 外观库，rmm-mars platform-build
   产物 16KB，导出 cuGetProcAddress[_v2]——cccl driver_api 运行期 dlopen 需要；经 $ORIGIN
   RUNPATH 解析）。
8. **RTLD_LAZY 预载兼容（关键运行模式）**：libcugraph.so 有 259 raw 未定义符号（被挡 TU
   跨 TU 引用）——CPython 扩展 RTLD_NOW 急结合 load-time 即炸；pylibcugraph/__init__.py
   以 RTLD_LAZY 预载 _libs/（_librmm→libcugraph→shim 句柄驻留），未定义符号保持未解析
   直到调用（GO 路径不触及）。**勿绕过 __init__ 直接 import 子模块**。
9. **cupy 契约**：cupy-mars 部署须 `export CUPY_HPCC_INCLUDE_PATH=$CUDA_HOME/include`；
   cupy.lexsort 契约 = (k,N) 2D 数组（末行=主键）非 numpy tuple——用
   `cupy.lexsort(cupy.stack([k2, k1]))`。

## 编译

五步 harness（见移植经验 3）；CPU 限核 taskset -c 0-7 nice -n 10、JOBS 4~6（共享机错峰）；
cu-bridge 标准口径（CUDA_HOME=fa-cudir、CUCC_TARGETS=htcore1000、HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200）。

## 测试与验证

- **Python 层六算法双通道 21 PASS / 0 FAIL**（test_cugraph_mars.py，真机 gpu-run 排队，
  零 HCR/ATU）：通道 1 pylibcugraph——pagerank vs networkx MAX_ABS=2.98e-08、**vs M3 C++
  harness 基准 0.000e+00 逐位一致**（顶点和=1.0）/ hits L2=1.03e-07·1.67e-07 / katz
  L2=3.54e-08 / bfs DIST 精确 + PRED 合法 / topological_sort 边约束全满足 / MIS 独立+极大；
  通道 2 cugraph shim（from_edgelist cupy 通道）六算法全绿；
- **加权 pagerank 实证 PASS**（vs networkx weighted MAX_ABS=2.98e-08）——edge_property_view
  单分区 raw-ptr 构造路径运行时可用；
- **wheel pip install 自足性实证**（test_pip_install.sh）：全新 venv 离线安装 → GPU smoke，
  LD_LIBRARY_PATH 不含 platform-build（_libs/ $ORIGIN 解析）→ pagerank vs M3 基准 3.78e-10；
- 覆盖清单：mars/reports/（api/ops + 机器可读 CSV/JSON）。

## 已知限制 / 边界

- **87/191 TU 被 hcThrust↔cuda::std::tuple 代际墙定界**（供应商工具链代际差：hcThrust 旧
  10 参数 null_type 尾填充 vs 上游 CCCL 3.x 统一 tuple）——赋值族/iterator_traits/zip 消费链
  结构性不可 shim；候选修复路径 A/B/C 见 COVERAGE.md §3；
- **社区发现/链接预测/部分组件 NO-GO**（运行时）：louvain/leiden（compute_modularity 等
  未定义 + 加权 gate）、jaccard 族、wcc/scc/sssp/betweenness/eigenvector/core_number/
  triangle_count 等——**编译通过 ≠ 运行时自包含**（M3 关键修正）；
- 绑定面 = int32 顶点/边 + float32 权重（v64 变体编译在库但未绑定未验证）；加权仅
  pagerank 实证（katz 签名接受权重未验证、hits 签名无权重参数上游如此）；
- pylibcugraph 层 CSR/CSC 直入；COO 边elist 入口 NotImplementedError（高层
  cugraph.from_edgelist 纯 cupy 原语转换可用）；renumber/symmetrize/drop_self_loops/
  drop_multi_edges 不支持；
- 方向语义：pagerank/hits/katz 需 store_transposed=True（CSC 入邻接）；bfs/
  topological_sort/MIS 需 False（CSR 出邻接）——内部转置未编译，方向不匹配显式报错；
- 生态死路定界 D1-D6：ucxx（SDK UCX --with-cuda=no）/dask 分布式/多卡 mg/cuda-bindings
  直接依赖（rmm-mars 替身解决）/cudf.DataFrame 入口（cudf-mars 未启动）/HNSW·spectral
  （→cuvs）；
- 对拍网络规模 = 小型固定图（5-6 顶点语义等价验证）；大规模/随机图对拍 + 性能基准 = 后续。

## 更新说明

- 2026-12-24：v26.12.00 发布（孤儿单提交 + tag + Release，单 wheel 自足）；维护技能建立。

## 性能优化波次（2026-12-26 轮 #21 闭环）

- **mars/PERF.md 在位**：图算法时延基线（V=20k/E=200k）——pagerank **1.9 ms** / hits **2.6 ms** / bfs **4.7 ms**（中位 n=3）。
- API 口径入档：from_edgelist 需 cupy int32 设备数组；pagerank/hits = max_iterations/epsilon；bfs = (G, source, depth_limit)；cupy hpcc build 需 CUPY_HPCC_INCLUDE_PATH（cu-bridge 头）。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（htcore1000 + cu-bridge + CCCL 3.6 声明级口径）；hcThrust 代际
墙属供应商工具链代际差——厂商 hcThrust 升级 CCCL 3.x 后可重评 87 TU 解锁面。