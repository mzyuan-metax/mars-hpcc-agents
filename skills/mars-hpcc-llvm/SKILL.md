---
name: mars-hpcc-llvm
description: 维护 llvm-mars 仓库（LLVM/MLIR + HPCC 方言扩展层 → Mars HTHPCC，三版本线）：源码线=上游固定 commit + layer/patch/recipe 重建（GPUToHPCC 契约重建三支柱法）、triton-3.9 编译依赖线（预编译包 + checked-in .inc）、二进制包版本线；跨代纪律（22-git 与 24-git 工具链与树必须同代）。触发词：llvm-mars 维护、LLVM Mars、HPCC 方言、GPUToHPCC、mlir-opt HPCC、triton LLVM_SYSPATH、MLIRHPCCDialect。
---

# mars-hpcc-llvm —— llvm-mars 仓库维护

> 维护 `mzyuan-metax/llvm-mars`——LLVM/MLIR + HPCC 扩展层（方言定义 + HTCore 内建 +
> GPUToHPCC 转换 + 方言库粘合），是 triton-mars / flagtree-mars 等下游的
> LLVM/MLIR 底座。**三版本线**：

## 仓库与发布约定

| 版本线 | 分支/tag | 形态 |
|---|---|---|
| 源码线 | `source` / tag `v24.0.0-b010a18d-source` | layer + patch + recipe 在库（基线=上游固定 commit 永久可得）；完整移植树=Release 附件 |
| 编译依赖线 | `triton-3.9` / tag `v24.0.0-b010a18d` | 预编译包 + checked-in `.inc`（triton-mars 3.9 消费形态） |
| 二进制包线 | `main` / `3.10.2.6` / tag `v3.10.2.6` | 厂商工具链包形态（mars_llvm 开发包分发副本） |

- **Mars 版本标识（按线分列，§3 约定 `<框架名称><框架版本>-hpcc<SDK版本>`）**：
  - 源码线 / 编译依赖线：`llvm24.0.0-b010a18d-hpcc3.10.2.6`（24-git 基线；
    tag `v24.0.0-b010a18d-source` / `v24.0.0-b010a18d`——同标识、形态不同：
    源码线=layer/patch/recipe 在库，编译依赖线=预编译包 + checked-in `.inc`）；
  - 二进制包线（`main` / `3.10.2.6` 同提交）：`llvm3.10.2.6-hpcc3.10.2.6`
    （包名 `mars_llvm3.10.2.6`；tag `v3.10.2.6`；仓内唯一载体 = 该仓 AGENTS.md §1，
    README 不承载——§5.2 红线）。
- 基线：上游 llvm-project @ `b010a18d2b648cab83c83967ff26b8fde11acdc6`（2026-08-03，
  tarball sha256 见 MANIFEST）——**纯上游零修改即基线**；移植 = 扩展层叠加
  （83 行 patch + 8 个新文件，可 review）。
- 工作树：dsh-space `llvm-mars-work/source-branch/`。

## 依赖关系

**下游**：triton-mars（3.9 线 LLVM_SYSPATH 消费 checked-in .inc 形态）、flagtree-mars。
**上游参照**：厂商工具链包（二进制包线 mars_llvm 包）——声明式源（.td/.h）回收出处。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-triton` | 直接下游（LLVM_SYSPATH 消费方） |
| `mars-hpcc-flagtree` | 下游（同源三方合并） |

## 移植经验（素材出处与重建路径——核心资产）

1. **扩展层出处**：
   - `HPCCOps.td` / `HPCCDialect.h` / `GPUToHPCCPass.h` / `IntrinsicsHTCore.td`：
     自厂商工具链包回收的声明式源——与 triton-mars main 树
     `third_party/mars/include/mlir/Dialect/LLVMIR/` **逐字节一致**（sha256 核验）；
   - `HPCCOps.cpp`（方言库粘合）：derived from triton-mars
     `third_party/mars/lib/HPCCDialect/HPCCOps.cpp`（含从 3.6 版
     `libMLIRHPCCDialect.a` 错误串与反汇编重建的 verify 实现，出处在文件头注释）；
   - `GPUToHPCC.cpp`：**契约重建实现**（非厂商源恢复——厂商源不存在）。重建三支柱：
     ① 厂商 `libMLIRGPUToHPCCTransforms.a` 符号面取证（13 个 HPCC op 构造 + 4 个导出函数）；
     ② 厂商 `mlir-opt --convert-gpu-to-hpcc` **oracle 行为校准**（gpu.barrier→hpcc.barrier、
     math.sqrt(f32)→llvm.call @hc_math_func_sqrtf 等逐一对照）；
     ③ 上游 `LowerGpuOpsToNVVMOps.cpp` 同构范式。
     math→`hc_math_func_*` 映射表 12 op（sqrt/sin/cos/exp/log/log2/log10/floor/ceil/
     round/tanh/erf × f32/f64）全部经 oracle 逐一校准。
2. **生成物策略**：11 路 `.inc` 源码线不 checked-in（上游惯例，CMake 块构建时再生；
   再生正确性已验证——与厂商产物 11/11 逐字节一致）；triton-mars 消费形态
   （checked-in .inc）在 `triton-3.9` 分支。
3. **跨代纪律（重要教训）**：厂商工具链 = LLVM 22.0.0git；源码线基线 = 24-git。
   方言 `.td` 跨代稳定实证 = tblgen 再生逐字节一致；但 **22-git llvm-tblgen 读不懂
   24-git 的 ValueTypes/SDNodeProperties 新构造**（IIT_RetNumbers 报错实证）——
   **工具链与树必须同代**。

## 编译

```bash
./apply_port.sh <pristine-tree>                                  # ① 叠加扩展层
cmake -S <pristine-tree>/llvm -B <build> -DLLVM_ENABLE_PROJECTS=mlir -G Ninja
ninja -C <build> MLIRHPCCDialect intrinsics_gen                  # ② 方言库 + 内建表
ninja -C <build> MLIRGPUToHPCCTransforms                         # ③ GPUToHPCC 转换库（可选）
```

## 测试与验证

- tblgen 再生 vs 厂商产物逐字节比对（11/11）；
- `mlir-opt --convert-gpu-to-hpcc` oracle 行为对照；
- 下游消费验证：triton-mars 3.9 以本树为 LLVM_SYSPATH 全量构建 + 真卡 kernel。

## 已知限制 / 边界

- GPUToHPCC 为契约重建（行为对齐 oracle，非厂商源逐行恢复）；
- 内建 lowering 等更深层能力仍厂商请求（README/登记口径）；
- 基线 commit 固定——上游新版本需重新走 layer/patch 叠加流程。

## SDK 兼容

二进制包线随 SDK 版本走（tag v3.10.2.6）；源码线/依赖线与 LLVM 代际绑定——
换 LLVM 大版本须重新验证 tblgen 兼容性与方言 .td 跨代稳定性。

## 功能测试闭环（2026-12-25，§5A）

- **契约 runner**：`bash mars/tests/run_all.sh`（CPU-only：mlir-opt 在位 + hpcc 方言注册 +
  `--convert-gpu-to-hpcc` pass + arith roundtrip；`MLIR_OPT` 注入双二进制）；真机双二进制
  （mars_llvm 包线 + triton 3.9 内置线）**ALL PASS**。
- **gpu2hpcc 定界 ⏳**：pass 部分转换契约（gpu.return 不在 legalization 集）；完整
  launch 上下文样本未定 → 不计分母。bring-up 坑：gpu.container_module 属性须挂外层
  builtin.module。
- 四分支镜像口径：main/3.10.2.6 同提交线；source/triton-3.9 独立克隆 fetch 后镜像 mars/。

## 性能优化波次（2026-12-25 轮 #7 已闭环）

- **mars/PERF.md 台账在位**（工具链时延面）：mlir-opt 启动 **9.70 ms** + 104-op
  roundtrip **10.07 ms**（启动主导小模块 → 批量走单进程/库内嵌）；方言/pass 时延
  矩阵待厂商补全 gpu2hpcc pass 后补。
- 队列位置：#7 已闭环（#6 tvm 执行面 pending wheel/包完整性链在跑）。

## gpu2hpcc 部分转换契约定界（2026-12-26 launch 样本实证）

- **已转换面**：gpu.func kernel 体 → llvm.func（memref ABI struct 解包 lowering；
  hpcc 方言操作在位可用）——无 launch_func 样本转换成功实证。
- **未转换面**：host 侧 `gpu.launch_func` **无 lowering 规则**（"failed to legalize
  operation 'gpu.launch_func' ... explicitly marked illegal"）= 部分转换契约边界
  实证（⏳ 闭环）。
- **验证器前置坑**（入档）：gpu.container_module 属性须挂 **builtin.module**（挂
  gpu.module 上报 "expected attribute attached to builtin.module"）；kernel func 须
  带 `gpu.kernel` 属性（缺失报 "kernel function is missing the gpu.kernel attribute"）；
  容器属性缺失报 "kernel container 'm' is undefined"。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
