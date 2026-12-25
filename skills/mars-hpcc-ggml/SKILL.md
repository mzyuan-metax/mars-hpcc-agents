---
name: mars-hpcc-ggml
description: 维护 ggml-mars 仓库（ggml 张量库 v1.3.0 → Mars HTHPCC，已发布 tag v1.3.0+hpcc3.10.2.6）：GGML_USE_HIP+GGML_USE_HPCC 双宏 vendor shim（9 文件/309 行，与 llama.cpp-mars shim 同源、单一事实源在 llama.cpp-mars 仓）、基线与 llama.cpp v1.2.0 树内 ggml 子树逐字节一致。触发词：ggml-mars、ggml Mars 移植、ggml shim 补丁、张量库 Mars。
---

# mars-hpcc-ggml —— ggml-mars（已发布）

> ggml（张量库）v1.3.0 → Mars HTHPCC。**状态：已发布**——mzyuan-metax/ggml-mars,
> 孤儿单提交 02be0e0 `Port ggml to Mars HTHPCC`,tag/Release `v1.3.0+hpcc3.10.2.6`（2026-12-20）。
> 真卡门禁全过：tbo CPU 28017/0、HPCC0 23742/0、HPCC1 23742/0。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/ggml-mars（main 基线；tag/Release v1.3.0+hpcc3.10.2.6，孤儿单提交 02be0e0） |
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

功能测试闭环（2026-12-25，§5A）：

- **一键 runner**：`bash mars/tests/run_all.sh`（GPU1 + flock + 逐后端 tbo CPU/HPCC0/HPCC1
  + 结构自检 + 测毕 ht-smi 复核；`GGML_SKIP_CPU=1` 仅 GPU 腿）。真机终验 ALL PASS
  （CPU 28017/0 + HPCC0 23742/0 + HPCC1 23742/0）。
- **门禁口径**：`test-backend-ops -b` 单值参数（后传覆盖先传），被跳过设备计入通过数——
  连用 `-b` 是假门禁；runner 已逐后端单独跑。**HPCC1 腿需双卡可见**（单卡 pin 下该卡
  枚举为 HPCC0）。
- **四态清单**：ops-coverage（逐后端 0 失败=100%）+ api-coverage（导出符号面
  1192/1192，分母口径头部声明）；README 中英双版十节。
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

## CUDA graphs（2026-12-20 实测启用,构建默认 GGML_CUDA_GRAPHS=ON）

1. **原关闭原因**：移植时保守默认（llama.cpp-mars 技能"已知限制"记录"graphs 未启用"）,
   并非不可用——本次实测全链路工作。
2. **实测数据**（经同源 llama.cpp 消费方 + 本仓 tbo 门禁）：
   - 正确性：Qwen3.5-2B 贪心 48/256 token 输出与 graphs OFF 逐字节一致；
   - 性能：Qwen3.5-2B tg128 87.69→90.81 t/s（+3.6%）；Qwen4-35B-A3B tg128 31.16→33.38（+7.1%）；
     pp512 持平；graphs ON 重建后 tbo 三后端（HPCC0/HPCC1/CPU）与 OFF 基线零回归；
   - 运行时特性位 `USE_GRAPHS = 1`；warmup→capture→instantiate→launch→reuse 全链路正常。
3. **已知降级**：`cudaGraphExecUpdate` 在 Mars 运行时返回 update failure → ggml 按设计回退
   destroy+re-instantiate（功能无损,属性变化步进付重实例化代价,后续优化点）。
4. **运行时基础**：`libruntime_cu.so` 完整映射 capture/instantiate/launch/ExecUpdate →
   `hcGraph*`（libhcruntime.so 导出 144 个 hcGraph* 符号）；设备 cc=CDNA3（AMD 偏移值）
   > GGML_CUDA_CC_VOLTA,不触发架构禁用。
5. **调试口径**：`GGML_CUDA_GRAPH_DEBUG=1` + llama 侧 `-v`（ggml DEBUG 日志需 verbosity ≥ DEBUG
   才透出,默认被 ERROR 级过滤——曾因此误判"无 graph 事件"）；`GGML_CUDA_DISABLE_GRAPHS=1` 可关。
6. **vLLM 无关性**：vLLM 不用 ggml；vLLM 的 CUDA graphs 走 torch→cudart(wcuda shim)→hcGraph*
   同一运行时基础（本实测已证明该基础可用）,启用与否是 vLLM-mars/torch-mars 层的事
   （如 --enforce-eager）,与 GGML_CUDA_GRAPHS 无关。

## 已完成

- [x] 建 GitHub 仓库 + 孤儿单提交 + tag + Release（按 mars-hpcc-github 规范,审计通过）
- [x] 红线审计；与 llama.cpp-mars 的 shim 同步状态核验（同源补丁,去 ggml/ 前缀,双向 apply 校验）
- [x] CUDA graphs 实测启用 + 验证 + 发布更新（9d7e3d4,amend 重打 tag,Release 关联完好）

## 性能优化波次（2026-12-26 轮 #11 闭环 CPU 面）

- **mars/PERF.md 在位**：CPU 后端 MUL_MAT op 级 perf 基线（tbo perf 模式）：
  k 维扫描 149→610 GFLOPS（k16→64）、n=1 向量形状 0.9–1.3 TFLOPS、q4_0 1.34 TFLOPS
  （访存 bound 与 llama.cpp 口径一致）；**GPU（HPCC）面阻塞于主机驱动态劣化**，
  恢复后 `-b HPCC0` 补录。
- op 名口径入档：ggml v1.3 无 MATMUL——matmul 即 `MUL_MAT`（`-o MATMUL` 假阴性根因）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
