# htvs 测试工具套件使用手册

> 源文档：`X系列_通用计算GPU_htvs测试工具套件使用手册_CN_V13.docx`（`D:\WorkSpace\mars-user-books\`）

## 概述

Mars 验收测试套件（HPC Tool Validation Suite，htvs）是Mars 面向服务器合作伙伴以及开发者提供的测试软件集合，便于用户方便快捷地了解X 系列GPU 的硬件能力，它支持PCIe 带宽测试和眼图报告获取、显存带宽测试、算力测试、压力测试等功能。
### 注解:
在使用 htvs 工具之前， 需确认已加载 X 系列 GPU 驱动。 例如， 在 Ubuntu 系统下， 查看/lib/modules/5.4.0‑xxx‑generic/extra/目录下是否存在 mars.ko 文件。
工具使用人员需要root 权限才能执行htvs 工具命令。

## 文档大纲

- i
- ii
- 概述
- 注解:
- 工具部署
- 设备信息显示
- 命令
- 显卡工作状态显示
- 命令
- 命令参数
- PCIe 验收测试工具
- PCIe 实时速率查询
- 命令
- 命令参数
- PCIe 单向带宽测试
- 命令
- 命令参数
- htvs 测试工具套件使用手册
- PCIe 双向带宽测试
- 命令
- 命令参数
- htvs 测试工具套件使用手册
- PCIe 眼图特性测试
- 命令
- 命令参数
- 注解:
- Memory 验收测试工具
- Memory 实时带宽查询
- 命令
- 命令参数
- Memory 带宽测试
- 命令
- 命令参数
- MarsLink 验收测试工具
- MarsLink 实时带宽查询
- 命令参数
- MarsLink 带宽测试
- 命令
- 命令参数
- MarsLink 眼图特性测试
- 命令
- htvs 测试工具套件使用手册
- 命令参数
- 注解:
- P2P 验收测试工具
- P2P 带宽测试
- 命令
- 命令参数
- 算力测试工具
- 命令
- 命令参数
- 注解:
- 压力测试
- HTCore 压力测试
- 命令
- 命令参数
- MarsLink 压力测试
- 命令
- 命令参数
- 光模块验收测试工具（仅适用于 X204）
- 单机MarsLink 带宽测试
- 命令
- 命令参数
- 跨机MarsLink 带宽测试
- Server 命令
- Server 命令参数
- htvs 测试工具套件使用手册
- Client 命令
- Client 命令参数
- 附录
- 术语/缩略语

## 符号索引（自动抽取，按出现顺序去重）

### 函数 / API（0）

（文档中未出现带括号的函数式符号，可能以 Python 对象/配置项形式描述）

### 环境变量 / 大写常量（1）

`F3_V13`
