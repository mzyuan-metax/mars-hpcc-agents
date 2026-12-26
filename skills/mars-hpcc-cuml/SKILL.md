---
name: mars-hpcc-cuml
description: 维护 cuml-mars 仓库（RAPIDS cuML scikit-learn 兼容 GPU 机器学习库 26.12.00 → Mars HTHPCC，单卡 cuvs-free estimator 子集）：上游源码直移 + Python 守护化 P0-P3 + C++ 墙补丁 C1/C3 + staged CCCL iota-diff；htcc int128×counting_iterator 墙与基类尾部不填充墙（W-C6）处置；双轨 55/55 PASS vs sklearn/scipy CPU 参考。触发词：cuml-mars 维护、cuML Mars、GPU 机器学习 Mars、sklearn GPU Mars、estimator Mars。
---

# mars-hpcc-cuml —— cuml-mars 仓库维护

> 维护 `mzyuan-metax/cuml-mars`（tag/Release v26.12.00）——RAPIDS cuML（GPU 加速机器学习
> 库，scikit-learn 兼容 estimator API）→ Mars HTHPCC。范围决策 = **单卡经典 cuvs-free
> estimator 子集**；cuvs 硬依赖组（kmeans/dbscan/kNN/silhouette/pairwise/tsne/umap/
> svm-svc）+ D 档树模型（nvforest/treelite）+ dask/accel/MG = 诚实缺口（COVERAGE.md §4）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/cuml-mars |
| 上游基线 | rapidsai/cuml 26.12.00（release/26.12） |
| Mars 版本标识 | `cuml26.12.00-hpcc3.10.2.6`（wheel 本地段下划线式 `+cuml26.12.00_hpcc3.10.2.6`——pip 文件名解析器禁 '-'，raft-mars 先例） |
| 分支 | main（基线）+ 26.12.00（版本分支） |
| 构建链 | rapids-build-backend/rapids-cmake **不移植**——自定义 build_cuml.sh（rmm/raft 先例） |
| 工作树 | dsh-space `cuml-mars-work/` |

## 依赖关系

**依赖栈（离线 wheelhouse）**：rmm-mars / cupy-mars / raft-mars wheels + CPU 依赖 +
**nvtx（必装——上游 internals/nvtx.py fallback 缺陷，见坑 7）**。
**补丁脚本（mars/scripts/，幂等可审计）**：apply_cuml_patches.sh → patch_cuml_python.py
（P0-P3 守护化）+ patch_cuml_cpp.py（C1/C3 墙补丁）+ patch_cccl_iota_diff.py（W-C1）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-rmm` / `mars-hpcc-cupy` | 基座栈 |
| `mars-hpcc-offline-build` | 离线真卡构建方法论（本仓构建即其实践） |
| `mars-hpcc-dev-libraries` | hcBLAS/hcSOLVER/hcCUB/hcThrust API 参照 |
| `mars-hpcc-github` | 发布规范（五类覆盖/audit） |

## 移植经验（核心资产——墙库结论）

1. **W-C1 htcc int128 表达式墙 × CCCL counting_iterator**：pca/tsvd → raft svd.cuh
   col_reverse → thrust::for_each(counting_iterator<unsigned long>) → `_IotaDiffT` =
   __int128 → hc_cub::for_each static_cast 拒 → staged CCCL `__get_wider_signed` int128
   分支回落 long long。**墙库候选**：一切 counting_iterator<8 字节类型> 消费面同踩。
2. **W-C6 htcc 基类子对象尾部不填充**（重要 ABI 墙）：ML::params{size_t,size_t,int gpu_id}
   g++ 24B vs htcc 20B → params 族派生字段偏移 -8B → PCA/TSVD 读垃圾 n_components
   （指针垃圾实证）。规避：gpu_id int→size_t（C3，死字段）。**墙库候选**：一切「g++ 扩展
   ↔ htcc 库」跨边界 struct（基类尾部窄类型成员）；排查模式 = offsetof 双侧对照 printf。
3. **W-C5 htcc 忽略 namespace 级 visibility 属性**：上游 `namespace CUML_EXPORT ML` 导出
   机制失效（函数级 template 显式实例化仍有效）→ 无 visibility 旗标全导出口径（weak
   interposition 风险理论性——同头实例化语义一致；raft 先例）。
4. **W-C4 nvcc/EDG vs clang 严格度差**：scoped enum int 默认实参 `level_enum verbosity = 0`
   nvcc 宽容收、htcc 拒 → level_enum::trace（TRACE=0 逐位等价）。
5. **W-C2 logger 宏命名空间**：cuml C++ 命名空间=**ML** 非 cuml——生成头 default_logger
   表达式 ML::（上游 CMakeLists 同口径）；raft logger_macros 用 RAFT 前缀（raft wheel
   include 树不含生成头）。
6. **nvtx 必装**：无 nvtx 包时上游 fallback 非生成函数 → "'function' object is not an
   iterator"（datasets/NB/nnls 全炸）；上游经 cudf 传递——子集无 cudf 必显式装。
7. **cudf 绝对导入绕过局部绑定**：`from cudf.api.types import X` 经 sys.modules 解析——
   _cudf_optional 替身必须 sys.modules 注册（cudf/cudf.api/cudf.api.types/cudf.pandas/
   cudf.errors）。
8. **U 符号认知修正**：shared .so 的 `nm -D --undefined-only` 计数非缺口判据——真门禁 =
   未定义符号 ⊆ 依赖库定义集（comm -23 差集）。
9. **构建门禁**：OBJ_COUNT 硬失败（缺 TU 即 BUILD_EXIT:1）+ 扩展符号闭环；源集 18 .cu
   （datasets×2/glm/metrics×10/pca/solver×3/tsvd；SINGLEGPU 无 MG/无 cuvs）；链接
   `-lruntime_cu -lhcblas -lhcblasLt -lhcsolver -lhcsparse -l:librmm.so`（rmm soname=
   _librmm.so）+ rpath $ORIGIN/../../{rmm,libraft/lib64}。

## 编译

```bash
WHEELHOUSE=<dir> bash mars/scripts/install_deps.sh ~/venv-cuml/bin/python
bash mars/scripts/apply_cuml_patches.sh                                    # 幂等
taskset -c 0-7 nice -n 10 env JOBS=5 bash mars/scripts/build_cuml.sh       # CPU 限核 JOBS 4~6 禁 16
pip install --no-index --no-deps dist/cuml-*.whl
source mars/tests/verify_env.sh && python mars/tests/verify_cuml.py
```

## 测试与验证

**双轨 run10 终态（2026-12-24 真机单卡）：55/55 PASS / 0 FAIL，stderr 零 HCR**——
12 模块组 vs sklearn/scipy CPU 参考：linear_model 10/10（LinearRegression coef 3.22e-06；
LogisticRegression predict agreement 1.000）/ decomposition 5/5（PCA explained_variance
3.28e-07）/ preprocessing 4/4 / metrics 12/12（ARI perfect 1.0）/ datasets 4/4 /
covariance 2/2 / naive_bayes 4/4 / random_projection 3/3 / kernel_ridge 1/1 / solvers 3/3
（nnls vs scipy 2.40e-06）/ A 级集成 3/3（pipeline 0.00e+00）/ cudf 守护契约 1/1。
覆盖率：声明面 100%（diff=0）；功能支持 63 项 API 面（COVERAGE.md §3）；五类清单
mars/reports/；一键复现 verify_cuml.py。

## 已知限制 / 边界

- **cuvs 门控组不可用**（KMeans/DBSCAN/kNN 族/silhouette/pairwise_distances/TSNE/UMAP/
  HDBSCAN/Agglomerative/Spectral）——替代 hcFaiss/sklearn CPU/scipy；W3.5 内联 spike
  候选序 kmeans→brute_force→ball_cover；
- **树模型不可用**（RF/IF/*Explainer——nvforest/treelite 未移植）；**SVC/SVR/LinearSVC/
  LinearSVR 不可用**（cuvs SMO + svm_base 耦合）；
- **cudf 集成面守护中**——cudf-mars 到位后自动全功能（守护式可选设计）；当前 cudf
  输入/输出/categorical/StratifiedKFold = 信息性错误；**守护错误包装坑**：check_cudf 宽
  except 将占位 RuntimeError 包装为通用 TypeError，"cudf is unavailable" 在 __cause__ 链
  （消费方异常处理需走 cause 链判定）；
- 分布式/多卡不可用（dask 全家 + MG，SINGLEGPU 构建）；accel 不可用（F 档 import 守护）；
- pairwise_kernels 部分度量（rbf/laplacian/cosine 走 cuvs pairwise_distances；
  linear/poly/sigmoid/chi2 在位）；
- float32 迭代解算子精度带（CD/Lars/LogisticReg ≤5e-3 收敛容差带；直接解 ≤1e-3）；谱方法
  符号约定与上游一致但跨实现可能差符号（验证以 sign-aligned 对拍）。

## 更新说明

- 2026-12-24：v26.12.00 发布（main + 26.12.00 双分支）；维护技能建立。双轨 55/55 为
  run10 终态。

## 性能优化波次（2026-12-26 轮 #21 闭环）

- **mars/PERF.md 在位**：估计器 fit 时延基线（20000×32 f32）——PCA **5.8 ms** / LinearRegression **4.7 ms**（中位 n=3）。
- 子集边界入档：KMeans/树簇 = 依赖链未移植（COVERAGE.md unsupported 面）不覆盖不硬做；cupy CUPY_HPCC_INCLUDE_PATH 门槛入档。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（htcore1000 + cu-bridge + CCCL 3.6 staged 口径）；W-C1/W-C6
墙属 htcc 工具链特性——工具链升级后须重验 int128 回落与跨边界 struct 布局。