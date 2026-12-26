---
name: mars-hpcc-sglang
description: 维护 sglang-mars 仓库（sgl-project/sglang → Mars HTHPCC，版本线 0.5.14/0.5.21/0.5.23/1.0.0）：边界感知命名转换（mcoplib→hcoplib 等）、厂商专有 import try/except 守护、sgl-kernel 纯 Python API 层架构（编译算子来自 hcoplib._C）、离线 wheelhouse 安装、/generate 与 /v1/chat/completions 真卡验证。触发词：sglang-mars 维护、sglang Mars 移植、is_hpcc 平台检测、sgl_kernel 算子、sglang 离线安装。
---

# mars-hpcc-sglang —— sglang-mars 仓库维护

> 维护 `mzyuan-metax/sglang-mars`（sgl-project/sglang 0.5.14，release/v0.5.14 分支 →
> Mars HTHPCC）。构建基线：SDK 3.10.2.6 + torch 2.13 + Python 3.12。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/sglang-mars（分支 0.5.14 + main） |
| 发布 | tags：v0.5.14 / v0.5.21 / v0.5.23 / v1.0.0（12-20 核实；v0.5.14 当时仅 tag 无 Release 对象——后续版本按规范补齐） |
| wheel 版本 | `<上游版本>+mars<SDK版本>.torch<torch版本>`（后缀由 python/tools/get_version_tag.py 从 torch 构建后缀派生） |

## 依赖关系

**上游/运行依赖**：Mars 版 torch + triton（SDK 构建）；**hcoplib**（编译算子底座，
`hcoplib._C` 注册 `torch.ops.sgl_kernel.*` 命名空间）；可选 hctlassEx、flash_attn、
flashinfer、flash_linear_attention、deep_gemm（全部 try/except 守护，缺失时核心服务可用）。
**离线依赖轮**（本地下载 cp312/manylinux 后 rsync 入机）：numpy==1.26.4、transformers==5.12.0、
xgrammar==0.1.32、torchao==0.9.0、compressed-tensors==0.15.0.1（+loguru）、pandas==2.2.3、
IPython 闭包、dill、setuptools-scm<9 等 + torch 运行依赖。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-hcoplib` | 算子底座（sgl_kernel 命名空间的实际提供者） |
| `mars-hpcc-offline-build` | 离线真卡机安装 runbook |
| `mars-hpcc-convert` | 命名转换规则参照 |
| `mars-hpcc-github` | 发布规范（本仓需补 Release 对象） |

## 移植经验

1. **范围**：0.5.14 厂商适配版（75 个携带厂商标识的文件）转换为 hpcc 栈 + 离线安装加固。
2. **命名转换（边界感知）**：mcoplib→hcoplib、mctlassEx→hctlassEx（env 变量族同理）；
   平台检测 → `is_hpcc()`（`"mars" in torch.__version__`）；厂商设备门 → `Mars*` 族
   （不用模型特定名）；SDK 路径 → /opt/hpcc（cu-bridge、cuda home）。
3. **厂商专有 import 守护**：hctlassEx（EP-MoE int8 grouped GEMM、w8a8 scaled_mm、
   MLA ScaledGEMM）、hcoplib（custom_ops fused rmsnorm-quant、triton_fused_moe、
   op/sgl_kernel/sgl_grouped_gemm_cuda）、deep_gemm（runtime-JIT 库）——全部 try/except，
   缺失时核心服务照常 import/运行，融合路径休眠（env 开关默认关）。
4. **厂商 kernel 特性 flag 默认关**（其门控的自定义 kernel 路径不在本构建内）。
5. **清理**：厂商 ops 工具目录、.github/、sgl-kernel-custom/（专有 kernel，不构建）、
   厂商内部 demo/tutorial/测试脚本、依赖专有 hctlassEx API 的示例——全部移除。
6. **JIT kernel 宏**：concat_mla.cuh 的旧厂商编译器守卫收敛为 `__HPCC__`（实证 htcc 定义 `__HPCC__`）。
7. **架构要点：sgl-kernel 是纯 Python API 层**——本栈编译算子来自 hcoplib
   （真机实证 fused_add_rmsnorm/gelu_and_mul/silu_and_mul/concat_mla_k/
   rms_norm_dynamic_per_token_quant_custom 等在位）；sgl-kernel/ 目录按**纯 Python wheel**
   打包（setuptools 后端；不用上游 scikit-build-core CMake 流程）。

## 编译与安装（离线真卡机）

```bash
# 1. 依赖轮本地下载（cp312/manylinux）→ rsync 入机
# 2. venv：/opt/conda/bin/python3.12 -m venv <venv>
# 3. 栈 wheel 离线安装：
pip install --no-index --find-links <wheelhouse> \
    torch triton hcoplib hctlassEx flash_attn flashinfer <deps...>
# 4. 源码包（--no-build-isolation）；wheel 版本后缀经 get_version_tag.py 派生
```

## 测试与验证

- 真卡生成验证：`/generate` 与 `/v1/chat/completions` 输出连贯、确定性、稳定。
- triton 广度套件：16/16，maxdiff=0。
- hcoplib._C 算子在位核验（import 后查 torch.ops.sgl_kernel.* 命名空间）。
- **一键 runner（2026-12-25 入库）**：`bash mars/tests/run_all.sh`（flock + env 探针
  sglang/torch/hcoplib 命名空间 + CLI 入口 `sglang.launch_server --help`；serve 冒烟
  SG_LANG_MODEL 门控）；真机终验 **ALL PASS**。四态：service-api 3/3=100% +
  api（hcoplib 命名空间 5/5）；README 中英双版。cli 步用真实 CLI 入口（内部模块
  import 脆，bring-up 坑入档）。

## 更新说明与缺口

- 版本线（12-20 核实远端 tags）：**v0.5.14 / v0.5.21 / v0.5.23 / v1.0.0**——新版本按同管线推进
  （0.5.21/0.5.23 勘察树曾在工作区，现已成正式 tag）。
- 历史遗留：v0.5.14 当时仅 tag 无 Release 对象——后续版本按 mars-hpcc-github 规范补齐 Release+wheel 附件。

## SDK 兼容

换 SDK：hcoplib/torch/triton 栈 wheel 需同 SDK 重配；is_hpcc() 检测口径不变；
重跑生成验证 + triton 广度套件作门禁。

## 性能优化波次（2026-12-26 轮 #17 serve 面首闭环）

- **mars/PERF.md 在位**（分支 1.0.1）：serve 基线——health 就绪 **98 s**（冷启动 JIT
  编译主导）；/generate n=10 median **182.5 ms** / p90 187.8 / min 181.7；chars 3150。
- **bring-up env 四件入档**（serve 面阻塞链全闭环）：ninja 在 PATH（triton JIT shell
  out）；`CUDA_HOME` = 虚拟 CUDA 工具包（nvcc shim → cucc）；`CPATH` = cu-bridge
  CUDA_DIR/include（`__macro_htcc.h` 等 htcc 宏头）；GPU pin 空闲卡。
- **triton 换装口径入档**：sglang-venv 内"上游 triton + 就地 mars 补丁"构建为
  `load_binary(None)` 根因 → 换装规范 triton-mars wheel（docker wheelhouse 在位）。
- pynvml 契约面（8 函数/7 常量/结构体/子类）wheel 线安装口径在案。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
