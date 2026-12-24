---
name: mars-hpcc-tileops
description: 维护 tileops-mars 仓库（TileOPs 0.1.0 spec 驱动 LLM 算子库 → Mars HTHPCC）：运行栈 TileOPs→tilelang hpcc 后端（pin tilelang==0.1.13+mars）→htcc→Mars GPU；离线 editable 安装口径（--no-deps --no-build-isolation）、binary_arith+argreduce 测试面、功能测试闭环（算子 13/13 + API 42/42 + roofline 基准）。触发词：tileops-mars 维护、TileOPs Mars、spec 驱动算子库、roofline 基准。
---

# mars-hpcc-tileops —— tileops-mars 仓库维护

> 维护 `mzyuan-metax/tileops-mars`（tile-ai/TileOPs 0.1.0 → Mars HTHPCC）。
> TileOPs 是 spec 驱动的 LLM 算子库（YAML spec + 测试 + roofline 基准）。
> 运行栈：TileOPs → **tilelang hpcc 后端**（配对 `tilelang==0.1.13+mars3.10.2.6`，
> 即 tilelang-mars 源码构建）→ HPCC SDK 工具链（htcc）→ Mars GPU。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/tileops-mars（main + tag v0.1.0 + Release，已核实；Gitee 镜像同步） |
| 版本 | `0.1.0+mars3.10.2.6`（pyproject.toml `[tool.setuptools_scm] fallback_version`，无 git 元数据构建时生效） |
| 配对声明 | pyproject.toml 的 `tilelang==0.1.13+mars3.10.2.6` pin 声明配对版本 |
| 提交形态 | 基线=孤儿单提交 `Port TileOPs to Mars HTHPCC`；增量=Conventional Commits（fix/test/docs） |
| mars 目录 | `mars/` 已就位（2026-12-24）：PROMPT.md / requirements.txt / scripts/install_deps.sh / tests/run_all.sh（一键）/ reports/（ops+api 覆盖率清单）/ README.orig.md（上游备份） |

## 依赖关系

**运行依赖**：Python ≥3.12；Mars 版 torch（如 2.13.0+mars3.10.2.6，设备以 `cuda` 类型呈现）；
**tilelang 0.1.13+mars3.10.2.6**（由 tilelang-mars 源码构建提供，不在公共索引）+ 配对的
apache-tvm-ffi（0.1.11+hpcc 或同系）；cloudpickle、ml-dtypes（可选路径依赖，实测 venv 未装
不影响本仓套件）、numpy、psutil、tqdm、typing-extensions、z3-solver（>=4.13,<4.15.5）、
torch-c-dlpack-ext、pyyaml。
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

## 测试与验证（功能测试闭环，2026-12-24 复测于 HEAD f84d38b）

- **算子面**：binary_arith（11 spec 实例：add/sub/mul/div/remainder/pow/floor_divide/
  lerp 标量+张量/maximum/minimum）+ argreduce（argmax/argmin）= **13/13**，
  `tests/ops/test_binary_arith.py` + `test_argreduce.py`：**271 passed / 1 xfailed /
  1 xpassed**（273 项用例；冷 JIT 约 7min，JIT 缓存热后约 1min）。
- **函数 API 面**：公共 API **42/42** 名称可解析（顶层 26 + backend 扩展 9 + manifest 7）；
  契约测试 `test_public_api.py` + `test_check_api_compat.py` + `test_backend.py`
  **111 passed**（CPU）；执行入口（Op.__call__）经算子套件端到端验证。
  注：`registered_targets()==[]` 属设计行为——内置算子走 build-target 路径，注册表供第三方
  内核构造器。
- **编译链冒烟**：`mars/tests/test_compile_chain.py`（tilelang hpcc 后端 → htcc → Mars GPU
  最小 kernel 对拍 + hpccinfo 探测）2/2 通过。
- **roofline 基准面**：`benchmarks/ops/bench_argreduce.py` **12/12 通过**（RUN_BENCH=1 或
  直接 pytest；报告产物 profile_run.log 会话末自动生成，不入库）。
- **一键入口**：`bash mars/tests/run_all.sh`（阶段 1 冒烟 → 2 算子套件 → 3 API 契约；
  `RUN_BENCH=1` 追加基准）。GPU 纪律：ht-smi 查空闲 + 锁排队 + 用后复核无残留。
- 清单文件：`mars/reports/ops-coverage.md`（13/13，余 193 条 spec 条目=有意裁剪未验证，
  逐族含原因）+ `mars/reports/api-coverage.md`（42/42，无不支持项）。
- 其余算子面（norm/gemm/attention/quantization 等 19 族）未覆盖，属当前测试边界
  （量化算子未专项验证/未基准，如实标注）。

## 已知坑（2026-12-24 批次实证）

1. **bench 的 torch-compile 基线在 hpcc 栈炸 TritonMissing**：Mars torch 设备以 `cuda`
   类型呈现但无 Triton，而 `workloads/device.py:torch_compile_unavailable` 对 cuda 设备
   不探测（"runner image must compile" 假设）→ 基准 12 项全 FAILED。修复（commit 3217b3b）：
   hpcc 设备按常规探测，基线行带原因剔除。任何基于 inductor 基线的 bench 在 hpcc 栈都
   适用此坑。
2. **flag_gems 基线库不随环境安装**：bench 相应行带原因跳过（环境口径，非缺陷）；
   torch eager 基线可用。
3. **末轴 argreduce 基准延迟偏高（性能现状，非正确性问题）**：tileops 末轴 argmax/argmin
   延迟显著高于 torch eager 参考（(4,102400) fp16：16.60ms vs 0.063ms；(4,128256) fp32：
   64.79ms vs 0.087ms）；非末轴 3D 形态与参考相当（0.061 vs 0.067ms）。kernel 配置
   （block_m=1/tile_n=10240/threads=128）未调优——调优列 Projects plan；功能对拍不受影响。
4. **pytest-timeout 未装**：真机 venv 无 pytest-timeout，pytest 命令行勿加 `--timeout`
   （unrecognized arguments 直接退出）。
5. **Mars 版 torch `USE_HPCC = bool(os.getenv("HPCC_PATH"))` 在 import torch 时求值**：
   测试脚本必须先 export HPCC_PATH 再 import torch（run_all.sh / 测试文件头已固化）。
6. **tilelang import 依赖 libmpi.so.40**：LD_LIBRARY_PATH 缺 `$HPCC_PATH/ompi/lib` 时
   import 直接 OSError。
7. **JIT 缓存串扰**：`TILELANG_CACHE_DIR` 按构建隔离（run_all.sh 默认 /tmp/tileops-cache）。
8. 真机 venv 名 `tileops-venv`、源码树 `tileops-src`（editable 指向）；源码树非 git 检出，
   与 HEAD 一致性靠 rsync 同步 + diff 核对。

## SDK 兼容

版本随 SDK（fallback_version）；换 SDK 需同步重建配对的 tilelang-mars（版本戳必须一致，
tilelang pin 是精确版本）；重跑 pytest 套件作门禁（`bash mars/tests/run_all.sh`）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
