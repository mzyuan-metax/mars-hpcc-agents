---
name: mars-hpcc-pynvml
description: 维护 pynvml-mars 仓库（NVIDIA NVML Python 绑定 nvidia-ml-py 13.620.70 的清洁室适配 → Mars HTHPCC，对接 libhtsml）：仅对齐公开 API 契约不复制上游源码、vendor pyhtsml 2.3.4、HTSML→NVML 错误码映射表、纯 Python wheel。触发词：pynvml-mars 维护、NVML Mars 适配、libhtsml pyhtsml、GPU 管理库 Python 绑定、清洁室适配。
---

# mars-hpcc-pynvml —— pynvml-mars 仓库维护

> 维护 `mzyuan-metax/pynvml-mars`（tag v13.620.70）——pynvml（NVIDIA Management Library
> Python 绑定，上游 nvidia-ml-py，BSD-3-Clause）在 Mars HTHPCC 的适配实现，
> 对接 Mars 管理库 **libhtsml**。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/pynvml-mars（tag v13.620.70） |
| API 契约 | nvidia-ml-py **13.620.70**；**清洁室适配**：仅对齐公开 API 契约，不复制上游源码 |
| Mars 版本标识 | `pynvml13.620.70-hpcc3.10.2.6`（wheel 本地段 `+pynvml13.620.70.hpcc3.10.2.6` 点分隔——wheel 文件名字段禁 `-`） |
| 形态 | 纯 Python wheel（py3-none-any），Python ≥3.8 |
| 工作树 | dsh-space `pynvml-mars-work/` |
| 分支 | main + 13.620.70（树等价：两分支同指孤儿提交，13.620.70 由 main 测试覆盖；等价判据 `git diff --stat main origin/13.620.70` 为空） |

## 依赖关系

**底座**：**libhtsml**（Mars 管理库，驱动包提供 `/opt/htdriver/lib/libhtsml.so`）+
**pyhtsml 2.3.4**（SDK `htsml-devel` 包内 Python 绑定，vendor 于本仓库
`python/pynvml_mars/_vendor/pyhtsml/`：__init__.py/htsml.py/htsml_extension.py/htsml_mcm.py）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-github` / `mars-hpcc-convert` | 命名转换/发布规范参照 |
| `mars-hpcc-dev-overview` | htsml 工具链背景 |

**上游分发形态（2026-12-24 实证）**：nvidia-ml-py **仅经 PyPI 分发**（无 GitHub 源码
仓库；PyPI homepage 指向 forums.developer.nvidia.com）。sdist 仅含 setup.py /
pynvml.py（8085 行）/ example.py / README.txt——**无 tests/ 目录、无正式测试套件**。
仓内亦无上游 README 可备份（清洁室，README 为原创；`mars/README.orig.md` 不适用）。

## 移植经验

1. **清洁室适配**：`pynvml.py` 为按上游 API 契约重写的模块（函数签名/返回结构/错误码表/
   常量值对齐 nvidia-ml-py 13.620.70），非源码派生——规避许可与厂商标识双重问题。
2. **vendor 规则**：pyhtsml = SDK htsml-devel 包内原样拷贝；**SDK 升级时同步版本并复跑验证门禁**。
3. **错误映射**：HTSML 错误码 → NVML 错误码表在 `backend.py::_HTSML_TO_NVML`
   （NO_DEVICE→GPU_NOT_FOUND、OPERATION_NOT_SUPPORT→NOT_SUPPORTED、
   LOAD_DLL_FAILURE→LIBRARY_NOT_FOUND 等；未映射码折叠 NVML_ERROR_UNKNOWN=999，不静默吞）。
4. **错误契约全面（2026-12-24 功能测试补齐）**：上游契约含逐码异常子类层级——
   `NVMLError(value)` 经 `_valClassMapping` 实例化为 `NVMLError_<CamelName>` 子类
   （如 NVMLError_Uninitialized / NVMLError_GpuNotFound），配 `nvmlExceptionClass(code)`
   （非法码 ValueError）与按值 `__eq__`；消费侧 `except NVMLError_Uninitialized` 精确捕获
   模式依赖此面。初版适配仅基类（缺失）——**清洁室重写时错误类契约面容易漏，对照上游
   `NVMLError` 类全量核对**（_valClassMapping/子类生成/__new__ 值映射/__eq__）。
   另有 `NVMLLibraryMismatchError` 独立异常类。
5. **契约面函数存在性须对上游 sdist 实证（勿凭记忆）**：`nvmlDeviceGetCudaComputeCapability`
   在契约版本 13.620.70 **存在**（上游 sdist pynvml.py 实证，返回 (major, minor)；旧记录
   「该版本亦无此函数」有误）——平台无 CUDA 计算能力概念，实现为显式 NOT_SUPPORTED stub
   （缺失会 AttributeError，消费侧体验差）。上游全函数面 433 个 `def nvml*`；本适配面 38 个
   （设备发现/监控/只读面，占 8.8%），其余为管理写/vGPU/MIG/NVLink/单元/事件/fabric 族
   （有意裁剪）。

## 编译

纯 Python（无编译链）；运行需 libhtsml.so（驱动包）在 LD_LIBRARY_PATH。

## 功能测试（2026-12-24 闭环结论）

- **套件**：`mars/tests/run_all.sh`（主套件：错误契约/错误映射/API 契约，99 项）+
  `--load`（动态负载套件 1 项，GPU1 + flock 排队 + torch 负载）。合计 100 项全过。
- **覆盖率**：函数 API **26/38（68.4%）**对 libhtsml 真实生效；12 个不支持项全部为
  平台无对应物/有意裁剪（清单 `mars/reports/api-coverage.md` 逐条原因）。
  无算子/CLI/服务/Web 面（上游 nvidia-ml-py 无 CLI 入口，example.py 为演示脚本非 CLI）。
- **隔离环境口径**：主套件 venv = `/opt/conda` py3.12 基座（`/home/test/venv-pynvml`），
  离线装 pytest/setuptools/wheel（wheelhouse `/home/test/mars-build/pip_deps`）+
  `pip install --no-index --no-deps` 装本 wheel；负载套件 venv = fa-venv 基座嵌套
  `--system-site-packages`（**嵌套 venv 不继承父 venv 的 site-packages——torch 需经
  PYTHONPATH 显式挂 fa-venv site-packages**）+ 独立装本 wheel。
- **上游测试套件可跑面**：无正式套件；README.txt doctest（19 行）与 example.py 均需
  真实 NVIDIA GPU + libnvidia-ml（example.py 还使用 NVML_GPU_VIRTUALIZATION_MODE_* 等
  未实现常量）——Mars 侧不可跑，以 mars/tests 契约面验证为替代口径。
- **坑（本轮实证）**：
  1. **温度传感器为活值**：相邻两次 `GetTemperature` 可差 1–2 °C——测试断言须带容差
     （±2），禁连续读取相等断言（flaky 根源）。
  2. `htSmlGetMemoryInfo` 单位 KB（×1024 转字节）；`htSmlGetClockInfo` 用
     `HTSML_CLOCK_TYPE_*` 族（用错 `HTSML_CLOCK_*` DpmIp 族在 Mars GPU 上 CSC 查询失败）；
     逐进程 `processGpuInfo` 定容数组仅前 gpuNumber 槽有效（垃圾槽位=天文数字）、
     `gpuMemoryUsage` 单位即字节；温度 v1 结构体 version=`1<<24|12`。
  3. libhtsml 无 shutdown 入口——`nvmlShutdown` 软实现（清标志位，库保持加载）。
  4. brand 平台原始值与 NVML 枚举不可通约——恒 NVML_BRAND_UNKNOWN。
  5. 真机 pip 调用勿用 `$VENV/bin/pip xxx`（venv 内 pip 可执行文件存在时正常；
     但脚本里变量展开成裸路径后接子命令易错——统一 `$PY -m pip` 口径）。

## SDK 兼容

SDK 升级 → 同步 vendor pyhtsml 版本 + 复核错误码映射表 + 复跑验证门禁
（`mars/tests/run_all.sh` 主套件 + `--load`；逐进程显存单位需复校准）。

## 性能优化波次（2026-12-26 轮 #7 首仓闭环）

- **mars/PERF.md 台账在位**：契约调用时延面（import 4.9 ms / init 9.0 ms 一次性；
  GetUtilizationRates 0.40 ms 最重单调用；其余 ≤0.023 ms）——只读面亚毫秒非瓶颈，
  冷路径一次性成本主导、轮询面注意采样间隔。
- 复现：`mars/benchmarks/mars_perf.py`。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
