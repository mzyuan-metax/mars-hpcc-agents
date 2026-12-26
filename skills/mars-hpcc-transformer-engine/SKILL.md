---
name: mars-hpcc-transformer-engine
description: 维护 transformer-engine-mars 仓库（NVIDIA Transformer Engine 2.22 → Mars HTHPCC Python API 契约层）：纯 Python wheel、评估+定界交付（C++ 核心依赖链死路）、Linear/LayerNorm/RMSNorm torch 原语数值等价、FP8 家族诚实硬件门控（本平台无 FP8/FP4 硬件）、Float8Tensor 软件量化存储、torch._scaled_mm 软件 FP8 路径实证。触发词：transformer-engine-mars 维护、TE Mars、Transformer Engine 契约层、FP8 门控、Float8Tensor。
---

# mars-hpcc-transformer-engine —— transformer-engine-mars 仓库维护

> 维护 `mzyuan-metax/transformer-engine-mars`（tag/Release v2.22）——NVIDIA Transformer Engine
> **Python API 契约层**：纯 Python wheel，对齐 TE 公开 API 面的高价值子集；BF16/FP16/FP32
> 路径以 PyTorch 原语数值等价实现，FP8 家族诚实硬件门控。**路线定性：评估+定界交付**
> （完整 C++ 移植不现实；契约层=合格交付的子集形态，先例：deep-gemm-mars /
> flash-attn-3-mars / hstu-attn-mars）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/transformer-engine-mars |
| 上游 | NVIDIA/TransformerEngine v2.22（recipe.py 纯 Python 直移，保留上游头） |
| Mars 版本标识 | `transformer-engine2.22.0-hpcc3.10.2.6` |
| 分发 | 纯 Python wheel（py3-none-any），本地版本段=mars 标识 |
| 分支 | main（基线）+ 2.22（版本分支，树与 main 等价）；发布 tag 与上游同名（v2.22） |
| 工作树 | dsh-space `transformer-engine-mars-work/transformer-engine-mars/`（评估报告 TE_ASSESSMENT.md 同目录） |
| 镜像 | Gitee `gitee.com/mzyuan-metax/transformer-engine-mars`（sync-gitee.sh 一键；main+2.22 双分支同推） |

## 依赖关系

**构建依赖**：无（纯 Python，setuptools ≥ 68）；**运行依赖**：平台栈 torch（**不声明**进
install_requires，保持离线零依赖安装）+ pydantic ≥ 2.0（recipe dataclass 需要）。
**pydantic 离线依赖链**：pydantic-core（平台相关二进制）+ annotated-types +
typing-extensions + typing-inspection≥0.4.4 + pydantic 本身——wheelhouse 备齐 5 件，
缺一即 No matching distribution。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-deep-gemm` | FP8 契约蓝图先例 + 软件 FP8 GEMM 路径（fp8_gemm_nt/grouped） |
| `mars-hpcc-flash-attention` | 注意力委派目标（本平台无 cuDNN-frontend C++ API） |
| `mars-hpcc-gpu-specs` | 硬件门控口径（FP8/FP4 非硬件支持） |
| `mars-hpcc-offline-build` | 离线 venv 部署方法论 |

## 移植经验（核心资产）

1. **路线定性依据**：C++ 核心 libtransformer_engine（~105K LOC C++/CUDA：gemm/
   normalization/cast/fused_attn/fused_rope/permutation/recipe/...）+ `tex` pybind 扩展
   （170 绑定）依赖 cuBLASLt/cuDNN-frontend/CUTLASS（SDK cute SM90 为 assert 桩）/NCCL-EP
   ——完整移植死路；厂商取证：vllm-mars/sglang-mars 树 TE 引用=0，FP8 面全部由
   deep_gemm/sgl_kernel 承接（E8M0 scale 在平台默认关闭）。
2. **契约对齐源**：上游 v2.22 tag 源码——Linear 默认 init `normal_(0, 0.023)`、RMSNorm
   `eps=1e-5`、`Float8Tensor._scale_inv = 1/scale`、`tex.fp8_dequantize` 的
   `value * scale_inv` 语义、quantization.py compute-capability 门控文案。
3. **FP8 硬件门控（核心）**：Mars GPU（htcore1000）无 FP8/FP4 硬件（htcore1600 世代能力）；
   设备报告 CC=(8,0) → 上游 FP8 门控（CC≥8.9）/MXFP8（CC≥10.0）/block-scaled GEMM（CC≥9.0）
   天然判不可用——`is_*_available()=False` 与上游门控契约一致，**非移植缺陷**。
4. **平台软件 FP8 路径（已实证、未接入契约层模块）**：`torch._scaled_mm`（fp8_e4m3fn ×
   fp8_e4m3fn → bf16 可执行）；`deep_gemm.fp8_gemm_nt`/grouped 变体。需要 FP8 GEMM 的
   调用方直接使用上述路径。
5. **离线部署口径**：隔离 venv + `.pth` 只读复用平台栈 torch（不改动平台 venv）；
   重装本 wheel 一律 `--no-deps`（无 --find-links 时依赖解析会中止，已装 pydantic 也不放行）。
6. **rsync 多源摊平坑**：`rsync srcA/ srcB/ dest/` 会把两源内容合并进 dest 根——发布物料
   传输用单源或显式子目录。

## 编译

```bash
python -m pip wheel --no-deps --no-build-isolation -w dist .
```

## 功能测试闭环（mars/tests/，2026-12-24 复测）

`mars/tests/test_te_contract.py` 一键运行（HPCC_PATH 自动注入 + flock GPU 排队 +
CUDA_VISIBLE_DEVICES 指定卡；pytest 兼容）：**39 PASS / 0 FAIL**
（函数 API 25 + 算子等价 10 + 软件量化/GEMM 4）。

覆盖率清单（§5A 口径）：`mars/reports/api-coverage.md`（函数 API 28/40=70%，
不支持 12 项逐条含原因）、`mars/reports/ops-coverage.md`（算子 9/14=64%，
torch 原语等价路径）。目录规范件齐：mars/PROMPT.md、requirements.txt、
scripts/install_deps.sh（离线感知）、README.orig.md（上游 README 备份）。

判据要点：fp32 归一化算子 **bit-exact** vs torch 参考（TF32 关闭防 oracle 伪差）；
fp16/bf16 按 dtype ulp 容差 + finite；Linear 前向/反向双轨对拍；FP8 门控诚实性 =
显式 False + 具体 CC/硬件原因（非静默）；Float8Tensor 往返 < e4m3 半 ulp 6.25%；
`torch._scaled_mm` 软件路径以 Float8Tensor 数据实证（finite + 相对 L2 < 0.25）。

## 测试与验证（verify_mars.py，2026-12-22 基线）

真卡 24 PASS / 0 FAIL，stderr 0 行（零 HCR、零警告；verify_mars.py T1–T7 单进程跑完即退）：

- T2 FP8 门控（a–d）：is_fp8_available()=False + 硬件原因；mxfp8/nvfp4 同；fp8_autocast
  一次性警告且上下文内正常运行；
- T3 Linear 对拍：fp32 err=0 / fp16 err=1.2e-4 / bf16 err=1.6e-3；默认 init std=0.0230、
  bias=0；bias=False；
- T4 LayerNorm/RMSNorm：zcg 两态 bit-exact vs 参考；bf16 输出 finite；
- T5 Float8Tensor 往返：max_rel=5.86%（< e4m3 理论半 ulp 6.25%）；scale/scale_inv 互逆；
- T6 recipe dataclass：DelayedScaling/MXFP8/NVFP4/Float8BlockScaling 实例化+repr；
- T7 软件 FP8 GEMM 探针：Float8Tensor 数据喂 torch._scaled_mm → bf16 输出 finite。

## 已知坑（实测累积）

- **HPCC_PATH 先于 import torch**：Mars 版 torch `USE_HPCC = bool(os.getenv("HPCC_PATH"))`
  ——测试脚本头部 `os.environ.setdefault("HPCC_PATH", "/opt/hpcc")` 必须在 import torch
  之前，否则设备后端判定失败。
- **`torch._scaled_mm` mat2 维度须 16 整除**：如 (32,24) 报 `mat2 shape (32x24) must be
  divisible by 16`；scale 参数用标量 tensor（`.reshape(())`）。
- **`CustomRecipe` 上游契约要求 `qfactory` 必填**：缺参 pydantic ValidationError（非缺陷，
  测试按此断言）；门控诚实性断言按「显式 False + 具体 CC/硬件原因」——注意
  `is_fp8_ue5m3_available` 的原因文案是 compute-capability 口径（CC 10.7），不含
  "hardware" 字样。
- **反向 pass 平台栈噪声**：首跑 backward 可能出现平台 torch UserWarning（cuBLAS "no
  current CUDA context"，graph.py 内部）——平台侧上下文初始化噪声，非契约层缺陷。
- **TF32 伪差**：torch 原生算子 oracle 对拍前关 `allow_tf32`（~1e-3 级伪差）。
- **构建产物不入库**（.gitignore dist/）。

## 已知限制 / 边界

- Float8Tensor 仅 per-tensor E4M3 存储；rowwise/colwise/grouped scale 布局、delayed scaling
  amax 历史缓冲、量化 autograd plumbing 未提供；
- TransformerLayer/DotProductAttention/MultiheadAttention/优化器（FusedAdam 等）/permutation/
  multi-tensor/router/EP/UB 重叠/张量流水并行选项：未提供；需要注意力时委派
  flash-attention-mars；
- 无 JIT/torch.compile 融合路径（平台 inductor 缺 hpcc 配置；eager 等价，语义不受影响）；
- TE Triton 内核面（上游 common/triton 8 kernel）未移植（辅助面；hcTriton 可评估）；
- 契约面对齐上游 v2.22 tag 的 API 签名与默认值；上游后续版本新增 API 不自动跟进。

## 更新说明

- 2026-12-24：功能测试闭环（mars/tests/ 39/39 + 覆盖率清单 mars/reports/ + 目录规范
  mars/ 件齐）；新坑入档（_scaled_mm 16 整除、CustomRecipe qfactory、UE5M3 文案口径、
  backward 平台 cuBLAS 噪声）；2.22 版本分支树等价确认（同 SHA）。
- 2026-12-22：v2.22 发布（评估报告 + 契约层 wheel + 真卡 24/24）；维护技能建立。

## SDK 兼容

纯 Python wheel 无编译期 SDK 耦合；运行期耦合 = 平台栈 torch（hpcc 构建）——torch 版本线
升级须复验 T3/T4 对拍与 T7 软件 FP8 路径。

## 性能优化波次（2026-12-26 轮 #14 闭环）

- **mars/PERF.md 在位**：BF16 契约层开销比（TE/torch）：Linear **0.87x**（无开销税）、
  LayerNorm **1.00x**、RMSNorm **3.16x**（fp32 累加契约诚实成本；热点管线降本走融合
  kernel 或显式声明偏离契约）。FP8 面硬件门控在案不适用。
- 复现：`CUDA_VISIBLE_DEVICES=0 python mars/benchmarks/mars_perf.py`。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
