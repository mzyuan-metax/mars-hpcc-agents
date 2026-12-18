# ht-exporter 使用手册

> 源文档：`X系列_通用计算GPU_ht-exporter使用手册_CN_V05.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

ht-exporter 是用于在集群环境中收集 X 系列 GPU 设备指标数据的工具。集群监控系统，如

## 文档大纲

- 概述
- 工具部署
- Wheel 包
- 安装
- 使用方法
- 示例 3
- 卸载
- ht-exporter 镜像
- 加载镜像
- 使用方法
- 示例 5
- 删除容器
- 配置文件使用说明
- 默认配置文件
- 修改配置文件
- 自定义指标集
- 修改指标名称、指标描述及标签
- 示例
- 指标及标签说明
- 指标说明
- 标签说明
- 指标输出示例
- # HELP ht_kernel_error Kernel errors # TYPE ht_kernel_error gauge
- HELP ht_device_type Device type # TYPE ht_device_type gauge
- HELP ht_bios_ver Bios version # TYPE ht_bios_ver gauge
- TYPE ht_driver_ver gauge ht_driver_ver{deviceId="0",driver="2.3.0"} 1.0
- HELP ht_chip_hotspot_temp Chip hotspot temperature # TYPE ht_chip_hotspot_temp g…
- HELP ht_board_core_temp Board DrMOS Core temperature # TYPE ht_board_core_temp g…
- TYPE ht_vpue_usage gauge ht_vpue_usage{Hostname="htsrv003",bios_version="1.7.4.0…
- TYPE ht_vpud_usage gauge ht_vpud_usage{Hostname="htsrv003",bios_version="1.7.4.0…
- TYPE ht_memory_usage gauge ht_memory_usage{Hostname="htsrv003",bios_version="1.7…
- HELP ht_memory_total Total HBM and system memory in KB # TYPE ht_memory_total ga…
- HELP ht_memory_used HBM and system memory used in KB # TYPE ht_memory_used gauge
- HELP ht_gpu_usage GPU uage in percent # TYPE ht_gpu_usage gauge
- HELP ht_board_power Board power in milliwatt # TYPE ht_board_power gauge
- TYPE ht_vpue_clock gauge ht_vpue_clock{Hostname="htsrv003",bios_version="1.7.4.0…
- TYPE ht_vpud_clock gauge ht_vpud_clock{Hostname="htsrv003",bios_version="1.7.4.0…
- TYPE ht_mem_clock gauge ht_mem_clock{Hostname="htsrv003",bios_version="1.7.4.0",…
- HELP ht_gpu_clock GPU clock frequency in MHz # TYPE ht_gpu_clock gauge
- HELP ht_pcie_speed Pcie current speed in GT/s # TYPE ht_pcie_speed gauge
- TYPE ht_pcie_width gauge ht_pcie_width{Hostname="htsrv003",bios_version="1.7.4.0…
- TYPE ht_htlk_speed gauge ht_htlk_speed{Hostname="htsrv003",bios_version="1.7.4.0…
- HELP ht_htlk_width MarsLink current link width # TYPE ht_htlk_width gauge
- HELP ht_htcore_dpm_level Dpm htcore performance level # TYPE ht_htcore_dpm_level…
- TYPE ht_gpu_state gauge
- 兼容性
- 附录
- 术语/缩略语

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（4）

`F3_V05`, `HTHPCC`, `CONFIG_FILE`, `MOUNT_POINT`
