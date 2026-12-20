---
name: mars-hpcc-ggml
description: 维护 ggml-mars（ggml 张量库 v1.3.0 → Mars HTHPCC，在建未发布）：GGML_USE_HIP+GGML_USE_HPCC 双宏 vendor shim（9 文件/309 行，与 llama.cpp-mars shim 同源、单一事实源在 llama.cpp-mars 仓）、基线与 llama.cpp v1.2.0 树内 ggml 子树逐字节一致。触发词：ggml-mars、ggml Mars 移植、ggml shim 补丁、张量库 Mars。
---

# mars-hpcc-ggml —— ggml-mars（在建）

> ggml（张量库）v1.3.0 → Mars HTHPCC。**状态：移植树完成（AGENTS.md 齐），GitHub 仓库未建**
> ——建仓发布时按本技能执行。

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

## 待办（建仓发布时）

- [ ] 建 GitHub 仓库 + 孤儿单提交 + tag + Release（按 mars-hpcc-github 规范）
- [ ] 红线审计；与 llama.cpp-mars 的 shim 同步状态核验