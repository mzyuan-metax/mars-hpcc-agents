---
name: mars-hpcc-flash-mla
description: 维护 flash-mla-mars 仓库（DeepSeek FlashMLA 1.0.1 → Mars HTHPCC，基于 FlashAttention-2 2.6.3 + hctlass）：fp16/bf16、MTP≥1、paged kvcache（block size=2^n）、hctlass 源码依赖、孤儿单提交发布。触发词：flash-mla-mars 维护、FlashMLA Mars、MLA 注意力移植、paged kvcache hctlass。
---

# mars-hpcc-flash-mla —— flash-mla-mars 仓库维护

> 维护 `mzyuan-metax/flash-mla-mars`（tag v1.0.1）——FlashMLA 1.0.1 在 HTHPCC 的移植，
> **基于 FlashAttention-2（2.6.3）实现，依赖 HPCC 工具链与 hctlass**。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-mla-mars（tag v1.0.1，12-19 已发布） |
| 提交形态 | 孤儿单提交 `76fdfc7`（setup.py 含 hpcc 适配） |
| 工作树 | dsh-space `flash-mla-mars-work/FlashMLA/`（README 为安装/运行权威；AGENTS.md 缺失待补） |

## 依赖关系

**运行依赖**：HTHPCC GPU；HPCC 开发工具链；**hctlass 源码**（SDK 分发渠道获取）；
hpcc 版 PyTorch 与 Triton（wheel 包，2.1+；验证基线 torch 2.13+mars / hcTriton 3.6+mars）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-attention` | 底座 FA2 2.6.3 移植 |
| `mars-hpcc-dev-libraries` | hctlass 库知识 |
| `mars-hpcc-qwen-sparse-attn` | 同族稀疏注意力（厂商 QSA 实现 Adapted from FlashMLA） |

## 移植经验

1. **实现基座**：FlashMLA 语义由 FA2（2.6.3）内核承载——MLA（Multi-head Latent Attention）
   的 paged kvcache 解码路径复用 FA2 的 flash_attn_2_cuda 扩展能力 + hctlass 模板内核。
2. **支持面**（README 口径）：fp16/bf16；Multi-Token Prediction ≥1；paged kvcache
   block size = 2^n（n≥0）。
3. **hctlass 源码依赖**：构建需 hctlass 源码（SDK 分发渠道获取）——这是与纯 FA2 移植
   的关键差异（模板内核编译期依赖）。

## 编译

cu-bridge 链（同 flash-attention-mars 口径）：

```bash
export HPCC_PATH=/your/hpcc/path
export CUDA_PATH=$HPCC_PATH/tools/cu-bridge
# conda env 内：确认 hpcc 版 PyTorch 与 Triton 已装；hctlass 源码就位
cd FlashMLA && python setup.py bdist_wheel   # 具体开关见工作树 README
```

## 测试与验证

- 真卡功能测试（tests/ 目录随树）；benchmark/ 性能基线。
- 验证数据载体：工作树 README + 发布记录（AGENTS.md 待补——下轮迭代补齐）。

## 更新说明

- v1.0.1（12-19 发布）：孤儿单提交；setup.py 含 hpcc 适配（76fdfc7）。

## SDK 兼容

换 SDK：底座 FA2（flash-attention-mars）需同 SDK 重编；hctlass 模板内核 ABI 复核；
重跑 tests/ 真卡门禁。厂商参照 wheel flash_mla-1.0.1（厂商 wheel 库在列）可作行为 oracle。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
