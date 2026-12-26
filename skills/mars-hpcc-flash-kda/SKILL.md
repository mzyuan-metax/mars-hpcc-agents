---
name: mars-hpcc-flash-kda
description: 维护 flash-kda-mars 仓库（MoonshotAI FlashKDA 0.0.1 → Mars HTHPCC，纯 Python+Triton）：SM90 CUDA 内核轨死路定论、fla fused_recurrent_kda 内核路线（chunk_kda 编译失败实证）、上游 API 契约与 torch_ref 判据、厂商 wheel 噪声级一致验证。触发词：flash-kda-mars 维护、FlashKDA Mars、KDA 算子、fused_recurrent_kda。
---

# mars-hpcc-flash-kda —— flash-kda-mars 仓库维护

> 维护 `mzyuan-metax/flash-kda-mars`（tag v0.0.1）——MoonshotAI/FlashKDA 0.0.1
> （基线 b8a96a6）在 Mars HTHPCC 的移植树。**纯 Python + Triton 包，无 CUDA C++/native
> extension**，wheel 为 `py3-none-any`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-kda-mars（tag v0.0.1，12-19 已发布；12-24 功能测试闭环增量提交已推 main，Gitee 镜像同步） |
| 上游 | MoonshotAI/FlashKDA@b8a96a6（v0.0.1，与厂商版本线一致） |
| wheel | `flash_kda-0.0.1+mars<SDK版本>torch<torch版本>-py3-none-any.whl`（12 文件） |
| 工作树 | dsh-space `flash-kda-mars-work/flash-kda-mars/`（wheel 在 flash-kda-wheels/） |

## 依赖关系

**运行依赖**：Mars 版 torch（现环境 2.13.1+torch2.13.1-hpcc3.10.2.6；12-18 首验时为
2.13.0+mars，环境曾更新——requirements.txt 按实测锁定）、hcTriton（3.6.0+mars）、
Python 3.12。**内核来源**：flash-linear-attention 0.5.0 的 `fused_recurrent_kda`
Triton kernel（MIT，vendored 于 `flash_kda/_vendor/`：op/softplus 最小依赖 +
compat.py 内联 shim）。**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-linear-attention` | vendored 内核来源（fla 0.5.0） |
| `mars-hpcc-offline-build` | 离线真卡机 runbook |

## 移植经验（路线决策——三步定论）

1. **上游 SM90 源码经 cu-bridge = 死路（实证）**：上游 csrc 为 SM90-only CUTLASS/cute
   （TMA+GMMA+warp 特化，仅 90a/100a/103a/120a）；htcc 设备端 asm 仅 `r` 约束
   （f/d/h/l 全 invalid），mma.sync/wgmma/ldmatrix 报 invalid instruction，
   cp.async.bulk.tensor/mbarrier 报 unexpected token；SDK cute 的 SM 硬件路径全是
   CUTE_RUNTIME_ASSERT 桩（强制 CUTE_ARCH_* 宏无效）。Mars GPU 无 TMA 引擎、无 WGMMA。
2. **fla chunk_kda Triton 路径也不可行**：核心 kernel 在全部 12 个 autotune 配置下
   触发 `custom op 'hpcc.shfl.sync' is unknown`（MLIR→LLIR 翻译层未注册；触发面=
   bf16/fp32 tile 乘积 feeding tl.trans/tl.dot 的布局转换，与 dtype/配置/加载方式无关）；
   hcTriton 无源码级稳定绕法（fp32 提升/积后置 trans/去掩码/arange 加载/配置裁剪均试过）。
3. **选定：fla `fused_recurrent_kda`**（token 级递归单 kernel，fp32 状态）——结构更简单，
   Mars GPU 直接编译通过，与厂商原生 wheel 输出 **bf16 噪声级一致**；数学语义与上游
   chunked 实现完全等价（同一 KDA delta-rule 前向）。
4. **契约与判据**：采用上游 **API 契约**（fwd/get_workspace_size 语义与参数面）与
   **测试判据**（tests/torch_ref.py 算法参考）。

## 编译

无需 GPU、无需 cu-bridge，任何有 setuptools 的机器可构建（纯 Python+Triton）。

## 测试与验证（12-24 功能测试闭环后口径）

- 验证环境：Mars GPU（htcore1000，64-lane warp）真卡，SDK 3.10.2.6，
  torch 2.13.1+torch2.13.1-hpcc3.10.2.6，hcTriton 3.6.0+mars，Python 3.12。
- **一键入口**：`mars/tests/run_functional_tests.sh`（自动 export HPCC_PATH/
  LD_LIBRARY_PATH/HTCC_TOOLCHAIN_PROGRAM_TIMEOUT；探测 venv-kda-ours 与厂商
  oracle .so；共享机经 flock 排队）。内容 = `test_api_contract.py`（API 面 3 +
  校验正例 3 + 校验负例 13 + GPU 冒烟 4，共 23 项）+ `test_fwd_mars.py`
  （数值 5 组：torch_ref + 厂商 oracle 双参照）。
- **覆盖率结论**：算子 1/1（100%，`mars/reports/ops-coverage.md`）；
  函数 API 2/2（100%，`mars/reports/api-coverage.md`）。判据：vs torch_ref
  err_ratio ≤ 1e-2（实测 ≤ 4.2e-3）；vs 厂商 oracle max_abs ≤ 5e-2 且
  err_ratio ≤ 1e-2（实测 max_abs ≤ 4.9e-4，bf16 噪声级）。数值跨日确定性复现
  （12-18 与 12-24 逐项一致）。
- 判据：上游 torch_ref.py 算法参考 + 厂商 wheel 输出对照（bf16 噪声级一致）。

## 已知坑（本仓实证）

- **mars torch `USE_HPCC = bool(os.getenv("HPCC_PATH"))` 门控**：测试脚本必须
  自动 export HPCC_PATH（真机 /opt/hpcc），否则走不到 hpcc 设备路径
  （已固化进 run_functional_tests.sh）。
- **validate_inputs rank 检查顺序坑（12-24 负例测试发现，已修复）**：shape 解包
  先于 dim 检查 → 5D 输入报 "too many values to unpack" 而非契约 ValueError
  消息。修复=dim 检查前置。教训：输入校验负例测试要覆盖 rank 异常并断言
  **错误消息内容**（仅断言"抛了异常"会漏掉这类消息错位）。
- **non-contiguous 测试构造坑**：size-1 维度上的 transpose 结果仍是 contiguous
  （torch 对 size-1 维度 stride 不敏感）；构造非连续张量须用 permute 交换
  非平凡维度或中间维切片（如 `randn(1,4,128,2).permute(0,1,3,2)`）。
- **厂商原生 oracle 的 fp32 state 路径在本 SDK 上有缺陷**（fp32 final_state →
  ATU trap；非零 fp32 initial_state → NaN；bf16 state 正常）——oracle 对比用
  bf16 state 或无 state。
- **git 暂存坑（提交操作通用）**：`git mv` 后对工作树文件的后续修改（sed 等）
  不在索引中，会被下一次 `git commit` 以旧内容提交（重命名先走、内容修改漏网）。
  提交前逐组 `git add` 并 `git show --stat` 核对。
- torch.compile 不可用（mars torch inductor 缺口）：本树未使用，无影响。

## 更新说明与已知限制

- v0.0.1（12-19 发布）；仅前向语义（fwd + get_workspace_size，与上游一致）。
- 12-24 增量（main）：功能测试闭环——mars/ 目录规范全套（PROMPT.md/
  requirements.txt/scripts/install_deps.sh/reports/tests/README.orig.md）、
  validate_inputs 稳健性修复（wheel 重建重装机上 venv）、全树 GPU 型号规范化
  （X201 → Mars GPU）、README 十节化 + 功能节覆盖率结论。
- 若后续立项 htcore 原生重写：wmma 16x16x16 atom 与 KDA mma_m16n16 数学结构对齐
  （探测产物在 flash-kda-mars-work/probes/）；上游 tests/torch_ref.py + test_fwd.py
  判据可复用。

## SDK 兼容

纯 Python+Triton 层随 hcTriton 版本走；换 SDK 重验 hcTriton 编译（fused_recurrent
路径）+ torch_ref 对拍（一键入口 `mars/tests/run_functional_tests.sh`）。

## 性能优化波次（2026-12-26 轮 #27 闭环）

- **mars/PERF.md 在位**：FlashKDA fwd 基线（B1H8K128 bf16）——**µs/token 恒定
  22.2–22.8 = 时延对 T 严格线性**（序贯 delta-rule 递推 latency-bound 实证）；
  chunk 并行扫描路线阻塞在案 → 交付核 = fused_recurrent 序贯路线基线；跨核类别差
  口径入档防误读。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
