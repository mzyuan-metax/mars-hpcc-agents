# 命名映射规则表（maca/MetaX → hpcc/Mars）

> 通用化规则表，供框架级移植 S2 命名适配使用。执行工具可用 `maca2hpcc` / `mars-hpcc-convert` CLI（scan/apply/verify）；盲子串替换实现须配保护清单 + 长串优先 + verify 残留扫描。

## 1. 精确替换（先长后短执行）

| 类别 | from → to | 备注 |
|---|---|---|
| 栈名主映射 | `MXMACA→HTHPCC`、`MACA→HPCC`、`maca→hpcc`、`Maca→Hpcc` | |
| 厂商标识 | `MetaX→Mars`、`Metax→Mars`、`metax→mars` | **大小写口径按目标仓库既有成品定**（见 §4 警示） |
| 通信库 | `MCCL→HCCL`、`mccl→hccl` | hccl 符号以官方参照 wheel 二进制符号为准（如 `hcclAllReduceExt`） |
| 编译器 | `mxcc→htcc`、`mxgpu_llvm→htgpu_llvm`、`__MXCC__→__HTCC__`、`COMMON_MXCC_FLAGS→COMMON_HTCC_FLAGS` | |
| SML | `MXSMLEX→HTSMLEX`、`MXSML→HTSML`、`MxSml→HtSml`、`mxSml→htSml`、`mxsml→htsml`、`libmxsml→libhtsml`、`pymxsml→pyhtsml` | |
| 库名 | `mcblas→hcblas`、`mcdnn→hcdnn`、`mccub→hccub`、`mcsparse→hcsparse`、`mcsolver→hcsolver`、`mcrand→hcrand`、`mcfft→hcfft`、`mcjpeg→hcjpeg`、`mcthrust→hcthrust`、`mcapex→hcapex`、`mcconnect→hcconnect`、`MCOPLIB/mcoplib→HCOPLIB/hcoplib`、`MCTLASS→HCTLASS` | |
| 头文件/符号 | `mc_runtime.h→hc_runtime.h`、`mc_common.h→hc_common.h`、`mcStream_t→hcStream_t`、`mcIpcMemHandle_t→hcIpcMemHandle_t`、`mcFree→hcFree`、`mcBLASLt→hcBLASLt`、`MCFLASHATTN→HCFLASHATTN`、`MCDNN→HCDNN` 等 | |
| 路径/设备 | `/opt/maca→/opt/hpcc`、`/dev/mxcd→/dev/htcd`、`.maca→.hpcc`、`.mcfb→.hcfb` | |
| CLI 工具 | `mx-smi→ht-smi`、`mx-diagease→ht-diagease`、`mx-report→ht-report` | |
| 构建变量 | `MACA_PATH→HPCC_PATH`、`MACA_CLANG_PATH→HPCC_CLANG_PATH`、`MACA_INSTALL_TARGET_DIR→HPCC_INSTALL_TARGET_DIR`、`MACA_HOME→HPCC_HOME`、`MACA_VERSION→HPCC_VERSION`、`PYTORCH_MACA_VERSION→PYTORCH_HPCC_VERSION`、`MACA_VISIBLE_DEVICES→HPCC_VISIBLE_DEVICES`、`MACA_LAUNCH_BLOCKING→HPCC_LAUNCH_BLOCKING`、`USE_MACA_COPY→USE_HPCC_COPY`、`IS_MACA→IS_HPCC`、`DUSE_MACA→DUSE_HPCC` | |
| 编译宏 | `__MACA_ARCH__→__HPCC_ARCH__`、`__MACACC_RTC__→__HPCCCC_RTC__` | |
| 目录/模块 | `maca_kernels→hpcc_kernels`、`fa_maca_api→fa_hpcc_api`、`maca_tools→hpcc_tools`、`maca_samples→hpcc_samples`、`config_maca→config_hpcc`、`maca_path→hpcc_path`、`maca_version→hpcc_version`、`use_existing_maca→use_existing_mars` | |
| 内核/类名 | `IndexKernelMaca→IndexKernelHpcc`、`Indexing_maca→Indexing_hpcc`、`PersistentSoftmax_maca→PersistentSoftmax_hpcc`、`getMacaCurrentDeviceAbility→getHpccCurrentDeviceAbility` 等 | |
| 容器/文档 | `maca-pytorch→hpcc-pytorch`、`maca-python→hpcc-python`、`maca-native→hpcc-native` 等 | |

## 2. 前缀正则（精确替换后执行，仅词首、仅后接大写）

| 规则 | 命中示例 |
|---|---|
| `\bmc(?=[A-Z]) → hc` | `mcError_t`、`mcInit`、`mcDeviceGet`、`mcStreamCreate`、`mcBLAS`/`mcDNN`/`mcCUB` |
| `\bmx(?=[A-Z]) → ht` | `mxDevice`、`mxStream`（`mxcc` 已被精确规则先处理） |

## 3. 保护项与 DNR（不替换）

| 项 | 原因 |
|---|---|
| 官方测试变量（如 `macademia`） | 上游原生 token |
| `mxml` / `MXML` | 官方参照 wheel 保留项 |
| **非厂商术语**：`MX_SCALE`、`MXFp4`/`mxfp4`（MX 浮点格式）、`mxn`（FBGEMM 矩阵术语 transpose_mxn/mxn） | 与沐曦命名无关；**案例教训**：`transpose_mxn→transpose_htn` 误伤破坏 inductor 测试（P1 级、需 revert + token 保护） |
| tokenizer/vocab 类文件专项 | 子串替换可能伤词表（跨项目曾现实词损坏）；替换后须专项抽查 |
| CUDA 兼容语义 token（DNR）：`cuda`、`CUDA`、`cucc`、`CUDA_PATH`、`CUCC_PATH`、`cu-bridge`、`sm_80`/`sm80`、`threadIdx`、`blockDim`、`warpSize`、`__device__`/`__host__`/`__global__`、`__threadfence*`、`mtreg`/`streg` | 两栈共用（cu-bridge 为 CUDA 兼容层）；`torch.cuda` 命名空间同理保留 |
| 二进制文件 | 扩展名清单 + 首 8KB 含 NUL 判定 |
| 内嵌 base64 的大文件（如 profiler UI 单文件） | 子串替换会误伤 blob |
| 符号链接、`.git/` 内容 | 跳过 |

## 4. 跨项目口径警示（不可互搬）

- **大小写口径**：PyTorch 类仓库按历史成品用 `MetaX→Mars`（大写 M）；vLLM 类仓库用 `metax→mars`（小写，如 `vllm_metax→vllm_mars`）。**以目标仓库既有成品/上游惯例为准，两口径不可互搬**。
- 替换实现差异：盲子串替换（长串优先 + 保护清单）vs 边界感知替换（token 两侧非字母数字 + camel 规则）——后者误伤面更小；选择时评估树内第三方 vendor 代码占比。
- `MX_SCALE`、`dsml` 类 token 在部分规则集显式保护、部分靠前缀规则天然不命中（小写 `\bmx(?=[A-Z])` 不匹配全大写）——**大小写不敏感的扫描/verify 模式会误报**，人工审查勿当残留。

## 5. 全大写宏特别处理

全大写 `MC_*`/`MX_*` 宏（如 `MC_ERROR_VALUE`、`MCCL_*`）极易误伤普通词（MATCH/MAX/MIX），通用 CLI 不自动替换——**人工逐个确认后替换**（`MC_→HC_`、`MX_→HT_`、`MCCL→HCCL`）。

## 6. verify 残留扫描要点

- 扫描词：`maca`（-i）、`metax`（-i）、`__MACA_ARCH__`/`__MXCC__`/`USE_MACA`/`MACA_PATH`/`MXMACA`/`PYTORCH_MACA` 等宏族；
- 白名单：§3 保护项 + 已知合理残留（如上游原生 token）；
- 自然词专项：搜 `mxn`/tokenizer/vocab 类文件交叉确认；
- 大小写敏感区分：verify 报告分「真残留/误报」两类（§4 末条）。
