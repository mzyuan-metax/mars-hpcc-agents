# vLLM-metax 适配面地图（实测基线：official v0.33.0 / v0.35.0）

数据来源：`work/analysis/diff_report.json`（2026-12-15 实测，official tag v0.33.0/v0.35.0 vs
vLLM-metax origin/v0.33.0-dev / origin/master(f1ff4b68)）。

## 总体量级

| 指标 | v0.33.0 对 | v0.35.0 对 |
|---|---|---|
| 共有但不同（MACA delta 核心） | 137 | 138 |
| metax 独有（新增适配） | 127 | 116 |
| upstream 独有（被移除/未覆盖） | 788 | 844 |
| 根级不同（构建/CI/csrc/文档） | 262 | 264 |

共有差异文件的分布（两版本几乎一致，说明 MACA delta 稳定）：
`models` 66/69、`model_executor` 29/28、`v1` 24/24、`distributed` 7/6、`<root>` 5/5、
`device_allocator` 3/3、`utils` 2/2、`third_party` 1/1。

0.33 → 0.35 之间共有差异集变化很小（132 个交集；仅 0.33 有 5 个、仅 0.35 有 6 个）。
0.35 新增的差异文件全部是上游新功能带来的 MACA 重适配点：
`models/deepseek_v4/common/grouped_wo_a.py`、`spec_decode.py`、`models/minimax_m3/common/dspark.py`、
`dspark_context_kv.py`、`models/qwen4_exp/common/qsa.py`、`qsa_indexer.py`。
→ **升级新版本时，差异面增量很小；大头是把新上游实现与既有 MACA 差异重新合流。**

## metax 独有文件分类（pkg 级，116–127 个）

| 类别 | 代表文件 | 说明 |
|---|---|---|
| 平台 | `platform.py` | 取代官方 `vllm/platforms/*`；MACA 设备探测、MacaPlatform/MxsmlMacaPlatform |
| 注册/算子 | `registry/`、`_custom_ops.py`、`_dummy_ops.py` | CustomOp、量化配置、算子注册 |
| 补丁层 | `patch/`（bugfix/、enhancement/、AUDIT.md、README.md） | 运行时猴子补丁，移除优先审查 |
| MoE 配置 | `model_executor/layers/fused_moe/configs/'E=...,device_name=MXC500,...json'` 等 | MACA 设备（MXC500/550/588/600、MXN300、Device_4000）调优配置，替代 NVIDIA 配置 |
| MoE 专家 | `experts/batched_w4a8_deep_gemm_moe.py`、`masked_int8_moe.py`、`int8_source_pack.py`、`source_packed_dispatch.py`、`deepep_chunking.py`、`deepep_fixed_geometry.py`、`router/fp32_router_gemv.py`、`experts/minimax_m3_nvfp4.py` | MACA MoE 专家实现 |
| 在线旋转 | `model_executor/kernels/online_rotate/`、`layers/online_rotation.py` | GLM5Next 等需要 |
| 量化 | `layers/quantization/_cutlass_ops.py`、`_python_api_ops.py`（0.35 新增） | MACA 量化算子绑定 |
| 模型 | `models/deepseek_v4/`、`deepseek_v41/`、`qwen4_exp/`、`minimax_m3/`、`glm5next/`、`step3p5*.py`、`cosyvoice2.py`、`deepseek_mtp.py`、`glm4_1v.py`、`qwen3_dflash.py`、`qwen3_dspark.py` 等 + 各 `SPEC.md` + 各模型 `metax/` 子目录 | 本地自有模型（SPEC.md = 模型移植规格文档） |
| 模型补充 | `models/clip.py`、`pixtral.py`、`qwen2*.py`、`qwen3*.py`、`siglip.py`、`vision.py`、`interfaces_base.py`、`module_mapping.py` | 保留/补充的上游模型 |
| 分布式 | `distributed/pd_proxy.py`、（0.33 还有 `kv_transfer/step5_mooncake/`、`step5_nixl/`、`contract.py` 等，0.35 已收敛回上游） | PD 分离代理、KV 连接器 |
| 注意力 | `v1/attention/backends/cp_utils.py`、`v1/attention/registry.py`、`v1/attention/ops/bf16_mqa_logits.py`、`v1/attention/backends/mla/README.md` | MACA 注意力后端/注册 |
| 工具 | `utils/mccl.py`（MCCL 封装）、`utils/msprobe_debug.py`、`utils/fused_moe.py`、`utils/math_util.py` | MCCL=沐曦集合通信库 |
| 第三方 | `third_party/pymxsml.py`（MXSMLEX/NVML 兼容绑定）、`third_party/fa_interface.py` | sml=设备管理库；fa=flash attention 接口 |

## upstream 独有文件分类（被移除/未覆盖，788–844 个）

| 类别 | 数量级 | 代表 |
|---|---|---|
| fused_moe NVIDIA 调优配置 | ~458 | `model_executor/layers/fused_moe/` 下大量 config json |
| v1 attention CUDA 后端/ops | ~91 | `v1/attention/backends/`、`v1/attention/ops/` |
| 量化 | ~24 | `model_executor/layers/quantization/` 部分 |
| 异构加速器 ops | 3 | `_aiter_ops.py`(ROCm)、`_cpu_ops.py`、`_xpu_ops.py`(Intel) |
| NVIDIA 通信器 | ~15 | `distributed/device_communicators/`：pynccl、symm_mem、flashinfer_*、custom_all_reduce、nvlink_fabric、mnnvl_compat 等 |
| 其他 | ~150 | benchmarks/、compilation/、config/、cute_utils/、部分 utils/distributed |

→ **裁剪原则：与 NVIDIA/CPU/XPU/ROCm 硬件强绑定的后端与调优配置移除；平台无关逻辑保留。**

## 根级适配（仓库顶层）

| 面 | 文件 | 要点 |
|---|---|---|
| 构建 | `setup.py`、`CMakeLists.txt`、`cmake/utils.cmake` | MACA_HOME/cmake_maca/-DUSE_MACA=1/版本后缀；MACA 编译选项 |
| 依赖 | `requirements/maca.txt`、`maca_private.txt`、`common.txt` | vendor 依赖独立成文件；`torch==2.13.0+metax3.10.1.3` |
| 环境 | `env.sh` | MACA_PATH=/opt/maca、cu-bridge、CUCC_CMAKE_ENTRY=2、mxgpu_llvm |
| 镜像 | `docker/vllm_metax.Dockerfile`、`docker/build_image.sh` | MACA 基础镜像 |
| csrc | `csrc/quickreduce/`、`csrc/libtorch_stable/`、`csrc/quantization/w8a8/fp8/metax/`、`csrc/attention/*`、`csrc/cuda_compat.h` 等 | MACA 原生算子；cuda_compat.h 屏蔽 CUDA 差异 |
| CI/工具 | `.github/workflows/vllm_metax_tests.yaml`、`daily_tests.yaml`、`.modelpath`、`AGENTS.md`、`.agents/` | 自有 CI 与 agent 工具链 |
| 文档 | `docs/`（裁剪 + MACA 章节）、`README.md` | 发布说明与部署文档 |

## 版本后缀口径（vendor 包）

- MACA 版 torch：`torch==2.13.0+metax3.10.1.3`（`+metax{SDK版本}`）
- mcoplib：`mcoplib==0.4.16+gefeffa6.maca3.10.1.11.torch2.13`（`+maca{SDK版本}`）
- lmcache：`lmcache==0.5.4+maca3.10.1.0`
- deep_gemm：`deep_gemm==0.5.0+maca0.0.0.0torch2.13`
- 历史文档中还有 `maca2.33.1.13`（SDK 2.x 时代）等口径。

## 关键运行时事实

- vllm_metax 通过 `pyproject.toml` 的 `[project.entry-points."vllm.platform_plugins"]` 注册；
  官方 `vllm` 包必须存在且版本与 metax 发布对齐（metax 用 "sync code with vX.Y.Z" 提交跟踪 API 变化）。
- `vllm_metax/patch/` 在运行时重定向 vllm 内部实现（sys.modules 重定向/注册表变更/别名），
  因此「共有但不同」的文件是插件覆盖点的实现副本，升级时必须按 upstream-first 重新合流。
- 内核 provider：`USE_PRECOMPILED_KERNEL=1`（mcoplib 预编译库）/ `=0`（本地 csrc 编译）。