---
name: mars-hpcc-flash-attn-3
description: 维护 flash-attn-3-mars 仓库（FlashAttention-3 公共 API 的 Mars HTHPCC 源码实现，纯 Python API 适配层建于 flash_attn 2.6.3 hpcc 之上）：路由到 FA2 三入口、forward-only 行为、厂商 wheel 为 API 契约蓝图、版本线对齐厂商命名。触发词：flash-attn-3-mars 维护、FA3 Mars、flash_attn_3 包、FA3 API 适配层。
---

# mars-hpcc-flash-attn-3 —— flash-attn-3-mars 仓库维护

> 维护 `mzyuan-metax/flash-attn-3-mars`（tag v3.0.0）——FlashAttention-3 公共 API 的
> Mars HTHPCC 栈源码实现。**源码移植/自维护包，不是厂商二进制重打包**。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-attn-3-mars（tag v3.0.0 / v3.0.0-hcflash / v3.1.0） |
| 形态 | **纯 Python 包**（无自有编译扩展），`py3-none-any` wheel |
| 版本线 | `3.0.0+mars<SDK版本>torch<torch版本>`（对齐厂商 wheel 命名） |
| 版本线代际 | **v3.0.0 = API 适配层**（forward-only 契约镜像，路由 FA2 三入口——本技能正文所述形态）；**v3.0.0-hcflash / v3.1.0 = 原生 HCFLASH 内核代际**（12-23 发布：ctypes 调用 Mars SDK 原生 HCFLASH 注意力内核，forward+backward、dense/varlen/kvcache；v3.1.0 另加纯 torch attention combine + 全网格性能报告 mars/reports/VERSIONS_PERFORMANCE.md）。hcflash 代际的构建/验证细节以仓库 README/AGENTS.md 为准 |
| 工作树 | dsh-space `fa3-port-work/flash-attn3-mars/`（wheel 在 fa3-port-wheels/） |

## 依赖关系

**运行时依赖（out-of-band，不在本 wheel 内声明）**：
- **flash_attn 2.6.3 (hpcc)**——FlashAttention-2 内核（flash-attention-mars 源码树产物，
  `flash_attn_2_cuda` C++ 扩展提供 fwd/varlen_fwd/fwd_kvcache）；
- Mars 版 torch + HPCC SDK。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-attention` | 底座 FA2 移植（本包路由目标） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（架构设计）

1. **定位**：以厂商 flash_attn_3 wheel 内可读 Python 层为 **API 契约 + 行为参照**（蓝图），
   在自有 FA2 HPCC 移植**之上**构建实现层。
2. **路由**（`_flash_attn_forward` 内部）：厂商版是单一 C++ 入口（fa3_fwd）多路复用；
   本包按参数形态路由到 FA2 三个入口（fwd / varlen_fwd / fwd_kvcache）。
3. **forward-only**：反向传播、`flash_attn_combine`、`get_scheduler_metadata` 抛
   `NotImplementedError`——与厂商版在此平台的 forward-only 行为一致。
4. **API 面**（6 函数 re-export）：flash_attn_func（布局 [B,S,H,D]）/ qkvpacked /
   varlen（cu_seqlens+seqused）/ with_kvcache（page_table+rotary+scheduler_metadata）/
   combine / get_scheduler_metadata；fp8 走 q/k/v_descale(e4m3)——**fp8 需 htcore1600 系**
   （htcore1000 运行时报错，报错一致性已验证）。
5. **行为 oracle**：厂商 wheel（sha256 e664c068…，98.5MB）装隔离 venv 作对照；
   真机 e2e vs fp32 SDPA：fp16 D64/128 max|diff| 2.0e-4~9.9e-4、bf16 1.3e-3~8.5e-3、
   varlen fp16 8.9e-4、cos≈1。

## 编译

纯 Python 构建（无 cu-bridge、无 GPU 要求）：setuptools 打 `py3-none-any` wheel。
版本戳经环境变量注入（对齐 `3.0.0+mars<SDK>torch<torch>` 线）。

## 测试与验证

- API 对齐/缺口清单 + 已知限制见工作树 AGENTS.md（§4 起）。
- 真机验证矩阵：fp16/bf16 × D64/128 × forward/transposed + varlen，vs fp32 SDPA；
  fp8 报错一致性；厂商 oracle 双对比。

## SDK 兼容

纯 Python 层不直接绑 SDK 版本；能力边界随底座 FA2（htcc/hctlass）与硬件世代
（fp8 需 htcore1600 系）；换 SDK 重验底座 flash-attention-mars 后跑 e2e 矩阵。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
