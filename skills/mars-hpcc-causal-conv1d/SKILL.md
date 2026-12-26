---
name: mars-hpcc-causal-conv1d
description: 维护 causal-conv1d-mars 仓库（Dao-AILab causal-conv1d 1.7.0 → Mars HTHPCC，纯 CUDA extension 经 cu-bridge）：FORCE_BUILD 构建口径、HPCC_PATH 环境门槛、dweight 偏差=参考侧 TF32 伪差（kernel 精确，fp64 取证）、pytest 门禁双口径。触发词：causal-conv1d-mars、causal_conv1d 维护、因果卷积算子 Mars、varlen dweight。
---

# mars-hpcc-causal-conv1d —— causal-conv1d-mars 仓库维护

> 维护 `mzyuan-metax/causal-conv1d-mars`（Dao-AILab/causal-conv1d v1.7.0 → Mars HTHPCC）。
> 纯 CUDA extension、无厂商 fork——移植工作全部在构建层（cu-bridge 翻译 nvcc 专属 flag）。
> 详细指南见 mars-hpcc-agents 仓库 `hpcc-ai/causal-conv1d-mars/README.md`。
>

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/causal-conv1d-mars |
| 发布 | Release v1.7.0（当前无 wheel 附件，可补） |
| wheel | `causal_conv1d-1.7.0-cp312-cp312-linux_x86_64.whl`（上游 setup.py 口径，无 +mars 戳） |
| 版本对照 | 厂商参照包内是 causal_conv1d-**1.5.4**；本树为源码 1.7.0（更新） |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（基线 2.13+mars，cp312）。
**构建依赖**：HPCC SDK（htcc/cu-bridge）；编译器包装目录 `<fa-cudir>`（bin/nvcc、bin/gnu → cucc）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座（cu-bridge 环境 runbook） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **零源码适配**：cu-bridge（nvcc→cucc→htcc）翻译裸 htcc 拒绝的 flag
   （--expt-relaxed-constexpr、--use_fast_math、-gencode、--threads）。
2. **构建开关**：`CAUSAL_CONV1D_FORCE_BUILD=TRUE` 强制源码编译（否则 setup.py 尝试下载预编轮）。

## 编译

```bash
export CUDA_HOME=$HOME/fa-cudir        # bin/nvcc,gnu wrappers -> cucc -> htcc
export HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
export CAUSAL_CONV1D_FORCE_BUILD=TRUE
python setup.py bdist_wheel -d dist
```

## 测试与验证

**环境门槛（必守）**：跑任何 causal_conv1d 调用/测试前必须 `export HPCC_PATH=/opt/hpcc`
（及 LD_LIBRARY_PATH/PATH）。Mars torch 的 `USE_HPCC = bool(os.getenv("HPCC_PATH"))`
（torch._utils_internal）——缺失时 `torch._inductor.config` 不导出 `hpcc`，任何自定义
算子调用触发 `ImportError: cannot import name 'hpcc'`（全量测试失败，易误判为算子问题）。

**一键入口（入仓，2026-12-23 起）**：`bash mars/tests/run_mars_tests.sh`（GPU flock 锁 +
HPCC 环境自动设置 + pytest 双口径 + 结构化验证）；共享机被外部负载占卡时用
`bash mars/scripts/wait_gpu_and_test.sh`（轮询 ht-smi 空闲 + flock，严禁抢卡——抢卡症状
=`htkwCreateQueueBlock ioctl timeout` 反复重试挂起）。

```bash
pytest tests/test_causal_conv1d.py -q                      # 默认环境
# TF32 关闭严格口径（门禁）：
python -c "import torch; torch.backends.cudnn.allow_tf32=False; import pytest,sys; sys.exit(pytest.main(['tests/test_causal_conv1d.py','-q']))"
python mars/tests/verify_mars_ops.py                       # 结构化 31 项（内部已关 TF32）
```

真卡结果（2026-12-23，Mars GPU / SDK 3.10.2.6 / torch 2.13 Mars cp312）：
- 默认环境：**9404 passed / 81 failed / 3888 skipped**
- TF32 关闭：**9485 passed / 0 failed / 3888 skipped（全量通过）**
- 结构化验证 `mars/tests/verify_mars_ops.py`：**31/31 PASS**
  （fwd 10 / bwd 6 / update 6 / varlen 4 / 函数 API 5；fp32/fp16/bf16 × width 2/3/4 ×
  bias/silu/布局/initial+final_states/seq_idx 参数面）

**81 项失败的根因（2026-12-23 fp64 取证，旧「varlen dweight 已知限制」结论已修正）**：
全部为 dweight（权重梯度）断言 = 63 项 `test_causal_conv1d_varlen` + 18 项
`test_causal_conv1d`（fp32 + seqlen=1 + channel_last 角落）。**根因=参考侧 TF32 伪差**：
本平台 `cudnn.allow_tf32` 默认 True，参考 `causal_conv1d_ref` 的 `F.conv1d` 反向
（grad_weight）走 TF32（~1e-3 相对精度）→ 对精确 dweight 产生 ~2e-3–3.4e-3 绝对伪差
（小幅值元素超 atol=1e-3）。三方对拍：kernel vs fp64 精确值 ≤1.5e-5（**kernel 精确**）；
参考 vs 精确值 ~2e-3；关 TF32 后 kernel vs 参考 ≤2.3e-5。旧假设（kernel --use_fast_math
累加 / htcore 归约顺序）**已排除**。调用方须知：自研对拍以 F.conv1d 反向为参考比较
dweight 时需关 TF32 或放宽容差至 ~5e-3。forward/dx/dbias 不受影响。

## SDK 兼容

换 SDK 复核：cu-bridge flag 翻译表、`CAUSAL_CONV1D_FORCE_BUILD=TRUE`（离线必须）、
`HPCC_PATH` 门槛、重跑 pytest 双口径（默认 + TF32 关闭）对比失败集；
TF32 关闭口径应恒为 0 failed，若出现新失败即为真回归。

## 性能优化波次（2026-12-26 轮 #15 闭环）

- **mars/PERF.md 在位**：causal_conv1d_fn 前向时延中位 **0.073 ms**（B1/D2048/L4096/W4 bf16）；vs torch conv1d(groups=D) fp32 参考 diff 6.12e-02 = bf16 舍入类。轻核访存 bound 非瓶颈面。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
