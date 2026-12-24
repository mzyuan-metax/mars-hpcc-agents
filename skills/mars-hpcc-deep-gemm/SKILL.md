---
name: mars-hpcc-deep-gemm
description: 维护 deep-gemm-mars 仓库（DeepGEMM FP8/BF16 GEMM + MQA 打分算子库 → Mars HTHPCC，已发布 tag v0.5.0，版本线 0.5.1）：版本线 0.5.0=厂商参考包自有线（上游谱系 1.0.0→2.x 无 0.5.0，git log -S 全史核实）、移植基线=厂商集成对应的上游功能代际（2.6.x–2.9.x API 面）、纯 Python wheel（PyTorch tensor core 路径无 JIT 无 native）、FP8 硬件门控双口径（API 软件执行可用 + 硬件加速缺口分列）、FP4-only 入口诚实门控、mars/tests/ 功能测试闭环。触发词：deep-gemm-mars、DeepGEMM Mars、FP8 GEMM 移植、MQA logits、fp8_gemm_nt、FP8 硬件门控。
---

# mars-hpcc-deep-gemm —— deep-gemm-mars

> deepseek-ai/DeepGEMM（FP8/BF16 GEMM + MQA 打分算子库，MIT）→ Mars HTHPCC 源码移植。
> **状态：已发布**（mzyuan-metax/deep-gemm-mars，tag v0.5.0，12-20 核实；
> 版本线 0.5.1 = v0.5.1 分支 DeepJIT 后端集成 + main 功能测试闭环）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/deep-gemm-mars（main + v0.5.0 版本分支（与 tag 同名）+ v0.5.1 分支） |
| Mars 版本标识 | `DeepGEMM0.5.0-hpcc3.10.2.6`；0.5.1 起 `DeepGEMM0.5.1-hpcc3.10.2.6`；wheel 实测形态 `deep_gemm-0.5.1+deepgemm0.5.1.hpcc3.10.2.6-py3-none-any.whl`（大写归一小写、连字符归一点，pip install/show 实测一致）；`__init__.__version__` 须与 wheel 版本线同步（0.5.1 线已对齐） |
| 目标栈 | htcore（X201=htcore1000 / X203=htcore1500） |
| 工作树 | dsh-space `deepgemm-mars-work/deep-gemm-mars/` |
| 分支等价规则 | git fetch 后逐对 `git diff --stat` + tree SHA 比对；main vs v0.5.1 = 仅文档差异（代码树逐字节一致，main 测试覆盖 v0.5.1 代码）；v0.5.0 vs v0.5.1 = 代码差异（DeepJIT 后端 6 文件）→ 分别测试 |

## 依赖关系

**执行层**：PyTorch（hcBLAS backing）tensor core 路径——**无 JIT 编译、无 native 扩展**
（纯 Python wheel，py3-none-any）。可选后端：`hctlassEx`（厂商 INT 原生包，可导入时
承担 INT8 调度）、`deep_jit`（deepjit-mars 扩展，`backend='deepjit'` BF16 GEMM 路由）；
两者未安装时 auto 回落 torch_bf16（**显式请求未安装后端 = RuntimeError，不静默降级**；
auto/None 与形状/dtype 不符才回落——2026-12-24 实测口径）。
**技能依赖**：`mars-hpcc-github`（发布规范）、`mars-hpcc-offline-build`（取证方法论）、
`mars-hpcc-transformer-engine`（FP8 门控口径互证）。

## 移植经验（版本线考据——重要教训）

1. **版本 0.5.0 = 厂商参考包的自有版本线**：上游仓库历史中**不存在 0.5.0**
   （上游谱系 1.0.0 → 2.x；经 `git log -S"0.5.0"` 全史核实）——移植版本线以厂商参照包为准，
   不可想当然按上游 tag 对齐。
2. **移植基线 = 厂商栈集成代码对应的上游功能代际**（2.6.x–2.9.x API 面）：
   `fp8_gemm_nt` recipe 接口、`fp8_m_grouped_gemm_nt_masked` 别名、mqa logits 家族、
   `tf32_hc_prenorm_gemm`、`transform_sf_into_required_layout`、mega_moe 家族名称
   + 厂商扩展面（backend 调度 kwarg、`workers_per_sm`、INT8/BF16 mqa logits 变体、
   INT8 paged sparse schedule）。
3. **厂商 wheel 不可得**（三查记录：全盘检索/运行时镜像探测/公开渠道）→ oracle 轨 =
   厂商栈集成代码契约语义（test_contract 88 API 名复现）+ 上游移植参考实现 + FP32 反量化参考。

## FP8 硬件门控口径（核心经验，与 transformer-engine 批互证）

当前代 Mars GPU 无 FP8 tensor core（htcore1600 世代能力）+ 离线工具链无 PTX 指令级
翻译。**两种诚实口径并存，按契约层性质选择**：

- **TE 批口径**（契约要求硬件语义）：FP8 家族显式门控 `is_*_available()=False` + 硬件原因；
- **本包口径**（契约=block-scale GEMM 数值语义，可由软件满足）：**FP8 API 面可用** =
  精确反量化（E4M3/E5M2 ⊂ FP32/BF16 无损）+ BF16/FP32 matmul + FP32 累加；
  **FP8 硬件加速不支持**单独登记为硬件缺口（四态清单「不支持」项，原因=硬件门控）。
  即「FP8 功能支持」与「FP8 硬件加速不支持」**不得混同**——四态清单分列。
- 判据：语义轨 vs FP32 反量化参考（`torch_fp32` < 1e-6 实测达 0.00e+00 bit-exact、
  `torch_bf16` < 3e-2）；量化轨 vs 原始 BF16 matmul（< 1e-2）。
- 实证支撑：fp8 设备张量（e4m3/e5m2）+ 设备内 cast + uint8 位视图可用；
  `torch._int_mm` 可用——反量化执行路径安全前提成立。

## FP4 静默别名坑（v0.5.0 线教训，main 已修复）

**现象**：`fp4_gemm_nt`/`m_grouped_fp4_gemm_nt_*` 为 FP8 实现的静默别名；packed FP4
操作数（int8 payload，K/2 列）被按 FP8 数值解释——**不报错、输出有限但数值完全错误**
（真卡探针 max-rel 683.8）。**根因**：`check_not_fp4` 对 plain int8 放行（INT8 硬件
支持，无法从 payload dtype 区分 FP4）→ FP4 检测必须做在**入口名级**。**修复口径**：
FP4-only 入口名（fp4_gemm_*、m_grouped_fp4_*、cublaslt_nvfp4_*）显式
`HardwareGapError`；`fp8_fp4_gemm_*` 主实现保留（fp8_gemm_* 是其别名，消费面在用）。
**普适教训**：操作数格式靠名字/类型分派的库，合并实现时**每个别名面都要过一遍门控
归属**——「能跑」不等于「跑得对」，静默误算比报错危险。

## 功能测试闭环（mars/tests/，2026-12-24 规范 v2 口径）

`mars/tests/run_all.sh` 一键运行（HPCC_PATH 自动 export + flock GPU 排队 +
`CUDA_VISIBLE_DEVICES` 选卡 + 日志落盘 `mars/tests/logs/<时间戳>/` + PASS/FAIL 汇总；
`--bench` 附带性能观测）：**main 6 套件 ALL PASS / v0.5.0 独立树 5 套件 ALL PASS**。

| 套件 | 覆盖面 |
|---|---|
| test_gemm | FP8 E4M3/E5M2 × 4 向 × 3 shape × 2 backend 双轨 + epilogue + BF16 4 向 + grouped（contiguous/masked 零填充断言）+ einsum 4 表达式 + 门控面 |
| test_attention | MQA logits 家族：FP8/BF16/INT8 × prefill/paged（bit-exact）+ Triton shim 等价 + paged sparse 往返不变量 |
| test_utils | 量化原语往返（FP8 < 1e-2、FP4 < 5e-2）+ UE8M0 打包 + no-TMA 布局 + 运行时配置 + locality |
| test_hyperconnection | prenorm GEMM 误差补偿（1e-13 级，TF32 开/关双环境） |
| test_contract | 厂商集成调用形态复现（sglang/vllm 契约）+ 88 API 名存在性 |
| test_mars_platform（新增） | 后端解析语义（auto/显式不可用报错/无效名）+ FP8 软件执行诚实性探针 + FP4 入口门控 + MegaMoE 家族 11 项 + epilogue/locality/运行时状态 |

四态覆盖率清单：`mars/reports/ops-coverage.md`（算子 21/32 = 65.6%）、
`mars/reports/api-coverage.md`（函数 API 76/105 = 72.4% + 2 初判待复测）。
计数口径：别名入口合并计、门控面计一条、初判不支持不计分母。

## 性能观测口径（PERF.md 素材，真实绝对值）

GPU1 空闲窗口、torch 2.13.1+hpcc3.10.2.6、CUDA events warmup+median（2026-12-24）：
bf16_gemm_nt LLM 形（4096×7168×7168）187.5 TFLOPS / 8192³ 213.2（时钟波动区间
~187–201，单次运行内口径一致）；fp8_gemm_nt[torch_bf16] 4096³ 50.2（语义轨
4.54e-6）/ LLM 形 63.5——FP8 软件路径 ≈ BF16 原生 27–34%（反量化开销）；
fp8[torch_fp32] 20.6（语义轨 0.00e+00）；fp8_mqa_logits prefill（seq512/kv4096/
h32/d64）1.559 ms；tf32_hc_prenorm 7.3 TFLOPS。**注意**：bench 脚本记录设备名须
脱敏（torch device name 含 X 系型号 → 泛称 Mars GPU，禁串红线）。

## 已知坑（实测累积）

1. mars torch `.view(torch.float32)` 保留 size-1 尾维 → `contiguous().reshape()`；
2. mars torch `.view` 对非连续切片宽容（行为不可依赖）→ 同上；
3. fp32 matmul 跨调用非确定（~1e-7）→ epilogue 断言门控 1e-4、语义轨 1e-6 稳过；
4. `from .testing import *` 遮蔽 `utils` 包 → 不星号导入 testing；
5. TF32 开/关双环境 prenorm 均 1e-13（误差补偿自稳，调用方无需管理全局状态）；
6. einsum `bhr,hdr->bhd` = per-head 批量 matmul（torch.einsum 直译）；
7. GPU1 外部负载窗口（vllm 服务）→ 队列创建挂起 `htkwCreateQueueBlock timeout`：
   **排队等待勿抢卡**，延迟探针（等空闲自动执行）是共享机正确姿势；
8. MQA logits 压缩窗口输出含 -inf 填充（`clean_logits=True` 语义）→ 断言用
   「每行有限列数 ≥ 最小窗口」而非 isfinite。

## 测试与验证（verify 口径）

- 真机 GEMM/MQA 打分验证数据见工作树 AGENTS.md §7/§7.1（2026-12-24 闭环：
  main 6/6 + v0.5.0 5/5 + FP4 探针 + bench）；
- wheel 构建安装：`python setup.py bdist_wheel` → 隔离 venv
  `pip install --no-index --no-deps`（不动平台栈 fa-venv；运行 = 平台 torch +
  PYTHONPATH 暴露 venv site-packages）。

## 发布状态

- ✅ 已发布：deep-gemm-mars tag v0.5.0（12-20 核实）；版本线 0.5.0（厂商参考包自有线）已落地；
- ✅ v0.5.1 分支：DeepJIT 后端集成（代码与 main 一致，仅文档差异）；
- ✅ main 功能测试闭环 + FP4 诚实门控修复 + mars/ 目录规范件齐（2026-12-24）。

## 待验证 / 已知缺口

- [x] ~~`init_dist`/`uneven_all_gather` 单 rank 退化探针复测~~：**已验证（2026-12-24）**——卡空闲窗口 `DIST-PROBE-OK`（world=1 逐位一致）；转支持 ⬆️（api-coverage 78/107 = 72.9%）。教训：共享机外部负载窗口的验证失败 ≠ 能力缺口，延迟探针（等空闲自动跑）是正确姿势
- [ ] v0.5.0 线 FP4 静默别名是否回填修复：已发布 tag 重写式修复需单独决策（当前口径：不回填，KNOWN-ISSUES #1 记录 + 调用方指引 main/v0.5.1+）
- [ ] hctlassEx / deep_jit 扩展安装后的后端调度全路径复验（当前窗口两扩展均未安装，auto 回落 + 显式报错语义已实证；原生 INT8 调度路径未实证）
- [ ] hcTriton 原生 kernel 路线（FP8/INT8 面性能调优候选）：契约层定位已定，性能工作属后续
- [ ] 上游 2.x 线新 tag 追踪：API 面增量评估按 UPSTREAM-TRACK.md 约定（不自动移植 tag 分支）
