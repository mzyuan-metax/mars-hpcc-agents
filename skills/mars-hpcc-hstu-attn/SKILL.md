---
name: mars-hpcc-hstu-attn
description: 维护 hstu-attn-mars 仓库（HSTU 层次序列转换注意力算子 1.0 → Mars HTHPCC，已发布 tag v1.0）：参考包为预编译 native wheel 内核源不可得 → 保留 Python API 契约、内核以 hcTriton 重写 varlen 前向/后向（纯 Python py3-none-any）、厂商 wheel 实证反推语义 + 双轨验证。触发词：hstu-attn-mars、HSTU Mars、HSTU 注意力移植、hcTriton 重写内核、生成式推荐算子。
---

# mars-hpcc-hstu-attn —— hstu-attn-mars

> HSTU（Hierarchical Sequential Transduction Unit）注意力算子 1.0 → Mars HTHPCC。
> **状态：已发布 + 功能测试闭环完成**（mzyuan-metax/hstu-attn-mars，tag v1.0；
> 2026-12-24 功能测试闭环：CPU 35/35、双轨 A 64/64、双轨 B 14/14 + 2 错误契约 SKIP）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/hstu-attn-mars（main + 1.0 版本分支；tag v1.0） |
| 分支等价规则 | `git diff --stat main origin/1.0` 为空 → 树逐字节一致，「1.0 由 main 测试覆盖」（2026-12-24 核实：两分支同指 170b539）；推送时两分支同步快进 |
| Mars 版本标识 | `hstu_attn1.0-hpcc3.10.2.6`（setuptools 规范化后以 pip install 实测为准） |
| 目标栈 | htcore1000（Mars GPU） |
| 工作树 | dsh-space `hstu-port/hstu-attn-mars/` |
| 镜像 | Gitee mzyuan-metax/hstu-attn-mars（sync-gitee.sh 可用；分支需逐个核对，脚本可能只推 main——1.0 落后时补推 `git push gitee refs/heads/main:refs/heads/1.0`） |

## 依赖关系

**运行依赖**：Mars 版 torch + hcTriton（内核运行时编译）——**纯 Python 包**
（py3-none-any），无 native extension、无 cu-bridge 依赖。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-dev-frameworks` | hcTriton 知识 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **参考包取证**：参考 HSTU attention 包为**预编译 native wheel**（CUDA 风格内核，厂商构建），
   **内核源不可得**——语义经厂商参考 wheel 实证反推（AGENTS.md §5 取证结论）。
2. **移植策略**：保留其 **Python API 契约**（函数签名、参数校验、错误文案、autograd 形态），
   内核以 **hcTriton 重写**为 varlen 前向/后向 Triton kernel。
3. **双轨验证**：vs fp32 torch 参考 + vs 厂商参考 oracle。

## 编译

纯 Python 构建（无设备编译链）。

## 测试与验证（功能测试闭环，2026-12-24）

- **一键入口**：`bash mars/tests/run_all.sh`（真机 GPU1，经 `flock /home/test/.gpu-test.lock`
  排队；HPCC_PATH/PYTHONPATH 自动 export；厂商 oracle venv 在位时自动跑双轨 B）。
- **结果**：CPU 单测 35/35、双轨 A（vs fp32 torch 参考）64/64、双轨 B（vs 厂商 oracle）
  14/14 PASS + 2 错误契约 SKIP（hd32 厂商拒绝/vdim 双方同文案）——全绿。
- **覆盖率**（清单在 `mars/reports/`）：算子 16/23（69.6%，ops-coverage.md）；
  函数 API 函数级 5/5（100%）、参数级 35/48（72.9%）、错误契约 11/11（api-coverage.md）。
  不涉及 CLI/服务/Web 三类。
- **判过线**：fp16 max|diff| ≤ 2e-2、bf16 ≤ 5e-2（vs fp32 参考）；双轨 B 容差
  2e-2 abs 或 2e-2 rel（HSTU 无 softmax 归一化 → 输出可大，需 rel 口径）。
- **目录规范就位**：`mars/`（PROMPT.md / requirements.txt / reports/ / scripts/install_deps.sh /
  tests/）；上游 README 无（参考包为二进制 wheel，无源码树 README，无需备份）；
  测试代码一律 `mars/tests/`（文件头含运行条件注释 + HPCC_PATH 自动 export）。

### 新坑（2026-12-24 批次实证）

1. **旧契约测试随功能支持而失效**：flash 路径（jagged_mask=None）从 stub 变为支持后，
   CPU 契约测试里旧的「flash stub raises」检查会穿透到 kernel 启动器，在 CPU 张量上
   报 Triton "Pointer argument cannot be accessed"（非契约异常）→ 接口校验测试须
   改用仍拒绝的路径（显式 `jagged_mask`）。**规律：特性从「拒绝」转「支持」时，
   对应的错误契约测试必须同步改写，否则测试闭环首跑即崩**。
2. **厂商 oracle venv 借共享 torch**：`venv-hstu-vendor` 无独立 torch，跑 dump 脚本须
   `PYTHONPATH=$HOME/fa-venv/lib/python3.12/site-packages`（run_all.sh 已自动处理；
   手工分步跑时最易漏）。
3. **torch 版本漂移**：AGENTS.md 旧记录 torch 2.13.0，真机实测 2.13.1
   （`2.13.1+torch2.13.1-hpcc3.10.2.6`）——验证状态以真机实测为准并回填。
4. **hcTriton JIT 缓存**：首跑编译较重（htcc 全配置 JIT），二跑缓存命中后全套
   （含双 venv 双轨）约 2 分钟——重跑验证不必每次预留长窗口，但首跑须 nohup 后台化。

## 发布状态

- ✅ 已发布：hstu-attn-mars tag v1.0（12-20 核实）；发布规范与红线审计按 mars-hpcc-github 执行完毕。
- ✅ 功能测试闭环（2026-12-24）：commits c3136fc（test：mars/tests 一键套件）+
  5e895c8（docs：覆盖率清单与 mars 脚手架）；GitHub/Gitee 双仓 main+1.0 已推送；
  tag v1.0 保持在发布提交 170b539 不动；Projects 看板已回写。

## 关联

厂商 wheel 库在列 hstu_attn-1.0（S2 全系）——binary_only 备选路径存在；
本移植为源码轨（hcTriton 重写）。

## 性能优化波次（2026-12-26 轮 #26 闭环）

- **mars/PERF.md 在位**：HSTU varlen 核基线（T4096 H8 D128 bf16）——**1.787 ms =
  38.5 TFLOPS eff**，与同族 flash_attn_varlen 参照（1.868 ms / 36.8）持平偏优——
  hcTriton 重写核处于 triton 注意力能力带无异常慢面；跨核类别差口径同
  flash-prefill 台账入档。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
