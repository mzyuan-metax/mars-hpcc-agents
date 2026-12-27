---
name: mars-hpcc-sglang
description: 维护 sglang-mars 仓库（sgl-project/sglang → Mars HTHPCC，版本线 0.5.14/0.5.21/0.5.23/1.0.0/1.0.1，main 跟上游 main）：0.5.x 边界感知命名转换（mcoplib→hcoplib 等）+ 1.0.x 官方源码直移 + hpcc 适配集（JIT asm/PTX 软件回退、-lruntime_cu 链接、64KB-smem attention tile、Qwen4 PLE host-table pin_memory 路由、moe_align 64-lane warp 扫描修复）、sgl-kernel 纯 Python API 层架构（编译算子来自 hcoplib._C）、离线 wheelhouse 安装、/generate 与 /v1/chat/completions 真卡验证、并发×长度性能矩阵基准、无模型支持评估的静态调研方法论（GLM5.4 案例）。触发词：sglang-mars 维护、sglang Mars 移植、is_hpcc 平台检测、sgl_kernel 算子、sglang 离线安装、sglang 1.0.1 移植、AWQ Marlin 缺口、sglang 性能矩阵、moe_align warp 扫描、Qwen4 fused_moe 崩溃、GLM5.4 调研、静态调研方法论。
---

# mars-hpcc-sglang —— sglang-mars 仓库维护

> 维护 `mzyuan-metax/sglang-mars`（sgl-project/sglang 0.5.14，release/v0.5.14 分支 →
> Mars HTHPCC）。构建基线：SDK 3.10.2.6 + torch 2.13 + Python 3.12。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/sglang-mars（版本分支 0.5.14 / 0.5.21 / 0.5.23 / 1.0.0 / 1.0.1 + main 跟上游 main） |
| 发布 | tags：v0.5.14 / v0.5.21 / v0.5.23 / v1.0.0（12-20 核实）；v1.0.1 分支已建（12-26，tag 待发布规范补齐）。main 12-26 同步至上游 main（孤儿提交，适配基线沿用 1.0.1） |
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
8. **1.0.x 路线 = 官方源码直移 + hpcc 适配集**（区别于 0.5.x 的厂商版命名转换）：
   上游 serving 栈设备无关，经 hpcc torch 的 CUDA 兼容面运行；适配集中在
   JIT-CUDA/htcc 兼容 + 低共享内存 attention + 离线依赖版本。**Qwen4-MoE
   （`qwen4_moe`/`Qwen4MoeForConditionalGeneration`）自上游 v1.0.1 起原生解析**
   （`configs/qwen4_exp.py` + `hf_transformers/common.py` 注册）——1.0.0 时代的
   `_Qwen4MoeConfig` 重映射 hack 在 1.0.1 **不再需要**（仅 1.0.0 分支携带）。
   CLI 变更：`--disable-cuda-graph` → `--disable-decode-cuda-graph
   --disable-prefill-cuda-graph`；`--disable-fast-image-processor` →
   `--image-processor-backend pil`。新硬依赖 `meteorjson>=3.13.0`（替代 orjson，
   上游 #57401 RCE）。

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

- 版本线（远端 tags 核实）：**v0.5.14 / v0.5.21 / v0.5.23 / v1.0.0**；**1.0.1 分支已建**
  （12-26，官方 v1.0.1 tag + hpcc 适配集 + bring-up JIT 修复，tag/Release 待按规范补齐）。
  **main 12-26 同步至上游 main**（孤儿提交 `Port SGLang to Mars HTHPCC`，适配基线沿用 1.0.1；
  fork=0 下 force-push，旧 main 内容存于 1.0.0 分支）。新版本按同管线推进。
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

### 波次 1（2026-12-27，Qwen3.5-4B tp=1，PR #4 已合并 1c739fc7f9）

- **基线复测**：24/24 格 ±2.7% 内可复现（12-26 基线稳定，A/B 对拍有效）。
- **H1 extend attention tile 重调**：head_dim 256 档 (64,32)→(64,16)——kernel 级
  2.7–2.9×（3.47→10.39 TFLOPS causal 调整 @L=3072；64KB smem 预算内；(64,64)/
  (128,*) OOR、(64,8) hcTriton 编译失败）；D≤128 档实测 (64,32) 已最优不动。
  e2e 全格 +18–56%（与 H2 合并构建）。
- **H2 GemmaRMSNorm → hcoplib fused_add_rmsnorm 路由**：hcoplib 无 gemma 变体
  （gemma_rmsnorm/gemma_fused_add_rmsnorm 实测未注册）；GemmaRMSNorm 的
  gemma_weight=w+1 预计算 buffer（ROCm/vllm 融合路径同源）+ 标准 fused op =
  数学等价（13–14×/调用，decode 形状 0.0796→0.0055 ms）。hpcc 门控 +
  bf16/contiguous 门控 + torch 链回退。20 探针 temp-0 对拍 16/20 逐位一致
  （4 分歧 = bf16 级口径变化的近 tie 翻转/晚段措辞，两侧均连贯）。
- **flashinfer norm 家族三后端 parity 一致**（hcoplib/flashinfer/torch 链
  3.9–5.8e-3）；decode 形状 hcoplib 直连更快（0.0055 vs flashinfer 0.0085 ms）
  → sgl_kernel wrapper 的 flashinfer-first 派发在 hpcc 非最优，sglang 侧
  hcoplib 直连是正确路由。attention 主路径（extend/decode backend）解锁
  本轮不评估（0.2.6 API 面早于 sglang 1.0 急切导入；定界入 PERF §8.2.3）。
- **H3 冷/热启动**：冷 75.3 s vs 热 34.4 s（−54%）；缓存 = TRITON_CACHE_DIR +
  SGLANG_JIT_CACHE_DIR（默认 ~/.cache/sglang/jit），落盘持久跨重启；
  warm-start = 部署侧不清缓存目录（操作建议，无代码变更）。
- **H4 decode cuda graph（平台级发现）**：hpcc 上 hybrid GDN 模型 decode graph
  capture/replay 验证可用且稳定（backend=full，8/8 格 rc=0，C=1–64 无回退
  无崩溃无 NMI）：单请求 decode 38→86 tok/s（2.26×），新峰值 2624 tok/s。
  **默认保持关**（bring-up stability 口径无在案事故 + 长时/VLM/tp=2 未覆盖）；
  bench 通道 `SGLANG_BENCH_KEEP_GRAPHS=1` 受控入口；扩展稳定性验证后切默认
  （后续波次）。
- **教训（guard 竞态）**：bench-guard 类守护的 release sweep 按模型模式匹配
  所有同模型进程——多轮运行共用 alive-pat 时，stale guard 会误杀下一轮刚
  启动的服务（本轮冷启动服务被上一轮 guard 误杀一次）→ 新一轮启动前确认
  无 stale guard；guard alive-pat 用脚本名（非 run 标签参数）匹配。

### 波次 2（2026-12-27，PR #5 待评审）

- **decode cuda graph 切默认为开**（三面验证全过）：① 45min 混合并发浸泡
  （15247 请求，0 fallback/0 崩溃/0 NMI，decode 日志 4937/4937 graphed）；
  ② VLM 面 8/8 格 +27..176%（新峰值 3011 tok/s）；③ tp=2 面（27B，
  2249/2249 graphed，smoke C=1 3.06×）。单流 decode 38→86 tok/s（4B）。
  逃生门：`SGLANG_BENCH_NO_GRAPHS=1`（bench，恢复双关口径）/
  `--disable-decode-cuda-graph`（服务）；波次 1 `SGLANG_BENCH_KEEP_GRAPHS`
  被替代（drop-both 会触发 prefill 边界，且从未被执行过）。
- **prefill graph 边界（指令级）**：prefill capture 走 BreakableCUDAGraph，
  `_check_cuda_bindings` hard-require NVIDIA-only `cuda-python` 包（本栈无）
  → 启用即 capture 期 ImportError → scheduler SIGQUIT。decode graph
  （torch.cuda.graph 路径）不经此依赖。**口径：prefill 关、decode 开。**
- **graph 确定性定界方法**（可复用）：soak 高周转形态的输出哈希偏离 ≠ graph
  缺陷——受控探针（固定输入 ×N 轮，graph ON vs OFF）逐位一致即证 replay
  数值等价；变体文本分析（公共前缀/吸引子收敛）区分近 tie 翻转 vs garble。
  本例：退化随机输入 prompt 首 token 近 tie 翻转（graph OFF 同型先例在案）。
- **27B tp=2 重测（H1+H2+graph 合并 vs 旧基线）**：24/24 格 +51..204%；
  单流 ~3×（14.3→43.5 tok/s）；新峰值 591.9 tok/s；3072×1024 饱和
  252–254→382–396（+51–56%）；TTFT/时延全格下降；矩阵墙钟 113→~55min。
  前提核对：head_dim=256 → H1 适用；qwen3_5 家族 → H2 适用（128 norm/step）。
  归因口径：合并收益不逐项拆分（4B 波次 1 数据为 H1+H2 单变量参照）。
- **flashinfer 解锁定界（符号级，本轮不实施）**：flag=true 启动即死——
  `compressed_tensors_w4a4_mxint4_moe.py:44` 门内无守护导入
  `flashinfer.fused_moe.convert_to_block_layout`/`trtllm_mxint4_block_scale_moe`
  + `fused_moe.core.*`（0.2.6 fused_moe 单模块，无 core 子包/无 MXINT4 Gen API）；
  第二杀手 `flashinfer_utils.py:6` `comm.mnnvl`（模块缺失）。**与 attention
  后端无关**；attention 面（wrappers/fast_decode_plan/cascade/rope/norm 基础族）
  + AOT fatbin（bf16 D=256 全 swa×logits_cap 变体 + gdn_decode/gdn_prefill）
  就绪。解锁清单 + 对拍口径入 PERF §9.C.3（净收益>0 才切）。波次 1
  「0.2.6 早于急切导入面」口径成立（精确化，非过时）。
- **教训升级（guard 竞态复现）**：波次 2 再次踩中——kill run 进程时未连带
  kill 其 guard，stale guard 的 release sweep 误杀下一轮刚启动的服务。
  协议强化：**kill run 时连带 kill 其 guard/breaker；新一轮启动前复核零
  stale guard（ps 检查 + 计数）**；guard release 的 LEFT sweep 范围天然覆盖
  同模型新进程，竞态窗口 = guard 轮询间隔（60s）。

## 1.0.1 bring-up 与 JIT 兼容修复（2026-12-26）

1.0.1 真机 bring-up 需以下 JIT/htcc 兼容修复（均 `__HPCC__`/`is_hpcc_runtime()` 门控软件回退，
1.0.1 分支已验证通过并推送）：

- **asm 输出约束**：htcc 不支持 64 位/FP `=f`/`=h`/`l` 约束。
  `kernels/jit/include/sgl_kernel/activation.cuh`（ex2/rcp/tanh/sqrt approx_ftz）、
  `csrc/moe/route_warp.cuh`（ex2_approx_ftz/div_full）、`csrc/sampling/softmax.cuh`
  （ex2_approx）、`csrc/attention/qsa_indexer.cuh`（eager_round bf16/fp16）改软件实现。
- **`include/sgl_kernel/math.cuh` `rcp_nr_ftz`** + **`csrc/sampling/verify_penalties.cuh`
  `verify_penalties_div`**：同类（64 位 `l`/FP 约束 → 软件除法/倒数）。
- **`include/sgl_kernel/utils.cuh` `get_lane_id()`**：读 `%%laneid` PTX 特殊寄存器（本栈不可用，
  且目标 64-lane warp）→ hpcc 走 HIP 式 `threadIdx.x % kNumThreads`。缺此修复 JIT KV-cache/
  sampling 内核编译失败、sglang 回退（非致命但慢）。
- **`libdevice::` helper**（activation.cuh exp/log1p/tanh/erf → `__nv_*f` 符号，htcc 运行时不
  导出，链接期 `lld: undefined protected symbol`）→ `__HPCC__` 门控回退标准设备数学函数
  （expf/log1pf/tanhf/erff）。解锁 JIT activation 模块，Qwen4-35B-A3B 全生成由此打通。
- **编译/链接面**：`kernels/jit/utils/common.py` 增 `is_hpcc_runtime()`；`arch.py`
  `get_default_target_flags` 注入 `-D__grid_constant__=`；`compile/toolchain.py`
  `base_link_flags` 从 `$HPCC_PATH/lib` 链接 `-lruntime_cu`（替代 libcudart）。
- **低共享内存 attention（64KB/block，目标报 sm80 但仅 64KB）**：`extend_attention.py`/
  `decode_attention.py`/`qsa/sparse_attn.py` hpcc 分支缩 tile / num_stages=1；GDN 用
  `SGLANG_GDN_CHUNK_H_NUM_STAGES=1`。
- **Qwen4 PLE host-table**（`srt/layers/ple_host_table.py`）：`pinned` 后端在 CUDA 构建走
  `CudaRTLibrary` 断言 `libcudart is not loaded`（hpcc 无 libcudart，是 libruntime_cu）→
  hpcc 路由到 `torch.empty(..., pin_memory=True)`（经 torch 自身 CUDA 兼容运行时，得到同样的
  page-locked host 指针）。**真机已验证**（Qwen4-35B-A3B tp=2 模型加载通过 PLE，forward 推进
  到 fused_moe 层）。
- **单 CTA `moe_align` JIT 内核 64-lane warp 扫描缺陷**（`kernels/jit/csrc/moe/
  moe_align_kernel.cu`，1.0.1/main 已修）：内核用硬件 `warpSize`（本目标 64）算 lane/warp，
  但 warp shuffle 是 width 32（`kWarpThreads`=32，把每个硬件 warp 切成两个独立 32-lane 段）→
  上半段 lane 丢失下半段贡献 → 块前缀和/padded 总数/expert map 偏移全错 →
  `expert_ids`/`sorted_token_ids` 写错位置（留未初始化空洞）→ fused_moe 读到垃圾 expert id
  → OOB 权重读 → 首个 MoE forward `cudaErrorIllegalAddress`（任何 MoE 模型；dense 模型不走
  此路径故 Qwen3.5-4B 无恙）。修复：lane/warp 改用 `WARP_SIZE`(32) 派生 + 默认掩码 width-32
  inclusive scan（与同文件 multi-block 内核约定一致）。**教训：64-lane 目标上，凡
  `warpSize` 与 width-32 shuffle 混用的 JIT 内核都可疑；定界方法 = 隔离 harness 对拍
  CPU 参考（align 输出逐字段），修复后跑崩溃矩阵 + fp32 数值对拍。**

## 性能矩阵基准设施与结果（2026-12-26）

- **`mars/benchmarks/bench_matrix.py`**（1.0.1 分支入库）：一服务跑完整个并发×长度矩阵
  （text 走 `/generate` input_ids + min_new_tokens；VLM 走 `/v1/chat/completions`
  stream_options.include_usage）；自动注入 env（HPCC_PATH/CUDA_HOME/CPATH/PATH）；按 PID
  精确 teardown。配套 `summarize_bench.py` / `merge_bench.py` + `data/*.json`。
- **并发测量口径**：prompts ≥ 并发数（`n = max(8, min(C*2, 256))`）保证真实并发；否则低并发
  单元格退化为串行。高并发单元格需 n≥C 重跑合并。
- **Qwen3.5-4B tp=1 实测**（并发 1-128 × 3072/1024、1024/1024、256/256 + VLM 224×224）：
  3072×1024 峰值 ~880 tok/s（C=128，prefill-bound）；256×256 ~1884；VLM ~2100 tok/s；
  单请求 decode ~38 tok/s。完整曲线见 `mars/PERF.md`。
- **Qwen3.8-27B tp=2 实测**（2026-12-27，24/24 完整）：单流 decode ~14.3 tok/s；C=1→32
  近线性（→268 tok/s）；饱和带 C≥64 ~250–320 tok/s，峰值 321.6（C=128 256×256）；
  3072×1024 饱和更低（~252–254，prefill-bound，与 4B 同模式）；C=128 TTFT 排队极端
  （3072×1024 median 421 s）。完整曲线见 `mars/PERF.md` §5.1。长矩阵运行用「排队 watcher +
  强制释放守护」（bench-guard：bench 退出/停滞 50min/5h 硬上限 → 按 PID 释放 + ht-smi 复核，
  范围限定本模型进程）——多会话等卡场景的闭环口径。
- **真机资源纪律**：GPU 被外部服务占用必须排队等待（抢卡致 `htkwCreateQueueBlock ioctl
  timeout` 无限挂起）；按 PID 精确 kill（`pkill -f` 会匹配 ssh 会话自身 → exit 255）。

## 已知限制（1.0.1 真机定界）

- **AWQ Marlin 快速路径缺口（判定已修正，2026-12-27 深入调研）**：初判「AWQ 不支持」过宽——
  下沉到指令级定界后：**Marlin GEMM 模板**（marlin_template.h，dense/MoE 两份同构）绑定
  NVIDIA tensor core PTX（`mma.sync.m16n8k16.bf16` + `ldmatrix.m8n8.x1/x2/x4` + 16×`"f"`/
  3×`"l"` 约束；连 marlin_moe_gemv 也用 mma.sync），htcore1000 自有 16×16×16 MMA 不兼容
  → Marlin 移植 = MMA 流水线重写（独立工程，维持）。**但 AWQ 格式本身可支持**：hcoplib 0.4.17
  原生 `sgl_kernel.gemm.awq_dequantize(qweight, scales, qzeros)`（零点 ✓）；sglang 非 Marlin
  linear = 逐 forward dequantize + matmul（无 Marlin 依赖）；MoE 无现成 triton 路由（普通
  AWQConfig GPU 不支持 MoE，AWQMarlinConfig 硬编码 MARLIN runner）。支持路线：R1 离线
  bf16 转换（~61 GB，零 sglang 改动，推荐先行）/ R2 进程内加载期 dequantize scheme（~150 行，
  hpcc 门控）。默认路径注意：ckpt 自动转换 awq_marlin 会在 JIT 编译期失败（marlin.cuh 2×`"l"`
  约束，htcore1000），服务必须走支持路线。bf16 模型不受影响。
- **Qwen3.8-27B tp=1 OOM**：27B hybrid mamba，51.75GiB 权重 on 64GiB
  （`total_rest_memory=-5.28GB`）→ tp=2 必需（物理约束）；tp=2 完整矩阵 24/24 已完成
  （峰值 ~321 tok/s，见上节）。
- **Qwen4-35B-A3B tp=2 必需**（~70GB bf16，物理约束非软件缺口）。1.0.1 线曾阻塞于两缺陷
  （PLE host table + 单 CTA moe_align warp 扫描，均已修——见上）；修复后内核级验证通过
  （align 对拍 CPU 参考全 PASS；隔离 fused_moe 矩阵 4/9 崩溃 → 0/9，数值 rel ≤ 0.6% vs
  fp32 参考）；**服务端 e2e 通过（2026-12-27）**：health ~55s，/generate + /v1/chat/completions
  连贯（17+25 → "42."）。排队自动化在 GPU 释放后自动完成验收并按 PID 释放。
- **支持判定纪律**（用户确立）：「不支持」仅授予有明确缺口定界的路径，且定界必须下沉到
  **指令/约束级**而非内核名级（AWQ 案例：初判过宽，下沉后修正——墙在 mma.sync/ldmatrix/
  `"f"`/`"l"`，格式本身可 dequantize 支持）；
  显存等物理约束记为 tp 需求而非不支持（Qwen3.8-27B/Qwen4 均 tp=2 支持）；未实测的组合
  不判定（如 bf16 Qwen3-30B-A3B——同架构 MoE 路径已经 Qwen4 验证，但真机无此 ckpt 不实测
  不下结论）；判定矩阵 + 证据等级入库 `mars/PERF.md` §5。

## 静态调研方法论（无模型支持评估，GLM5.4 案例 2026-12-27）

真机无模型 ckpt（不可实测）时的模型支持调研 = 静态调研五件套，与真机侧「支持判定纪律」
（上节）互补；调研口径开头明示（代码级核查 + 上游 Release Notes，**未做真机验证**——
RESEARCH-sglang-1.0.1-support.md 同口径先例）：

1. **注册面 grep**：模型注册面逐点核查（`srt/models/` 实现文件 + `configs/` +
   `hf_transformers/common.py` 注册 + 测试面）——判定上游是否原生解析该模型
   （Qwen4-MoE v1.0.1 原生解析先例：`configs/qwen4_exp.py` + common.py 注册 →
   1.0.0 remap hack 不再需要）。
2. **容量数学**：权重量（参数量 × dtype 字节）vs 物理显存（X201 64GiB）→ tp 需求 /
   物理约束判定（记 tp 需求，不记不支持；Qwen3.8-27B / Qwen4 先例）。
3. **Day-0 PR 追踪**：上游 PR / Release Notes / cookbook recipes（Verified 标记为准）
   追踪目标模型的支持与修复 PR，评估与目标版本线的距离。
4. **四级证据等级**（通用化口径，源 mars-dev GLM5.4 调研报告 §0，经 Boss 转供）：
   结论逐条标注证据等级——**[本地实测]** = 本地安装树只读盘点（符号导出/枚举/配置/
   帮助文本，确定性事实）；**[技能校准]** = 技能引用的真机校准记录（API 导出状态、
   JIT 实证等，注明校准 SDK 线）；**[静态推断]** = 源码/配置静态分析或官方文档对照；
   **[台账实测]** = 引用项目台账既有真机失败/通过记录。「支持」结论须有真机实证
   等级支撑，仅 [静态推断] 只出静态判断（与「支持判定纪律」未实测不判定一致）。
5. **「无模型真机不可评估」分界**：无 ckpt → 不实测、不下结论——只输出静态判断 +
   验证条件（何种真机测试可将结论升级）；与「未实测的组合不判定」口径一致。

平台技能候选（调研方法）：当前 1 项目来源（sglang-mars），≥2 项目复现后按
mars-hpcc-github §0.11 晋升。

## 待验证 / 已知缺口

- [x] decode cuda graph 默认切换验证（波次 2 完成，PR #5）：三面全过
  （45min soak 0 fallback/0 崩溃/0 NMI；VLM 8/8 +27..176%；tp=2 全 graphed）
  → 切默认为开；prefill graph 保持关（BreakableCUDAGraph 需 NVIDIA-only
  cuda-python，指令级定界）。残留：>1h 长时与 graph 交互的超长浸泡未做
  （45min + 8/8 格已覆盖任务口径）；VLM 长时浸泡未单独做（VLM 格全过）。
- [x] flashinfer attention 主路径解锁评估（波次 2 定界，PR #5）：boot 杀手
  符号级定界（compressed_tensors_w4a4_mxint4_moe.py:44 + flashinfer_utils.py:6，
  0.2.6 缺件）；attention 面 + AOT fatbin 就绪；解锁清单 + 对拍口径入
  PERF §9.C.3——实施留后续波次（净收益>0 才切）。
- [ ] GEMV 效率 ~50%（decode 全模型线性层 8.7 ms vs 权重带宽理论下限 4.4 ms）
  ——kernel 库级优化候选（hcBLAS GEMV / host dispatch config selector 模式，
  见 mars-hpcc-gpu-specs §14 注意力实测先例）；来源：sglang-mars 波次 1（PERF §8.1）。
- [ ] prefill graph 平台补丁评估：BreakableCUDAGraph 的 cuda-python 依赖是否
  可经 sdk-patches/兼容层解（hc_runtime graph API 面）或上游 lazy-import 化；
  验证条件：补丁后 prefill graph capture 冒烟 + 数值对拍；来源：sglang-mars
  波次 2（PERF §9.A.4）。
- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
