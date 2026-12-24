# 版本命名口径与验证门禁判据

> 配套 `SKILL.md` S4（版本命名）与 S6（验证门禁）。数字为真机实证锚（PyTorch 2.13 → Mars HTHPCC 3.10.2.6 范例），方法通用化。

## 一、版本命名口径（S4）

### 1.1 注入机制

- 环境变量 `PYTORCH_HPCC_VERSION`（或框架等价变量，默认=SDK 版本，如 `3.10.2.6`）；
- 版本生成脚本（PyTorch 范式：`tools/generate_torch_version.py`）读取该变量，在基础版本号（仓库 `version.txt`，如 `2.13.0`）后追加 PEP 440 本地版本段 **`+mars<SDK版本>`**；
- 同时写入版本元数据的 SDK 字段（如 `torch.version.hpcc`），供运行时核验。

### 1.2 wheel 命名结构

```
torch-<上游版本>+mars<SDK版本>-cp<pythonXY>-cp<pythonXY>-linux_<arch>.whl
示例：torch-2.13.0+mars3.10.2.6-cp312-cp312-linux_x86_64.whl
```

- 与官方参照包内核心 wheel 命名**精确一致**（CA-1 判据核心）；
- 生态包（triton/torchvision 等）若同发布：`<name>-<version>+mars<SDK版本>torch<上游短版本>-...`（后缀编码「针对该 torch 构建」；具体以参照包实际清单为准）。

### 1.3 参照包结构规范（一致性基线）

官方 Mars wheel-only 参照包的典型结构（实证范例：31 工件 + 镜像层定义）：

```
<SDK版本>/
├── wheel/                  # 核心 1 个 + 生态 N 个 + 工具链归档
│   ├── torch-<ver>+mars<SDK>-cpXX...whl          # 核心（移植对标物）
│   ├── <生态包>-<ver>+mars<SDK>torch<ver短>-...whl  # 生态（后缀带 torch 版本）
│   ├── <个别例外：tar.gz 或无 torch 后缀>            # 命名不完全统一时以清单为准
│   └── mars_llvm<SDK>-x86_64.tar.xz               # 工具链（非 wheel）
└── .layerspec/             # 镜像层定义（Dockerfile/install.sh/config/conda 基础环境 tar）
```

- **移植前先解析清单**：工件计数、命名模式、例外项（tar.gz/无后缀）逐条记录——「N 个生态 wheel」类口径以清单实证为准，勿凭印象；
- 核心 wheel 可解包作 Python 面/头文件对照基线（逐字节对齐证据）。

### 1.4 接口口径对齐

- cu-bridge 呈现的 **CUDA 接口版本**（如 11.6）与 **cudnn 版本**（如 8.4，卷积走 v7 路径）须与参照一致——不一致会导致行为/符号差异；
- 构建产物的 `torch.version.cuda`/cudnn 字段纳入 CA-1 核验。

### 1.5 元数据预期差异白名单（防误报）

| 项 | 定性 | 理由 |
|---|---|---|
| git_version | expected | 源码 commit 必然不同（自编译 vs 参照构建机） |
| RECORD 内容哈希 | 仅比路径集合、不比哈希 | 构建不可复现 |
| 构建路径/时间戳 | expected | 环境天然差异 |
| 内部 `_C` 下划线属性差异 | 基线树差异类 expected | 公共面（非下划线）全等才是要点；Python 包装器 AttributeError 风险另记档为缺口 |

## 二、验证门禁判据（S6）

### 2.1 CA-1 版本命名

- 产物文件名 / METADATA version / `torch.__version__` / 版本元数据 SDK 字段 / 运行时 cuda 接口字段——**五项与参照包精确一致**；
- **本地版本段归一化口径（2026-12-24 实测，PEP 427/440）**：PEP 440 本地版本段中的 `-` 分隔符被 setuptools 在 **wheel 文件名与 METADATA Version 字段**中归一化为 `.`（如本地段 `torch<X>-hpcc<SDK>` → 文件名/METADATA `torch<X>.hpcc<SDK>`）；安装后 `torch.__version__`（来自构建期生成的 version.py）**保留原始 `-` 标识**——验证链中两形态并存时先统一口径：文件名/METADATA 匹配门禁按归一化形态写预期名（或模式匹配），安装后 `__version__` 验证用原始标识（见 pitfalls C10）；
- git_version 走白名单（§1.5）。

### 2.2 CA-2 函数/符号覆盖

- **torch.ops schema 全等**（实证范例 4362=4362，only_in_ref=0/only_in_new=0）——函数覆盖一致性的核心判据；
- `dir` 公共面全等（nn/Tensor 等）；内部下划线属性差异按基线树差异定性；
- 符号面（nm 对照，见 §2.5）；stub/降级符号在位且干净报错。

### 2.3 G2 算子精度/稳定性（范式）

- **矩阵**：算子集 × dtype（fp32/fp16/bf16）× shape（S/M 均衡），GPU vs **CPU 参考**；
- **容差分级**：fp32 `atol=rtol=1e-5`、fp16 `1e-3`、bf16 `1e-2` 起步；特殊算子（reduce/attention/conv 等）按参考实现/参照包对照放宽、**须书面依据**；
- **TF32 显式关闭**（cudnn+matmul）保 fp32 公平比对——TF32 默认开启会引入 ~1e-3 级假差异；
- 固有噪声项（如 fp16 前缀累加 cumsum）降 WARN 报告项、不当缺陷；
- FAIL 逐条定性甄别（harness 缺陷/容差标定/真缺陷）后再下结论；
- **稳定性套件**：大 matmul（时延/TFLOPS 记录）、大 conv、千步循环 nan=0、显存泄漏粗检（增长阈值）、多卡并行、分布式冒烟（hccl all_reduce 数值正确）；
- **净新增益算子**（参照本身缺口的，如 int4mm 案例）：ground truth = CPU 参考实现（语义与上游路径逐行一致），真卡全形状/边界验证 + 错误路径干净。

### 2.4 G3 框架测试（范式）

- **API 分级**：P0 通过率 100%（硬门禁）、P1 ≥95%；
- **应用测试**：≥3 类端到端（训练/推理/checkpoint 往返位一致、loss 下降）；
- **覆盖率**：行覆盖（口径=被测路径白名单分母）+ 算子矩阵覆盖；阈值与口径变更走会签、不现场调；
- 失败逐条定性闭环（测试脚本缺陷 ≠ 框架缺陷——框架缺陷数单列）；
- probe-skip 项（后端不确定）记录原因、不计失败。

### 2.5 一致性对照（vs 参照 wheel）

- **nm 符号对照**：预期排除面=0（如 frontend 类）、保留面核对（hcdnn/v7 包装数≈参照）、缺口符号族**全分类零未归因**、条目差（文件级）全归因；
- **cu-bridge 映射 API 探针规则**：nccl* 名可能是 static inline wrapper（从不是动态符号）——nm 必须探 **hccl\* 目标符号**，「grep nccl*=0」不能直接判缺席（详见 pitfalls C2）；
- 体积/符号量级差按 release vs debug 构建定性（名称级分类，勿以行级差判缺陷）；
- 差异全进分类台账（expected/reasonable-remove/reasonable-add），**unclassified=0 才过**；台账条目数与消费重跑账目自核验。

### 2.6 防假 PASS 三步（产物可信）

1. 构建 RC=0（硬门槛：体积下限 + verify 非零退出，封死骨架 wheel）。**注意：cu-bridge `cmake_hpcc` 会吞 make 退出码（BUILD_RC 假 0、wheel 打包旧库）——RC 不可单独采信，须叠加日志级 `\] Error [0-9]+` 检测**（2.15 r22 实证）；
2. 关键 `.so` mtime 新鲜度（确系本轮重编）；
3. nm 对照新符号/修复符号在位 + 旧字符串消失（防「验证了旧产物」）。
4. **关键扩展模块存在性**：wheel 内 `torch/_C*.so` 在位（新版 scikit-build-core 迁移的 `if(SKBUILD)` install 暗坑，2.15 r19 实证）+ import 冒烟。

> **configure 失败残留变体（2026-12-24 实测）**：configure 失败后残留半配置 `build/` 目录（CMakeCache），重跑会跳过 configure 直接产出骨架 wheel（setup.py 链路仍 exit 0）——重跑前必须 `rm -rf build dist`；硬门槛（体积下限 + 关键 .so 存在性 + 文件名匹配）可拦截（见 pitfalls B15）。

### 2.7 R22 归因法（docstring/行为不符项，四步）

1. **参照环境独立复现**（不依赖自编译产物）；
2. **源码级归因**：定位行为源（native C++ / Python wrapper / 迁移 diff 触碰面——注意行为源可能不在直觉层，如 Python wrapper 自算公式而非 native 转调）；
3. **定性**：上游原生 / 参照固有 / 迁移引入（三选一，附证据链）；
4. **运行时抽查留痕**（入抽检清单；NW≠RW 即缺陷单）。
配套约束：测试用例**禁止**以上游 docstring 期望为断言（对双构建双伪失败）。

### 2.8 门禁与审批

- 证据逐项核验（路径/执行人/结论/时间；缺证据不得过）；
- 独立抽检：P0 100% 复核 + ≥10% 抽样复跑；
- 安全合规：密钥扫描（全仓严格模式、0 真实凭据）、许可证/NOTICE、依赖登记（离线 wheel 全登记）、产物 sha256、源码溯源（remote/HEAD/干净树）；
- 多角色签署（质量/代码/发布授权），**审批不 bypass**；签署后任何 commit/产物变更须重审。

### 2.9 分布式验证门禁（2.15+ 多后端时代）

1. **先判默认路径**：新版可能引入多后端/新引擎（torchcomms/nccl2 类），但默认路径或仍是传统 ProcessGroupNCCL（`use_torchcomms` 类开关默认 False + 外部包 import 失败双条件 fallback）——以 config 默认值 + Python fallback 逻辑实证，勿假设「新引擎=默认」（2.15 T8 教训）；
2. **hccl API 面以实符号为准**：nm 探 libhccl.so（hccl\* 前缀）定论能力；版本头可能虚高（HCCL_VERSION_CODE=23004 但 hcclConfig 仍 v21400）——config 字段访问独立门控（T7 教训）；
3. **dist 套件**：torchrun 双卡传统后端（init/all_reduce 位精确/all_gather/broadcast/训练参数同步 5/5）；
4. **子集缺口逐条文档化**：新后端/symm_mem/弹性 API 等不可用项进门清单（根因/处置/依赖——如「待 MetaX hccl 补信号原语」），README「已知缺口」同步；
5. **import 级检查入套件**：torch.distributed.fsdp 等关键模块逐一 import（Python 无编译检查，合并损坏 latent——C9 教训）。
