---
name: mars-hpcc-gpu-specs
description: Mars 通用计算 GPU 产品规格速查技能，覆盖当前支持的两个型号 X201（PCIe 卡）与 X203（OAM1.5 / OAM2.0 模块）的算力（FP64/FP32/TF32/FP16/BF16/INT8）、显存（64GB HBM2e 1.8TB/s）、PCIe/SRIOV、MarsLink 互联与 Bridge 卡、功耗与供电、散热要求（CFM/压强）、过温保护、环境可靠性、外形尺寸与订购料号，同时给出 X201 与 X203 的选型对照及"仅支持 X201/X203"的范围声明。触发词：Mars GPU 规格、X201、X203、OAM1.5、OAM2.0、产品规格书、MarsLink、Bridge 卡、HBM2e、板卡功耗、散热风量、过温保护、设备 ID 0x7801/0x7800、XCP-X00201、XCP-X0203A。
---

# mars-hpcc-gpu-specs —— Mars GPU 产品规格速查（X201 / X203）

## 适用范围（重要）

- **当前仅支持 X201、X203 两个型号**；X203 分 **OAM1.5** 与 **OAM2.0** 两种形态。
- 其他型号**暂不考虑、不在支持范围**。现有三份规格书（V02）中也未出现其他型号。
- 原始文档（NDA 三级保密，勿外传）：
  - `E:\GPU-X201\产品规格书\X201_通用计算GPU_产品规格书_CN_V02.pdf`（CSPB-24012-070-F3_V02，2025-04-24）
  - `E:\GPU-X201\产品规格书\X203_通用计算GPU（OAM1.5模块）_产品规格书_CN_V02.pdf`（CSPB-24013-070-F3_V02）
  - `E:\GPU-X201\产品规格书\X203_通用计算GPU（OAM2.0模块）_产品规格书_CN_V02.pdf`（CSPB-24014-070-F3_V02）

## 一分钟速查

| 项目 | X201（PCIe 卡） | X203（OAM1.5 / OAM2.0） |
|---|---|---|
| 形态 | PCIe 全高全长，风冷双槽 / 液冷单槽 | OCP OAM 1.5 / 2.0 风冷模块 |
| FP64 vector / matrix | 15 / 30 TFLOPS | 18 / 36 TFLOPS |
| FP32 vector / matrix | 15 / 30 TFLOPS | 18 / 36 TFLOPS |
| TF32 | 120 TFLOPS | 140 TFLOPS |
| FP16 / BF16 | 240 TFLOPS | 280 TFLOPS |
| INT8 | 480 TOPS | 560 TOPS |
| 显存 | 64 GB HBM2e，4096-bit，1.8 TB/s | 同左 |
| 板卡功耗 | 最大 350 W | 450 W |
| 供电 | 2× PCIe 8-Pin（+12V）；金手指 +12V/+3.3V | P48V（+48~54V ≤9.4A）+ P3V3 |
| MarsLink | 3 口，384 GB/s 双向；Bridge 卡组 2/4 卡 | 7 口，896 GB/s 双向；8 卡 Fully Connected |
| PCI 设备 ID | 0x7801（厂商 0x2020） | 0x7800（厂商 0x2020） |
| 工作温度 | 0°C–50°C | 0°C–35°C |
| MTBF（40°C） | 953,272 h | 266,185 h |
| 订购料号 | XCP-X00201（风冷）、XCP-X20102（液冷） | XCP-X0203A（OAM1.5）、XCP-X0203B（OAM2.0） |

共性：PCIe Gen5 x16/x8（通道/极性反转支持，Completion Timeout 不支持）；SRIOV 1/2/4/8 VF；ECC；MSI/MSI-X；BAR0 64 GB（VF 32 GB）/ BAR2 8 MB / BAR5 1 MB；VBIOS 16 Mbit 无 UEFI；视频解码 160 路 1080p@30FPS、编码 16 路；GPU SMBus 0x55（7-bit）；被动散热；产地中国。

**过温保护**：GPU 结温 >108°C 或 HBM >120°C（X203 另加 PCB >85°C）→ 停机；>100°C / >95°C（PCB >75°C）→ 主动降频；≤100°C / ≤95°C（PCB ≤75°C）→ 长期运行。

## 何时读哪个文件

| 需求 | 读取 |
|---|---|
| X201 完整参数、散热曲线、电源/管脚、Bridge 卡、订购 | `references/X201.md` |
| X203 OAM1.5 完整参数、散热、电气、订购 | `references/X203-OAM15.md` |
| X203 OAM2.0 完整参数、散热、电气、订购 | `references/X203-OAM20.md` |
| 三型号横向对照与选型要点 | `references/specs-summary.md` |
| 规格书页面原文（PDF 提取，含图页标注） | `references/raw/X201.txt`、`raw/X203-OAM15.txt`、`raw/X203-OAM20.txt` |

## 使用注意

- 选型/部署要点：X201 用 PCIe 8-Pin，**不可用 CPU 8-Pin 电缆**；X201 支持左右双向气流，需按进风温度满足 CFM/压强曲线（或液冷：入水 5–50°C、≥0.8 L/min、压降 ≤10 kPa、25% 乙二醇或去离子水）。X203 工作温度上限只有 35°C，散热要求更高（97/90 CFM @35°C）。
- 规格书只给理论峰值与板级参数，不含 SM 数 / warp 宽度 / 指令集；软件栈与编程细节请查 `mars-hpcc-dev-*` 系列技能，真机属性核对见 `mars-hpcc-dev-overview/references/host-calibration-3.10.2.6.md`。
- 真机实测（X201，SDK 3.10.2.6）：2×X201、64 GB HBM（可用 65120 MiB）、104 SM、warpSize 64、CC 10.0，与规格书一致。
- 文档为 NDA 三级保密信息，仅限内部使用，勿复制/外发 PDF。
