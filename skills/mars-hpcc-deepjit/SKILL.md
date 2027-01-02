---
name: mars-hpcc-deepjit
description: 维护 deepjit-mars 仓库（DeepJIT header-only C++20 JIT 编译框架 → Mars HTHPCC 后端 + DeepGEMM 风格 BF16 GEMM 生产路径 + 注意力实验 kernel）：kernel 名契约 extern "C"（tag==函数名）、单 shared 缓冲+寄存器双缓冲 GEMM 4096³ 115.2 TFLOPS、async copy stride 缺陷与 PAD 偶数约束、64KiB smem/16 warps 上限、v0.1.0–v0.1.9 自研迭代版本线（树等价比对法）、功能测试闭环（契约/API 面/注意力/Python 集成四套件）。触发词：deepjit-mars 维护、DeepJIT Mars、JIT kernel 编译 Mars、BF16 GEMM 调优、fa_deepjit。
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
| 上游 | DeepJIT（header-only C++20 JIT kernel 编译框架，MIT，CUDA + Ascend 双后端） |
| tag 线 | v0.1.0 – v0.1.9（**自研迭代版本线**，10 Releases；无 wheel 附件——header-only 源码分发）。**版本线考证**：v0.1.x 非上游官方 tag——全部版本分支是 main 的祖先提交（线性累积，无分叉）；v0.1.3 与 v0.1.2 同 commit，v0.1.9 与 main 同 commit；框架核心（include/deep_jit/）自 v0.1.0 后零变更 |
| 交付面 | HPCC 后端（include/deep_jit/backend/hpcc/：backend/driver/kernel/device/options/stable_torch_utils）+ 生产 GEMM kernel（kernels/：tuned_gemm.hpcc、wmma_dgemm.hpcc）+ 注意力实验（attention/：fa_deepjit.hpcc、triton_flash_attn.py）+ deepgemm-cpp 示例（examples/） |
| 工作树 | dsh-space `deepjit-mars-work/deepjit-mars/` |
| 镜像 | Gitee `gitee.com/mzyuan-metax/deepjit-mars`（仅代码/tag/Release）；Projects 回写三 Draft item（版本状态/已知问题/待执行计划；issue 仅 bug/特性，2027-01-02 迁移） |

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
   编译 tag 与函数名一致（多 kernel 源需调用方保证）。同模块多 kernel 可按名加载
   （`Kernel::load(dir, env, name)`，错误 tag 抛异常——契约负例已测试覆盖）。
2. **硬件约束**：动态 shared memory ≤ 64 KiB（launch 前检查）；warpSize=64（warp mask
   用 64 位）；无内联 PTX；无 `__dp4a`；`__HPCC_ARCH__==1000`；warp 数上限 16
   （32 warps/2048 线程 launch 报 9）。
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
9. **include 解析器 header digest 按 runtime 缓存（上游契约，2026-12-24 实证）**：
   修改 tracked header 后同一 Runtime 的 `cache_key` 不变——测试/工具侧须**重建
   Runtime** 才能观察新 digest（B5 测试初版因此误报 FAIL；上游 README 亦明示
   "recreate the runtime after changing tracked header files"）。
10. **Python 路由 TFLOPS 波动（2026-12-24 实测）**：deep_gemm `backend='deepjit'`
    路由 4096³ 两批次实测 71.6–115.7 TFLOPS（C++ 直调 115.5 同档为上限）——波动源为
    共享机 CPU 负载下的 host 侧分发开销，非 kernel 差距；性能报告须记录测试时主机
    负载口径。

## 分支等价比对方法（版本线验证，2026-12-24 实践）

自研迭代版本线（非上游 tag）的等价比对三步法：

1. **树 SHA + 祖先关系**：git fetch 后逐分支 `rev-parse <branch>^{tree}` 比对 +
   `merge-base --is-ancestor` 核实——同 commit/同 tree 记「树等价，由 X 覆盖」；
   线性祖先链记「代码含于 main 历史」。
2. **差异代码面分类**：`diff --name-only` 过滤文档面（README/docs/svg）——仅文档差异
   记「代码覆盖注明」；代码树不同者进真机独立测试。
3. **真机独立冒烟**（代码树不同者）：每分支 worktree 构建 `tests/test_backend.cpp`
   （JIT 链冒烟，全版本线同一 blob）+ `bench_deepgemm_cpp`（GEMM 数值对拍），
   分支持有 GPU 锁；结果入 branch-logs。

本仓结论：10/10 分支覆盖齐全——v0.1.3≡v0.1.2、v0.1.9≡main（树等价）；v0.1.6 对
v0.1.5 仅文档差异（代码覆盖 + 补直接证据）；其余 7 分支真机独立测试全 PASS。

## 编译

```bash
htcc -offload-arch=native ...                          # kernel 编译（JIT 运行时同链）
# Python 绑定：-DUSE_HPCC -DUSE_CUDA + torch/c10/hcruntime include 与链接
# （-ltorch -ltorch_cpu -ltorch_cuda -lc10 -lc10_cuda -ltorch_python -l:libhcruntime.so -ldl -lpthread）
```

## 测试与验证（功能测试闭环，2026-12-24）

**一键 runner**：`bash mars/tests/run_all.sh`（构建 taskset 限核降优先级 → GPU flock
排队 → 逐用例 + 磁盘缓存冷热对比 → SUMMARY；退出码 0=全过含允许 SKIP）。
**Runner 可复现门禁**：runner 写完/改动后必须实跑验证（相对路径对仓库结构自检）。

测试套件（mars/tests/）：

- `test_jit_contract.cpp`（T1–T7）：JIT 全链 / kernel 名契约（含错误 tag 负例）/
  内存缓存 / smem>64KiB host 侧拒绝 / warp 上限（32 拒 16 过）/ 编译选项 digest /
  冷-热编译计时；
- `test_api_surface.cpp`（B1–B6）：compile_without_load→load / 设备查询 / 显式 stream /
  lazy jit / include 解析 digest 敏感性（注意经验 9）/ 编译选项透传（extra_htcc_flags、
  with_debug_info）；
- `test_attention_jit.cpp`（A1–A4）：注意力 kernel JIT 链 + CPU fp32 参考对拍 + TFLOPS 冒烟；
- `test_python_integration.py`（P1–P7）：deep_jit 扩展正确性（vs fp32 参考）/ 6 类非法
  输入契约 / deep_gemm 后端解析语义（auto 回落 + 显式 hctlassEx 报错）/ deepjit 路由数值 /
  不合格形状回落 / TFLOPS 冒烟 / **平台基线对拍（vs torch BF16 matmul = hcBLAS 路径）**。

四态覆盖（mars/reports/）：算子 8/9 支持（88.9%，1 不支持=硬件 async copy 有意裁剪）；
函数 API 17/18 支持（94.4%，1 不支持=get_jit() 透出有意裁剪；1 初判不支持待深挖=
cooperative，不计入分母）。

真机数据（最终轮）：冷编译 521.2 ms → 磁盘缓存 1.9 ms（~274×）→ 内存缓存 ~48–66 µs；
GEMM maxdiff 0.015625/0.03125（BF16 精度级）；dispatch 4096³ 115.5 / 8192³ 120.5 /
4096×4096×14336 117.4 / 2048×7168×2048 97.0 TFLOPS；注意力 maxdiff ≤0.000289、
fa2_deepjit_128 @4096 h32 15.9 TFLOPS；GEMM 基准 4096³ 115.2 / 8192³ 121.0 /
4096×4096×14336 116.5 / 2048×7168×2048 95.9 TFLOPS（迭代史）；同机对照 hcBLAS 194.5 /
hctlassEx 193.7 / hcTriton 84.9 / mma_perf 指令峰值 239；注意力 FA3 124.3 / FA2 90.6 /
SDPA 90.1 / hcTriton 31.3 / fa2·fa3-DeepJIT 15.8–16.0 / TileLang 7.2 TFLOPS。

## 已知限制 / 边界

- **注意力内核为实验性质，未达生产质量**（与 FA3 差距约 7.8×：无 cp.async 四阶段流水、
  每 N tile 3 次 __syncthreads）；**GEMM 路径是生产交付物**；
- 上游 CUDA/Ascend 后端的编译期校验逻辑未完整复现（nvcc/clang 专属项已裁剪）；
  JSON 属性映射、post_hook、PTX/SASS 转储未实现（上游 CUDA 专属面）；
- 64 KiB smem 上限；warp 数上限 16（32 warps launch 报错）；
- 仅支持 -O/-use-fast-math/-g/extra flags/arch；
- 无 GIL 纯 C++ 场景用 `-DDJ_DISABLE_GIL=1`；
- cooperative 启动：host 侧选项存在，设备端 cooperative-groups 支持面待深挖（KI-9）；
- Python 路由 TFLOPS 受主机 CPU 负载波动（经验 10）。

## 更新说明

- 2026-12-22：v0.1.0–v0.1.9 十次迭代线发布（后端移植 → GEMM 调优 → 注意力 → 整合归档）；
  维护技能建立。
- 2026-12-24：功能测试闭环批次——mars/tests/ 四套件（T/B/A/P）+ 一键 runner + 四态清单
  （ops 8/9、api 17/18）+ 分支等价比对矩阵（10/10 覆盖）+ README 中英双版 + mars/ 目录
  规范全套；新经验：include 解析器 header digest 按 runtime 缓存（经验 9）、Python 路由
  TFLOPS 负载波动（经验 10）、分支等价三步法。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准；kernel 依赖 htcore1000 能力面（warp 64 / 无内联 PTX /
smem 64KiB），换架构世代须重验 async copy 与对齐约束。

## cooperative ⏳ 定界（2026-12-26 探针：双缺口环境/接口定界）

- **host 侧选项在位**（options.hpp cooperative optional + kernel.hpp
  CU_LAUNCH_ATTRIBUTE_COOPERATIVE 属性路径）；**设备侧 cooperative-groups 未实证**。
- **C++ 轨构建阻塞**：deep_jit/backend/hpcc/stable_torch_utils.h 需
  torch/csrc/stable/accelerator.h——机器全部 venv（fa/omni030/sglang）torch 均无
  stable ABI 头 → C++ harness 不可构建（环境缺口，非移植缺陷）。
- **Python 轨未透出**：python_api.hpp 无 cooperative 暴露 → Python 集成面不可探。
- 定界结论：KI-9 cooperative = **环境/接口双缺口**（torch-stable 头缺失 + Python API
  未透出），待 torch-stable 头提供或 Python API 扩展后真机实证；不硬做。

## 待验证 / 已知缺口

- [ ] cooperative 启动设备侧支持面（KI-9）：构造最小 cooperative-groups 探针验证
  hcModuleLaunchKernelEx + 设备同步语义（htcore1000 / SDK 3.10.2.6 口径）。
- [ ] Python 路由 TFLOPS 波动的定量归因（host 分发 vs GPU 时钟）：固定 CPU 负载档
  （taskset 隔离）复测 4096³ deep_gemm deepjit 路由，确认 71.6–115.7 区间的主导因子。
- [ ] 硬件 async copy stride 缺陷（KI-1）后续 SDK/驱动版本是否修复：换 SDK 批次时以
  kernels/archive/async_pad 探针复验（修复则可重启四阶段流水调优，预期对齐 hctlass 级）。