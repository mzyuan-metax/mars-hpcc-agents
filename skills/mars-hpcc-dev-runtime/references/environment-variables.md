# HTHPCC 运行时环境变量（指南表 4-1 全量 + 运行时常量）

> 源：《运行时 API 编程指南》CN_V08 4.4 环境变量（表 4-1）。设置方式：`export VAR=value`，或写入 `~/.bashrc`。

## 一、设备枚举与属性
| 环境变量 | 取值 | 说明 |
|---|---|---|
| `HPCC_VISIBLE_DEVICES` | GPU UUID（如 `GPU-ad2367dd-a40e-...`）或设备节点 ID（如 `0,2`） | 指定对进程可见的 GPU |
| `HPCC_DEVICE_ORDER` | `FASTEST_FIRST`（默认）\| `PCI_BUS_ID` | FASTEST_FIRST：按计算能力从快到慢排序；PCI_BUS_ID：按 PCI 总线 ID 升序 |

## 二、编译控制 / Binary Cache
| 环境变量 | 取值 | 说明 |
|---|---|---|
| `HPCC_CACHE_DISABLE` | `0`（默认）\| `1` | 1=禁用 binary cache；0/未设=启用 |
| `HPCC_CACHE_PATH` | 文件路径 | cache 文件目录；默认 `<user home>/.mars/shadercache/` |
| `HPCC_CACHE_MAXSIZE` | 整数（字节） | 单个 cache 文件上限；desktop/server 默认 268435456（256MB），最大 4294967296（4GB）；超过 4GB 按 4GB 生效 |

## 三、执行控制
| 环境变量 | 取值 | 说明 |
|---|---|---|
| `HPCC_LAUNCH_BLOCKING` | `0`（默认）\| `1` | 1=流上内核启动表现为同步（调试用）；0=异步 |
| `HPCC_TRAP_HANDLER` | `0` \| `1`（默认）\| `2` | 0=关闭 trap 上报（trap 指令替换为 snop 继续执行）；1=仅 Fatal 类异常上报；2=Fatal + Numeric 类异常上报 |
| `HPCC_GRAPH_LAUNCH_MODE` | `0`（默认）\| `1` | 1=图编程任务采用任务图提交模式；0=标准核函数提交模式 |
| `HPCC_DIRECT_DISPATCH` | `0`（默认）\| `1` | 1=Stream 上在 Application 线程直接管理任务并提交硬件；0=每个 Stream 额外创建线程管理任务 |
| `HPCC_LAUNCH_MODE` | `0`（默认）\| `1` \| `2` | 内核启动 Acquire Fence 配置：0=默认；1=skip L2 cache flush（保留 flush SL1&VL1）；2=skip L2&VL1（仅 flush SL1） |
| `HPCC_CPU_THREAD_POLICY` | `-1` ~ `2`（默认 `0`） | -1=最小化 CPU 占用；0=默认平衡 CPU 占用与 API 延迟；1=温和抢占 CPU 提升 event/signal/sync 延迟；2=激进抢占 |
| `HPCC_SYNC_POLICY` | `0`（默认）\| `1` \| `2` \| `3` | 0=默认 CPU 同步；1=GPU signal 同步（offload CPU，提升同步延迟）；2=GPU event 同步；3=GPU signal & event 同步 |
| `HPCC_MODULE_LOADING` | `LAZY`（默认）\| `EAGER` | LAZY=内核首次在设备执行时加载设备代码；EAGER=调用模块加载 API 时预加载 |

## 四、多进程服务
| 环境变量 | 取值 | 说明 |
|---|---|---|
| `HPCC_MPS_MODE` | `0`（默认）\| `1` | 0=独占模式（一个进程独占申请的 GPU 硬件 queue）；1=共享模式（多进程共享硬件 queue 提交工作）。需 Linux + UVA + 内核 `CONFIG_DRM_SCHED`，否则强制独占 |

## 五、内核态环境变量
| 变量 | 取值 | 说明 |
|---|---|---|
| `pri_mem_sz` | `0`~`36`（默认 4），单位 KB | 内核模块参数，对服务器上所有进程生效；加载时设置：`insmod mars.ko pri_mem_sz=XX`（private memory 大小） |

## 六、日志 / 调试
| 环境变量 | 取值 | 说明 |
|---|---|---|
| `HTLOG_LEVEL` | `off` / `error` / `warning` / `info` / `debug` | 驱动软件日志输出等级；未设置时默认 `error` 或 `info`。配合 `htlog.h` 的 `LOGE/LOGW/LOGI/LOGD/LOGV` 与链接 `-lhcanalyzer` |

## 七、默认流语义（编译期控制，非环境变量）
| 方式 | 说明 |
|---|---|
| `htcc --default-stream per-thread` | 默认流使用每线程语义 |
| 头文件包含前 `#define HPCC_API_Per_thread_DEFAULT_STREAM` | 启用每线程默认流 |
| 显式句柄 `hcStreamLegacy` / `hcStreamPerThread` | 直接指定遗留或每线程默认流 |

## 八、调优快速组合（经验，需实测）
- 低延迟事件/同步敏感：`HPCC_CPU_THREAD_POLICY=1` 或 `2`，配合 `HPCC_SYNC_POLICY=1`~`3`（测试收益与 CPU 占用权衡）。
- 短 kernel 极多：先 `HPCC_GRAPH_LAUNCH_MODE=1` 对比；若并发资源竞争导致变慢则回退 0。
- 启动期抖动：`HPCC_MODULE_LOADING=EAGER` 预加载，换取运行时稳定。
- 调试挂死/越界：`HPCC_LAUNCH_BLOCKING=1` 让启动同步暴露错误位置；`HPCC_TRAP_HANDLER=2` 获取更全 trap。
- 缓存盘占用：`HPCC_CACHE_MAXSIZE` 调小或 `HPCC_CACHE_DISABLE=1`。
