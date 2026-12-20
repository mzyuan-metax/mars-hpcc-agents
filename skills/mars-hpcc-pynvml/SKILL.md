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

## 依赖关系

**底座**：**libhtsml**（Mars 管理库，驱动包提供 `/opt/htdriver/lib/libhtsml.so`）+
**pyhtsml 2.3.4**（SDK `htsml-devel` 包内 Python 绑定，vendor 于本仓库
`python/pynvml_mars/_vendor/pyhtsml/`：__init__.py/htsml.py/htsml_extension.py/htsml_mcm.py）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-github` / `mars-hpcc-convert` | 命名转换/发布规范参照 |
| `mars-hpcc-dev-overview` | htsml 工具链背景 |

## 移植经验

1. **清洁室适配**：`pynvml.py` 为按上游 API 契约重写的模块（函数签名/返回结构/错误码表/
   常量值对齐 nvidia-ml-py 13.620.70），非源码派生——规避许可与厂商标识双重问题。
2. **vendor 规则**：pyhtsml = SDK htsml-devel 包内原样拷贝；**SDK 升级时同步版本并复跑验证门禁**。
3. **错误映射**：HTSML 错误码 → NVML 错误码表在 `backend.py::_HTSML_TO_NVML`
   （NO_DEVICE→GPU_NOT_FOUND、OPERATION_NOT_SUPPORT→NOT_SUPPORTED、
   LOAD_DLL_FAILURE→LIBRARY_NOT_FOUND 等）。

## 编译

纯 Python（无编译链）；运行需 libhtsml.so（驱动包）在 LD_LIBRARY_PATH。

## 测试与验证

- 真机验证结果与已知限制见工作树 AGENTS.md（§4+）。

## SDK 兼容

SDK 升级 → 同步 vendor pyhtsml 版本 + 复核错误码映射表 + 复跑验证门禁。