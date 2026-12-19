---
name: mars-hpcc-tileops
description: 维护 tileops-mars 仓库（TileOPs 0.1.0 spec 驱动 LLM 算子库 → Mars HTHPCC）：运行栈 TileOPs→tilelang hpcc 后端（pin tilelang==0.1.13+mars）→htcc→Mars GPU；离线 editable 安装口径（--no-deps --no-build-isolation）、binary_arith+argreduce 测试面。触发词：tileops-mars 维护、TileOPs Mars、spec 驱动算子库、roofline 基准。
---

# mars-hpcc-tileops —— tileops-mars 仓库维护

> 维护 `mzyuan-metax/tileops-mars`（tile-ai/TileOPs 0.1.0 → Mars HTHPCC）。
> TileOPs 是 spec 驱动的 LLM 算子库（YAML spec + 测试 + roofline 基准）。
> 运行栈：TileOPs → **tilelang hpcc 后端**（配对 `tilelang==0.1.13+mars3.10.2.6`，
> 即 tilelang-mars 源码构建）→ HPCC SDK 工具链（htcc）→ Mars GPU。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/tileops-mars（main + tag v0.1.0 + Release，已核实） |
| 版本 | `0.1.0+mars3.10.2.6`（pyproject.toml `[tool.setuptools_scm] fallback_version`，无 git 元数据构建时生效） |
| 配对声明 | pyproject.toml 的 `tilelang==0.1.13+mars3.10.2.6` pin 声明配对版本 |

## 依赖关系

**运行依赖**：Python ≥3.12；Mars 版 torch（如 2.13.0+mars3.10.2.6，设备以 `cuda` 类型呈现）；
**tilelang 0.1.13+mars3.10.2.6**（由 tilelang-mars 源码构建提供，不在公共索引）+ 配对的
apache-tvm-ffi（0.1.11+hpcc 或同系）；cloudpickle、ml-dtypes、numpy、psutil、tqdm、
typing-extensions、z3-solver（>=4.13,<4.15.5）、torch-c-dlpack-ext、pyyaml。
**测试依赖**：pytest（attention 类 workload 另需 einops）。
**HPCC SDK**（HPCC_PATH，默认 /opt/hpcc）：bin/hpccinfo、htgpu_llvm/bin/htcc、
lib/libhcruntime.so；**LD_LIBRARY_PATH 须含 $HPCC_PATH/ompi/lib**（tilelang 依赖 libmpi.so.40）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-tilelang` | 直接上游（tilelang hpcc 后端配对） |
| `mars-hpcc-offline-build` | 离线安装/真卡测试 runbook |

## 安装（离线）

```bash
python3.12 -m venv ~/tileops-venv
# 全部依赖 --no-index --find-links <wheel 目录> 安装（torch/tilelang/运行依赖/pytest）
pip install --no-index --find-links <wheels> "tilelang==0.1.13+mars3.10.2.6" ...
# 本仓库：editable；--no-deps（tilelang 由 mars 生态供包）+ --no-build-isolation（离线）
pip install --no-deps --no-build-isolation -e .
```

## 测试与验证

- 真卡套件：**271 passed / 1 xfailed / 1 xpassed**（仅 binary_arith + argreduce 两面——
  其余算子面未覆盖，属当前测试边界）。
- GPU 纪律：运行前 ht-smi 确认卡空闲。

## SDK 兼容

版本随 SDK（fallback_version）；换 SDK 需同步重建配对的 tilelang-mars（版本戳必须一致，
tilelang pin 是精确版本）；重跑 pytest 套件作门禁。