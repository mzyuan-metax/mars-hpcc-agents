---
name: mars-hpcc-lmcache
description: 维护 lmcache-mars 仓库（LMCache LLM 推理 KV cache 管理层 0.5.4 → Mars HTHPCC）：中立 Python 源码零命名迁移、C++/CUDA 面经 cu-bridge、仅 2 处守护性适配（死代码/不可移植 PTX）、torch.cuda 可用即自动选 cuda 后端；含 air-gapped 功能测试闭环（HF 离线守护/HPCC_PATH 时序/服务 API 协议契约）。触发词：lmcache-mars 维护、LMCache Mars、KV cache 管理移植、v1 缓存引擎、平台抽象层 DeviceSpec。
---

# mars-hpcc-lmcache —— lmcache-mars 仓库维护

> 维护 `mzyuan-metax/lmcache-mars`（tag v0.5.4）——LMCache（LLM 推理 KV cache 管理层，
> 降 TTFT 提吞吐；GPU/CPU/disk/S3 多级缓存，集成 vLLM/SGLang）0.5.4 移植。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/lmcache-mars（main 基线 + 0.5.4 版本分支；孤儿单提交，tag v0.5.4） |
| 上游 | LMCache tag v0.5.4（2026-08）；wheel 版本由 SETUPTOOLS_SCM_PRETEND_VERSION 承载 |
| Mars 版本标识 | `lmcache0.5.4-hpcc3.10.2.6`（PEP 440 文件名 `+lmcache0.5.4.hpcc3.10.2.6`，pip 显示回连字符形态，二者同义） |
| 目标栈 | htcore1000/1500；torch 基线 **2.13.1（H2D 修复版）**、triton 3.6、Python 3.12 |
| 工作树 | dsh-space `lmcache-mars-work/lmcache-mars/` |

## 依赖关系

**运行依赖**：Mars 版 torch（2.13.1 H2D 修复版）、triton、hcPyTorch（torch.cuda 命名空间）、
numba（+llvmlite、numpy<=2.2.6——`import lmcache` 硬依赖，缺失静默降级 CLI-only）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机构建 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **无命名空间迁移需求**：上游为中立 Python 源码 + 标准 CUDA/C++ 扩展——
   Python 面**零改动**直接对齐；`mars-hpcc-convert` 本包未用到。
2. **C++/CUDA 面经 cu-bridge**（nvcc→cucc→htcc）构建。
3. **源码适配仅 2 处**（工作树 AGENTS.md §5.1/§5.2）：均为**死代码/不可移植 PTX
   的守护性处理**（cuda_fp8.h 死包含守护宏；mp_mem_kernels 内联 PTX→普通向量访问）。
4. **平台检测零改动**：目标栈 `torch.cuda` 可用 → 上游平台抽象层（DeviceSpec 注册表 +
   cuda/cpu 后端 + torch_ops 纯 torch 回退）自动选择 cuda 后端。

## 编译

Python 面 pip 安装 + C++/CUDA 扩展经 cu-bridge 构建；口径见工作树 AGENTS.md §4-5。
要点：`BUILD_WITH_CUDA=1` + `TORCH_CUDA_ARCH_LIST=8.0` 单 arch、`MAX_JOBS=16` 共享机
错峰、隔离 venv `--system-site-packages`（严禁污染基线 torch 环境）。

## 功能测试闭环（2026-12-24 全量，air-gapped 真机）

**测试体系**：`mars/tests/`（run_all.sh 一键 + env_setup.sh 环境门 + 结构化 5 文件 +
run_upstream_suites.sh 上游可跑面）；GPU 排队 `flock -w 7200 <lock>`（脚本不自 flock
防双锁）；四态覆盖率报告入 `mars/reports/`（函数 API 75% / CLI 100% / 服务 API 92%），
逐项明细入 `mars/docs/`。

**关键坑（新增，真机实证）**：

1. **HPCC_PATH 时序（硬约束）**：mars torch 在 `import torch` 时以
   `USE_HPCC = bool(os.getenv("HPCC_PATH"))` 门控 hpcc 后端——HPCC_PATH 必须
   **先于任何 python/torch 启动**导出（env_setup.sh 为第一层门；conftest/模块头
   为第二层）。违反时序不报错但静默走非 hpcc 路径。
2. **air-gapped cli 套件网络挂起**：`tests/cli/` 的 bench workloads 用例构造
   workload 时 `try_load_tokenizer("test-model")` → `AutoTokenizer.from_pretrained`
   → huggingface_hub HEAD `https://huggingface.co/...`；离线机连接黑洞 + hub 库
   5 次指数退避重试（1+2+4+8+16s+）逐用例累积 → 套件挂起至超时（EXIT=143）。
   **规避**：环境统一离线守护 `HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
   TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1`——查找快速失败
   （LocalEntryNotFoundError），上游 `try_load_tokenizer` 已捕获返回 None，
   测试断言只覆盖 workload config 不受影响。修复后 cli 631 全过。
   **通用化**：任何 air-gapped 机跑含 HF/transformers 依赖路径的测试套件，
   先挂这组离线守护（跨项目候选，见反哺）。
3. **服务 API 协议契约**（自写服务测试必对齐真实协议，首跑失败实证）：
   - `lmcache_server` socket 协议：`ClientMetaMessage.serialize()` 对**一切命令**
     （含 HEALTH）要求非空 key（`key.to_string()`）——服务端 HEALTH 忽略 key，
     客户端侧仍须传真实 key；帧格式 = struct 打包 meta（packlength）+ 可选 payload。
   - `lmcache_controller`（FastAPI）：`GET /` 在前端静态资产未随 wheel 打包时返回
     **404（文档化行为）**；`/lookup`、`/health` 等数据路径经 controller manager
     派发到**已注册 worker**，无 worker 时不可确定性断言 200。自写测试应走
     `/openapi.json` 路由集 + schema 确定性校验；worker 数据路径属集成栈范畴。
4. **cli 套件退出时段错误（偶发）**：用例全过后解释器退出阶段一次 core dump
   （EXIT=139），faulthandler 复跑未复现——疑 CUDA/numba teardown 竞态；
   测试结论不受影响，复现时用 `-X faulthandler` 定位。
5. **telemetry 测试 ERROR 日志噪声**："ContinuousUsageContext instance already
   created" 为测试内预期路径（文案自注 "except in test"），非失败。

**验证规模**（2026-12-24）：上游可跑面 10 批次 2033 passed + 15 skipped + 1 xpassed；
结构化套件（平台后端/KV 引擎 e2e/守护适配/CLI 面/服务 API）全过；补充批次
valkey connector 66 / internal_api_server 104 / mp_coordinator。5 个 collect 导入
错误 = 可选依赖缺失（bigtable/awscrt/vllm），对应面定性入四态清单。

## SDK 兼容

torch 基线钉在 2.13.1（H2D 修复版）——torch 升级需先确认 H2D 修复是否上游化；
cu-bridge PTX 守护面（§5 两处）随 SDK 升级复核。

## 7 项 KNOWN-ISSUES 深挖定界（2026-12-26 探针）

- **环境缺口实证**：venv-lmcache 无 vllm/sglang（集成层 + CLI describe/ping/query/
  kvcache-clear 真实服务路径同缺口）；redis-server/valkey-server 二进制无（真服务器
  路径缺口；连接器 mock 面已支持）。
- **serde 压缩 codec 级 round-trip 实证**：asym_k16_v8 fp8 路径
  quantize_v_fp8/dequantize_v_fp8（ScaleScope.PER_TENSOR + scales (1,1,1)）
  **rel=0.0266**（fp8 e4m3 量化误差类）；turboquant Serializer/Deserializer 类在位
  （config 驱动）。分布式路径本身仍范畴外，codec 面已实证。
- **hcTriton 面**：compute/attention/utils 导入在位（vllm 函数 lazy）；kernel 执行面
  受 hcTriton 后端缺口约束（口径不变）。

## 待验证 / 已知缺口

- [ ] cli 退出时段错误（EXIT=139）根因：faulthandler 单次未复现；复现条件=
      连续批次运行后首跑，验证手段=`-X faulthandler` traceback 定位（2026-12-24 登记）
- [ ] Redis/Valkey 真服务器对拍：连接器 mock 面已 66 passed，真服务端路径待
      离线 wheelhouse 补服务端后验证（2026-12-24 登记）
- [ ] KV 传输内核 64-lane warp 调优空间（当前仅功能正确性，无性能基线）
