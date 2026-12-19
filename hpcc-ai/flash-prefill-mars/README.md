# flash-prefill-mars —— 移植与编译指南

> 拿到本文档 + Mars HTHPCC SDK 环境即可编译与测试运行；SDK 版本差异见文末兼容说明。

## 基本信息

| 项 | 值 |
|---|---|
| 上游源 | qhfan/FlashPrefill `main`@baa6120（无 1.0 tag；论文官方实现） |
| 我方仓库 | mzyuan-metax/flash-prefill-mars（孤儿单提交 + tag v1.0.0 + release） |
| 已发布版本 | 1.0.0 |
| wheel | `flash_prefill-1.0.0+mars3.10.2.6-py3-none-any.whl`（11.9KB） |
| 形态 | **纯 Python + Triton**（4 类 Triton kernel：块均值/块打分/阈值选块/块稀疏 flash 前向；无 csrc、无 native extension） |
| 验证环境 | Mars X201（htcore1000）、SDK 3.10.2.6、torch 2.13.0+mars、hcTriton 3.6.0+mars、Python 3.12 |

## 移植经验（6 项适配）

1. **`fla.utils` 依赖内联化**：上游依赖 flash-linear-attention（离线不可得）——
   新增 `flash_prefill/_compat.py` 等价内联：`autocast_custom_fwd` =
   `torch.amp.custom_fwd(device_type='cuda')`；`contiguous` = 位置参数 `.contiguous()` 透传。
2. **包更名 `ops` → `flash_prefill`**：顶层 `ops` 包 wheel 化后命名空间冲突风险大；
   patches/ruler 等导入同步更新。
3. **移除 `torch.compile` 装饰器**（deal_output_score / normalize_scores）：
   mars torch inductor 不完整——任何 compile 模态都 `ImportError: cannot import name 'hpcc'
   from 'torch._inductor.config'`；回退 eager，语义一致（仅损失主机端融合加速）。
4. **bf16 tile `tl.sum` 缺口绕行**：hcTriton mars 后端对 bf16 tile 的 `tl.sum` lowering 失败
   （MLIR `unrealized_conversion_cast i16→bf16`；fp16 正常）——`compute_mean_vector(_varlen)`
   改 fp32 累加，store 时隐式回转输出 dtype。
5. **varlen autotune 配置裁剪**：`Q_TILE=128 且 K_TILE=128 且 num_stages>=4` 的 8 个配置
   在 X201 上 private memory 溢出（5–6KB/thread > 系统 4KB），launch 报
   `too large to fit in 32 bit`；真卡 sweep 72 配置证实其余全部可用——仅剔该 band。
6. **死导入清理**：删除无用的 `from numpy import dtype`。

## 编译经验

**无需 GPU、无需 cu-bridge**，任何有 setuptools 的机器可构建：

```bash
cd <tree-root>
python3 setup.py bdist_wheel -d dist
# 产物: dist/flash_prefill-1.0.0+mars3.10.2.6-py3-none-any.whl
```

**离线真卡机安装运行**（不污染共享 venv）：

```bash
~/fa-venv/bin/python -m venv --system-site-packages ~/venv-prefill
~/venv-prefill/bin/pip install --no-index --no-deps <wheel路径>

export HPCC_PATH=/opt/hpcc
export PATH=/opt/hpcc/bin:$PATH
export LD_LIBRARY_PATH=/opt/hpcc/ompi/lib:/opt/hpcc/lib:/opt/hpcc/lib64
export PYTHONPATH=$HOME/fa-venv/lib/python3.12/site-packages   # 借共享 venv 的 torch/hcTriton
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
ht-smi   # 先确认目标卡空闲
```

注意：`venv --system-site-packages` 只暴露基座解释器 site-packages，**不含** fa-venv 的，
必须用 PYTHONPATH 显式带上。

## 测试运行

`tests/test_flash_prefill_mars.py`（上游无测试，本树新增）：用 dense causal attention
（fp32 数学）做参考，稀疏阈值放宽到全选（alpha=0、window 全覆盖、sink=0），
此时块稀疏 kernel 必须还原 dense attention。

- 判过标准：输出全有限，`max|diff|` fp16 ≤ 2e-2、bf16 ≤ 5e-2。
- 真卡实测（2026-12-18）：native fp16 9.77e-4 / bf16 7.81e-3、GQA(Hq8/Hk2,D128) fp16 1.95e-3、
  varlen（384/256 两条）全 PASS；稀疏路径 sanity（sink=2/window=4/alpha=0.7，S=1024）输出全有限。

## 更新说明

- v1.0.0（12-18 发布）：孤儿单提交 + tag + release + wheel 附件一次完成；
  真卡全绿后发布，铁律自查 0 命中、无 CI、无运维敏感信息。

## 相关技能

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机 venv 编译运行 runbook（本包安装/测试模式即其范式） |
| `mars-hpcc-dev-frameworks` | hcTriton 后端知识（tl.sum 缺口、autotune 行为背景） |

## SDK 版本兼容注意

- 版本后缀 `+mars<SDK版本>` 由构建时注入；换 SDK 重编需 hcTriton 版本同步（本包基线 hcTriton 3.6.0+mars）。
- 检查清单：① `ht-smi` GPU；② `HPCC_PATH` 在位（triton mars driver 依赖它定位 SDK include/lib）；
  ③ torch（hcPyTorch）+ triton（hcTriton）可用；④ bf16 `tl.sum` 缺口与 autotune private memory
  限制属当前后端状态，换 SDK 版本后先跑 tests/ 脚本复核。
- 已知限制（随版本复核）：仅前向（上游固有）；torch.compile 不可用（栈限制）；
  算子约束——自注意力 prefill（key_len==query_len）、varlen 路径 block_size==k_stride、
  native 路径 block_size 建议 2 的幂且 ≥ Q/K tile。