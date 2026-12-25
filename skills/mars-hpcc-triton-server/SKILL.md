---
name: mars-hpcc-triton-server
description: 维护 triton-inference-server-mars 仓库（NVIDIA Triton Inference Server 2.77.0 → Mars HTHPCC）：零上游源码改动（适配全在构建编排层）、离线依赖镜像 insteadOf 机制、CPU 服务端层 + minimal 后端 e2e 交付、与 OpenAI Triton 编译器（triton-mars）不同物。触发词：triton-inference-server-mars 维护、Triton 推理服务 Mars、libtritonserver、KServe v2、模型仓库调度、TIS 部署。
---

# mars-hpcc-triton-server —— triton-inference-server-mars 仓库维护

> 维护 `mzyuan-metax/triton-inference-server-mars`（tag/Release v2.77.0）——NVIDIA
> Triton Inference Server（超重 C++ 推理服务栈：core + HTTP/gRPC 前端 KServe v2 +
> 模型仓库 + 调度/动态批处理 + Backend C API + ensemble/BLS + 指标）→ Mars HTHPCC。
> **⚠️ 与 OpenAI Triton 编译器（triton-mars 仓）不同物**，两者无依赖关系。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/triton-inference-server-mars（main = 上游快照 + `mars/` 交付物） |
| 版本线 | 上游 main 快照（TRITON_VERSION 2.77.0dev，server HEAD ae3f188d，2026-12-19）；上游无 release tag → 发布即 main 快照 |
| 伴生仓快照 | core a4cbd737 / common 53b818bb / third_party e8648293 / backend c92e0b51（离线 bundle 按同一时刻固定） |
| Mars 版本标识 | `triton-inference-server2.77.0-hpcc3.10.2.6` |
| 工作树 | dsh-space `triton-server-mars-work/triton-inference-server-mars/` |

## 依赖关系

**交付范围**（评估 + 定界 + 最小有用子集）：CPU 服务端层（模型仓库/调度/HTTP 协议/
指标）+ minimal 示例后端端到端验证；**GPU 推理后端为独立上游仓**，集成路线见 AGENTS.md §7。
**构建依赖**：gcc/g++ ≥ 11（C++20；实测 11.4 通过——stop_token/jthread/span/concepts
探针全过）、make、python3 ≥3.8、git；离线依赖包：cmake 3.31.10 / boost 1.89 头文件 /
openssl 3.0.18 静态库 + 三方 git 镜像（grpc v1.81.1 含物化子模块、libevent、
prometheus-cpp、pybind11、rapidjson）+ triton 伴生仓快照 + cp310 wheelhouse。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机构建方法论 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **零上游源码改动**：适配全部落在构建编排层（`mars/` 目录）——离线依赖镜像、
   构建脚本、验证脚本；上游树原样（仅按发布规范移除 CI/治理文件）。
2. **离线依赖镜像机制**（不改上游源码的关键）：
   - `git config url.<local>.insteadOf <github-url>`（经 `GIT_CONFIG_GLOBAL` 注入）；
   - `TRITON_REPO_ORGANIZATION=file://<mirror>`（上游 CMake 原生参数）。
3. **`mars/` 交付物**：setup_offline_env.sh（工具链）/ build_tritonserver.sh（服务端核心
   + HTTP 前端 + minimal 后端）/ verify_e2e.sh（启动→模型加载→HTTP 推理断言→端点检查→
   退出）/ model_repository/minimal_nonbatching/ / BUNDLE.md（依赖清单）/
   gitconfig.offline（insteadOf 模板）。

## 编译

```bash
# 离线真机，前置见 mars/BUNDLE.md
bash mars/setup_offline_env.sh        # cmake/boost/openssl 工具链
bash mars/build_tritonserver.sh       # 服务端核心 + HTTP 前端 + minimal 后端
bash mars/verify_e2e.sh               # 端到端验证
```

## 测试与验证

- verify_e2e.sh：启动服务 → minimal 模型加载 → HTTP 推理断言 → 端点检查（健康/就绪/
  模型元数据）→ 退出；全链路通过为门禁。
- **一键 runner（2026-12-25 入库）**：`bash mars/tests/run_all.sh`（flock 排队 +
  HPCC_PATH export + verify_e2e 包装 + 测毕 ht-smi 复核）；真机终验 **ALL PASS**
  （KServe v2 HTTP 推理断言 + 端点全通）。四态清单 service-api 实证面 6/6=100%
  （gRPC/metrics/GPU 后端 ⏳ 不计分母）。README 中英双版 + AGENTS §6A。

## 更新说明

- v2.77.0（12-21 发布）：CPU 服务端层 + minimal 后端 e2e；GPU 后端集成待上游仓移植。

## SDK 兼容

CPU 服务端层不直接依赖 SDK（GPU 后端集成时经 cu-bridge）；上游快照升级时伴生仓
快照须同步重取（bundle 清单按同一时刻固定）。

## 性能优化波次（2026-12-25 轮 #5 已闭环）

- **mars/PERF.md 台账在位**：服务层基线（KServe v2 HTTP + minimal 后端回显）顺序
  median **0.169 ms** / p95 0.287 ms；并发 C=4 **2437.6 rps**——服务编排开销亚毫秒，
  推理时延由后端决定（CPU 服务层口径，与厂商 oracle 含 GPU 推理口径差异说明入档）。
- 拉起口径 = verify_e2e.sh 同族（install/triton/lib + vendor-libs libb64 +
  verify-backends/minimal staging + `--allow-http=true` 需布尔值入档）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
