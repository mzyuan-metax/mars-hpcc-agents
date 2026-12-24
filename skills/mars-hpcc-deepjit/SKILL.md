---
name: mars-hpcc-deepjit
description: 维护 deepjit-mars 仓库（DeepJIT header-only C++20 JIT 编译框架 → Mars HTHPCC 后端 + DeepGEMM 风格 BF16 GEMM 生产路径 + 注意力实验 kernel）：kernel 名契约 extern "C"（tag==函数名）、单 shared 缓冲+寄存器双缓冲 GEMM 4096³ 115.2 TFLOPS、async copy stride 缺陷与 PAD 偶数约束、64KiB smem/16 warps 上限、v0.1.0–v0.1.9 迭代版本线。触发词：deepjit-mars 维护、DeepJIT Mars、JIT kernel 编译 Mars、BF16 GEMM 调优、fa_deepjit。
---

# mars-hpcc-deepjit —— deepjit-mars 仓库维护

> 维护 `mzyuan-metax/deepjit-mars`——DeepJIT（header-only C++20 JIT kernel 编译框架）
> Mars HTHPCC 后端移植 + DeepGEMM 风格 BF16 GEMM 路径（**生产交付物**）+ 注意力实验
> kernel。迭代版本线 v0.1.0 → v0.1.9（移植 → GEMM 调优 → 注意力调优 → 整合归档，
> 10 个 Release）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/deepjit-mars |
| 上游 | DeepJIT（header-only C++20 JIT kernel 编译框架） |
| tag 线 | v0.1.0 – v0.1.9（迭代开发史，10 Releases；无 wheel 附件——header-only 源码分发） |
| 交付面 | HPCC 后端（include/deep_jit/backend/hpcc/：backend/driver/kernel/device/options/stable_torch_utils）+ 生产 GEMM kernel（kernels/：tuned_gemm.hpcc、wmma_dgemm.hpcc）+ 注意力实验（attention/：fa_deepjit.hpcc、triton_flash_attn.py）+ deepgemm-cpp 示例（examples/） |
| 工作树 | dsh-space `deepjit-mars-work/deepjit-mars/` |

## 依赖关系

**构建依赖**：Mars HTHPCC SDK（/opt/hpcc，htcc 在 htgpu_llvm/bin，`-offload-arch=native`）；
Python 绑定构建另需 torch dev 头 + libhcruntime（链接面见仓库 AGENTS.md §4）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-deep-gemm` | GEMM 路径风格参照（DeepGEMM 家族） |
| `mars-hpcc-flash-attention` | 注意力对拍目标（FA2/FA3 基准） |
| `mars-hpcc-gpu-specs` | 硬件能力口径（warp 64 / MMA / smem 上限） |
| `mars-hpcc-tilelang` | 注意力性能对照（TileLang 7.2 TFLOPS 基线） |

## 移植经验（核心资产）

1. **kernel 名契约**：hc_runtime 无 kernel 枚举 API → kernel 用 `extern "C"` 导出、
   编译 tag 与函数名一致（多 kernel 源需调用方保证）。
2. **硬件约束**：动态 shared memory ≤ 64 KiB（launch 前检查）；warpSize=64（warp mask
   用 64 位）；无内联 PTX；无 `__dp4a`；`__HPCC_ARCH__==1000`。
3. **GEMM 最终配置**（BF16，调优史 42.6 → 115.2 TFLOPS，+170%）：方阵 256×128×64、
   warp 64×32、16 warps、PAD=4、**单 shared 缓冲 + 寄存器双缓冲**、4×32-bit 共享写、
   GROUP_M=4、kernel 句柄缓存；高 K 形状 128×256×32、warp 64×64、GROUP_M=8。
   三条主收益（mma_perf 参考实现反推）：降寄存器压力、提 fragment 复用（BK=64）、
   提并发 CTA（单缓冲 2 CTA/SM）。
4. **async copy 缺陷（重要实证）**：硬件 async copy（`__builtin_htc_ldg_b128_bsm`）在
   目标 shared 行 stride ≠ 源 global 行 stride 时源侧按目标 stride 取址出错（带 padding
   的拷贝错位），仅 PAD=0 正确 → 放弃，用寄存器双缓冲替代；寄存器级 async
   （`__builtin_htc_load_global_async128`）可用且正确，但性能与同步寄存器预取持平。
5. **arrive 语义**：等待全部 async 完成须 `arrive(64)`；`arrive(64+X)`（X≥1）不再等待。
6. **对齐约束**：bsm 16B 目标需 16B 对齐；PAD 取奇数触发 Memory Violation(0x4)——
   **PAD 必须取偶数**。
7. **注意力调优**（实验性质）：register softmax（16-lane shfl）、Q 常驻寄存器、
   BLOCK_M=128（8 warps）→ 15.8–16.0 TFLOPS；hcTriton 参考 shape-aware 配置
   （S≥4096: 128×32/8 warps；S≤2048: 64×16/4 warps）→ 31.3 TFLOPS。
8. **工具链回退**：无 `<format>` 工具链用 `{fmt}`（utils/format_compat.hpp）；
   elfutils 缺失回退 dladdr（utils/exception.hpp）。

## 编译

```bash
htcc -offload-arch=native ...                          # kernel 编译（JIT 运行时同链）
# Python 绑定：-DUSE_HPCC -DUSE_CUDA + torch/c10/hcruntime include 与链接
# （-ltorch -ltorch_cpu -ltorch_cuda -lc10 -lc10_cuda -ltorch_python -l:libhcruntime.so -ldl -lpthread）
```

## 测试与验证

- vector add PASS；BF16 GEMM maxdiff 0.015625；
- JIT 缓存层次：冷编译 ~1.1–1.3 s → 磁盘缓存 ~1.4 ms（~875×）→ 内存缓存 ~50 µs；
- GEMM 基准：4096³ 115.2 / 8192³ 121.0 / 4096×4096×14336 116.5 / 2048×7168×2048 95.9 TFLOPS；
  同机对照 hcBLAS 194.5 / hctlassEx 193.7 / hcTriton 84.9 / mma_perf 指令峰值 239；
- 注意力（BF16 non-causal d=128，4096 h=32）：FA3 124.3 / FA2 90.6 / SDPA 90.1 /
  hcTriton 31.3 / fa2·fa3-DeepJIT 15.8–16.0 / TileLang 7.2 TFLOPS；DeepJIT kernel maxdiff=0。

## 已知限制 / 边界

- **注意力内核为实验性质，未达生产质量**（与 FA3 差距约 7.8×：无 cp.async 四阶段流水、
  每 N tile 3 次 __syncthreads）；**GEMM 路径是生产交付物**；
- 上游 CUDA/Ascend 后端的编译期校验逻辑未完整复现（nvcc/clang 专属项已裁剪）；
- 64 KiB smem 上限；warp 数上限 16（32 warps launch 报错）；
- 仅支持 -O/-use-fast-math/-g/extra flags/arch；JSON 属性映射不支持；
- 无 GIL 纯 C++ 场景用 `-DDJ_DISABLE_GIL=1`。

## 更新说明

- 2026-12-22：v0.1.0–v0.1.9 十次迭代线发布（后端移植 → GEMM 调优 → 注意力 → 整合归档）；
  维护技能建立。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准；kernel 依赖 htcore1000 能力面（warp 64 / 无内联 PTX /
smem 64KiB），换架构世代须重验 async copy 与对齐约束。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
