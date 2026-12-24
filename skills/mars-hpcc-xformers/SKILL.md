---
name: mars-hpcc-xformers
description: 维护 xformers-mars 仓库（facebookresearch/xformers 0.0.22 → Mars HTHPCC）：native 纯 CPU C++（g++ 直编 XFORMERS_MARS_CPU_ONLY=1 只编 13 个 .cpp）、GPU attention 委派 flash_attn、Triton 核走 hcTriton、cutlass/CUDA 面诚实缺口（参考 wheel 蓝图本身不含）。触发词：xformers-mars 维护、xformers Mars 移植、fmha flash 委派、XFORMERS_MARS_CPU_ONLY、sputnik 核缺口。
---

# mars-hpcc-xformers —— xformers-mars 仓库维护

> 维护 `mzyuan-metax/xformers-mars`（tag v0.0.22）——facebookresearch/xformers 0.0.22
> 的 Mars HTHPCC 源码移植（BSD）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/xformers-mars（main 基线 + 0.0.22 版本分支；孤儿单提交，tag v0.0.22） |
| Mars 版本标识 | `xformers0.0.22-hpcc3.10.2.6`（setuptools 规范化 `+xformers0.0.22.hpcc3.10.2.6`，pip install 实测可解析为准） |
| 目标栈 | htcore（X201=htcore1000 / X203=htcore1500） |
| 测试记录 | mars-hpcc-ops 仓库 xformers 目录 |

## 依赖关系

**运行依赖**：Mars 版 torch；**flash_attn ≥ 2.6**（GPU attention 委派）；hcTriton（Triton 核）。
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
| Triton 面 | **hcTriton 直移植** | 实测可用 |
| cutlass/CUDA 面 | **不移植（诚实缺口）** | cu-bridge 无 PTX 指令级翻译、SDK cute 为 assert 桩的架构性不兼容先例；且**参考 wheel 蓝图本身不含这些核**——其 GPU attention 即委派 flash_attn |
| CPU 面 | g++ 直编 | `XFORMERS_MARS_CPU_ONLY=1` 门控只编 CPU 子集（13 个 .cpp） |

1. **Python 面完整保留**：含对参考 wheel 的 6 处 Python 适配的逐字复刻（AGENTS.md §5/§7）。
2. **native 扩展为纯 CPU C++**（g++ 编译，无设备代码）。
3. **GPU attention 经 flash_attn 包委派**（xformers.ops.fmha.flash，需 flash_attn ≥2.6）。
4. 原生重写先例（sage/sparge/hstu 范式）本次未采用——蓝图范围外。

## 编译

`XFORMERS_MARS_CPU_ONLY=1` 门控构建（CPU 子集 13 .cpp）；Triton 核运行时经 hcTriton JIT。

## 测试与验证

- Python 面 API 对齐 + CPU 核功能 + GPU attention 委派链验证；
- 参考 wheel 取证结论见 AGENTS.md §7；测试记录入 mars-hpcc-ops 仓库。

## SDK 兼容

CPU native 面随 g++/SDK 头走；hcTriton 面随 triton 栈走；换 SDK 重跑委派链与 CPU 核验证。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
