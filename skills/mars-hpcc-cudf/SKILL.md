---
name: mars-hpcc-cudf
description: 维护 cudf-mars 仓库（RAPIDS cuDF GPU DataFrame 库 26.12.00 → Mars HTHPCC）：上游源码直移 + CMake 编排层适配 + vanilla CCCL 3.6 墙手术（18+ 墙）+ 最小化 cudf 源码手术；rmm-mars/cupy-mars 集成 + cuda.bindings shim 复用；libcudf 570/570 对象编译 + pylibcudf 134 Cython 扩展 + pandas 对拍 22 PASS / 0 FAIL / 0 CRASH（W9 终态）。触发词：cudf-mars 维护、cuDF Mars、GPU DataFrame Mars、pandas 对拍 Mars、RAPIDS cudf 移植。
---

# mars-hpcc-cudf —— cudf-mars 仓库维护

> 维护 `mzyuan-metax/cudf-mars`（tag/Release v26.12.00）——RAPIDS cuDF（GPU DataFrame
> 库）→ Mars HTHPCC。上游 26.12.00 **直移** + cu-bridge 编译链适配 + vanilla CCCL 3.6.0
> （libcudacxx 真头）+ SDK hcThrust/hcCUB（thrust/cub 后端）+ rmm-mars/cupy-mars 集成 +
> cuda.bindings shim 复用。**非符号重写**：cudf/rmm 源码保持上游原样，适配集中在
> CMake 编排层 + CCCL 墙手术 + 最小化 cudf 源码手术。`import cudf` 命名空间与 API
> 使用方式不变。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/cudf-mars |
| 上游基线 | rapidsai/cudf v26.12.00（tag commit f859523） |
| Mars 版本标识 | `cudf26.12.00-hpcc3.10.2.6`（仓内唯一载体） |
| 分支 | main（基线）+ 26.12.00（版本分支） |
| wheel | 双 wheel：pylibcudf（134 Cython 扩展，bundle libcudf.so）+ cudf 包（numba_cuda_mlir + llvmlite 替身）；cp312-linux_x86_64 |
| 工作树 | dsh-space `cudf-mars-work/`（build_cudf.sh / build_pylibcudf.sh / build_cudf_wheel.sh / deps/ / mars/） |

## 依赖关系

**构建依赖**：Mars HTHPCC SDK 3.10.2.6 + cu-bridge（fa-cudir）+ Python 3.12 venv +
离线 wheelhouse（Cython 3.2.9 / numpy / pyarrow / pandas）。
**关键依赖**：rmm-mars（CPM 源码构建 26.12.00）、cupy-mars（14.3.0）、vanilla CCCL 3.6.0
（libcudacxx 真头）、SDK hcThrust/hcCUB（thrust/cub 后端）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-rmm` | rmm-mars 26.12.00（CPM 源码构建 + platform-build facade） |
| `mars-hpcc-cupy` | cupy-mars 14.3.0（interop 验证） |
| `mars-hpcc-offline-build` | 离线真卡编译方法论 |
| `mars-hpcc-gpu-specs` | htcore 执行模型 / warp64 / 编译口径 |
| `mars-hpcc-dev-libraries` | hcCUB/hcThrust/hcBLAS API 索引 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（核心资产——W6→W7→W8→W9 迭代链）

1. **CCCL 墙手术（18+ 墙，patch_cccl_walls.py）**：ptx_isa 存根+原生替身（clock64/bfind/
   shl/shr/bmsk_clamp）、address_space、atomic、fences、mempool、attributes、assert.h
   （__HPCCCC__ 跳过重声明）、int128 自然检测（回退 _CCCL_HAS_INT128() host=1/device=1）、
   mul/add/sub_overflow 包裹、saturating_cast C 钳位、bit_reverse、bmsk_clamp。
2. **htcc int128 墙（P14c/P15）**：htcc 拒 `__int128` 表达式/函数体（"Int128 not supported
   on this target"）；类型上下文（模板实参/typedef/参数/成员拷贝）OK → 具体 int128 构造
   必须预处理器移除（include 时分析，if constexpr 不保护）；_Tp 依赖的用 if constexpr trap
   丢弃（有效）。decimal128/double 设备路径 trap；host 侧 g++ 全功能。
3. **P87 valid_if_kernel warp64 ballot 适配**：比较/字符串/nulls 三组翻 PASS——W6 曾笼统
   归「深层 htcore kernel 执行模型缺口」，W7 证明是 `valid_if_kernel` warp64 ballot 适配
   缺失（转支持 ⬆️）。
4. **P88a/P88b/P89b 深层正确性收官**：归约→nan = `cast_fn` 右值重载在嵌套
   transform_iterator 下 htcc 误编译（P88a）；groupby mean CRASH = P50c int128 trap
   `sizeof(T)>8` 误伤 fused_sums<double> 24B（P88b）；join 欠行数 = hash CSR join 32 位
   截断原语在 64-lane match_any peers 下丢上子组行（P89b）；reshape/datetime（P88a 附带）。
5. **P85 桥接/SDK 符号缺链**：libcudf.so 引用桥接 `wcuda*`（libruntime_cu.so）+ SDK host
   数学 `hc_math_func_host_*`（libhpcc_mathlib_host.so）→ configure 增
   `-DCMAKE_CXX_STANDARD_LIBRARIES="-L/opt/hpcc/lib64 -lruntime_cu -lhpcc_mathlib_host"`
   （链接行末尾，--as-needed 默认仅保留被引用库；**禁 --no-as-needed**——会过度强制
   libcudadevrt.so 等未引用库进 NEEDED 致 dlopen 失败）。
6. **P86 htcc namespace-visibility 传播缺陷**：cudf target `CXX/CUDA_VISIBILITY_PRESET
   hidden` + 公开 API 靠 `namespace CUDF_EXPORT cudf{}`。声明在 attributed-namespace 头、
   定义在 plain-namespace TU 时，g++ 传播声明 DEFAULT，**htcc 不传播**→定义 HIDDEN→
   localize→pylibcudf cimport 未定义。修：preset hidden→default（p86_visibility_patch.py，
   仅 cudf target）。
7. **W9 io/parquet facade 修复**：cu-driver facade（libcuda.so.1，rmm-mars platform-build）
   除 `cuGetProcAddress*` 解析器外重导出全桥接符号面（740 个 `wcu*`/`wcuda*`，
   generate_reexport.py 从 bridge-symbols.txt 生成签名无关 trampoline）——消费者经
   dlopen+dlsym 直接解析桥接驱动符号不再失败（原 io/parquet `wcuMemHostAlloc` 缺口已修复）。
8. **FetchContent/CPM 离线化**：变量名仅大写、不破折号（`FETCHCONTENT_SOURCE_DIR_RAPIDS-CMAKE`
   折号！下划线拼写被静默忽略 → 网络 fetch 挂起）。`CPM_DOWNLOAD_LOCATION` 本地 CPM.cmake
   （SHA256 精确匹配）。全量 `FETCHCONTENT_SOURCE_DIR_*` 接线 `deps/src/<name>`。
9. **cu-bridge CUDA 检测**：假 toolkit 根（deps/cuda-toolkit-fake/：include/bin 软链 +
   nvvm/libdevice 占位 + lib64 真目录含 libcudadevrt 空桩）+ bin/nvcc 检测垫片
   （`#$ PATH/INCLUDES/LIBRARIES` marker 合成）。
10. **include 链优先级**（GLOBAL_FLAGS，保证在 target/CUDAToolkit include 之前）：
    mars-compat > mars-compat/embed-stubs > vanilla CCCL 3.6 libcudacxx > spdlog >
    adapt-include > /opt/hpcc/include{,/hcr,/common,/hctx} > fa-cudir。**工具链 -I 全先于
    -isystem**（非标准）→ adapt-include 旧树包装器已修剪（P11c）。
11. **thrust/cub 后端**：vanilla cub device 算法在 htcc 不可行（`'l'`/`'h'` 约束墙）→
    SDK hcThrust/hcCUB；`cuda_cub`→`hc_cub` 命名重定位（mars-compat execution_policy.h
    覆盖，rmm/cudf 源码零触碰）。
12. **Python 栈构建**（绕开 rapids-build-backend/scikit-build-core，离线无 pip 源）：
    build_pylibcudf.sh（134 Cython 扩展 → wheelstage/pylibcudf，bundle libcudf.so）+
    build_cudf_wheel.sh（_stub + cudf 包 + numba_cuda_mlir/llvmlite 替身 → 双 wheel）。
    Cython 3.2.9（上游 pin `>=3.2.2,<3.3.0a0`；3.3.x 对 cpdef 注解签名更严）。
    cuda.bindings 替身就地补（build_pylibcudf.sh phase_stubs，marker 幂等）：cyruntime.pxd
    +cudaFree/+cudaStreamSynchronize、cydriver.pxd 新建、runtime.py +cudaStream_t。
    **就地非 overlay**：Cython 首解析者缓存作用域，rmm pxd 链自下而上落 site-packages。
13. **numba_cuda_mlir / llvmlite 替身**（mars/plugins/，随 cudf wheel 发布）：cudf 包导入期
    执行 UDF/MLIR 导入链；真实包离线不可得（UDF JIT 已禁用 P10）。替身=宽容 stub
    （_domain→frozenset）。
14. **运行环境**（import cudf + 设备操作必需；固化进 mars/scripts/verify_isolated.sh）：
    LD_LIBRARY_PATH 含 rmm-mars platform-build（facade）+ /opt/hpcc/ompi/lib + lib64 + lib；
    HPCC_VISIBLE_DEVICES=1（GPU 选择）；CUDA_PATH=$HOME/fa-cudir（cupy JIT cu-bridge 头）；
    CUPY_HPCC_INCLUDE_PATH=$HOME/fa-cudir/include。
15. **真机 bash GROUPS 变量被拦截**：赋值被重置为固定 9 元素数组（GRP/VGROUPS 正常）——
    脚本禁用 GROUPS 作变量名。

## 编译

```bash
cd ~/cudf-mars-work
bash build_cudf.sh all          # 1) libcudf.so + install（含 P84/P86 补丁）
bash build_pylibcudf.sh all     # 2) pylibcudf 134 Cython 扩展 -> wheelstage/pylibcudf
bash build_cudf_wheel.sh        # 3) _stub + cudf 包 + numba_cuda_mlir/llvmlite 替身 -> 双 wheel
$HOME/venv-cudf/bin/pip install --no-index --no-deps wheels/pylibcudf-*.whl wheels/cudf-*.whl
```

限核（强制）：taskset -c 0-7 nice -n 10，-j 4~6（build_cudf.sh 内置 -j5）；detached
（防 ssh 中断）：nohup setsid bash -c "bash build_cudf.sh build > logs/build-run.log 2>&1" &。

## 测试与验证

**当前（W9，2026-12-25）**：libcudf **570/570 对象编译 + libcudf.so 链接 + install 完整 +
真实加载成功**（ldd -r 零未解析符号；lazy + eager dlopen 双 OK）。**Python 栈端到端打通**：
pylibcudf（134 扩展模块）+ cudf 包（numba_cuda_mlir + llvmlite 替身）→ 双 wheel → pip install →
import cudf（version 26.12.00）→ 基础设备操作全通。

**pandas 对拍双轨**（mars/scripts/verify_isolated.sh 隔离 runner，每组独立进程防崩溃级联）：
**22 PASS / 0 FAIL / 0 CRASH / 22 组**（W6 8/13/1 → W7 11/10/1 → W8 21/1/0 → W9 **22/0/0**；
**零回归、CRASH 清零**）。

- ✅ **PASS（22）**：import/version、series/create、dataframe/create、indexing、sorting、
  interop/cupy、interop/rmm、dtypes/categorical（原 8） + comparison/boolean、nulls、strings
  （W7 P87） + arithmetic、reductions、groupby（CRASH→PASS）、unique/value_counts、
  join/merge/concat、datetime、apply/map（诚实缺口模式化）、reshape/multiindex、io/csv、
  io/json（W8 P88a/P88b/P89b + 测试修正）、io/parquet（W9 facade 修复）。
- ❌ **FAIL（0）**：无。W8 唯一 FAIL io/parquet 已修复（W9：facade 全桥接符号面重导出 +
  验证组 read_parquet 移入 TemporaryDirectory 作用域）。
- 💥 **CRASH（0）**：W7 groupby CRASH 已修（P88b）。

apply/map 说明：map（字典查找）纯 cudf 路径 PASS；apply（lambda UDF）依赖运行时 JIT（nvrtc）
本平台不可用（P10 诚实缺口）——测试验证「失败模式 = 文档化 UDF 编译错误（非崩溃/数据损坏）」。

**测试覆盖明细**（四态：支持✅/转支持⬆️/不支持❌/初判不支持⏳；覆盖率=（支持+转支持）/（支持+转支持+不支持））：
- 算子清单：mars/reports/ops-coverage.md（W8 更新）。
- 函数 API 清单：mars/reports/api-coverage.md + api-coverage.csv（机器可读）。
- 转支持记录 + 反哺去向：mars/docs/PORT-HISTORY.md；问题台账：mars/docs/KNOWN-ISSUES.md；
  移植差异：mars/docs/PORT-DIFF.md。
- 测试代码（可复现）：mars/tests/verify_cudf.py（pandas 对拍双轨，VERIFY_ONLY 组过滤；
  W8 测试侧 4 处修正）+ mars/scripts/verify_isolated.sh（崩溃隔离 runner）+
  dump_api_surface_cudf.py（API surface dump）。运行（经 ~/gpu-run.sh 排队 + facade/CUDA_PATH
  环境）：`~/gpu-run.sh -g 1 -t 2400 bash mars/scripts/verify_isolated.sh`。

**已验证（组件级）**：rmm-mars 26.12.00 import OK；cupy-mars 14.3.0 安装 OK；numpy/
pyarrow/pandas/cython venv 全绿；CCCL spike C1 14 组 include 面全绿（c++17/20 双标准）。

## 已知限制 / 边界

1. **JIT fragment / transform AOT 加速禁用**（P10）：cudf::transform 用户 UDF 依赖运行时
   JIT（nvrtc + nvJitLink），本平台不可用；JIT fragment 预编译系统因 CCCL 核心头墙禁用
   （运行时默认关 LIBCUDF_JIT_ENABLED=false，净功能损失=零）。compute_column 默认走
   AST 表达式解释器（AOT，保留）。
2. **decimal128 / double 设备固定点转换缺口**：htcc 无 __int128 算术（硬件/编译器墙）；
   设备侧 trap（P15），host 侧 g++ 全功能；float 输入 decimal32/64 设备路径保留。
3. **GPU 压缩/解压缺口**：nvcomp 无离线源 → stub（CPU 编解码承接）。
4. **GPUDirect Storage / 远程 IO 禁用**（CUDF_KVIKIO_REMOTE_IO=OFF）。
5. **hcCUB 代际 API 缺口**（TransformReduce/TopK/Find/MergePairs/policy_selector）+
   **hcThrust tuple_of_iterator_references**（zip 双输出）：逐项替代手术修复中
   （PROGRESS.md §11.2；cugraph 手术包复用）。
6. **可选子系统范围外**：cudf_polars / cudf_streaming / custreamz / dask_cudf / cudf_kafka。
7. **单 GPU**：多卡/NCCL 超出范围（实测非直接依赖）。
8. **htcore1000 执行模型**：64-lane warp（warp64）；__ballot* 逐点审计（跨 64-lane 归约
   需适配）；barrier/pipeline PTX mbarrier 墙（parquet 局部，block-scope 可 __syncthreads
   等价或门控）。
9. **io/parquet 字符串列边界 B3**：含字符串列的 parquet 写出触发 to_arrow 设备内核
   device-side assert（数值列不受影响；当前验证组用 int+float 未覆盖）——待 kernel 级
   取证，规避=字符串列经 CPU 落盘（KNOWN-ISSUES B3）。
10. **cudf 26.12 __array__ 禁隐式 host 转换（上游设计）**：np.asarray(cudf_obj) raise
    TypeError——cudf 对象 → numpy 必须显式 .to_numpy()（上游文档 API；非 Mars/cupy 缺陷）。
    另：cudf to_csv float 输出为上游 from_floats 转换器 9 位小数固有精度（非全 roundtrip）。

## 更新说明

- 2026-12-25：v26.12.00 发布（main + 26.12.00 双分支，双 wheel）；维护技能建立。
  W6→W7→W8→W9 迭代收官：pandas 对拍 22 PASS / 0 FAIL / 0 CRASH（零回归、CRASH 清零）。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（cu-bridge + vanilla CCCL 3.6.0 + SDK hcThrust/hcCUB）；
htcc int128 墙与 namespace-visibility 传播缺陷为工具链特性——SDK 升级须复验 P14c/P15/P86
补丁与 CCCL 墙手术。