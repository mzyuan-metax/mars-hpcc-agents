# SDK 侧迭代项清单（sdk-iteration-items）

> 从框架移植视角看，SDK（htcc / hcTriton / hc_runtime / 驱动 / hcPyTorch）需要迭代的项。
> 每项四字段：**什么框架**（谁被卡）/ **什么算子或接口**（缺什么）/ **用户侧实现方式**（当前怎么绕过）/
> **可在 SDK 侧哪里实现**（建议落点）。新增条目按「现象 → 四字段 → 验证」结构追加，并更新速览表。
>
> 真机校准：SDK 3.10.2.6（2× Mars GPU）；逐条注明验证状态。关联：`key-lessons.md` §1
> 「htcc asm 约束全谱」、`skills/mars-hpcc-offline-build`（hcTriton 缺口批次实证）。

## 速览

| # | 项 | 框架 | 状态（2026-12-20） |
|---|---|---|---|
| 1 | 内联汇编浮点寄存器约束（=f/=d/=h/=l invalid） | sglang / triton / apex | 适配层已兜底（triton-mars 兼容重写，bit-exact）；SDK 原生支持待迭代 |
| 2 | hcTriton lowering 缺口（bf16 tl.sum / shfl.sync / smem 容量 / 报错文案） | flash-linear-attention / flash-prefill / flash-kda / sglang | 各有规避；后端增强待迭代 |
| 3 | HTCD ringbuf 并发争用（queue block timeout） | 全部多进程 GPU 负载 | 运维纪律规避（ht-smi 前查后停）；驱动侧待迭代 |
| 4 | NVML 接口缺失 | sglang / vllm 监控路径 | **pynvml-mars 适配已交付**（清洁室 API 适配 + libhtsml 底座，真机验证监控面全通）；SDK 原生程序化接口待议（低优） |
| 5 | SDPA/flash/mem-efficient attention 后端缺失 | sglang diffusion / hcPyTorch | 其他 attention 后端回退；构建选项待迭代 |

## 1. 内联汇编浮点寄存器约束（主项）

**现象**：含浮点内联汇编的 kernel 编译即死：
`lld: error: couldn't allocate output register for constraint 'f'` → `htc-link command failed`
→ 加载期 `Triton Error [HPCC]: device kernel image is invalid`（热缓存路径只报后者，
llir 错误行仅冷编译打印）。htcc asm 约束仅支持 32 位整型寄存器；**实测 `"=r"` 整数约束 +
f32 指令文本同样被拒**——缺口在 htcc 对 f32 PTX 指令 + 内联汇编的整体支持，非仅约束分配器。

**什么框架**：
- **sglang**：`kernels/numerics.py` 的正确舍入原语 `mul_rn_f32` / `div_rn_f32` /
  `rsqrt_approx_f32`（及派生 `cuda_rsqrtf`，用于阻断 FMA 收缩）全部命中；树内 35 个文件
  使用 `inline_asm_elementwise`。现实阻塞点：扩散 MiniMax-H3 VAE 融合 norm
  （`ops/diffusion/norm/h3_vae_fused_norm.py::_scale_add_rmsnorm_kernel`，warmup 与生成请求均炸）。
- **triton**：通用 `tl.inline_asm_elementwise` 浮点约束路径。
- **apex**：group_norm / fast_layer_norm（`'l'` 约束）——缺口至修复（见迭代台账）。
- **flash-kda**：「htcc asm 约束全谱」实证来源（key-lessons §1）。

**什么算子或接口**：浮点约束内联汇编——`mul.rn.f32` / `div.rn.f32` / `rsqrt.approx.f32` /
`ex2.approx` / `lg2.approx` / `rcp.approx` / `sqrt.approx` 族；入口
`tl.inline_asm_elementwise`；htcc asm 约束分配器（lld / MC 层）。

**用户侧实现方式**：
- **triton-mars 兼容重写**（已实施并真机验证）：`compiler.py::_rewrite_f32_inline_asm()`
  在 llir 阶段（extern-lib 链接前）把已知模式重写为 SDK 数学库调用 + 补 declare
  （`mul.rn.f32`→`hc_math_func_fmul_rn`、`div.rn.f32`→`hc_math_func_fdiv_rn`、
  `rsqrt.approx.f32`→`hc_math_func_rsqrtf_fast`；定义于 `hpcc_mathlib.bc`，经
  `extern_libs['libdevice']` 链接，与 libdevice 绑定产出同形）。未知 asm 模式原样放行
  （仍按原状失败，无回归）。验证（SDK 3.10.2.6 冷编译缓存）：三模式 vs torch 参考
  **bit-exact（maxdiff=0.0）**；MiniMax-H3 VAE 融合 norm PASS；MiniMax-H3-Image 扩散
  端到端 HTTP 200 且**无任何消费侧补丁**。落点：triton-mars 3.6 线 `62f32ba`、
  main `3c09394`；issue mzyuan-metax/triton-mars#6。
- **libdevice 等价直用**：triton libdevice 的 `mul_rn` / `div_rn` / `rsqrt` 在 Mars 原生可用
  （extern_elementwise → `hc_math_func_*`，bit-exact）——消费侧可平台门控直接切换。
- **apex**：group_norm / fast_layer_norm 路径缺失，至 SDK 修复。

**可在 SDK 侧哪里实现**：
- **htcc lld / MC 层 asm 约束寄存器分配器**：支持 `f`（fp32）/ `d`（fp64）/ `h`（fp16）/
  `l`（64 位整型）寄存器类——根本解，任意浮点内联汇编直接可用。
- 或**编译器前端内联 asm lowering**：已知数学 asm 模式 → 数学库调用映射（与 triton-mars
  兼容表同思路，SDK 内实现可覆盖全部消费方）。

**验证**：2026-12-20 真机（SDK 3.10.2.6，冷编译缓存）；最小复现与验证脚本见
triton-mars issue #6（`mul.rn.f32` 30 行 Triton kernel 即触发）。

## 2. hcTriton lowering 缺口

**现象**（2026-12 批次实证，详见 `skills/mars-hpcc-offline-build` 与 flash-* 技能）：
- bf16 tile `tl.sum` lowering 失败；
- `hpcc.shfl.sync` 未注册 → chunk 型 kernel 全灭；
- 64KB smem/块上限 → 大 tile kernel 启动即 invalid argument；
- private memory 4KB/线程溢出报错文案 "32 bit too large" 具误导（真因 = 寄存器溢出区超限）。

**什么框架**：flash-linear-attention / flash-prefill / flash-kda / sglang（hcTriton 为共享底座）。

**什么算子或接口**：bf16 reduce lowering、shfl.sync 原语注册、smem tiling 策略、诊断报错。

**用户侧实现方式**：fp32 累加绕 bf16 tl.sum；token 递归绕 shfl.sync（flash-kda A-lite 路线）；
降 Triton tile / num_stages；sglang 扩散 fast path 自动回退 eager。

**可在 SDK 侧哪里实现**：triton-mars mars codegen 后端（ttgir→llir：bf16 reduce、
shfl.sync 注册、smem tiling）；报错文案改进。

**验证**：2026-12 批次真机实证；flash-kda 切换 chunked 路线以 shfl.sync 修复为前提。

## 3. HTCD ringbuf 并发争用

**现象**：并发 GPU 负载下 kernel 派发 / NCCL 路径挂起——
`ioctl create queue block timeout`（ETIMEDOUT）/ dmesg `RINGBUF create ringbuf failed, -110`；
基础 CUDA 计算与 gloo 正常，仅集合通信 / kernel 派发路径故障。2026-12-20 真机两次实证
（hcoplib pytest 与 deepep test_intranode 争用窗口；争用源结束后自愈）。

**什么框架**：全部多进程 GPU 负载（sglang / vllm / deepep / 算子库测试套件均观察到）。

**什么算子或接口**：HTCD 驱动 ringbuf（命令队列）创建路径；NCCL all_reduce kernel 派发。

**用户侧实现方式**：运维纪律——跑验证前 `ht-smi` 确认目标卡 Available 且 no process found；
验证完即停服释放（已固化入相关技能）。

**可在 SDK 侧哪里实现**：HTCD / 驱动 ringbuf 创建超时与并发争用处理（UMD 重试策略、
queue block 分配 contention 处理）。

**验证**：2026-12-20 真机双向实证（争用窗口内挂起、争用解除后 ws=1/ws=2 均通过）。

## 4. NVML 接口缺失（用户侧适配已交付；SDK 原生接口低优待议）

**现象**：sglang `check-gpu` 报 `NVML Shared Library Not Found`；nvidia-ml-py 在 Mars 无效。

**什么框架**：sglang / vllm 的 GPU 监控路径。

**什么算子或接口**：NVML（设备查询 / 遥测）。

**用户侧实现方式**：**pynvml-mars 已交付**（2026-12-20）——nvidia-ml-py 13.620.70 API 契约的
清洁室适配（顶层 `pynvml` 模块 drop-in + `nvml` 别名），底座 libhtsml（pyhtsml 2.3.4 vendor）。
真机验证（SDK 3.10.2.6）：监控只读面全通——显存（与 ht-smi 基线/增量对拍）、利用率
（负载 96%）、温度、时钟（SM/MEM/VIDEO）、节流、逐进程显存（字节单位对拍）、功耗、
PCI/UUID/序列号、错误契约；SGLang-Omni `check-gpu` 由报错变为完整 GPU 清单。管理类写接口
明确 NOT_SUPPORTED；`GetUtilizationRates().memory` 恒 0（平台无对应物）。wheel：
`pynvml_mars-13.620.70+pynvml13.620.70.hpcc3.10.2.6-py3-none-any.whl`。

**可在 SDK 侧哪里实现**：hc-smi 等价程序化查询接口（可选，低优先级——pynvml-mars 已覆盖
框架监控面需求；SDK 原生接口可免除 vendor 耦合与逐 SDK 复校准成本）。

## 5. SDPA/flash/mem-efficient attention 后端缺失

**现象**：sglang 扩散 VAE 报 `cuDNN SDPA failed (No available kernel)` 回退层 attention 后端；
hcPyTorch 未编译 memory-efficient / flash / cuDNN attention（`cuDNN version too old (< v9.0.0)`）。

**什么框架**：sglang diffusion（VAE attention）、hcPyTorch。

**什么算子或接口**：`torch.nn.functional.scaled_dot_product_attention` 各后端。

**用户侧实现方式**：`component_attention_backends` / eager 回退（正确性保证，性能次优）。

**可在 SDK 侧哪里实现**：hcPyTorch 构建选项（SDPA 后端编入 torch）或 hcDNN attention kernel 接入。
