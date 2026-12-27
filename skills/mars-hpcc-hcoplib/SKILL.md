---
name: mars-hpcc-hcoplib
description: 维护 hcoplib 仓库（HTHPCC 平台推理算子库，vLLM/SGLang/LMDeploy 自定义算子内核）：6 个扩展模块（op/_C/_moe_C/sgl_kernel/sgl_grouped_gemm_cuda/lmdeploy，abi3+标准 ABI）、env.sh 环境口径、cmake_hpcc 构建、GPTQ Marlin 开关、下游融合算子路由先例（sglang GemmaRMSNorm→fused_add_rmsnorm）。触发词：hcoplib 维护、hcoplib 编译、sgl_kernel、_moe_C、cmake_hpcc 构建、GPTQ Marlin 算子、fused_add_rmsnorm、GemmaRMSNorm 路由。
---

# mars-hpcc-hcoplib —— hcoplib 仓库维护

> 维护 `mzyuan-metax/hcoplib`（自研库，保持自身名称、不加 -mars 后缀）——面向 HTHPCC 平台的
> 推理算子库，为 vLLM、SGLang、LMDeploy 提供高性能自定义算子内核；底层基于 hpcc 运行时与
> hcBLAS/hctlass/hccl，由 htcc 工具链与 cmake_hpcc 构建。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/hcoplib（自研库名，无 -mars 后缀） |
| 发布 | Release v0.4.17（wheel 383MB） |
| wheel | `hcoplib-0.4.17+g<commit>.hpcc<SDK版本>.torch<torch版本>-cp312-...whl` |
| 提交形态 | 注意 tag 与分支同名时 force-push 会断 release 的 tag 关联（0.4.17 教训）——推送用完整 ref |

## 依赖关系

**上游/运行依赖**：Mars 版 torch ≥2.10（hpcc 构建版，安装环境与编译环境一致）；Python 3.10~3.12；
pyyaml、pydantic≥2.10、pybind11≥2.13.1、triton≥2.0、regex（`hcoplib/__init__.py` 额外导入）。
**构建依赖**：HPCC SDK ≥3.8.2（默认 /opt/hpcc，版本见 Version.txt；最低兼容由 setup.py
`MIN_COMPATIBILITY_HPCC_VERSION` 决定）；CMake ≥3.26.1、Ninja ≥1.11.1.4、gcc/g++（C++17）；
cu-bridge（`~/cu-bridge/CUDA_DIR`，提供 CUDA 兼容头/库与 cmake_hpcc 入口）；
setuptools≥69.5.1,<80、setuptools-scm≥8、wheel≥0.45.1、packaging≥24.2。
**硬件**：编译可无卡；运行算子/单测需真实 Mars GPU。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-libraries` | hcBLAS/hctlass/hccl 底层库背景 |
| `mars-hpcc-vllm` / `mars-hpcc-sglang` | 下游消费方（hcoplib 为其提供算子） |

## 扩展模块结构

| Python 模块 | 对应框架 | 源码目录 | 产物 ABI |
|---|---|---|---|
| `hcoplib.op` | 公共算子 | `op/` | 标准 CPython ABI |
| `hcoplib._C` | vLLM | `op/vllm/` | 稳定 ABI（abi3） |
| `hcoplib._moe_C` | vLLM MoE | `op/vllm/moe/` | abi3 |
| `hcoplib.sgl_kernel` | SGLang | `op/sglang/csrc/` | 标准 CPython ABI |
| `hcoplib.sgl_grouped_gemm_cuda` | SGLang | `op/sglang/csrc/moe/` | 标准 CPython ABI |
| `hcoplib.lmdeploy` | LMDeploy | `op/lmdeploy/ops/` | 标准 CPython ABI |

## 移植经验与构建口径

1. **环境一键化**：`source env.sh`（HPCC_PATH、CUDA_PATH=$HOME/cu-bridge/CUDA_DIR、
   CUCC_PATH、PATH/LD_LIBRARY_PATH、CUCC_CMAKE_ENTRY=2、ENABLE_BUILD_GPTQ_MARLIN_OP=1）；
   本地开发用 `env_local.sh`（关 GPTQ Marlin 算子缩短编译时间）。
2. **构建系统**：setuptools + CMake 混合（cmake_hpcc 入口）；多框架算子编译为独立 .so 扩展。
3. **真机单测**：13/14 文件 PASS（103 断言）；仓库内 `unit_test/`。

## 测试与验证

- 真卡单测（unit_test/）：13/14 文件 PASS（103 断言）。
- 下游集成验证：vLLM-mars / sglang-mars 推理 e2e（hcoplib 为其算子底座）。

## SDK 兼容

- SDK 最低版本由 `MIN_COMPATIBILITY_HPCC_VERSION` 门控（现 ≥3.8.2）；换 SDK 关注：
  ① cmake_hpcc 入口行为；② cu-bridge CUDA_DIR 头/库完整性；③ 重跑 unit_test 作门禁。
- 发布注意：tag 与分支同名时 force-push 会断 release tag 关联——重写后逐个核对 release
  的 tag_name，变 untagged 用 `PATCH releases/{id}` 恢复（附件不受影响）。

## 功能测试闭环（2026-12-25，§5A）

- **一键 runner**：`bash mars/tests/run_all.sh`（flock + GPU1 + env/opgate；
  `HCOPLIB_PYTHON` 注入）；真机终验 **ALL PASS**（omni030-venv 0.4.17+d534fe3：
  import + 四族命名空间 + rms_norm in-place 7 参执行）。
- **venv 代际入档**：hcoplib 安装于 omni/sglang 系 venv（fa-venv 无）。
- **skip 不污染 RC_ALL** runner 缺陷修复入档。
- 并发重写处置：main 线重放推送；版本分支 tip 持续变动时镜像暂缓（不硬推）。

## 数值对拍/lmdeploy 定界（2026-12-26 探针）

- **rms_norm 数值对拍 PASS**：in-place 7 参形态（out, x, w, eps, None, None, False）
  vs torch 参考 rel=2.30e-4（fp16 舍入类）——「数值对拍 ⏳」实证闭环。
- **lmdeploy 模块契约面钉死**：reshape_and_cache_new 8 参签名
  （k, v, kv_cache, slot_mapping, Tensor, str, float, float）入档；执行语义待上游
  调用样例（sglang/lmdeploy 侧接线时实证）；lmdeploy_rotary_embedding /
  paged_attention_v1 在位未执行（同待接线样例）。
- CV 面：hcoplib 无独立 CV 扩展模块（op/_C/_moe_C/sgl_kernel/sgl_grouped_gemm_cuda/
  lmdeploy 六模块）——「CV ⏳」口径修正为六模块面全覆盖探针（op 族已 runner 实证）。

## 下游路由先例：sglang GemmaRMSNorm → fused_add_rmsnorm（2026-12-27，sglang PR #4 合并）

- **gemma 变体无注册（实测）**：hcoplib 无 gemma_rmsnorm / gemma_fused_add_rmsnorm——
  sglang 波次 1 以**路由侧预计算**规避新增 kernel：GemmaRMSNorm 残差-add →
  sgl_kernel `fused_add_rmsnorm` + gemma_weight=w+1 预计算 buffer（与 ROCm/vllm 融合
  路径数学同源），13–14×/调用（decode 形状 0.0796→0.0055 ms）；sglang 侧
  hpcc + bf16/contiguous 门控 + torch 链回退。交叉链接：mars-hpcc-sglang 波次 1。
- **启示（下游融合需求处置顺序）**：模型特有 norm 变体先查「既有 fused op + 权重
  预计算」能否数学等价达成；不能才新增 kernel。未来若 hcoplib 增 gemma 变体，
  sglang 路由可直接替换（接口不变）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
