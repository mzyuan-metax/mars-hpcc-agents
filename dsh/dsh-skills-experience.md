# DSH 技能体系经验总结

> 基于 2026-12 对本机 `~/.dsh/skills/` 下 19 个 mars-hpcc 技能的盘点与 DSH 文档（dsh-doc skill）研读整理。
> 目的：沉淀 DSH 技能「怎么写、怎么装、怎么维护」的经验，供后续技能开发迭代参考。

## 1. DSH 技能机制（事实基础）

### 1.1 安装位置与结构

```
~/.dsh/skills/<技能名>/
├── SKILL.md          # 必需：YAML frontmatter + 正文
├── references/       # 可选：详细文档（按需加载）
├── scripts/          # 可选：可执行工具
└── config.example.json  # 可选：配置模板（真实 config.json 不进仓库）
```

- 技能目录拷入 `~/.dsh/skills/` 即被 DSH 发现，**新会话生效**，无需注册。
- 每个技能在会话中只暴露 frontmatter 的 `name` + `description` 给模型（目录级摘要）；
  模型判断相关后才通过 `skill` 工具加载完整 `SKILL.md`（渐进式披露）。
- `references/` 下的文件由 SKILL.md 正文指引模型按需读取，不占常驻上下文。

### 1.2 SKILL.md 格式

```markdown
---
name: mars-hpcc-vllm
description: <一句话定位：做什么 + 管线概要 + 关键产出>。触发词：<词1>、<词2>、...。
---

# 标题 —— 副标题
（正文：SOP、规则表、验证清单、已知坑、资源导览）
```

## 2. 技能编写经验（8 条规则）

1. **description 是唯一发现入口**。模型只看得到它——必须包含「做什么 + 适用场景 + 触发词」。
   触发词要覆盖用户的口语说法（如「maca 转 mars」「真机编译」「镜像迁移」），
   这是技能被正确触发的关键。本机所有成熟技能都遵循此模式。

2. **渐进式披露，SKILL.md 保持主干**。SKILL.md 写 SOP 主线 + 决策表 + 坑清单（本机实践：
   100~150 行为宜）；大表（完整规则、API 索引、手册全文）放 `references/`，正文给导览。
   反例是把所有细节堆进正文，常驻上下文膨胀且触发后加载慢。

3. **技能间显式分工**。每个技能正文放一张「技能 | 角色」分工表，说明与相邻技能的
   上下游/互斥关系（如 `mars-metax-vllm` 是 `mars-hpcc-vllm` 的前置；
   `mars-hpcc-convert` 是通用工具、`mars-hpcc-vllm` 是专属管线）。
   分工表能显著减少触发歧义。

4. **数据与代码分离，规则表驱动**。命名/映射规则放 `references/rules.json`
   （exact/camel/prefix 三类 + 不替换清单），转换器 `scripts/convert.py` 只实现引擎。
   规则迭代（如新增 htsml/HCCL 映射）只改 JSON，不动代码，且可 diff 可审计。

5. **dry-run / verify 内建设计**。转换器必须带 `--dry-run`（只看计划）与 `--verify`
   （残留核查）模式——批量替换类工具的安全性全靠这两个模式 + 保护清单（DNR）。

6. **已知坑逐条留痕**。`references/known-issues.md` / `pitfalls.md` 按
   「现象/根因/处置/实证来源」记录（如 tokenizer 误伤 Obamacare→Obahpccre、
   make 假 PASS 骨架 wheel、hctlass 头包含顺序）。坑是技能最值钱的资产。

7. **真机校准标注**。凡经真机验证的结论显式标注（如「3.10.2.6 头文件共 50 个 hccl* 函数」
   「htcc 位于 $HPCC_PATH/htgpu_llvm/bin/」）；未验证的写「待真机确认」。
   本机 dev-* 系列技能均有 `*-calibration-3.10.2.6.md` 类文件承载。

8. **安全铁律（进仓库前必做脱敏）**。
   - 真实 `config.json`（含密码）不进 git，只留 `config.example.json`；
   - 服务器 IP/内网 IP 用占位符（`<阿里云服务器公网IP>` 等）；
   - 脚本不得硬编码默认密码（本机曾发现 remote_run.py 硬编码 RP 默认值，入库前已清除，
     凭据一律走环境变量）；
   - 入库前跑一遍扫描：IP 正则 + password/token/secret 赋值语句 + 公网可达地址。

## 3. 现有技能生态盘点（19 个，2026-12-18）

### 3.1 分类

| 类别 | 技能 | 角色 |
|---|---|---|
| 符号迁移工具 | `mars-hpcc-convert` | 通用 maca→hpcc 盲替换 CLI（scan/apply/verify） |
| 框架迁移管线 | `mars-hpcc-vllm` | vLLM 专属：规则表+边界感知转换+分支发布约定 |
| | `mars-hpcc-torch` | 框架级移植方法论（S1~S7，含验证门禁） |
| 上游适配 | `mars-metax-vllm` | vLLM 官方 → vLLM-metax（沐曦侧，迁移前置） |
| 构建/验证 | `mars-hpcc-offline-build` | 离线真卡机 venv 编译+真卡测试 |
| 镜像迁移 | `mars-metax-docker-image` | 阿里云 ACR 镜像迁移 |
| 平台知识 | `mars-hpcc-dev-overview` | 软件栈总览/驱动 SDK/平台工具 |
| | `mars-hpcc-dev-runtime` | hc_runtime API（15 模块 181 API） |
| | `mars-hpcc-dev-cpp` | 设备端 C++ 编程 |
| | `mars-hpcc-dev-frameworks` | hcPyTorch/hcApex/hcTriton |
| | `mars-hpcc-dev-hccl` | HCCL 集合通信 |
| | `mars-hpcc-dev-libraries` | 计算库/算子库合集 |
| | `mars-hpcc-dev-apps` | 应用开发与部署 |
| | `mars-hpcc-dev-profiling` | hcProfiler/hcTracer 性能分析 |

### 3.2 演进史（旧名 → 新名）

| 旧技能（已废弃倾向） | 新技能 | 变化 |
|---|---|---|
| `maca2hpcc` | `mars-hpcc-convert` | 更名 + 新增 flash-attention 案例与规则同步备份 |
| `mars` | `mars-hpcc-vllm` | 更名 + known-issues/convert.py 迭代 |
| `metax` | `mars-metax-vllm` | 更名 |
| `offline-hpcc-build` | `mars-hpcc-offline-build` | 更名 + AGENTS.md/SKILL.md 更新 |
| `acr-image-migrate` | `mars-metax-docker-image` | 更名 |

**命名约定**：`mars-hpcc-*` = Mars/HTHPCC 侧；`mars-metax-*` = MetaX/MACA 侧；
`mars-hpcc-dev-*` = 平台开发知识库（与迁移工具链分开）。

**遗留问题（已于 2026-12-18 处置）**：新旧 5 对技能曾同时装在 `~/.dsh/skills/`，
触发词完全相同，造成选择噪音。已从 `~/.dsh/skills/` 移除 5 个旧技能（19→14）；
仓库工作区同样只保留现行技能，旧版需要时从 git 历史恢复。并同步修复依赖：
`~/.local/bin/maca2hpcc` 入口重定向到 `mars-hpcc-convert/scripts/migrate.py`、
`mars-hpcc-vllm` 正文旧路径 `~/.dsh/skills/mars` 已修正。

## 4. hpcc 适配规则体系要点（技能群的核心知识）

- **核心结论**：Mars HTHPCC 与沐曦 MXMACA 同源同构，唯一差异是命名空间前缀
  （mc/mx/maca → hc/ht/hpcc）；迁移 = 系统化命名替换 + 构建脚本调整，而非重写。
- **三类替换规则**（按数组顺序、长串优先）：
  - `exact`：边界感知（两侧非字母数字），防 Obamacare/Macabre 类自然词误伤；
  - `camel`：`Maca/Mxsml` 专用，允许大写跟随、禁小写跟随；
  - `prefix`：词首 `mc/mx` + 大写 → `hc/ht`（mcError_t→hcError_t）。
- **不替换清单（DNR）**：CUDA 兼容语义两栈共用——`cuda/cucc/CUDA_PATH/sm_80/threadIdx/
  __device__` 等；非厂商 token——`MX_SCALE`（Triton 浮点格式）、`dsml`（tokenizer 标记）。
- **不变式**（框架移植）：`torch.cuda` 命名空间保留不改名；官方参照 wheel = 一致性基线。
- **验证门禁**：verify 无残留 → 文件数公式（源−24）→ compileall → 与上一版分支 diff 全可解释
  → 真机编译 + e2e；框架级另有 CA-1/CA-2/算子精度矩阵/一致性对照（详见 mars-hpcc-torch）。

## 5. 平台使用经验（DSH 侧）

- 技能更新流程：改 `~/.dsh/skills/<名>/` → 新会话验证触发 → 同步回本仓库 skills/ 存档 → 提交。
- 技能含可执行脚本时，注意脚本内路径引用（如 `SKILL=~/.dsh/skills/mars` 这类硬编码路径
  应随技能更名同步更新——mars-hpcc-vllm 正文仍引用旧路径 `~/.dsh/skills/mars`，属待修复项）。
- 多技能协作时让模型先 `list_agents`/读分工表再动手，避免在错误的技能管线上操作。

## 6. 跨工作区共享可写目录配置（2026-12-24 实证）

**问题**：项目会话在 `workspace-write` 模式下只能写当前工作区，无法把 RSI 反哺
直接落盘到 `mars-hpcc-agents` / `~/.dsh/skills`。曾评估三案：
项目仓 `mars/skills/` + 汇聚脚本（引入分支副本与保鲜复杂度）、每工作区维护会话
（会话管理复杂）、DSH 插件（权限问题本质在 sandbox，不必写插件）——**均弃用**。

**最简解**：`sandbox-policy` 的 `additionalWritableRoots` 是**全局、所有会话共享、
重启后持久**的额外可写根（无需插件、无需 session 级 `registerWritableRoot`；
后者仅按会话授权且 resume/fork 后失效）。

### 6.1 配置写法

在 `~/.dsh/profiles/web/cordis.patch.yml` 追加 override 行（`id` 与默认行一致以覆盖）：

```yaml
- id: sandbox-policy
  name: '@deepseek-ai/dsh-sandbox-policy'
  config:
    mode: !!js process.env.DSH_PERMISSION_MODE ?? 'workspace-write'
    workspaceRoot: !!js process.cwd()
    additionalWritableRoots:
      - /home/yuanmingzhuo/dsh-space-mars/mars-hpcc-agents
      - /home/yuanmingzhuo/.dsh/skills
```

- `mode` 与 `workspaceRoot` 必须保留原 `!!js` 表达式（与 `--dump-config` 默认行一致），
  否则覆盖后丢失默认模式与 cwd 根；
- `read-only` 模式**忽略** `additionalWritableRoots`，必须是 `workspace-write`；
- 路径必须为绝对路径、真实目录、非符号链接，否则 `confine()` 抛 `SANDBOX_INVALID_ROOT`；
- Linux bwrap / Seatbelt / Landlock 均支持；Windows ACL 后端仅 file tools 认额外根，
  进程权限不变。

### 6.2 生效与验证

1. `dsh --profile web --dump-config | grep -A5 additionalWritableRoots` 确认 composed 配置；
2. **重启 DSH Web**（Cordis 启动时冻结 `additionalWritableRoots`，热改不生效）；
3. 在任意工作区会话验证：对两个目录各做一次写 → 读 → 删除探针；
4. 会话运行时上下文会显示 `Additional writable directories: [...]`。

### 6.3 配套规范

技能反哺必须**按顺序双写**（见 `mars-hpcc-github` §0.10）：
① `mars-hpcc-agents/skills/<技能>/`（权威源）→ ② `~/.dsh/skills/<技能>/`（环境生效）
→ ③ `sync-sanitize.sh --check` 门禁 → ④ 记 CHANGELOG、提交推送双仓库。
只写一处不算完成。

## 7. DSH 上下文自动压缩（compaction）配置实证（2026-12-26）

### 7.1 插件族与分工

| 插件 | 作用 |
| --- | --- |
| `@deepseek-ai/dsh-compaction-basic` | 核心：token 压力增大时自动把最老历史浓缩为摘要 |
| `@deepseek-ai/dsh-command-compact` | `/compact` 手动即时压缩命令 |
| `@deepseek-ai/dsh-compaction-tool-result-pruner` | 先无模型调用裁剪超长工具输出，裁够就跳过摘要 |
| `@deepseek-ai/dsh-image-offload` | 图片外置 |
| `@deepseek-ai/dsh-token-meter` | token 计量（触发阈值依据，前置依赖） |

### 7.2 机制：oldest-first，与「久远的压狠、recent 不动」需求天然吻合

- 触发：压力超过 `min(W×thresholdRatio, W−O−headroomTokens)`（默认 0.8 / 预留输出 / 65536）；
- 压缩：最老的「平衡区间」（工具调用/结果成对完整、不含首条 system）整体替换为
  一条 `<compacted-summary>` 摘要消息；**最近尾部逐字保留**（`retainRatio` 默认 0.16×(W−O)）；
- 渐进多档：压完仍超阈值按 `compactionRetries` 再压；超长会话反复压缩时旧摘要被再次
  摘要——越久远的历史压得越厉害，等效梯度压缩；
- 溢出兜底：provider 确认 `CONTEXT_WINDOW_EXCEEDED` 时绕过阈值做最大化压缩并重试
  （`maxOverflowRetries` 默认 1）；
- 摘要模型：默认用「产出最新助手消息的模型」；可 `summarizationProvider`+`summarizationModel`
  指定便宜模型。

### 7.3 前置条件：适配器必须声明 contextWindow

- 自定义 openai-completions 端点不会自报窗口，**不声明则无法计算阈值**
  （`TargetPressureConfigError`）；
- 实测法：`curl <baseURL>/models` 读 sglang 的 `max_model_len`
  （本机 qwen4-3/qwen4-4 端点均 1048576）；
- 写入 `cordis.patch.yml` 的 provider `models[].contextWindow`（正整数）。

### 7.4 生效方式（两类配置区别对待）

- **provider 的 `contextWindow`**：providers 文档明确「适配器下一次请求重读，无需重启」；
- **插件启停**：`plugin_manager set_plugin`（`include:compaction-basic` /
  `include:command-compact`）即时 `application: applied`；
- **sandbox-policy 类配置**（`additionalWritableRoots` 等）：启动时冻结，必须重启
  （见 §6.2）——同一份 `cordis.patch.yml`，不同插件的生效语义不同，勿一概而论。

### 7.5 全部可调参数（默认值）

`thresholdRatio 0.8` / `headroomTokens 65536` / `retainRatio 0.16`（与 `retainTokens`
互斥）/ `maxTokens`（摘要输出上限，默认随 headroom）/ `compactionRetries 1` /
`maxOverflowRetries 1` / `modelPolicies[]`（按 provider+model 精确覆盖）/
`summarizationProvider`+`summarizationModel` / `auto true`。

调优示例（更早触发、保留更少原文、摘要走便宜模型）：

```yaml
- id: compaction-basic
  name: "@deepseek-ai/dsh-compaction-basic"
  config:
    thresholdRatio: 0.7
    retainRatio: 0.1
    summarizationProvider: qwen4-3
    summarizationModel: /models/Qwen4-35B-A3B
```

### 7.6 验证方法

1. `plugin_manager list_plugins` 确认两插件 `enabled: true`；
2. 长会话观察：超阈值后自动出现压缩事件（报告浓缩条数与释放 token 数）；
3. 任意会话输入 `/compact` 手动压缩，低于阈值也生效；
4. 压缩摘要只保留返回文本（reasoning/工具调用不进 checkpoint）。

### 7.7 更正：cordis.patch.yml 配置变更可热生效（2026-12-26 实证）

此前 §6.2/§7.4 「patch 文件只在启动时解析」的结论**不完整**。实证：

- `@deepseek-ai/dsh-hmr` 用 chokidar **监听 profile 的 `cordis.patch.yml`**
  （及 home 级 patch、overlay、profile `package.json`）；
- 文件变更 → `reconcileProfile()` → `recomposeProfile()` **实时重配运行中的
  loader**：配置变更即时注入（插件按新配置重挂载），**无需重启进程、不中断
  在执行会话**；只有**模块代码**变更才可能报 `restartReason`（旧代码继续跑到
  重启为止）；
- 验证手段：`cordis_inspect` Host `Service.listService`（service=compaction
  存在即插件挂载成功）+ `Config.listConfigs`（entry 的投影 schema）；
  配置非法会 fail-fast（插件加载失败、服务消失），服务在 = 配置被接受；
- 实例：给 compaction-basic 写入 thresholdRatio 0.7 / retainRatio 0.1 /
  summarizationProvider qwen4-3 / modelPolicies（qwen4-3+qwen4-4 双路由）后，
  保存即热生效，`ctx.compaction` 服务存活确认。

结论修正：`additionalWritableRoots` 等 sandbox-policy 配置同样可经此路径热生效；
「必须重启」仅适用于模块代码级变更（如插件 lib 文件），且即便那种情况，
HMR 也会让旧代码继续运行直到下次重启，不会崩溃。
