# pytorch-mars —— 移植与编译指南

> 拿到本文档 + Mars HTHPCC SDK 环境即可编译与测试运行；SDK 版本差异见文末兼容说明。
> 方法论全文见 [iteration-history.md](iteration-history.md)（S1~S7），工作区全貌见 [iteration-status.md](iteration-status.md)。

## 基本信息

| 项 | 值 |
|---|---|
| 上游源 | pytorch/pytorch 官方 tag（2.0.0 / 2.4.0 / 2.6.0 / 2.8.0 / 2.10.0 / 2.13.0） |
| 我方仓库 | mzyuan-metax/pytorch-mars（分支=版本线，tag `<版本>-mars3.10.2.6`） |
| 已发布版本 | 2.0.0 / 2.4.0 / 2.6.0 / 2.8.0 / 2.10.0 / 2.13.0（2.0 为 cp310，其余 cp312） |
| wheel | `torch-<版本>+mars<SDK版本>-cp3xx-cp3xx-linux_x86_64.whl`（273~448MB） |
| 形态 | 源码全量编译（cu-bridge 链） |
| 参照基线 | 官方 wheel-only 参照包（如 hpcc-pytorch2.13-py312-3.10.2.6-x86_64.tar.xz）= 一致性对照物 |

## 移植经验

1. **命名空间适配**：只改框架自身命名空间与 SDK 符号层（maca/MetaX/mc/mx → hpcc/Mars/hc/ht）；
   **`torch.cuda` API 命名空间保留不改**（CUDA 兼容语义两栈共用，cu-bridge 呈现 CUDA 接口）。
2. **版本升级移植 = 三方合并**：base=上一版上游 / ours=新版上游 / theirs=上一版适配成品，
   逐文件合并、冲突逐处解决；历史工具链适配（编译器开关/命名修复）移植到新版。
3. **USE_HPCC 设备守卫**：设备侧能力差异用 `#ifdef USE_HPCC` / CMake 选项门控；
   门控改动复核必附**预处理器配平计数**（#if*/#endif 逐文件核对——单 TU 编译通过不能替代）。
4. **命名替换保护项（DNR）**：`mxn` 系 FBGEMM 矩阵术语、`MX`（OCP microscaling 格式名，
   quack `mx_utils` 不得改名）、CUDA 兼容 token（`cuda/cucc/sm_80/threadIdx` 等）不替换；
   盲替换曾造成 `transpose_mxn→transpose_htn` 误伤（P1）与 tokenizer 词表损坏。
5. **launcher 分派语义核对**：opaque/nocast vs dynamic-cast 替换差异会产生值转换损坏
   （torch.where P0 案例）——分派语义核对入评审清单，算子矩阵全量兜底。
6. **语言标准拆分**：设备侧 C++17（cu-bridge 呈现的 CUDA 方言上限）、宿主侧 C++20（`-Xcompiler` 透传）。

## 编译经验

**构建链**：`nvcc` 接口 → cu-bridge `cucc` 包装器 → `htcc` 设备编译器；
`CUCC_PATH=$HPCC_PATH/tools/cu-bridge`；`htcc` 位于 `$HPCC_PATH/htgpu_llvm/bin/`（不在 `bin/`）。

**离线一键编译**（远程无网环境，素材：offline_bundle/offline_build.sh）：

```bash
# 环境变量
export HPCC_PATH=/opt/hpcc                 # SDK 路径
export PYTORCH_HPCC_VERSION=3.10.2.6       # 版本后缀 → 生成 <上游版本>+mars3.10.2.6
export MAX_JOBS=$(nproc)                   # 并行度
export ENABLE_NINJA=1                      # 有 ninja 则开（无 ninja 回退串行 distutils，极慢）
export SMOKE_TEST=1                        # 编译后安装 wheel 并导入冒烟

bash offline_build.sh <源码目录> <bundle目录>
# bundle 含：pip_deps/（离线依赖 wheel）、docker 静态包（可选容器化）
```

**仓库内构建入口**：`hpcc_tools/build_and_run.sh --hpcc_path <sdk> --py_setup_cmd bdist_wheel --max_jobs <N>`；
内部口径 `CUCC_CMAKE_ENTRY=2`、`CUCC_TARGETS=htcore1000`（目标架构可按机型覆盖）。

**构建坑**（真实踩过）：

1. **make 假 PASS**：make 失败仍 exit 0 并打包骨架 wheel——硬门槛 = wheel 存在 + 体积下限 + verify 非零退出即失败；
2. **防假 PASS 三步核验**：构建 RC=0 → 关键 `.so` mtime 新鲜 → nm 对照新符号在位；
3. **include 子目录缺头误诊**：SDK 头在 `include/<子目录>/`（运行时头在 `include/hcr/`）；
   htcc 有内置路径兜底、宿主 g++ 没有——报「缺头」先查子目录；
4. **静默失败编译开关**：如 `-htgpu-hoist-else-arrive=true` 使 htcc 静默退出 0 不产 .o——可疑开关逐 TU 隔离验证；
5. **vendor 世代漂移**：树内 vendor 子模块（kineto 类）世代旧于参照时，以参照 wheel 对齐版为准；
6. **TORCH_FN/yaml 注册 = 加载期地址物化**：kernel 符号缺席 → dlopen 失败 → `import torch` 必败；
   符号扫描须含 yaml + 显式注册 + 全树 C++ 引用三面。

## 测试运行

- **G2 算子精度**：算子矩阵 × dtype（fp32/fp16/bf16）× shape，GPU vs CPU 参考，TF32 关闭保公平；
  2.13 实测 445 PASS / 0 FAIL / 3 SKIP / 2 WARN（int4mm hctlass 实做 24/24 超参照）。
- **G3 框架测试**：API P0/P1 分级 + 场景（训练/推理/checkpoint 往返）；2.13 实测 152/0，P0/P1 100%。
- **e2e/功能**：真卡功能 27/27 + 分布式 5/5（X201、hccl、TF32 off）；证据存档 `team/test/`。
- **一致性门禁**：CA-1 版本命名与参照包精确一致；CA-2 torch.ops schema 全等（2.13 实测 4362=4362）；
  nm 符号对照零未归因。

## 更新说明

- 2.0/2.4/2.10：2026-12-17 发布（2.0 用 cp310——上游 ABI 边界）；2.6/2.8：12-18 发布（三方合并+补完工具链适配）；
  2.13：12-17 首发（G0–G5 全门禁）；其后追加 CI 清理 + README 改进。
- **2.15.0 进行中**：三方合并工作流（adapted-2.15-work + .compare-2.15）。
- 功能缺口（文档化，用户已裁决接收）：AsyncMM（sm90 TMA/hccl 原语缺失）、GroupMM bf16 fast path、
  RowwiseScaledMM/ScaledGroupMM fp8×fp8、2.0 MHA-BLAS 符号缺口。

## 相关技能

| 技能 | 角色 |
|---|---|
| `mars-hpcc-torch` | 框架级移植方法论（S1~S7 + 门禁判据，本指南的展开版） |
| `mars-hpcc-offline-build` | 离线真卡机编译底座（依赖准备/传输/venv/真卡测试） |
| `mars-hpcc-convert` | 通用命名替换 CLI（S2 的执行工具） |

## SDK 版本兼容注意

- **版本后缀随 SDK**：`PYTORCH_HPCC_VERSION` 默认=SDK 版本；换 SDK 版本重编时 wheel 戳自动跟随
  （`+mars<新SDK版本>`），但与官方参照包的命名一致性（CA-1）以新参照包为准。
- **已知 SDK 相关事实**（3.10.2.6 实证，换版本需复核）：htcc 位于 `htgpu_llvm/bin/`；
  cu-bridge 呈现 CUDA 11.6 接口；`-maxmregcount` 类 MetaX 专有 flag 在 htgpu_llvm 中不存在。
- **检查清单**：① `ht-smi` 确认 GPU 与驱动；② `which htcc`（或查 `$HPCC_PATH/htgpu_llvm/bin/`）；
  ③ SDK 头文件子目录结构（`include/hcr/` 等）；④ cu-bridge conf.json 的 flag 翻译表；
  ⑤ 参照包是否存在对应 SDK 版本（无参照则 CA-1/CA-2 门禁降级为自洽验证）。