---
name: mars-hpcc-ollama
description: 维护 ollama-mars 仓库（Ollama v0.40.23 → Mars HTHPCC，零源码补丁纯集成移植）：Go 层无 GPU 代码经 llama-server 子进程驱动推理、GPU 引擎复用 llama.cpp-mars 构建产物、generic GGML backend probe dlopen 发现 Mars libggml-cuda.so、版本配对约束（v0.40.23 pin b13269 为 llama.cpp-mars v1.2.0 基线祖先）。触发词：ollama-mars 维护、Ollama Mars、GGML backend probe、llama-server 子进程集成、ollama 量化模型部署。
---

# mars-hpcc-ollama —— ollama-mars 仓库维护

> 维护 `mzyuan-metax/ollama-mars`（tag/Release `v0.40.23+hpcc3.10.2.6`）——Ollama
> （LLM 本地服务：API server + 模型管理 + 调度）→ Mars HTHPCC。
> **零源码补丁的纯集成移植**：上游树原样（baseline v0.40.23，仅移除 `.github/` CI）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/ollama-mars |
| Mars 版本标识 | `v0.40.23+hpcc3.10.2.6`（tag 即此形态） |
| 工作树 | dsh-space `ollama-mars-work/ollama-mars/`（移植树）+ `ollama-mars-work/src/ollama-v0.40.23/`（上游基线） |

## 依赖关系

**核心依赖**：**llama.cpp-mars 构建产物作原生 payload**（`lib/ollama/` + `lib/ollama/hpcc/`
布局）——Ollama Go 层不含 GPU 代码，经 spawn `llama-server` 子进程 + HTTP
（`/completion`、`/v1/chat/completions`）驱动推理。
**版本配对约束（硬）**：Ollama v0.40.23 pin llama.cpp `b13269`，是 llama.cpp-mars v1.2.0
基线的**祖先**（引擎是 Go 层期望的严格超集）——**v0.40.23 是正确配对**；
v0.40.25 pin `b13494`（比 v1.2.0 新 126 commit），会期望引擎不具备的特性，**不可用**。
**后代引擎实证（2026-12-29，item 66）**：v0.40.23（pin b13269）+ llama.cpp-mars b13494
引擎线（后代/超集）serve/create/generate/OpenAI 全端点正常、无配对报错——「祖先配对」
约束（引擎为 pin 的超集）在后代引擎上同样成立；见「真机运行矩阵实证」节。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-llamacpp` | GPU 引擎来源（llama.cpp-mars 构建产物 + GGUF 量化管线） |
| `mars-hpcc-ggml` | ggml 张量库底座（libggml-cuda.so 后端模块） |
| `mars-hpcc-gpu-specs` | INT4 量化（AWQ/W4A16/GPTQ）与 GGUF Q4_K_M 支持面 |

## 移植经验（集成架构三支柱）

1. **Go 层零 GPU 代码**：API server/模型管理/调度/GPU discovery 全部经子进程 + HTTP；
   无需任何 Ollama 源码改动。
2. **GPU 发现走 generic GGML backend probe**：dlopen `libggml-base.so`/`libggml.so` +
   `ggml_backend_load()` 加载后端模块——后端无关，Mars 构建的 `libggml-cuda.so`
   被自动发现为 GPU 设备。
3. **版本配对纪律**：升级 Ollama 前必须核对新 pin 的 llama.cpp commit 与
   llama.cpp-mars 基线的祖先/后继关系（见依赖关系节）。

## 编译

```bash
# 全量构建（仓库根）
cmake -B build .
cmake --build build --parallel 8
./ollama serve
# Go-only 快速迭代（复用已有原生 payload）
go build . && go run . serve
```

原生 payload：llama.cpp-mars 构建产物按 `lib/ollama/` + `lib/ollama/hpcc/` 布局就位。

## 测试与验证

功能测试闭环（2026-12-25，§5A 服务类）：

- **一键 runner**：`bash mars/tests/run_all.sh`（GPU1 + flock + serve 拉起 + 端点 +
  CLI + teardown 精确 kill 释放 GPU，trap 保障）；真机终验 **ALL PASS**
  （serve/create/generate/chat/openai/CLI 全 rc=0）。
- **四态清单**：service-api 5/7=71.4%（pull/push ❌ 网络门控；show/ps/embed/cp ⏳）+
  cli 7/13=53.8%（registry/account 族 ❌；run/stop/cp/runner ⏳）。
- **判定口径**：thinking 模型 content 可能为空（max_tokens 仅容思考）——连贯性以
  response/content/reasoning 任一非空判定。
- 模型部署：GGUF 量化模型经 Ollama 模型管理导入（air-gapped = create 本地 GGUF）；
- 健康检查与生成连贯性验证方法同 llama.cpp-mars（llama-bench 口径可复用）。

## 更新说明

- v0.40.23（12-21 发布）：纯集成移植，零源码补丁；配对 llama.cpp-mars v1.2.0 引擎。

## SDK 兼容

随 llama.cpp-mars 引擎走（SDK 升级先引擎后 Ollama）；GGML backend probe 接口稳定，
换 SDK 重跑生成验证即可。

## Feature follow-ups (2026-12-21)

- **FA**: `OLLAMA_FLASH_ATTENTION=1` overrides the `Library=="CUDA"` gate in
  `LlamaServerFlashAttention()` (backend is registered as `HPCC`). No source patch.
- **MTP**: request `options.draft_num_predict>0` → Ollama passes `--spec-type draft-mtp`.
  `hasMTPDraft()` checks `nextn_predict_layers` with arch-prefix auto-added by
  `Metadata.KeyValue()` — qwen4exp GGUF detected. **Must set `num_ctx` explicitly**:
  MTP doubles KV cache; default VRAM-derived ctx (262144) causes Load failed.
  Verified Qwen4-35B-A3B Q4_K_M: 33.34→44.34 t/s (+33%) with num_ctx=8192.
- **`ollama pull`**: air-gapped → `registry.ollama.ai:443 i/o timeout` (network, not port).
  Use `ollama create` from local GGUF. Private registry: fully-qualified model names.
- **Prebuilt package**: Release tarball `ollama-mars-v0.40.23-hpcc3.10.2.6-linux-x86_64.tar.gz`
  (93262082 bytes, sha256 229dbb19...), extracts to `~/ollama-mars` with env.sh.
- **README**: fixed install path `~/ollama-mars`, env-var table, no `<PREFIX>` placeholders.

## 真机资源纪律（必须遵守）

**测试/验证完毕后必须释放 GPU 资源**——真机是共享环境，遗留的 llama-server /
ollama serve 进程会占用显存并导致后续任务（编译、其他会话的推理）出现队列创建
超时（`htkwCreateQueueBlock ioctl ... timeout`）甚至挂起。

标准流程：

1. 查看占用：`ht-smi | tail -12`（Process 段列出 GPU 上 PID 与显存）。
2. 按 PID 精确清理：`kill <pid>`（先 ollama serve，再 llama-server 子进程）。
3. 复核：`ht-smi | tail -12` 应为 `no process found`。
4. 后续需要时再按 README 的 `~/ollama-mars/bin/ollama serve` 重新拉起。

**禁止** `pkill -f "ollama serve"` / `pkill -f "llama-server.*<port>"` 等模式匹配——
ssh 自身命令行含同样字符串会被匹配，导致会话被杀（exit 255）。用 `ss -ltnp` 找
PID 或 `ht-smi` 的 Process 段取 PID，再逐个 kill。

## 性能优化波次（2026-12-26 轮 #24 闭环）

- **mars/PERF.md 在位**：serve 面基线（Qwen3.5-2B IQ4_NL）——serve 就绪 **2 s**；
  /api/generate 中位 **508.6 ms/64 tok**（p95 6156 ms 首请求冷载离群）；引擎上报
  eval **134.3 tok/s**；稳态推得 ≈126 tok/s vs 引擎面 llama-bench 139.6 tok/s →
  Go 服务层开销 ≈10% 量级。引擎复用口径入档（ollama 无自有 GPU 内核）。

## CLI 面实证定界（2026-12-26 探针，Qwen3.5-2B-BF16 主权重）

- **PASS 实证**：create / show / run（生成含 "Hi" 输出）/ ps / stop / cp 全 rc=0。
- **embed**：v0.40.23 CLI 无 embed 命令（unknown command）→ 嵌入走 API /api/embed，
  CLI 面此项 = 命令不存在（非缺陷）。
- **runner 缺陷**：`ollama runner` → `Error: MLX not available: failed to load`——
  runner 子命令在 Linux/Mars 被路由到 MLX 加载器（平台错路由缺陷，入档待修）。
- 探针纪律：serve 按 PID kill + ht-smi 复核 no process found（残留 serve 计数清零）。

## 真机运行矩阵实证（2026-12-29 item 66，ollama bring-up）

mars-infer item 66 目标2 runtime 矩阵 ollama bring-up 实证（数据仓 mars-hpcc-data
a7ca005 raw JSON bench_meta.notes，mars-infer 侧统一推送）：

- **ignore_eos 不支持（静默忽略）**：v0.40.23 顶层字段 / options 透传 / 原生 /api/chat
  三入口实证均被静默忽略（不钉输出长度，"hi" prompt finish=stop 自然停）→ bench 口径
  改为 max_tokens 上限 + 实记 completion_tokens + 偏差标注（throughput 类 workload 实测
  跑满上限、无实际偏差；长输出 speedbench 类可能提前 EOS）。
- **thinking 流式字段名 = `reasoning`**（非 OpenAI `reasoning_content`）：打流/计数侧需
  适配同口径计入（content+reasoning 均计生成 token）；usage.completion_tokens =
  reasoning+content 总和已实证，流式 include_usage honored、chunk==usage 一致。
- **OLLAMA_NUM_PARALLEL=8 真并发**：服务端 8 slot 各全量 n_ctx_slot（无 ctx 切分）实证；
  c8/c1 扩展比正常无串行退化；但 c8 绝对值/扩展比低于 llama-server 直连 -np 8（Go 服务层
  并发调度开销，量级见 item 66 数据）→ ollama 面性能报告须注明服务层口径。
- **版本配对后代引擎实证**：v0.40.23（pin b13269）+ llama.cpp-mars b13494 引擎线
  （后代/超集）serve/create/generate/OpenAI 全端点正常、无配对报错——「祖先配对」约束
  在后代引擎上同样成立（依赖节已补）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
