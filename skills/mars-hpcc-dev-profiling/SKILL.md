---
name: mars-hpcc-dev-profiling
description: Mars HTHPCC 性能分析与调试工具：hcProfiler（Windows GUI + 远程 Linux 采样，SOL/RoofLine、Memory/Computing/Scheduling 指标、Exec Perf 任务与多轮度量）、hcTracer（Linux 命令行抓取 Runtime API/Kernel/HCTX 事件，--odname/--name/--hctx，JSON 用 hcTracer-Viewer 查看）。触发词：hcProfiler、hcTracer、hcTracer-Viewer、libhcToolsExt、-lhcToolsExt、SOL、RoofLine、性能剖析、时间线、HCTX、GPU 性能调优。
---

# mars-hpcc-dev-profiling —— 性能分析与事件追踪

> 源手册：`X系列_通用计算GPU_hcProfiler使用手册_CN_V04.docx`、`X系列_通用计算GPU_hcTracer使用手册_CN_V04.docx`（`D:\WorkSpace\mars-user-books\`）。
> 摘要：`references/hcprofiler.md`、`references/hctracer.md`。

**工具分工**：
- **hcProfiler**：跨平台性能剖析。Windows 上运行 GUI 选择指标并发起任务，实际在 Linux HTHPCC 机器上通过 SSH 采样，结果回 GUI 分析（SOL / RoofLine / 分模块深入）。
- **hcTracer**：Linux 命令行事件追踪器，抓 Runtime API、GPU Kernel、HCTX 自定义标签段，输出 JSON，用 Windows 上的 hcTracer-Viewer 查看时间线。

两者都依赖 **`libhcToolsExt.so`**（随 HTHPCC 安装）：被分析程序编译/链接时加 **`-lhcToolsExt`**，否则无法启用调试/追踪支持。

## 真机校准（3.10.2.6）

- **hcTracer 可用**：`/opt/hpcc/bin/hcTracer`，`--help` 显示 `Version: 3.10.2.6-45b5573`；支持 `-t/--types api,stream,ringbuffer,all`（默认 `api`）、`--debug`、`--hctx`、`--odname <dir>`、`--name <prefix>`、`--attach <pid>`（运行中附加，Ctrl+T 停止）。
- `libhcToolsExt.so` 与 `libhcToolsExt_lite.so` 位于 `/opt/hpcc/lib`，编译加 `-lhcToolsExt` 可用。
- 运行时内置性能剖析 API 已在 `libhcruntime.so` 中导出（12 个）：`hcProfilerInitialize`、`hcProfilerStart`、`hcProfilerStop`、`hcProfilerEnable`、`hcProfilerDisable`、`hcProfilerReset`、`hcProfilerConfig`、`hcProfilerConfigFile`、`hcProfilerGet`、`hcProfilerConditionSet`、`hcProfilerSetEventMode`、`hcProfilerSetReplayMode`（签名见 `mars-hpcc-dev-runtime/references/api-3.10.2.6-not-in-doc.md`）。
- 真机 `/opt/hpcc` 下**未发现 hcProfiler 独立工具/GUI 或 hcTracer-Viewer**（win-perf-kit 的 Windows GUI 需另行获取）；Linux 端本轮可直接验证的是 `hcTracer`。hcProfiler 的 GUI 任务流程仍按 `references/hcprofiler.md`，采样目标填真机 `<真机IP>`。
- 样例 `/opt/hpcc/samples/0_Introduction/profilerScope` 可用于验证剖析标签/链接。

## 一、hcProfiler

### 安装与运行形态
- 包含在 **win-perf-kit** 工具包；Windows UI 程序，解压后双击 `gui-profiler.exe`。
- 纯绿色软件，删除整个 hcProfiler 文件夹即卸载。

### 前置条件
- **GUI 平台（Windows）**：需要相应网络权限，建议关闭防火墙对 GUI 程序的拦截。
- **HTHPCC 平台（Linux）**：开放 SSH；密码或私钥登录。用私钥时确保用户目录权限通常 `700`、公钥文件 `600`。
- 目标程序链接 `libhcToolsExt.so`（编译加 `-lhcToolsExt`）。

### 创建度量任务（Exec Perf）
点击左上角 `+Exec Perf`，逐项设置：
| 字段 | 说明 |
|---|---|
| 指标（metrics） | 多选，默认全选；**选的指标越多，采集与分析时间越长** |
| Environment Variables | 目标程序运行时环境，如 `HPCC_PATH`、动态库路径 `LD_LIBRARY_PATH` |
| Command Line | 目标程序执行命令；支持多条 bash 语句，用分号 `;` 分隔 |
| Case Name | 任务名称，自定义、可重复 |
| Remote IP / Remote Port | HTHPCC 节点 IP / SSH 端口 |
| Remote User / Remote Password | SSH 登录凭据 |
| Run in host/docker | 目标任务在宿主机还是容器中执行，默认宿主机 |
| Container Name or ID | 选 docker 模式时必填 |

### 执行与结果
- 确认后左侧任务栏显示状态：`executing` → `done`。
- 选多个指标时会执行多轮测量，每轮信息在 `Execute Loop n` 标签。
- 执行完成，在左侧 `Case Report` 查看分析结果。
- 分析视图包括：全局 SOL 与各子模块 RoofLine；Memory / Computing / Scheduling 分类指标；各模块资源使用与详细指标（定位 memory-bound、compute-bound 还是调度开销）。

### 常见坑
- 目标程序没链接 `-lhcToolsExt` → 没有性能数据。
- 指标全选导致采集轮次多、耗时长；先按假设选关键分类，再逐步下钻。
- 容器内运行忘记打开 `Run in host/docker` 或填错 Container Name/ID → 命令找不到设备/程序。
- SSH 私钥权限过宽（目录非 700、公钥非 600）→ 登录被拒；Windows 防火墙拦截 GUI。

## 二、hcTracer

### 组成
- **采样端**：`/opt/hpcc/bin/hcTracer`，Linux 命令行（随 HTHPCC 软件包安装）。
- **查看端**：`hcTracer-Viewer`，Windows UI（在 win-perf-kit 中，解压即用）。

### 抓取内容
- HTHPCC Runtime API 活动（`hc*` 调用）；
- HTHPCC Kernel（X 系列 GPU 上的核函数）；
- HCTX 自定义标签段数据（需开启 `--hctx`）。

### 命令格式与选项
`hcTracer [options] <user program> [user program args...]`

| 选项 | 作用 |
|---|---|
| `--help` | 帮助 |
| `--debug` | 输出 hcTracer 自身调试信息 |
| `--odname <name>` | 自定义输出文件夹；默认 `当前路径/tracer_out_${timestamp}` |
| `--name <prefix>` | 自定义输出文件名前缀；默认 `tracer_out-${pid}.json` |
| `--hctx` | 开启 HCTX 自定义标签段追踪（HTHPCC 内 HCTX API 会被记录） |

示例：`hcTracer ./vecAdd 1024 256`（手册以向量加、宽×高 1024×256 的程序演示；程序参数按实际替换）。执行结束后在当前目录生成 `tracer_out_${timestamp}/tracer_out-${pid}.json`（若未指定 `--odname` / `--name`）。

### 查看与清理
- Windows 打开 `hcTracer-Viewer`，直接加载 `tracer_out-${pid}.json`，按时间序列查看 API / Kernel / HCTX 活动。
- hcTracer 无单独卸载流程，卸载 X 系列 GPU 驱动后自动移除；hcTracer-Viewer 删除文件夹即卸载。

### 常见坑
- 不传 `--hctx` 就看不到自定义 HCTX 标签段。
- 被追踪程序过长/事件过多 → JSON 很大，先缩小问题规模或只跑目标迭代。
- 默认输出按时间戳建目录，脚本化采集时用 `--odname`/`--name` 固定路径。
- JSON 在 Linux 生成、Viewer 在 Windows，需要复制到 Windows 机器打开。

## 三、建议工作流

1. 先用 **hcTracer** 看时间线：是否存在不必要的同步、串行化、拷贝或 kernel 间隙（结合 `mars-hpcc-dev-runtime` 的默认流 legacy 语义排查隐式同步）。
2. 再用 **hcProfiler** 选 Memory / Computing / Scheduling 关键指标做 SOL/RoofLine 分析，确定瓶颈类型。
3. 针对性优化：kernel 配置/共享内存/占用率→ `mars-hpcc-dev-cpp`、`mars-hpcc-dev-runtime`；库调用→ `mars-hpcc-dev-libraries`；多卡通信→ `mars-hpcc-dev-hccl`；框架层→ `mars-hpcc-dev-frameworks`。
4. 复测同一 Case/metrics，保留改动前后数据对比。

## 四、相关 skills

| 需求 | skill |
|---|---|
| 平台/驱动/环境 | `mars-hpcc-dev-overview` |
| 运行时同步、流、事件规则 | `mars-hpcc-dev-runtime` |
| C++ kernel 与占用率 | `mars-hpcc-dev-cpp` |
| 库与通信 | `mars-hpcc-dev-libraries` / `mars-hpcc-dev-hccl` |
| 框架与推理部署 | `mars-hpcc-dev-frameworks` / `mars-hpcc-dev-apps` |

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
