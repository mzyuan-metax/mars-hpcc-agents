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

- 模型部署：GGUF 量化模型（llama.cpp-mars 量化管线产出）经 Ollama 模型管理导入；
- 服务端点：`/completion`、`/v1/chat/completions`（OpenAI 兼容）；
- 健康检查与生成连贯性验证方法同 llama.cpp-mars（llama-bench 口径可复用）。

## 更新说明

- v0.40.23（12-21 发布）：纯集成移植，零源码补丁；配对 llama.cpp-mars v1.2.0 引擎。

## SDK 兼容

随 llama.cpp-mars 引擎走（SDK 升级先引擎后 Ollama）；GGML backend probe 接口稳定，
换 SDK 重跑生成验证即可。