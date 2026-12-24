---
name: mars-hpcc-xformers
description: 维护 xformers-mars 仓库（facebookresearch/xformers 0.0.22 → Mars HTHPCC）：native 纯 CPU C++（g++ 直编 XFORMERS_MARS_CPU_ONLY=1 只编 13 个 .cpp）、GPU attention 委派 flash_attn、Triton 核走 hcTriton、cutlass/CUDA 面诚实缺口（参考 wheel 蓝图本身不含）、fmha 三方对拍（委派 vs flash_attn 直调 vs SDPA 位级一致）、缺口定界套件（PASS=文档化行为确认）。触发词：xformers-mars 维护、xformers Mars 移植、fmha flash 委派、XFORMERS_MARS_CPU_ONLY、sputnik 核缺口、fmha 三方对拍。
---

# mars-hpcc-xformers —— xformers-mars 仓库维护

> 维护 `mzyuan-metax/xformers-mars`（tag v0.0.22）——facebookresearch/xformers 0.0.22
> 的 Mars HTHPCC 源码移植（BSD）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/xformers-mars（main 基线 + 0.0.22 版本分支；孤儿单提交，tag v0.0.22） |
| Mars 版本标识 | `xformers0.0.22-hpcc3.10.2.6`（setuptools 规范化 `+xformers0.0.22.hpcc3.10.2.6`，pip install 实测可解析为准） |
| 目标栈 | htcore（htcore1000 / htcore1500） |
| 测试记录 | mars/tests/（功能测试闭环）+ mars/reports/（四态清单）+ AGENTS.md §6 |

## 依赖关系

**运行依赖**：Mars 版 torch；**flash_attn ≥ 2.6**（GPU attention 委派）；hcTriton（Triton 核）；
**tqdm**（flash_attn import 链依赖——缺失会静默降级 FLASH_VERSION=0.0.0，fmha 派发落到
cutlass op 报 CUDA backend 缺失）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-attention` | GPU attention 委派目标（xformers.ops.fmha.flash） |
| `mars-hpcc-offline-build` | 厂商 wheel 取证（解包/符号/oracle/探针）方法论 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（路线决策，在案）

上游 0.0.22 kernel 范式 = CUTLASS 2.x custom-MMA fmha（SM80 32-lane mma.sync/ldmatrix/
cp.async 内联 PTX，autogen ~50 实例）+ 手写 CUDA sputnik 核 + Triton 核 + CPU OpenMP 核。

| 面 | 决策 | 依据 |
|---|---|---|
| Triton 面 | **hcTriton 直移植** | 实测可用（softmax/layer_norm/RMSNorm/dropout/fused_linear 全过；激活融合与 rope_padded 除外，见缺口） |
| cutlass/CUDA 面 | **不移植（诚实缺口）** | cu-bridge 无 PTX 指令级翻译、SDK cute 为 assert 桩的架构性不兼容先例；且**参考 wheel 蓝图本身不含这些核**——其 GPU attention 即委派 flash_attn |
| CPU 面 | g++ 直编 | `XFORMERS_MARS_CPU_ONLY=1` 门控只编 CPU 子集（13 个 .cpp） |

1. **Python 面完整保留**：含对参考 wheel 的 6 处 Python 适配的逐字复刻（AGENTS.md §5/§7）。
2. **native 扩展为纯 CPU C++**（g++ 编译，无设备代码；`_C.so` 无 .nv_fatbin/.nv_info 段）。
3. **GPU attention 经 flash_attn 包委派**（xformers.ops.fmha.flash，需 flash_attn ≥2.6）。
4. 原生重写先例（sage/sparge/hstu 范式）本次未采用——蓝图范围外。

## 编译

`XFORMERS_MARS_CPU_ONLY=1` 门控构建（CPU 子集 13 .cpp：attention CPU 核 + indexing/swiglu
schema 与宿主层）；Triton 核运行时经 hcTriton JIT。构建日志核验口径：恰好 13 个 .cpp 编译
命令、无 .cu、`cpp_lib.json` `cuda: null`。

## 功能测试闭环（2026-12-25，真卡 71/71 PASS）

**套件结构**（`mars/tests/`，一键 `bash mars/tests/run_all.sh`）：

| 套件 | 覆盖 | 用例 |
|---|---|---|
| test_01 | import 面（9 模块）+ `_C` 加载（built_with_cuda=False）+ cpp_lib.json cuda=null + `_C.so` 无设备段 + 19 个 `torch.ops.xformers.*` + 2 个 `xformers_flash::*` | 15 |
| test_02 | **fmha 委派三方对拍**（见下） | 15 |
| test_03 | CPU native：masked_matmul（bool/additive × CPU/CUDA）、sputnik sddmm/spmm/sparse_softmax(+bwd)、SwiGLU CPU 全 dtype + GPU fp32 eager | 12 |
| test_04 | hcTriton 核：softmax/log_softmax/layer_norm/FusedLayerNorm/RMSNorm(module+func)/dropout/FusedLinear(纯 matmul)/FusedDropoutBias | 9 |
| test_05 | 组件面：激活/MLP/local attention(CPU)/SinePositional/RotaryEmbedding/PreNorm/factory | 8 |
| test_06 | **缺口定界**（G1-G10，PASS=文档化缺口行为被确认） | 12 |

**runner 工程口径**（run_all.sh 教训沉淀）：
- `HPCC_PATH`/`LD_LIBRARY_PATH` 自动 export，**早于任何 python 启动**；
- flock 排队自包装：`exec env XFM_TESTS_LOCKED=1 flock -w 7200 "$LOCK" "$0" ${ORIG_ARGS[@]}`
  ——**必须在参数解析前保存 `ORIG_ARGS=("$@")`**（case/shift 消费 `$@` 后 re-exec 丢参，
  实测 `--json-out` 丢失落回默认时间戳目录）；`flock file cmd` 不加 `--`；rc 经 exec 自然捕获；
- 相对路径自检：`REPO="$HERE/../.."` 须对实际仓库结构核验（`$HERE` = mars/tests → 仓库根
  是上两级；多写一层 `..` 指向父目录是已知坑）；
- `--skip-gpu` 仅跑 CPU 面（GPU 套件无 CUDA 时自动 SKIP 退出码 0）。

**fmha 三方对拍方法**（委派路径验证范式，可复用于其他委派型移植）：
- 三方 = xformers `memory_efficient_attention`（委派）vs `flash_attn.flash_attn_func` 直调
  vs `torch.nn.functional.scaled_dot_product_attention`（[B,H,S,D] 转置参考）；
- 判据：fp16/bf16 fwd/causal/bwd **位级一致（max_abs_diff=0.0）**——同一 kernel 路径；
  bwd 梯度同样位级（同 seed 同输入）；
- fp32：xformers 经 fp32→bf16 转换计算（参考 wheel 语义），vs fp32 SDPA fwd ~5e-3 /
  causal ~1.2e-2（精度按 bf16 计，预期内）；**flash_attn 直调拒 fp32**（「only support
  fp16 and bf16」）——印证转换必要性，fp32 探测用 try/except 记录不作硬断言；
- 形状面：4D [B,S,H,D] / **3D = BMK 遗留格式**（[batch, seqlen, K]，内部 unsqueeze(2)
  单头化——不是 [S,H,D]！）/ head_dim 128 / seqlen 1024。

**缺口定界套件模式**（PASS = 文档化缺口行为被确认；意外成功 = 行为面变化需重评清单）：
四态清单（reports/）的可复现载体；「初判不支持→转支持」机制的入口（调用成功即触发重评）。

**输入布局约定**（components 面易错点）：
- `components.attention.*`：输入 3D [B, S, D]（BMK 风格，无 head 维）；
- `RotaryEmbedding`：输入 **4D [B, H, S, D]**（cos/sin 表 [1,1,S,D] 广播语义；3D 输入
  会广播出 4D 输出——形状断言会炸）；
- `FusedLayerNorm` 属性名是 **`epsilon`**（不是 `.eps`）；
- local attention `window_size` **必须奇数**（self + 两侧 wings）；GPU 路径级联
  sputnik CPU-only 缺口（掩码构建经 sddmm_sputnik）→ 组件测试走 CPU；
- `FusedDropoutBias`：shape[-1] > 512 才触发 Triton 融合路径（小 buffer 回退 pytorch）。

**厂商参照 wheel 同套对照**：同一套件在 vendor venv 复跑（`VENV=<vendor>`）；预期差异仅
import 链（参考 wheel 无 blocksparse 守护 → components/factory/helpers import 死；本仓
守护后可用——「本仓更宽」类别非回归）；功能面（fmha/CPU native/缺口行为）应与本仓一致。

## 测试与验证（历史 41 case 双轨，沿用）

- Python 面 API 对齐 + CPU 核功能 + GPU attention 委派链验证；
- 参考 wheel 取证结论见 AGENTS.md §7；`verify_xformers.py`（41 case 双轨）保留在仓库根。

## 已知缺口（功能测试闭环后口径，2026-12-25）

**蓝图既定缺口**（参考 wheel 蓝图不含，诚实缺口非缺陷）：cutlass FMHA CUDA 核族 /
swiglu fused CUDA 核（GPU fp16/bf16 派发不回落）/ indexing 算子（仅 schema）/
sputnik CUDA 后端 / blocksparse 组件 / decoder/small_k/triton_splitk op。

**平台编译器缺口（hcTriton/hcPyTorch，初判不支持待深挖）**：
- `FusedLinear` 激活融合分支（GeLU 等）：fused_matmul 内激活内联 CompilationError
  （gelu→tanh→tl.sigmoid 路径）；**纯 fused matmul（activation=None）可用**——激活外置
  或 MLP eager 路径替代；
- `rope_padded`：`tl.math.pow` 未注册 → kernel 编译失败；RoPE 用 components rotary 替代；
- LocalAttention GPU 路径：sputnik CPU-only 级联（CPU 路径可用）。

**平台边界（hcPyTorch，非本仓缺陷）**：默认开启的 TensorExpr fuser 生成的融合核引用
`mcr/hc_runtime.h`（SDK 3.10.2.6 无此头，正确前缀 `hcr/`）→ eager 元素级链融合编译失败；
规避 `torch._C._jit_set_texpr_fuser_enabled(False)` 回退 eager；**显式 triton.jit 核不受
影响**；触发面 = 点wise 算子链（如 rotary 的 cat/neg/mul/add），单算子不触发。

## SDK 兼容

CPU native 面随 g++/SDK 头走；hcTriton 面随 triton 栈走；换 SDK 重跑委派链与 CPU 核验证
（`mars/tests/run_all.sh` 一键）；fuser 规避口径随 hcPyTorch 版本复核（fuser 修复后 G7
定界用例会失败——属预期，转支持机制入口）。

## 待验证 / 已知缺口

- [ ] hcPyTorch TensorExpr fuser `mcr/hc_runtime.h` 前缀缺口：SDK 侧修复后复测 G7 与
      components rotary（fuser 开启态）；验证条件：新 SDK + fuser 默认态跑 test_06 G7
      （预期由「缺口确认」转失败 = 平台修复信号）
- [ ] hcTriton `tl.math.pow` 注册缺口：triton-mars 后端补注册后复测 rope_padded（G9）；
      或核内幂展开重写的收益评估
- [ ] FusedLinear 激活融合 CompilationError 根因：隔离 gelu/tanh 核单测定位（独立激活核
      是否可编译 vs 仅 fused matmul 内联场景失败）；验证条件：k_activations 单核冒烟
- [ ] fmha 委派路径性能专项：委派开销比值（xformers vs flash 直调）当前仅功能级测量，
      吞吐绝对值基线见 mars/PERF.md（SDK 同口径 = flash-attention-mars/HCFLASH 委派路径）
- [ ] 上游 0.0.23+ 版本线移植评估（tag 分支不自动移植，待用户指明）：复核 fmha 派发面/
      Triton 核 API 面/components 注册面变化