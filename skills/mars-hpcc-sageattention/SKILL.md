---
name: mars-hpcc-sageattention
description: 维护 sageattention-mars 仓库（SageAttention 2.0.1 量化注意力 → Mars HTHPCC）：Triton 量化器（hcTriton）+ htcore 原生重写内核（hctlass cute）、上游 SM80 手写 PTX MMA 内核架构性不兼容、INT8 量化走 FP16-MMA+FP32 累加精确整数收缩路线（零新硬件依赖）、厂商 wheel 仅作目标形态参照；功能测试闭环（一键 runner + 包/仓一致性门禁 + 厂商契约分层对照）。触发词：sageattention-mars 维护、SageAttention Mars、量化注意力移植、QK INT8 PV FP8、sageattn 绑定。
---

# mars-hpcc-sageattention —— sageattention-mars 仓库维护

> 维护 `mzyuan-metax/sageattention-mars`（tag/Release v2.0.1）——SageAttention
> （量化注意力：QK INT8 量化 + PV FP8/FP16；thu-ml/SageAttention v2.0.1，fa1d103，
> Apache-2.0）→ Mars HTHPCC。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/sageattention-mars（tag v2.0.1） |
| Mars 版本标识 | `sageattention2.0.1-hpcc3.10.2.6`（`SAGEATTN_LOCAL_VERSION` 可覆盖；setup.py 缺省即此标识——新产物一律新标识，旧 `+mars<SDK>torch<ver>` 式只存量不回填） |
| 目标栈 | htcore1000（64-lane warp、16x16x16 原生 MMA、64KB smem/block）/ htcore1500；SDK 3.10.2.6 + torch 2.13.1+mars + hcTriton 3.6 + Python 3.12 |
| 工作树 | dsh-space `sage-mars-work/sageattention-mars/` |
| 分支 | main（上游 main 基线+适配优化，README 中英双版）+ 2.0.1（版本分支，单版英文裁剪）；两分支树等价时一次测试覆盖双分支（记证据） |

## 依赖关系

**运行依赖**：Mars 版 torch；hcTriton（量化器）；hctlass（cute 内核底座）。
**移植参照**：厂商预编 wheel `sageattention-2.0.1+mars3.10.2.6torch2.13`
——仅作**目标形态参照**，非直接使用物。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-attention` | cute 底座范式来源（FA2 2.6.3 类底座） |
| `mars-hpcc-dev-frameworks` | hcTriton 知识 |
| `mars-hpcc-offline-build` | 厂商 wheel 取证四件套方法论 |
| `mars-hpcc-gpu-specs` / `mars-hpcc-dev-cpp` | MMA 能力矩阵 / 设备端 C++（cute 重写底座） |

## 移植经验（路线决策与证据）

**决策：Triton 量化器（hcTriton）+ htcore 原生重写内核（hctlass cute）。**

1. **厂商参照 wheel 解包分析**：Python 5 模块（675 行）量化全走 Triton
   （per_block_int8、FP8 e4m3 量化器）；原生扩展仅 4 绑定（int8-QK/fp16-PV、
   int8-QK/fp8-PV、fp8-QK/bf16-PV、构建标志）。原生 `.so` 符号面：
   `Flash_fwd_sage_params` + `run_mha_fwd` + `Flash_fwd_kernel_traits<...Arch1000/1500>`
   + hctlass cute 模板——厂商基于 FA2.6.3-mars 类 cute 底座 + hctlass 的重写。
2. **上游 kernel 范式勘察**：`csrc/qattn/` 为手写 PTX MMA 内核（SM80 32-lane、
   16x16x32 int8 MMA / 16x16x16 fp16 MMA、cp.async、swizzled smem）——与目标
   执行模型（64-lane warp、16x16x16 MMA、64KB smem）**架构性不兼容**
   （同 flash-moba / block-sparse-attn / flash-attn-3 先例）。
3. **量化路径硬件门控实测（关键洞察）**：INT8 16x16x16 MMA 内建可用但**非必要**——
   **FP16 MMA + FP32 累加对 INT8/e4m3 源给出逐位等价的精确整数收缩**
   （源值在 FP16 中精确可表、FP32 累加无舍入）→ 采用 FP16-MMA 路线
   （复用已验证的 htcore cute 范式，零新硬件依赖）。**本轮复验固化**：轨 1
   53/53（out ≤1.153e-3 门 5e-3）+ FP8 强制 54/54 + 厂商契约对照全对齐。
4. **Python 接口面与厂商参照逐模块一致**：`sageattn` / `sageattn_varlen` /
   `sageattn_fp8` / `sage_attn_cuda` 四绑定 / `is_htcore1600_built`。
5. **Q 尺度粒度自洽（产消一致）**：Q 尺度产出（Python 量化器 BLKQ）与消费
   （内核 128 行组）必须同粒度；厂商参照 fp16 路径自带产消不一致（BLKQ=64 产/
   128 消费），本包修复为自洽（采上游语义）→ 厂商对照 Sq≤64 全对齐、Sq>64
   有意偏离（归因证据链闭合：双侧语义参考探针）。
6. **cute 重写适配点（htcore 特有，跨项目同族）**：64-lane warp 行归约用
   `Partialreduce64`（xor 48/32/16，跨共享同一行的 4 个 lane {r,r+16,r+32,r+48}）
   ——htcore 16x16 fragment 行分布与 NVIDIA m16n8 不同，**不能照搬 NVIDIA quad
   模式**；`convert_layout_acc_Aregs` 在 htcore 为恒等（ALayout==CLayout，PV 的
   A 操作数免重排）；htcc 无 `__grid_constant__`（参数按值传递）；LDSM 仿真仅
   lane<32 → smem 拷贝用 DefaultCopy；`hctlass/arch/hpcc_fp8_tmp.h` 头链有
   `__half` 二义（自带 e4m3→fp16 精确转换规避，含 subnormal 归一化）。

## 编译

cu-bridge 链（nvcc→cucc→htcc）+ hctlass cute 内核编译；htcc 拒绝
`-gencode`/`--expt-*`/`--use_fast_math`/`--threads`（setup.py 已剔除）；
口径见工作树 AGENTS.md / `mars/QUICK_START.md` / `mars/ENV.md`。
限核编译（taskset + nice + MAX_JOBS）；长构建 nohup+setsid detach + 轮询。

## 测试与验证（功能测试闭环）

**一键 runner**：`mars/tests/run_all.sh [--fp8-forced] [--vendor] [--bench]`
（HPCC_PATH 自动 export；相对路径自检 `$HERE/../..`；runner 改动后必须实跑）。

七步结构（本轮全步骤实跑通过）：

| 步 | 内容 | 门 |
|---|---|---|
| env_probe | 环境 + **「安装包 == 仓库树」sha256 一致性门禁**（stale-install 检测，泛化模式） | 7 项 |
| api_surface | 公开 API/签名/缺省值/4 绑定/模块面 | 22 项 |
| ops_int8_grid | INT8-QK+FP16-PV 17 配置网格 vs 反量化精确参考 | out ≤5e-3、LSE ≤2e-3（53 项） |
| api_contracts | 输入校验/varlen 契约/FP8 门控消息/LSE 解析解 | 14 项 |
| ops_fp8_forced | `SAGE_ATTN_FORCE_FP8=1` emulated FP8 路径 | 门 3e-2（54 项） |
| vendor_contract | 厂商参照对照（分层门，见下） | A/B1 硬门 |
| bench | vs FA2 Mars 构建 + SDPA（同 shape/dtype/卡） | 数据入 PERF.md |

**厂商契约对照分层门口径**（目标形态参照的标准对照法）：

- **Part A API 契约（硬门）**：版本/模块面/公开签名/原生绑定名/构建标志/
  设备门控消息**逐字一致**/NotImplementedError 消息一致。
- **Part B 行为（按语义面分层）**：应与参照对齐的面（如 Sq≤64——两种量化粒度
  产出逐位相同）硬门 ≤5e-3 + dtype 一致；**有意偏离面**（如修复参照缺陷后的
  Q 尺度面）为信息项——偏离数值须与归因证据链（双侧语义参考探针）一致且可复现。

**双轨口径**：vs torch/fp32 参考（量化语义分层门：反量化精确参考为语义目标，
fp32 精确参考为信息项=内禀量化误差）+ vs 厂商 wheel（契约+行为）。
`is_htcore1600_built` 门控行为核验（FP8 两路径设备门控消息与参照逐字一致）。

**性能口径**：第一基线 = 平台栈 FP16 注意力路径同口径实测（FA2 Mars 构建）；
本包正确性优先首版**无速度优势**（慢 7–30×，如实记录）；优化空间 6 项已登记
`mars/PERF.md`（基线不是上限；回退条件 = 破坏分层门即回退）。

## 更新说明

- v2.0.1（12-20 发布）：htcore 原生重写路线落地；FP16-MMA 精确整数收缩路线实证。
- 12-25（功能测试闭环工程化）：runner 七步闭环 + env_probe 包/仓一致性门禁 +
  厂商契约分层对照；Q 尺度自洽修复后全量复验（与历史数据逐项一致）；性能基线
  建立（FA2/SDPA 对照）；README 中英双版 + mars/ 全目录。

## SDK 兼容

htcore 世代绑定（Arch1000/1500 kernel traits；htcore1600 走 `is_htcore1600_built`
标志门控）；换 SDK 复核 cute atom 面与 hctlass 模板，重跑双轨验证。
当前验证仅 htcore1000（cap (8,0)）；htcore1500/1600 世代待复核。

## 待验证 / 已知缺口

- [x] **FP16-MMA+FP32 累加精确整数收缩路线**：本轮复验固化——轨 1 53/53
  （out ≤1.153e-3）、FP8 强制 54/54（2.034e-3/2.171e-3 门 3e-2）、厂商契约
  A 11/11 + B1 6/6；INT8/e4m3 源逐位等价成立（htcore1000，SDK 3.10.2.6）。
- [x] **厂商契约对照口径**：A 契约硬门（门控消息逐字一致）+ B 行为分层
  （Sq≤64 硬门 ≤4.88e-4 / Sq>64 有意偏离与归因表逐项一致）——对照法可复用。
- [ ] **性能优化 6 项**（tile 128×64 / cp.async 流水线 / grid 顺序 / split-KV
  带 ATU trap 门控探针 / swizzle / INT8 MMA 原生路径）：已登记 `mars/PERF.md`
  §2，未落地；验证条件 = 各项落地后复跑 bench + 分层门回归。
- [ ] **htcore1500/1600 世代复核**：当前仅 htcore1000 验证；换世代复核 cute
  atom 面 + 重跑双轨（FP8 门控在 1600 世代应放行——需真机确认）。
- [ ] **跨项目晋升候选（平台技能反哺点，②类）**：
  - `Partialreduce64` 行归约模式（htcore 16x16 fragment 行分布 ≠ NVIDIA m16n8，
    quad 模式不可照搬）——本项目 + flash-moba/block-sparse-attn 同族先例
    （≥2 项目计数达标，待晋升 `mars-hpcc-dev-cpp` / `mars-hpcc-gpu-specs`）；
  - FP16-MMA+FP32 累加 INT8/e4m3 精确整数收缩（零新硬件依赖的量化注意力路线）
    ——同上族计数，待晋升 `mars-hpcc-gpu-specs`（MMA 能力矩阵节）；
  - ALAYOUT==CLayout（htcore PV 的 A 操作数免重排）——cute 重写口径，待并入
    `mars-hpcc-dev-cpp`。
- [ ] **泛化规范候选（③类，仅记录）**：env_probe「安装包 == 仓库树」sha256
  一致性门禁（扩展类移植仓通用 stale-install 检测）；厂商契约对照分层门口径
  （API 契约硬门 + 行为按语义面分层）——待提案 `mars-hpcc-github` §5A。
