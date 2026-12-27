---
name: mars-hpcc-deepinfer
description: 维护 deepinfer-mars 仓库（DeepSeek DeepInfer TileLang kernel 集 + DeepSelect TopK 算子 → Mars HTHPCC，Phase 1 kernel 提取）：定向 kernel 移植（非全框架转换）、target="cuda"→"hpcc" 重定向（14 文件 21 处）、编译期参数契约（dtype 字符串/ratios tuple/num_heads=1/V41_FORMAT 四元组）、PDL launcher 修复在 tilelang-mars 仓维护（归属标注）、htcore private memory 4KB/线程硬限 fragment 反比缩放、DeepSelect TopK v2 hybrid bitonic+iterative 全形状 ≥ torch.topk（1.04–1.27x）；53/53 jit entry 真机编译、纯 Python wheel 打包（py3-none-any）。触发词：deepinfer-mars 维护、DeepInfer Mars、DeepSelect TopK Mars、TileLang kernel 集移植、DeepInfer kernel 提取。
---

# mars-hpcc-deepinfer —— deepinfer-mars 仓库维护

> 维护 `mzyuan-metax/deepinfer-mars`——DeepSeek DeepInfer（deepseek-ai/DeepInfer，
> Apache-2.0）的 **TileLang kernel 集合 + DeepSelect TopK 算子** → Mars HTHPCC。
> **Phase 1 = kernel 提取/移植**：上游 engine/scheduler/worker 运行时**不移植**，
> kernel 集独立编译验证、可被上层框架调用。编译链经
> [tilelang-mars](https://github.com/mzyuan-metax/tilelang-mars) hpcc 后端
> （TileLang DSL → TVM TIR → htcc）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/deepinfer-mars |
| 上游基线 | deepseek-ai/DeepInfer `main` @ `cdd32f0`（上游无版本 tag → 基线 commit 承载） |
| mars 版本标识 | `deepinfer-cdd32f0-hpcc3.10.2.6`（基线 commit 占位；首次打包发布时如上游出现版本 tag 则切换）——仓内唯一载体（AGENTS.md §1） |
| 分支 | `main` = 上游 main 基线移植 + 适配优化增量提交（Conventional） |
| wheel | 纯 Python `deepinfer_mars-<ver>-py3-none-any.whl`（setuptools，无 C 扩展）；初始版本 `0.1.0`，正式发布切 mars 版本标识（wheel 本地段 PEP 440 保留 `+`） |
| 运行时包 | `tilelang_ops`（+ `.cuda` 34 模块）、`tile_kernels`（上游内部包 shim 替身）、`deep_select_mars`；`mars/` 树入仓/sdist **不入运行时 wheel** |
| 顶层包名注记 | `tile_kernels` / `tilelang_ops` 对齐上游导入结构；Mars 生态内已知无冲突，与同名包共存需命名空间隔离 |
| 发布状态 | 截至 2026-12-27 盘点：**无 tag/Release**（Phase 1 kernel 提取，wheel 打包完成待发） |
| 工作树 | dsh-space `deepinfer-mars/`（仓库树）+ `deepinfer-mars-work/`（探针/批量编译脚本） |

## 依赖关系

**运行依赖**（全部由 Mars 环境提供，**不声明为 install_requires**——mars 生态构建不在
PyPI；精确版本见 `mars/requirements.txt`）：

- [tilelang-mars](https://github.com/mzyuan-metax/tilelang-mars)：hpcc 后端；**必须 ≥
  PDL launcher 修复版本**（`fix: use native launch for PDL kernels on HPCC backend`——
  该修复在 tilelang-mars 仓维护，**此部分在 tilelang-mars 仓中维护**，本仓依赖其版本）
- torch（Mars 构建版）、apache-tvm-ffi
- `libmpi.so.40`（tilelang import 依赖，`$HPCC_PATH/ompi/lib`）

## 移植经验

1. **定向 kernel 移植定位**：非全框架转换仓——上游 `tilelang_ops/cuda/*.py` + 平台
   shim 定向提取；上游差异清单在 `mars/docs/PORT-DIFF.md`。
2. **`target="cuda"` 重定向 `hpcc`**：显式 `@tilelang.jit(target="cuda")` 在 Mars 解析到
   CUDA sm_80 target（tilelang-mars 未注册 cuda copy 实现 → `tl.copy` 报错；PDL kernel
   报 `PDL is not supported`）。移植时统一重定向 `target="hpcc"`（14 文件 21 处；
   hpcc.Copy/hpcc.Fill 实现在 tilelang-mars `src/hpcc/op/`）。
3. **编译期参数契约（harness/集成必读）**：上游 jit entry 编译期参数有严格契约——
   `kv_index_cat_tl` dtype 为**字符串**（"int32"）；`prepare_cp_mirror_tl` /
   `prepare_v4_decode_metadata_tl` 的 ratios 为 **tuple**（list 不可哈希）；
   `confidence_head_fused_tl` 断言 `has_markov_emb == (markov_rank > 0)`；
   `fused_norm_rope_cast_store_kvcache_tl` 要求 num_heads=1（MLA 单 KV 头）且
   `cast_fmt == cache_layout.quantized_dtype`、V41_FORMAT 约束
   (head_dim, num_per_channels, round_sf, sf_format) == (512, 32, True, "ue8m0")；
   `gather_tl` index_dtype 须整型。真实参数取自上游 dispatch 层调用点
   （`tilelang_ops/<kernel>.py`）。
4. **htcore private memory 4KB/线程硬限**：大 fragment（如 topk 的 [blk_m, N] ×2）
   超限 launch 报 `hcErrorMemoryValueTooLarge`。规避——fragment 按 N 反比缩放
   （`blk_m = max(1, min(64, 8192//N))`）。
5. **共享机 GPU 纪律**：目标卡有外部负载时队列创建可挂起（htkwCreateQueue 模式）——
   `ht-smi` 选空闲卡 + flock 排队；严禁抢卡；结束按 PID 释放（禁 pkill -f）。
6. **上游整体研判（调研结论，2026-12-26）**：DeepInfer 本体为框架级替代品且加速器
   硬门控（仅 SM100 / Ascend 950，CUDA ≥ 13.2）——**不可整体移植到 Mars**；其关键
   技术（FlashMLA/DSpark/SWA clip_prefix 等）正被 vLLM 上游 main 线收编
   （vllm v0.35.0 `models/deepseek_v41/nvidia/` 已集成）——对跟进 vLLM 主线的部署
   可"免费"获得。本仓价值 = kernel 提取复用 + 技术参考反哺。
7. **GPU-free 验证口径**：wheel 构建/安装/包结构检查与 import 冒烟（jit 装饰惰性）
   不需 GPU；kernel 运行验证才需空闲卡。

## 编译（运行形态）

无传统构建步骤——纯 Python kernel 集合（TileLang DSL，运行期 JIT → htcc）。
环境变量（**HPCC_PATH 必须先于 torch import**——mars torch 以
`USE_HPCC = bool(os.getenv("HPCC_PATH"))` 门控）：

```bash
export HPCC_PATH=/opt/hpcc
export PATH=$HPCC_PATH/htgpu_llvm/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$LD_LIBRARY_PATH
export PYTHONPATH=<tilelang-mars 源码或 site-packages>
```

kernel 首次调用触发 JIT（TIR → hpcc codegen → htcc）；编译缓存 `TILELANG_CACHE_DIR`。
依赖安装：`mars/scripts/install_deps.sh`（离线感知）。

打包（pure-Python wheel）：

```bash
python3 -m pip wheel . --no-deps -w dist/
```

## 测试与验证

- **kernel 编译**：34 模块 / **53/53 jit entry 真机编译通过**（import 34/34；
  修复链：target 重定向 +17、参数契约 +5、tilelang-mars PDL launcher 修复 +6、
  gather 传参 +1；从初始 24/53）。
- **DeepSelect TopK 正确性**：**8/8 用例 values+indices 与 torch.topk 完全一致**
  （MoE-gate / M128_N1024 / indexer-shape(1,2048,k512) / k=N / k=1 / M7_N33 /
  bf16 回退）。
- **性能**（median-50，vs torch.topk，v2 hybrid bitonic+iterative）：MoE-gate
  (320,128,k6) **1.20x**；mid (64,512,k32) **1.04x**；DSA-indexer (1,2048,k512)
  **1.05x**；large-N (256,4096,k64) **1.27x**——全形状 ≥ torch.topk（v1 仅
  iterative 最差 0.05x → bitonic 后 1.05x）；分形状结论见 `mars/PERF.md`。
- **复现入口**：`bash mars/tests/run_all.sh`（test_01 导入 / test_02 编译 /
  test_03 DeepSelect）。
- 四态清单：`mars/reports/ops-coverage.md`（kernel）+ `mars/reports/api-coverage.md`
  （DeepSelect TopK API）。

## 更新说明

- **版本线**：初始 `0.1.0`（pyproject）；正式发布切 mars 版本标识（§3 规范）。
- **TopK 路线**：v1 iterative-argmax → v2 hybrid（k/N≥1/32 → bitonic，否则
  iterative）；tie 语义——bitonic 路径保留全部重复副本（索引多重集与 torch.topk
  一致，ties 内次序不保证）；iterative 路径重复最大值收敛为一项（distinct-value）。
- **v1 验证子集**（deep_select_mars TileLang 路径）：2-D contiguous CUDA float32、
  1≤k≤N、无窗口/hint/output_idx——其余输入 torch.topk 回退（语义保留）。
- **后续方向**（待做）：chunked bitonic top-k（大 N 免全行排序）/ single-pass
  argmax / per-shape 调优——冲 DeepSelect 级全面 2–20x。
- 上游 `asc/`（NPU）变体与 CUDA C++（kerutils sm80/90/100）路径未移植。

## SDK 兼容

- 真机校准环境：HTHPCC SDK 3.10.2.6（htcore 目标，triple `htc-mars-hpcchca`）。
- **FP8/FP4 无硬件加速**：Mars GPU 无 FP8/FP4 执行单元（平台硬件事实）；相关
  kernel 路径为软件反量化/门控语义（上游格式通用处）。
- private memory 4KB/线程硬限（见移植经验 4）。

## 待验证 / 已知缺口

- [ ] DeepSelect 级全面 2–20x 差距：chunked bitonic top-k / single-pass argmax /
      per-shape 调优未落地（验证条件：大 N 形状对拍 + 性能实测）
- [ ] 上游 CUDA C++（kerutils）路径 warp-64 适配未启动（未来工作）
- [ ] 首次正式发布（tag / Release / wheel 附件）未做——上游若出现版本 tag 需切换
      mars 版本标识基线
- [ ] v1 验证子集扩展：窗口/hint/output_idx 输入路径（当前 torch.topk 回退）
