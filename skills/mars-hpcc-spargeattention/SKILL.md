---
name: mars-hpcc-spargeattention
description: 维护 spargeattention-mars 仓库（SpargeAttention 2.0.1 块稀疏量化注意力 → Mars HTHPCC）：hcTriton 融合量化器（厂商代码逐行保留）+ htcore 原生重写内核、均值池化/余弦相似度/top-cdf 块选择管线、厂商 .so 仅 Arch1000 符号、NHD-only 断言与 head_dim padding 契约；功能测试闭环（mars/tests 六步一键 runner + 块选择管线逐环节对拍 + 尾块未定义面 KI-SP08）。触发词：spargeattention-mars 维护、SpargeAttn Mars、块稀疏量化注意力、spargeattn_qk_int8_pv_fp16、top-cdf 块选择。
---

# mars-hpcc-spargeattention —— spargeattention-mars 仓库维护

> 维护 `mzyuan-metax/spargeattn-mars`（tag/Release v2.0.1）——SpargeAttention
> （块稀疏量化注意力：均值池化/余弦相似度/top-cdf 块选择 + INT8-QK + FP16-PV；
> thu-ml/SpargeAttn，Apache-2.0）→ Mars HTHPCC。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/spargeattn-mars（tag v2.0.1） |
| Mars 版本标识 | `spargeattention2.0.1-hpcc3.10.2.6`（`SPARGE_LOCAL_VERSION` 可覆盖；setuptools local 段 `-`→`.` 规范化，wheel 文件名实测可解析） |
| 目标栈 | htcore1000（64-lane warp、16x16x16 原生 MMA、64KB smem/block）；SDK 3.10.2.6 + torch 2.13 + Python 3.12 |
| 工作树 | dsh-space `sparge-mars-work/spargeattention-mars/` |
| 分支 | main + 2.0.1（版本分支；两分支同 SHA 树一致——git fetch 后 `git diff --stat` 记证据） |

## 依赖关系

**运行依赖**：Mars 版 torch；hcTriton（融合量化器）；hctlass（cute 内核底座）。
**移植参照**：厂商预编 wheel `spargeattention-2.0.1+mars3.10.2.6torch2.13`
——仅作目标形态参照。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-sageattention` | 同族范式（量化注意力 htcore 重写路线，取证方法论同源） |
| `mars-hpcc-flash-attention` | cute 底座范式来源 |
| `mars-hpcc-offline-build` | 厂商 wheel 取证四件套 |

## 移植经验（路线决策与证据）

**决策：Triton 量化器（hcTriton，厂商代码逐行保留）+ htcore 原生重写内核。**

1. **厂商参照 wheel 取证四件套**（解包读契约 / nm -D 符号形态 / 隔离 venv oracle
   同输入对比 / 边缘语义探针）：
   - Python 5 模块（~21.7KB）：`spargeattn` 接口（**NHD-only 断言 + head_dim
     padding 逻辑**）、`spargeattn_qk_int8_pv_fp16`（quantize → block-map → 单绑定）、
     融合 Triton 量化器（`triton_bmm_pool_sim_simmean_fuse_quant`：块均值池化 +
     行 L2 归一 + 余弦 Gram 相似度 + sm_scale 烘焙 + per-block int8 量化一体）、
     块选择（pooled-score softmax → top-(topk·nk) ∪ 低相似块 ∪ causal ∪ sink）、logger；
   - 原生 `.so`（1.77MB）：单 pybind `qk_int8_sv_f16_accum_f32_attn`；
     `Flash_fwd_sparge_params` + `run_sparge` + `Flash_fwd_kernel_traits<...>`
     ——厂商基于 flash-attention-mars 类 cute 底座 + hctlass 的重写（与 sageattention
     厂商 wheel 同族范式）；**仅 Arch1000 符号**（nm -D 实测：Arch1000 116 处、
     Arch1500/1600 零——test_vendor_so.py 固化为回归门禁）。
2. **上游 kernel 范式勘察**：`csrc/qattn/` 手写 PTX MMA 内核——与目标执行模型
   架构性不兼容（同族先例结论）。
3. **Triton 量化器逐行保留厂商实现**（hcTriton 可编译）；原生内核 htcore 重写。

## 编译

cu-bridge 链 + hctlass cute 内核编译；口径见工作树 AGENTS.md（构建节）。
htcc 拒绝 `-gencode`/`--expt-*`/`--use_fast_math`/`--threads`（torch 注入项由
cu-bridge 翻译）；无 `__grid_constant__`（参数传值）。

## 测试与验证（功能测试闭环，2026-12-25 定版）

**一键入口**：`bash mars/tests/run_all.sh`（六步：env_probe / track1 /
pipeline_ops / api_contract / vendor_so / oracle_grid；flock GPU 排队、
HPCC_PATH 自动 export、厂商 venv 缺失自动 SKIP、相对路径自检 rc=2 防呆、
SUMMARY + rc）。分步用法/门控容差/结果判读见仓内 `mars/docs/TESTS-USAGE.md`。

| 层 | 内容 | 口径 |
|---|---|---|
| 轨 1（track1，136 项） | 主网格 20 配置 + 边缘（head_dim 路径/GQA+LSE/per-head 张量/identity-V/空行/pvthreshd 边界/确定性/绑定门控） | vs 反量化精确稀疏参考（同一融合量化器产出）：out ≤5e-3、LSE ≤2e-3、+inf 行模式全对；稠密 fp32 为信息项 |
| 管线逐环节（pipeline_ops） | A 均值池化（fp32 累加 vs torch）/ B 余弦 flags（满块全等；**尾块未定义面信息上报**）/ C int8 值全等 + 尺度 ≤1e-6 / D top-cdf mask vs 独立 torch 参考全等（topk/causal/sink/GQA 5 配置 + 结构性质）/ E 原生内核直绑 vs 精确整数收缩参考 + mask 块丢弃语义 | 真卡逐环节对拍 |
| API 契约（api_contract，35 项） | 5 模块可调用面/版本/logger + NHD-only 断言 + head_dim padding 契约（D≤64 报错文案逐字/D>128 ValueError/D=96 pad→切回）+ return_lse 条件返回 + 绑定门控（mask bool/pvthreshd 标量/GQA 整除双层/末维连续）+ per-head 张量超参 + smooth_k/sm_scale/sink/causal/quantization_backend | 契约行为逐字/逐形状核验 |
| 厂商 .so 口径（vendor_so，11 项） | Arch1000 符号 >0 且 Arch1500/1600 ==0、pybind/run_sparge/Flash_fwd_sparge_params/kernel traits 符号、厂商模块面一致、行为探针（fp16 dtype/shape） | nm -D + 隔离 venv 探针 |
| 轨 2（oracle_grid，13 配置） | 厂商 oracle 同 seed 同输入 + 偏差归因（oracle_attrib.py 双侧语义参考） | **预期形态**：DEV(expected)=11 + VENDOR-FAIL=2 + MINE-FAIL=0、归因 11/11 ATTRIB PASS（参照缺陷 1/2/4 所致）；仅 MINE-FAIL/归因失败 rc 非零 |

**覆盖率结论**（四态清单 `mars/reports/`）：算子 7/9 = 77.8%、函数 API
6/10 = 60.0%；不支持项原因逐项在案（NHD-only/varlen/反向/LUT 公开路径/
fp8-fp4-int4 硬件与模块面双缺）；无「初判不支持」/「转支持」项。

### KI-SP08：融合量化器尾块低相似 flag 未定义面（已定界）

- **现象**：N % BLK != 0 时尾块 sim flag 跨调用不确定（run1 vs run2 实证）；
  同配置池化/int8/尺度产物仍确定且与参考一致（池化仅对有效行）。
- **根因**：厂商保留代码 `tl.load(..., mask=xmask)` 无 `other`——尾行归一化
  除零/未定义值进入 Gram 求和 → 阈值比较未定义。
- **影响**：尾块「低相似强制保留」分支未定义；实测公开面输出在整个验证网格
  稳定（尾块池化分数有意义，top-cdf 通常已覆盖尾块）。
- **处置**：不修复（厂商代码逐行保留保真）；测试满块 flag 门控 + 尾块信息上报。
- **推广**：凡「厂商 Triton 核逐行保留 + masked load 无 other + 尾块归一化/除法」
  形态的移植项目，应把尾块产物列为未定义面探针项（池化/求和类产物不受影响，
  归一化/除法类受影响——按算子面区分）。

### 测试设计要点（可复用）

1. **HND/NHD 布局核对**：量化器原生 HND、公开 API NHD——测试构造输入后先核对
   张量维度语义再喂参考实现（踩坑：make_hnd 产物再 rearrange 会转置混淆）。
2. **GQA 门控分层**：公开 API 层非整除 GQA 先死于量化器形状（RuntimeError，
   与参照一致）；绑定层整除检查需直绑构造触达——两层分别断言。
3. **末维连续门控构造**：`transpose(1,2)` 不破坏末维连续——要用
   `[B,S,D',H]` 基张量 `transpose(2,3)` 视图（size 不变、末维 stride≠1）。
4. **厂商 .so 口径回归**：nm -D 符号计数（Arch1000 >0 / 1500/1600 ==0）+
   关键符号在位 + 模块面探针，固化为测试防 SDK 换代符号面漂移。

## 更新说明

- v2.0.1（12-20 发布）：量化器逐行保留 + 内核原生重写路线落地。
- 2026-12-25：功能测试闭环定版（mars/tests 六步 runner、逐环节对拍、API 契约、
  厂商 .so 口径、KI-SP08 尾块未定义面定界、README 中英双版、mars/ 目录全套）。

## SDK 兼容

厂商参照仅 Arch1000 符号——htcore1500/1600 行为为自有实现口径；换 SDK 复核
cute atom 面与 hctlass 模板，重跑双轨验证 + test_vendor_so.py 符号口径回归。

## 待验证 / 已知缺口

- [x] 功能测试闭环口径（2026-12-25 落地）：mars/tests/run_all.sh 六步全 PASS
  （track1 136/136、pipeline_ops 全 PASS、api_contract 35/35、vendor_so 11/11、
  oracle 归因 11/11 + 2 VENDOR-FAIL 预期）——已勾选。
- [x] 尾块低相似 flag 未定义面（KI-SP08，2026-12-25 真卡实证：跨调用不确定、
  池化/int8/尺度不受影响）——已定界并勾选。
- [ ] 性能基线与块稀疏收益实测（mars/PERF.md 框架已建、bench_attn.py 待真卡
  回填；HCFLASH 同口径对照可用 flash_attn 2.6.3 wheel）：验证条件 = GPU 空闲
  窗口跑 benchmarks；涉及版本 2.0.1 线。
- [ ] 内核性能调优空间（cp.async 双缓冲/swizzle smem/host dispatch tile 配置/
  split-KV，登记于 PERF.md「基线不是上限」节）：验证条件 = 数值门控回归不劣化。
- [ ] htcore1500/1600 架构符号面：厂商参照仅 Arch1000——自有内核在其他架构的
  编译验证待真机（X203 类）复核。