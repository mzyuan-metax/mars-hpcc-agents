---
name: mars-hpcc-ggml
description: 维护 ggml-mars（ggml 张量库 v1.3.0 → Mars HTHPCC，在建未发布）：GGML_USE_HIP+GGML_USE_HPCC 双宏 vendor shim（9 文件/309 行，与 llama.cpp-mars shim 同源、单一事实源在 llama.cpp-mars 仓）、基线与 llama.cpp v1.2.0 树内 ggml 子树逐字节一致。触发词：ggml-mars、ggml Mars 移植、ggml shim 补丁、张量库 Mars。
---

# mars-hpcc-ggml —— ggml-mars（已发布）

> ggml（张量库）v1.3.0 → Mars HTHPCC。**状态：已发布**——mzyuan-metax/ggml-mars,
> 孤儿单提交 02be0e0 `Port ggml to Mars HTHPCC`,tag/Release `v1.3.0+hpcc3.10.2.6`（2026-12-20）。
> 真卡门禁全过：tbo CPU 28017/0、HPCC0 23742/0、HPCC1 23742/0。

## 仓库与发布约定（建仓时生效）

| 项 | 约定 |
|---|---|
| 仓库（待建） | mzyuan-metax/ggml-mars（main 基线） |
| 上游 | ggml 上游开发位于 llama.cpp monorepo 的 ggml/ 子树，独立仓库为同步镜像；本仓基线 v1.3.0 与 llama.cpp v1.2.0 树内 ggml/ 子树**逐字节一致**（全树 diff 核验） |
| Mars 版本标识 | `ggml1.3.0-hpcc3.10.2.6` |
| 目标栈 | htcore1000（X201）/ htcore1500（X203） |
| 工作树 | dsh-space `ggml-mars-work/ggml-mars/` |

## 依赖关系

**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-llamacpp` | **shim 补丁单一事实源**（本仓补丁为其去 `ggml/` 前缀副本） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **双宏 vendor shim 方案**：不新写后端、不改 kernel；以 `GGML_USE_HIP` + `GGML_USE_HPCC`
   双宏让 ggml 的 CUDA 后端在 ROCm/CDNA3 兼容路径上运行于 Mars GPU。
2. **补丁规模**：9 文件 / 309 行（只动 `src/ggml-cuda/` 与 `include/ggml-cuda.h`），
   原件 `mars/ggml-hpcc-shim.patch`。
3. **单一事实源纪律**：该补丁与 llama.cpp-mars 的 `mars/llama.cpp-hpcc-shim.patch` 同源
   （仅路径前缀 `ggml/` 之差）——**单一事实源在 llama.cpp-mars 仓库**，本仓补丁为其去前缀副本；
   shim 变更须两处同步（以 llama.cpp-mars 为准）。
4. **不做命名替换迁移**：上游为纯 CUDA 代码，无厂商专有栈符号——移植靠 shim 补丁。

## 编译

shim 方案构建（同 llama.cpp-mars 双路径：手工 htcc / CMake+cu-bridge 虚拟工具链）；
口径见工作树 AGENTS.md。

## 测试与验证

- 真机算子/端到端验证（数据见工作树 AGENTS.md）。

## 实测要点（2026-12-20 发布时沉淀）

1. **`test-backend-ops -b` 为单值参数（后传覆盖先传）,且被跳过的设备计入通过数**——
   `-b HPCC0 -b HPCC1 -b CPU` 连用实际只测 CPU,是假门禁（llama.cpp-mars 技能旧门禁命令
   即此误区,已订正）。正确：每后端单独跑,或不带 `-b`（测全部 GPU、自动跳过 CPU）。
2. **GPU 卡上有外部负载时,新进程的队列创建可能无限超时挂起**
   （`htkwCreateQueueBlock ioctl create queue block timeout ... Retrying.`）——
   跑 tbo/推理前先 `ht-smi` 确认目标卡空闲；卡空闲后复跑即干净通过（环境因素,非构建问题）。
3. 独立构建（GGML_BACKEND_DL=ON）导出 `ggml_backend_init`,动态后端加载可用；
   llama.cpp 侧构建为静态链接配置不导出该入口（CMake 配置差异,非源码差异）。
4. 产物一致性：与 llama.cpp-mars 的 libggml-cuda.so fattn 内核符号 215:215 一致、
   导出 ggml 符号 1192:1191（唯一差异 ggml_backend_init,见上条）。

## 已完成

- [x] 建 GitHub 仓库 + 孤儿单提交 + tag + Release（按 mars-hpcc-github 规范,审计通过）
- [x] 红线审计；与 llama.cpp-mars 的 shim 同步状态核验（同源补丁,去 ggml/ 前缀,双向 apply 校验）