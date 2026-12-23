---
name: mars-hpcc-github
description: Mars HTHPCC 移植仓库的 GitHub 侧规范技能：仓库命名与描述规则（仓库名=开源仓库名-mars、描述固定模板且不含 GPU 型号、默认 org=mzyuan-metax）、git commit 日志规则（极简、无厂商标识、无版本号）、GitHub Release notes 规则（从简、版本由 tag 承载）、发布的 mars 版本命名规则（框架名称+框架版本+hpcc+SDK版本）、README 十节规范（概述含版本小节/特性/功能/提示词/编译/验证/运行Demo/Requirements/Release情况/免责声明，丰富记录重要内容，专项内容引用 OPS.md 等文档，免责声明含联系邮箱，README 禁 SDK 版本号但允许 HTHPCC SDK ≥ X.Y.Z 最低约束）、移植测试报告五类覆盖规范（算子/函数API/命令行参数/服务API接口/Web界面，项目有什么测什么，覆盖率总结入 README 功能节、支持/不支持清单含原因单独存 mars/reports/、测试代码入 mars/tests/ 可复现）、项目目录结构规范（源码原始结构 + README 备份 + AGENTS.md + mars/ 统一目录存放测试报告/测试代码/插件代码/脚本/提示词）、AGENTS.md 规则（约束/条件/过程描述的标准载体，重要事项/踩坑/验证数据/已知限制，移植测试细节均存于此，仓内唯一 SDK 版本/mars 版本标识载体）、GitHub Projects 维护规范（每仓一看板承载项目进展与待做清单：版本状态/已知问题/待执行计划三个跟踪 issue，任何写入动作必须回写 Projects，agents 读取清单干活，读开放写走项目写权限）。合并工作区全部约定：org/仓库/分支命名、孤儿单提交发布、CI 清理、禁串红线审计（子串级）、secret-scanning 误报清洗、amend+force-push 历史清理、GitHub API 发布工具链与已知坑。触发词：commit 规范、提交信息、release notes、mars 版本、版本命名、仓库名称、仓库描述、README 规范、README 结构、AGENTS.md、OPS.md、孤儿单提交、force push、禁串审计、推送保护、GitHub 发布约定、tag 规范、mzyuan-metax 发布、Projects 维护、项目进展、待做清单、进展看板、回写 Projects、待执行计划。
---

# mars-hpcc-github —— 移植仓库的 GitHub 发布与文档规范

Mars HTHPCC 移植仓库（`mzyuan-metax/*-mars` 等）推送到 GitHub 时**一切文本内容**
（commit message、release notes、README、AGENTS.md、源码注释）的统一规范。
迁移/转换/构建本身见上游技能（见分工表）；本技能只管「推到 GitHub 长什么样」。

与其他技能的分工：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-convert` / `mars-hpcc-vllm` / `mars-hpcc-torch` / `mars-hpcc-offline-build` | 迁移、转换、构建、真卡验证（本技能的上游） |
| `mars-hpcc-llamacpp` / `mars-hpcc-vllm` | 各含单项目专属发布约定（本技能是其通用化超集；冲突时项目约定优先） |
| `mars-metax-*` | 厂商侧（MetaX/MACA）适配，与对外发布无关 |
| **本技能** | GitHub 侧：仓库命名/描述 / commit / README / AGENTS.md / Release notes / mars 版本命名 + 发布 SOP + 红线审计 |

## 0. 总铁律（先于一切细则）

1. **禁串红线**：推送到 git 的一切内容（源码、README、AGENTS、注释、release notes、
   commit message、分支名以外的元数据）**不得出现**厂商与源栈标识：
   `metax` / `maca` / `MetaX` / `MXMACA` / `沐曦` / `metax-tech` / `MetaX-MACA` / `mxgpu` 等。
   - **子串级、大小写不敏感**审计（词边界审计会漏：`EMACallback` 含 "MACa" 真实案例；
     `gpuDirectRDMACapable` 同族——均已更名）。已知自然词误报清单见 `scripts/audit.sh`。
   - 对外只呈现**目标栈口径**：`hpcc` / `mars` / `ht` / `htcc` / `hc_runtime` / `htcore`；
     GPU 一律泛称 `Mars GPU`（型号标识见 §0.6）。
2. **版本号规则（2026-12-19 确立）**：**commit message 与 release notes 正文不出现任何版本号**
   ——含上游项目版本（2.6.3 / 0.35.0）、SDK 版本（3.10.2.6）、栈后缀（`+hpcc3.x` / `+mars3.x` /
   `+maca3.x`）、torch 版本（2.13）、内部代号分支名（`0.25.0_release3.8.0`）等。
   - 版本信息只由 **tag 名、Release 标题、分支名（`<version>` / `v0.X.Y-dev`）、
     mars 版本标识（§3）、wheel 文件名**承载。
   - **专有名词含数字不算版本号**：项目/模型/架构名（`FlashAttention-2`、`Qwen3.5`、`htcore1000`）
     是名词不是版本标识，允许出现。
   - AGENTS.md 正文**可以**记录版本线信息（含 mars 版本标识）；**README 不得出现 SDK 版本
     号与 mars 版本标识**——SDK 版本是公共变量（环境级信息，随构建环境变化，不属项目私有），
     由 AGENTS.md §1 / wheel 版本段 / Release 附件承载（§3、§5.2，2026-12-23 新增）；
     本条只约束 commit 与 release notes。
3. **零 CI**：推送前移除 `.github/`（workflows / actions / dependabot / ISSUE 模板 / CODEOWNERS）、
   `.gitlab-ci.yml`、`azure-pipelines.yml`、`.travis.yml`、`.ci/` 等；
   `git push origin --delete dependabot/*` 清已有分支（防 dependabot 噪音 + 上游 CI 必失败白耗额度）。
4. **零运维信息**：离线机 IP/密码、内网路径、迁移规则明细、凭据——只放 `~/.dsh/skills/`（本地、
   不推送），严禁进任何会被 git 提交的文件。凭据经环境变量或 git credential store 注入。
5. **历史即红线**：已推送内容若违反 1/3/4 → 重写为干净单提交 + force push（forks 会扩散，
   先确认 forks=0；GitHub 短期按 SHA 保留不可达提交，彻底 404 需等 GC 或联系 Support）。
6. **GPU 型号标识（2026-12-19 确立，2026-12-21 修订）**：**X 系 GPU 型号（`X201` / `X203` /
   `X204` 等）在项目仓库及其元数据的一切位置不得出现**——commit message、release notes、
   README、AGENTS.md、源码注释、构建脚本、仓库描述（About）、Projects 条目；一律泛称
   `Mars GPU` / `Mars HTHPCC`（仓库描述模板只保留 AI 框架口径，如
   `llama.cpp on Mars HTHPCC Platform`，见 §4.2）。
   - **架构编号**（`htcore1000` / `1500` / `1600` 等）属编译器/目标技术口径：AGENTS.md、
     源码、构建资料/脚本可保留（编译所需）；commit / release notes / README / 仓库描述
     不得出现。
   - `scripts/audit.sh` 专项：X 系型号全树检查；X 系+架构编号检查覆盖 commit/notes/README。
7. **默认 org（2026-12-21 确立）**：无特殊要求时，一切仓库一律建在并维护于 **`mzyuan-metax`**
   org——含新建仓库、推送、Release、GitHub Projects 看板、镜像/二进制发布记录。
8. **Projects 回写（2026-12-21 确立）**：mzyuan-metax 仓库的**任何写入动作**——迭代、维护、
   issue 处理、版本发布记录、打包、tag、更新镜像、二进制包等——必须同步在 org GitHub
   Projects 看板维护更新（§11）；Projects 承载**项目进展和待做清单**，agents 读取清单
   干活、完成后回写。**写入走项目写权限；读不受影响，均可读。**

## 0A. 一句话速记

> 默认 org `mzyuan-metax`；描述/README/commit/notes 无 GPU 型号；README 十节且禁 SDK 版本号
> （HTHPCC SDK ≥ X.Y.Z 最低约束除外）；
> 移植测试五类覆盖（有什么测什么；README 只写涉及类别、必附覆盖率/支持率结论禁空话，
> 清单入 mars/reports/、测试代码入 mars/tests/ 可复现）；
> 移植文件统一 mars/ 目录；一切写入回写 Projects（版本状态 / 已知问题 / 待执行计划）；
> 双仓库提交：GitHub 全量规范 + Gitee 镜像（只代码/tag/Release，项目管理不镜像，§12）。

## 1. git commit 规则（最严——单行、极简）

### 1.1 提交形态

| 项 | 约定 |
|---|---|
| 形态 | 迁移产物 = **孤儿单提交**（`git checkout --orphan`，无父提交、干净历史） |
| 分支 | `main`（基线/最新）+ `<version>` 版本分支双推；vLLM-mars 线例外：`v0.X.Y-dev` |
| 作者 | `<repo-name> <dev@<repo-name>.org>`（仓库级身份，如 `triton-mars <dev@triton-mars.org>`）；`vLLM-mars` / `llama.cpp-mars` 沿用 `pytorch-mars <dev@pytorch-mars.org>` |
| 条数 | 一个移植版本 = 一个提交。多提交工作流最后 squash 进孤儿提交 |

### 1.2 提交信息模板

**移植/导入提交（孤儿单提交）**——祈使句、≤50 字符、无版本号、无厂商标识、无 body：

```
Port <Project> to Mars HTHPCC
```

例：`Port FlashAttention to Mars HTHPCC`、`Port flash-linear-attention to Mars HTHPCC`。

**增量提交**（发布后的文档/修复）——Conventional Commits：

```
<type>(<scope>): <description>
```

- type：`docs` / `fix` / `chore` / `refactor` / `test` / `build` / `perf` / `style` / `revert` / `ci`。
- description：祈使句、小写开头、≤50 字符、结尾无句号。例：`docs: standardize README`。
- 需要 body 时空一行再写，72 字符换行，只讲 what/why 不讲 how（Chris Beams 七规则：
  主题与 body 空行分隔、主题≤50 字符（硬限 72）、首字母大写、句号结尾、祈使语气、
  body 72 字符换行、body 讲 what/why）。

### 1.3 禁止事项（commit message）

- ✗ 任何版本号/版本标识（见 §0.2）；✗ 厂商标识（见 §0.1）；✗ 内网 IP/路径/凭据；
- ✗ GPU 型号/架构编号（见 §0.6）；✗ 徽章/CI 工作流引用（树内不得含 CI 配置，§0.3）；
- ✗ 超长 message（GitHub UI 72 字符截断、50 字符警告）；✗ 句号结尾；✗ 过去式/进行式。

### 1.4 事后修正

修已推送的源码：`git commit --amend` + force-push **双分支与 tag**（Release 按 tag 引用自动跟随）。
修前确认 forks=0；重写式发布后必查 release 列表（删 tag 重建后旧 release 可能不自动消失）。

### 1.5 好/坏对照

| 判定 | 示例 | 原因 |
|---|---|---|
| ✅ | `Port SageAttention to Mars HTHPCC` | 祈使、短、无版本无厂商 |
| ✅ | `docs: standardize README` | Conventional、短 |
| ❌ | `Mamba-SSM 2.2.4 port for Mars X201 / HTHPCC (hpcc/mars) stack` | 含版本号、超长（旧口径，已被 §0.2 取代） |
| ❌ | `vllm 0.35.0 maca→hpcc 迁移` | 含版本号 + 厂商标识 |
| ❌ | `Fixed bug` / `update` | 非祈使、无信息量 |

## 2. GitHub Release notes 规则（从简）

| 项 | 约定 |
|---|---|
| tag | `v<上游版本>`（与上游 tag 同名，如 `v2.6.3` / `v0.5.0`）；孤儿单提交上强制重打（`git tag -f`） |
| 标题 | tag 名，或 `v<X.Y.Z> — Mars HTHPCC port`（**标题是版本允许出现处**） |
| 正文 | **≤3 句，禁版本号、厂商标识、CI/徽章引用、GPU 型号编号（§0.6）**：是什么 + 目标栈 + 验证一句话。环境口径不进 notes |
| 附件 | 预编译 wheel；本地版本段用 **mars 版本标识**（§3，如 `+torch2.15-hpcc3.10.2.6`）；大文件空响应=瞬态→幂等重试 |
| 预发布 | 无可用 wheel/需特定环境时标 prerelease |
| 数量 | 一个 tag 一个 release；重写式发布后核对 release 数、清理重复项 |

正文模板与好/坏例见 `references/templates.md` §3。

## 3. mars 版本命名规则（发布版本标识，2026-12-19 确立）

**每个发布的 mars 版本，其版本标识一律为：**

```
<框架名称><框架版本>-hpcc<SDK版本>
```

**示例**：`torch2.15-hpcc3.10.2.6`、`vllm0.35.0-hpcc3.10.2.6`、`flash-attention2.6.3-hpcc3.10.2.6`。

| 组成 | 取值 | 说明 |
|---|---|---|
| 框架名称 | 上游项目/包名，照写（`torch`、`vllm`、`flash-attention`、`sglang`…） | 与仓库/上游口径一致 |
| 框架版本 | 上游版本号照写（`2.15`、`0.35.0`、`2.6.3`…） | 不带 `+`/前缀 |
| `-hpcc` | 固定字面量 | 目标栈标识（对外口径） |
| SDK 版本 | hpcc SDK 版本号（现 `3.10.2.6`） | 随构建所用 SDK |

**应用位置**（2026-12-23 修订：**README 不再是应用位置**——标识含 SDK 版本号，
README 禁 SDK 版本号（§5.2，SDK 版本属公共变量））：

1. **AGENTS.md** §1 仓库概述「目标栈/版本」条目（**仓内唯一载体**，模板见 `references/templates.md` §2）。
2. **wheel 本地版本段**（PEP 440 local segment）：`<pkg>-<框架版本>+<框架名称><框架版本>-hpcc<SDK版本>`，
   如 `torch-2.15.0+torch2.15-hpcc3.10.2.6-...whl`。**新产物一律新标识**；旧标识
   （`+mars<SDK>`、`+hpcc<SDK>.torch<torch_ver>`、`+<SDK>.torch<ver>` 等散式）只存量保留、不回填。
3. **Release 附件说明/台账**：以同一标识指代该次发布（Release 标题仍按 §2 用 tag）。

**边界**：mars 版本标识属「版本承载层」（与 tag/标题/分支/wheel 同级），**不违反**
commit/release notes 零版本号红线（§0.2）——commit 与 notes 正文依旧不得出现它。

## 4. 仓库命名与描述（2026-12-19 确立）

### 4.1 仓库名称

- **默认 org = `mzyuan-metax`**（§0.7）：无特殊要求时一律建在该 org 下；org 同时是
  GitHub Projects 看板的宿主（§11）。
- **`<开源仓库名称>-mars`**（全小写、连字符；org = `mzyuan-metax`）。
  例：`flash-attention-mars`、`pytorch-mars`、`triton-mars`。
- **仓库名跟随上游仓库名，而非 wheel 包名**：即使迁移中 wheel 包名有改动
  （如 `cupy` 改名 `hcpy`），仓库名仍为 `cupy-mars`；whl 包名以实际依赖/包名
  为准（hcpy 情形产出 `hcpy` 包）。
- 例外：自研库（如 `hcoplib`）保持自身名称、不加 `-mars` 后缀。

### 4.2 仓库描述（About 字段，固定模板；2026-12-21 修订）

```
<开源仓库名称> on Mars HTHPCC Platform
```

例：`llama.cpp on Mars HTHPCC Platform`、`PyTorch on Mars HTHPCC Platform`。

- `<开源仓库名称>` 用上游项目通行名（与 commit message 的 `Port <Project>` 同口径），
  如 `FlashAttention`、`SGLang`、`vLLM`。
- **仓库描述不得含 GPU 型号**（2026-12-21 修订：旧模板尾部
  `, supports X201 and X203 GPUs` 废除，存量仓库已统一移除——§0.6 全仓禁型号）。
- 描述同样禁厂商标识（§0.1）与运维信息（§0.4）。设置用
  `PATCH /repos/{org}/{repo} {"description": ...}`，设置后回读核验。

## 5. README 规则（十节规范，2026-12-19 确立，2026-12-23 修订）

**原则**：README 是仓库主入口文档，**尽量丰富、放重要内容**；能引用其他文件的就引用
（如算子相关可新建 `OPS.md`，README 引用之）；**约束、条件、过程描述放 AGENTS.md**（§6）；
**测试细节（覆盖率清单、逐项数据）放 AGENTS.md / `mars/reports/`**（§5A）。

### 5.1 结构（十节，顺序固定）

> 顶层节标题加序号（`## 1. 概述` … `## 9. Release 情况`）；**免责声明不编号**（2026-12-23 确立）。

1. **概述**：描述参考是做什么的——可取材对应开源仓库（上游 README 定位段），
   上游没有的根据项目作用生成。带上游源链接 + 许可证 + **版本小节**
   （分支 | 版本 | 特性要点 表——自原「特性」节移入并更名；版本列只记上游版本，
   **不含 SDK 版本号**，§5.2）。
2. **特性**：列举**支持项与不支持项**（逐条；支持项与上游能力对齐的写明版本范围；
   细节清单见 AGENTS.md 与 `mars/reports/` 覆盖率清单）。
3. **功能**：功能能力（核心功能/使用场景，逐条）+ **测试覆盖情况**——**只写项目
   涉及的覆盖类别**（§5A）：不涉及的类别整行不写（不留「不涉及/N/A」占位）；
   涉及的类别**必须给出结论——覆盖率或支持率**（每类一句或小表，如「算子：
   120/120 用例通过，覆盖率 100%」「函数 API：30/40，支持率 75%」），**禁空话**
   （不写「已充分测试/全面验证」类模糊表述）；支持/不支持清单引用
   `mars/reports/` 清单文件；逐项数据与方法在 AGENTS.md。
4. **提示词**：**精简、规范、可复制的提示词**（置于可复制代码块；覆盖环境检测/下载源码/
   编译/安装/运行 Demo）+ 指向 `mars/PROMPT.md` 的链接（完整版与约束）。内联提示词须精简
   （非全文、可被用户直接复制）；完整版在 `mars/PROMPT.md`（结构化文档，**不命名"技能"**）。
5. **编译**：编译命令、前置条件（核心命令 + 一句前置；完整环境细节在 AGENTS.md）。
   依赖与环境要求统一见 **Requirements 节**（第 8 节），此处不重复。
6. **验证**：测试命令、测试条件（硬件/环境/数据条件；测试数据与逐项结果在 AGENTS.md）。
7. **运行（Demo）**：部署命令、Demo 案例、模型、算子性能（算子相关可新建 `OPS.md` 并引用）。
   **安装说明用具体包名**（`.run`/`.tar.gz` 文件名含 SDK 版本，照留——安装命令须可复制，§5.2 例外②）。
8. **Requirements**（置于 Release 之上，2026-12-23 确立）——硬件/软件/依赖要求统一在此：
   - **硬件**：Mars GPU（泛称，§0.6）等；
   - **软件门槛**：HTHPCC SDK 最低版本约束，写作 `HTHPCC SDK ≥ X.Y.Z`（§5.2 例外形式）；
     驱动等前置；
   - **关键依赖紧凑表**（框架/主要库 + 版本；Python/SDK 等样板行不默认列出）；
     **依赖项为 mars-hpcc 生态项目（`mzyuan-metax/*-mars` 兄弟仓库）时：依赖名写仓库名并加
     超链接（指向该仓库 GitHub，如 `[ggml-mars](https://github.com/mzyuan-metax/ggml-mars)`），
     版本只记上游版本、不带 SDK 标识**（不出现 `-hpcc<SDK>` / `+hpcc<SDK>` 后缀——§5.2 红线
     在兄弟仓库依赖上的直接体现）；
   - 指向依赖文件（`mars/requirements.txt` 或 `mars/DEPS.md`，§6A.6）与安装脚本
     `mars/scripts/install_deps.sh`；完整精确版本锁定在依赖文件。
9. **Release 情况**：tag + 预编译 wheel 附件说明、Releases 页链接；许可与引用（LICENSE + 上游 bibtex 可留）在此带一句。
10. **免责声明**（置底、固定文案逐字见 `references/templates.md` §1，
    **含联系邮箱 labelnet@foxmail.com**；措辞不得增删改）。

### 5.2 禁止事项（README）

- ✗ 厂商标识（红线）；✗ 内网 IP/路径/凭据/运维细节；✗ CI 徽章/工作流引用；
- ✗ GPU 型号/架构编号（`X201` / `htcore1000` 等 → 泛称 "Mars GPU"，§0.6）；
- ✗ **SDK 版本号与 mars 版本标识**（2026-12-23 新增红线：SDK 版本是公共变量、环境级
  信息，随构建环境变化 → **描述性版本声明**由 AGENTS.md §1 / wheel 版本段 / Release 附件
  承载，§0.2/§3；`audit.sh` 检查 #6）。**例外（2026-12-23 修订，允许出现）**：
  ① 最低版本约束 `HTHPCC SDK ≥ X.Y.Z`（项目兼容性门槛）；
  ② **具体软件包 / `.run` 包文件名**——安装说明需具体、可复制的包名，包名中 SDK 版本保留
  （如 `llamacpp-mars-v1.2.0-hpcc3.10.2.6-x86_64.run`，§5.1.7）；
  ③ **依赖模块版本号**——依赖文件 `mars/DEPS.md` / `requirements.txt` 中依赖模块版本保留
  SDK 版本（§6A.6；mars/ 允许 SDK，§6A.5）。
  `audit.sh` 检查 #6 对 ① 约束形式与 ② 包文件名（hpcc 版本 + 包扩展名连续 token）豁免。
  **分工**：README 依赖表的 mars 兄弟仓库引用用「仓库名 + 超链接 + 上游版本」（无 SDK，便于
  阅读）；精确 SDK 版本由 DEPS.md 与安装包名承载（②③）。
- ✗ 环境变量全量 export 块、编译踩坑说明、逐项测试数据、wheel 大小表（→ AGENTS.md / 专项文档）；
- ✗ 版本号堆砌（仅「版本」小节表中的上游版本可出现，其余指向 tag/AGENTS.md）。

模板见 `references/templates.md` §1。

## 5A. 移植测试报告规范（五类覆盖，2026-12-23 确立）

**原则：项目有什么测什么**——移植项目只测其涉及的覆盖类别（如只涉及算子与函数
API，就只测这两类）；**README「功能」节随之只写涉及类别：不涉及的整行不写
（不留占位），涉及的必须写覆盖率/支持率结论（禁空话；2026-12-23 用户规范）**；
每类产出测试报告：**覆盖率总结入 README「功能」节，支持/不支持清单单独存储**
（`mars/reports/`），逐项数据与方法入 AGENTS.md。

| # | 覆盖类别 | 适用场景 | 清单文件 |
|---|---|---|---|
| 1 | 算子 | 项目实现 GPU/CPU 算子 | `mars/reports/ops-coverage.md` |
| 2 | 函数 API | 项目对外暴露函数/接口 API | `mars/reports/api-coverage.md` |
| 3 | 命令行参数 | 项目有 CLI 可执行/入口 | `mars/reports/cli-coverage.md` |
| 4 | 服务 API 接口 | 项目为服务（HTTP/RPC 等） | `mars/reports/service-api-coverage.md` |
| 5 | Web 界面 | 项目有 Web UI | `mars/reports/web-coverage.md` |

**清单文件要求**（每类）：

- 支持清单：逐条（名称 + 一句话说明 + 验证方式/结果）；
- 不支持清单：逐条（名称 + **不支持原因**：硬件门控/编译器缺口/上游未实现/
  有意裁剪等——原因必须具体，不得写"未知"）；
- 覆盖率 = 支持数 /（支持 + 不支持）总数，文件头部标注；README「功能」节
  总结须与清单一致。

**测试代码**：入项目 `mars/tests/`，**可复现**（一键运行；依赖与运行条件注明在
文件头或 AGENTS.md）；真卡实测数据同步到 AGENTS.md §6 验证状态。

**与既有技能的关系**：真卡验证流程/工具链见 `mars-hpcc-offline-build`；
算子级对拍验证（test-backend-ops 等）见对应项目技能。

## 6. AGENTS.md 规则（重要事项的标准载体）

**定位（2026-12-19 强化）**：**约束、条件、过程描述一律放 AGENTS.md**——README 放重要内容与
入口命令，凡是「可能 clutter README 或对人类贡献者无关」的细节（构建步骤、约定、踩坑、
环境要求、验证过程、已知限制）都放这里；专项细节可拆专项文档（如 `OPS.md`）并由本文件引用。
遵循 [agents.md](https://agents.md/) 开放标准。无必填字段，但本工作区固化以下节骨架（22 仓实践合并）：

| 节 | 内容 |
|---|---|
| 1. 仓库概述 | 项目是什么、内部版本线、**mars 版本标识（§3）**、目标栈（htcore 架构）、分支布局 |
| 2. 迁移规则与工具 | 指向本地技能（convert CLI / rules.json / 本包案例），**不赘列规则明细** |
| 3. 目录结构 | 关键目录一句话一个 |
| 4. 构建指南 | 完整环境变量、编译器包装目录、构建步骤、内存/资源提示 |
| 5. 已知问题与规避 | 实机踩坑，每条=现象→规避 |
| 6. 验证状态 | 真卡实测数据（通过数/精度），✅ 列表 |
| 7. 已知限制/边界 | 如实记录（硬件门控/功能缺口/回退路径），调用方须知 |
| 8. 相关技能 | 本地技能名（技能不随仓推送，仅名字无妨） |

**内容红线**：不含厂商源码细节与厂商标识；不含运维凭据/IP/密码；取证结论（厂商 wheel 缺陷等）
一律入台账 + 本文件。模板见 `references/templates.md` §2。

**2026-12-23 补充**：移植测试项目细节（五类覆盖率清单、逐项测试数据、测试方法与
复现步骤）一律存本文件或本文件引用的文档（`mars/reports/` 清单、`mars/tests/` 测试代码）；
本文件是仓内 **mars 版本标识 / SDK 版本号（§3/§5.2）的唯一载体**——README 禁 SDK 版本号。
§6 验证状态下增设「测试覆盖明细」小节，引用 `mars/reports/` 清单与 `mars/tests/` 复现入口。

## 6A. 项目目录结构规范（2026-12-23 确立）

1. **源码原始结构**：移植仓库目录遵循上游源码原始结构，只增加下列文件，不重组源码树。
2. **README.md**：仓库主入口（十节，§5）；**上游若有 README.md 则备份保留**
   （建议 `mars/README.orig.md`），不得直接覆盖丢失。
3. **AGENTS.md**：功能不变（§6，重要事项标准载体）；**移植测试等项目细节均存这里**
   （README.md 不含细节）。
4. **`mars/` 统一目录**：移植新增的全部项目文件存放于此——

   ```
   mars/
   ├── PROMPT.md        # 完整提示词（README「提示词」节入口；类似技能的结构化文档，不命名"技能"）
   ├── requirements.txt # Python 项目依赖文件（精确版本，单一事实源；C++/混合项目改用 DEPS.md）
   ├── DEPS.md          # C++/混合项目依赖清单（依赖+版本+说明表；与 requirements.txt 按项目类型二选一）
   ├── reports/         # 测试报告与五类覆盖率清单（ops/api/cli/service-api/web-coverage.md，§5A）
   ├── models/          # 【推理/训练框架】按模型子目录 models/<模型名>/（模型测试脚本+测试报告，第 8 条）
   ├── ops/             # 【算子等库】算子测试脚本 + 算子测试报告（第 9 条）
   ├── tests/           # 测试代码（入仓、可复现，§5A）
   ├── plugins/         # 插件代码（不直接改项目源码的扩展实现）
   └── scripts/         # 脚本：install_deps.sh（依赖安装，离线感知）、pack.sh 等 .run 打包/发布脚本（第 6、7 条）、构建/测试/验证/工具链包装
   ```

5. **红线不变**：以上文件均不含厂商标识 / GPU 型号 / 运维信息；
   **README 禁 SDK 版本号**（§5.2），AGENTS.md 与 `mars/` 可含。
6. **依赖文件与安装脚本（2026-12-23 确立）**：依赖及精确版本以 `mars/requirements.txt`
   （Python）或 `mars/DEPS.md`（C++/混合）为**单一事实源**，**依赖模块版本号保留 SDK 版本**
   （§5.2 例外③；mars/ 允许 SDK，§6A.5）；**上游已有的依赖清单
   （requirements.txt / setup.py / CMakeLists / package.json）保留在原位**（源码原始结构），
   `mars/` 内只放本项目新增的。依赖安装脚本 `mars/scripts/install_deps.sh`（离线感知：
   真卡机 `pip install --no-index --find-links <wheelhouse>`）。README「Requirements」节放关键依赖
   紧凑表 + 指向依赖文件与安装脚本（§5.1.8）。
7. **.run 打包/发布脚本归入 `mars/scripts/`（2026-12-23 确立）**：涉及发 `.run` 二进制包的
   `pack.sh`（打包）、构建脚本等一律放 `mars/scripts/`；`.run` 包结构、前置依赖检查
   （驱动 `/opt/htdriver` + SDK `/opt/hpcc`）、纯净安装/卸载约定见 `mars-hpcc-dev-overview`
   技能 `references/binary-package-install.md`。
8. **推理/训练框架新增 `mars/models/<模型名>/`（2026-12-23 确立）**：模型测试脚本与
   测试报告（每个验证过的模型一个子目录，如 `mars/models/qwen4-35b-a3b/`）；模型级验证
   （生成对拍、性能、精度）产物均入此；README「功能」节模型验证结论可指向此处。
9. **算子等库新增 `mars/ops/`（2026-12-23 确立）**：算子测试脚本与算子测试报告；算子级
   验证产物入此。**按项目类型取舍**：框架用 `models/`、算子库用 `ops/`（两者皆涉及则都建）；
   `mars/reports/`（§5A）仍是五类覆盖**总结清单**，`models/` 与 `ops/` 存放对应项目类型的
   **明细**脚本与报告。

## 7. 发布 SOP（概览；全文见 references/publish-sop.md）

```bash
S=~/.dsh/skills/mars-hpcc-github
# 0) 审计门禁：bash $S/scripts/audit.sh <repo>      （全树：禁串/CI/运维信息/README GPU 型号）
#    commit/notes 文本审计：bash $S/scripts/audit.sh --text <信息文件>（禁串+GPU 型号+版本号模式）
# 1) 孤儿单提交：git checkout --orphan publish-orphan && git add -A
#    git commit -m "Port <Project> to Mars HTHPCC" --author="<repo> <dev@<repo>.org>"
#    git branch -M main
# 2) 建仓库（org endpoint）+ 推 main + <version> 双分支 + tag -f v<X.Y.Z>
#    + 设仓库描述（§4.2 新模板，无 GPU 型号）+ 回读核验
# 3) Release（POST releases，标题=tag、正文≤3句无版本）+ wheel 附件（幂等重试；
#    wheel 本地版本段=mars 版本标识 §3）
# 4) 验证：release 数核对、禁串复审计、secret-scan 误报清洗（Mistral 类名拆行等）
# 5) Projects 回写（§11，强制）：看板与三个跟踪 issue 在位（缺失则 ensure+seed）；
#    更新「版本状态」（tag/Release/wheel/镜像）、「待执行计划」勾选并附证据
```

API 辅助脚本：`scripts/gh_api.sh`（REST 调用）、`scripts/gh_upload.sh`（附件上传）、
`scripts/audit.sh`（推送前审计）。token 经 `git credential fill` 读取，不落命令行。

## 8. 推送前检查清单

- [ ] 禁串审计零真命中（子串级、大小写不敏感；误报逐条人工确认）
- [ ] commit message 与 release notes 正文**零版本号**、零厂商标识、零 GPU 型号编号
- [ ] README 零 GPU 型号编号（X201/htcore1000 等 → "Mars GPU"；audit.sh 有专项检查）
- [ ] **X 系 GPU 型号全树零出现**（X201/X203/X204 等，含 AGENTS.md/源码注释/构建脚本；audit.sh 专项检查）
- [ ] 提交信息 `Port <Project> to Mars HTHPCC`，作者=仓库级身份，孤儿单提交无父提交
- [ ] **mars 版本标识就位**：AGENTS.md §1 + 新 wheel 本地版本段 + Release 附件（§3；**README 不含**——README 禁 SDK 版本号，§5.2）
- [ ] 仓库名称=`<开源仓库名称>-mars`、org=`mzyuan-metax`（§4.1）；仓库描述=固定模板（§4.2，**无 GPU 型号**）
- [ ] **发布后描述回读门禁**：`bash $S/scripts/audit.sh --desc <repo>` 通过（§9.17）
- [ ] README 十节齐（概述含版本小节/特性/功能/提示词/编译/验证/运行(Demo)/Requirements/Release情况/免责声明；
      免责声明含联系邮箱、固定文案置底），约束/条件/过程描述在 AGENTS.md（专项内容如 OPS.md 已建并引用）
- [ ] **README 零 SDK 版本号**（公共变量、环境级信息 → AGENTS.md §1 / wheel 版本段 / Release；
      audit.sh 专项检查，§5.2）
- [ ] **测试报告就位**（§5A）：项目涉及类别才测；README「功能」节只写涉及类别
      （不涉及的整行不写、不留占位），涉及类别必须给覆盖率/支持率结论（禁空话）；
      支持/不支持清单（含原因）入 `mars/reports/`，测试代码入 `mars/tests/` 且可复现
- [ ] **目录结构就位**（§6A）：源码原始结构 + README.md（上游 README 已备份）+ AGENTS.md +
      `mars/` 目录（PROMPT.md / requirements.txt·DEPS.md / reports / models·ops / tests / plugins / scripts）
- [ ] **项目类型专属目录就位**（§6A.8/.9）：推理/训练框架 → `mars/models/<模型名>/`（模型测试脚本+报告）；
      算子等库 → `mars/ops/`（算子脚本+报告）；按项目类型取舍
- [ ] **依赖文件 + 安装脚本就位**（§6A.6）：Python `mars/requirements.txt` / C++·混合 `mars/DEPS.md`
      （精确版本，单一事实源；上游清单保留原位）+ `mars/scripts/install_deps.sh`（离线感知）；
      README「Requirements」节关键依赖紧凑表 + 指向依赖文件
- [ ] **.run 打包/发布脚本在 `mars/scripts/`**（§6A.7：pack.sh 等；binary-package-install 规范）
- [ ] AGENTS.md 八节齐（重要事项/踩坑/验证数据/已知限制在位；测试覆盖明细引用 mars/reports/）
- [ ] CI/治理文件已清（`.github/` 等），dependabot 分支已删
- [ ] 无运维信息（IP/密码/内网路径/凭据）
- [ ] tag 与上游同名、force 重打；Release 正文从简；附件上传成功且大小核对
- [ ] force-push 场景：forks=0 已确认、双分支+tag 同步、release 重复项已清
- [ ] **Projects 看板三个跟踪 issue 在位**（版本状态 `version-status` / 已知问题 `known-issue` /
      待执行计划 `plan`，已挂看板，§11）
- [ ] **本次写入动作已回写 Projects**（版本状态已更新 / 待执行计划已勾选并附证据 commit/tag/wheel/镜像；§0.8）

## 9. 已知坑（GitHub 工具链，全部实测）

1. **bash 传输层 redact 凭据关联模式**（`TOKEN=$(...)` → `***`）→ API 操作一律走脚本文件
   （`scripts/gh_api.sh` 模式），不在命令行内联 token 提取。
2. **大文件上传空响应=瞬态** → 幂等重试 + 响应落盘诊断；上传后核对 size。
3. **删 tag 重建后旧 release 可能不自动消失**（双 v2.6.3 教训）→ 重写式发布后必查 release 数并清理。
4. **推送 secret-scanning 误报**：32 字符类名（`Mistral3ForConditionalGeneration`）触发 Mistral API Key
   误报 → EntryClass 拆多行 / 导入改模块别名；测试用 sk-key/证书头拆串；`gpuDirectRDMACapable`
   是已知误报（含 "MACa" 子串）。
5. **本机 ssh 系统配置损坏** → ssh/scp/rsync 一律 `-F /dev/null`；GitHub 推送用 HTTPS
   （credential store），SSH key 对 github 时好时坏。
6. **GitHub API 删仓库 403**（OAuth app 限制，perms.admin=true 也没用）→ 删仓库只能网页端；
   建 org 仓库/Release 用 token 正常。
7. **沙箱 /tmp 不跨调用共享** → 跨步骤状态文件放 workspace。
8. **org endpoint 建仓库偶发空响应** → 重试 3 次、间隔 5s（见 publish-sop）。
9. **PEP 440 本地版本段**：`+<框架名称><框架版本>-hpcc<SDK版本>` 合法（字母数字段以 `.`/`-`/`_`
   分隔）；setuptools 生成时注意 `-`/`_` 规范化差异，发布前以 `pip install` 实测可解析为准。
10. **tag 与分支同名时 force-push 会断 release 的 tag 关联**（hcoplib `0.4.17` 教训）：
    refspec 歧义 + tag 移动瞬间会使 release 变 `untagged-<旧SHA>`。重写后必逐个核对
    release 的 `tag_name`；若变 untagged，`PATCH releases/{id} {"tag_name": ...}` 恢复
    （附件不受影响）。推送 `src:dst` 时用完整 ref（`refs/heads/<branch>`）避免歧义。
11. **平台兼容性**：`scripts/` 工具主支持 **Linux + GNU**（当前工作区环境）；
    macOS / Git-Bash 基本可用（grep 区间量词、find -maxdepth、UTF-8 locale 有细节差异）；
    BusyBox 与 Windows 原生不受支持。**切换平台时先跑 `bash scripts/platform-selftest.sh`**，
    按其 FAIL/WARN 提示适配后再用（脚本非 POSIX sh，须以 bash 执行）。
12. **重试/重写必须显式引用目标分支 tip，不得依赖当前 HEAD**：tag 推送失败后重试时若 HEAD
    停在别的分支，`git tag -f <tag>`（不带目标）会把 tag 打到错误提交（vLLM `v0.32.0` 教训：
    重试时 HEAD 在旧 v0.35.0-dev，tag 被打到 17de166）。正确：`git tag -f <tag> <目标分支或SHA>`。
13. **force-push 前核对并发修改**：远端分支 SHA 若与本地预期不符（如被其他会话/进程推送过），
    先比对再决定——发现并发开发内容（新补丁/新提交）时**不得盲目覆盖**，停下与用户确认
    （vllm-omni-mars 实例：main 与 v0.34.0-dev 在规范化推送后被外部推入新 KV-cache 补丁内容）。
14. **ProjectsV2 挂载瞬态错误**（2026-12-21 实测）：`addProjectV2ItemById` 偶发
    UNPROCESSABLE「created a temporarily...」→ 间隔数秒重试即成功（projects.sh seed 已内置
    一次重试）；若目标仓库 **issues 被禁用**（REST 410）→ 先
    `PATCH repos/{org}/{repo} {"has_issues":true}` 再建跟踪 issue（tvm-ffi-mars 实例）。
15. **org 级残留扫描**：`GET /search/code?q=<串>+org:mzyuan-metax` 可用于全组织代码残留扫描
    （2026-12-21 实测 X201/X203 命中 0）。
16. **ProjectsV2 单选字段 mutation 名**（2026-12-21 实测）：schema 中**不存在**
    `updateProjectV2ItemFieldSingleSelectValue`——正确为 `updateProjectV2ItemFieldValue` +
    `value: {singleSelectOptionId: ...}`（写前可 introspection 核实：
    `__type(name:"Mutation"){fields{name}}`）。
17. **发布前必须重载技能**（2026-12-21 教训）：onnxruntime-mars / triton-inference-server-mars
    发布时仍用旧描述模板（含 GPU 型号）——发布**会话早于技能更新**或引用了缓存约定。
    对策：发布流程开始处重新加载 `mars-hpcc-github`；发布后必跑
    `bash $S/scripts/audit.sh --desc <repo>`（远端描述回读门禁，X 系型号/厂商标识/模板核验）。

## 10. 存量仓库整改（可选，高风险操作）

现存 22+ 仓的旧提交含版本号/旧风格信息（如 `Mamba-SSM 2.2.4 port for ...`）、旧六节 README、
旧版式 wheel（`+mars<SDK>` 等）、README 含 GPU 型号编号（`X201` / `htcore1000` 等）。
如需按本规范整改：

1. 逐仓评估收益（公开可见性高、含敏感串者优先）；
2. 重写=amend/新孤儿提交 + force-push 双分支 + `tag -f` + release 重建 + 重复 release 清理；
3. 前置：确认 forks=0；告知 GitHub SHA 短期保留行为；整改后跑 `scripts/audit.sh` 复核。

不整改的仓库保持现状即可——本规范自下次发布起强制执行（旧 wheel 不回填新标识）。

> 2026-12-21 已完成：模板描述仓统一移除 GPU 型号（§4.2 新模板，回读核验、org 代码搜索
> X201/X203 零命中；含当日新发布的 onnxruntime-mars / triton-inference-server-mars 二次修正，
> §9.17）；45 个看板按 §11 就位（44 描述仓 + mars-hpcc-docker，每板三个跟踪 issue）；
> tvm-ffi-mars 已启用 issues。新增仓照 §11.5 ensure + seed 即可。

## 11. GitHub Projects 维护规范（2026-12-21 确立，所有 agents 必须遵守）

**定位**：org Projects（ProjectsV2）是 `mzyuan-metax` 下全部技能维护仓库的**写台账与
工作分派板**：一仓一看板（标题=仓库名），承载**项目进展和待做清单**。任何写入动作
必须回写（§0.8）；读对所有人开放（§11.3）。

### 11.1 看板固定结构（每板三个跟踪 issue）

| Issue | 标签 | 内容 | 更新时机 |
|---|---|---|---|
| 版本状态 | `version-status` | 当前版本基线：已支持版本、SDK、最新 tag/Release/wheel/镜像 | **任何发布/tag/wheel/镜像发布后必须更新** |
| 已知问题 | `known-issue` | bug/限制/待修复（逐条：现象→位置→状态） | 任何 agent 可追加（评论或仓内新建 issue 打此标签）；修复后更新状态 |
| 待执行计划 | `plan` | 待做清单：功能/优化/待决策（checkbox 列表） | **多工作区 agent 提交**；项目维护 agent 读取后迭代，完成勾选并附证据 |

- 三个 issue 建在对应仓库内（便于标签过滤与讨论），经 `addProjectV2ItemById` 挂到看板；
  看板条目 `Status` 字段（Todo / In Progress / Done）管条目状态。
- 标签缺失先建：`version-status` / `known-issue` / `plan`（`projects.sh seed` 自动处理）。

### 11.2 agent 协作流程（读→提交→执行→回写）

1. **读取（读开放，无需权限）**：干活前先读目标仓库看板的三个跟踪 issue + 仓内新增
   issue/评论，获取工作项；多个工作区的 agent 都可读、都可提交。
2. **提交**：发现 bug / 需要功能 / 有待决策 → 在「已知问题」/「待执行计划」issue 追加
   评论，或在仓库新建 issue 打 `known-issue` / `plan` / `bug` 标签并挂看板。
3. **执行**：项目维护 agent 从待做清单领取条目 → 仓库迭代（commit / tag / Release /
   镜像均按本技能对应章节执行）。
4. **回写（强制，无回写即不合规）**：每次写入动作完成后更新对应跟踪 issue——待办勾选
   + 附证据（commit SHA / tag / wheel 文件名 / 镜像 tag）；版本类写入必更新「版本状态」；
   issue 修复同步更新「已知问题」。

### 11.3 权限

- **写**：Projects 写入一律经**项目写权限**执行——token 需 `project` + `repo` scopes
  （当前凭据满足）；回写由负责该仓库维护的 agent 执行。
- **读**：看板内容对所有人可读；任何工作区的 agent 均可读取清单后干活，读操作不设限。

### 11.4 工具与 API 要点

- `scripts/gh_graphql.sh <query文件> [vars文件]`：GraphQL 调用（token 脚本内部读取）。
- `scripts/projects.sh <子命令>`：`list` / `show <repo>` / `ensure <repo>` / `items <repo>` /
  `link-issue <repo> <issue编号>` / `status <repo> <item-id> <Todo|In Progress|Done>` /
  `seed <repo>`（建三个跟踪 issue 并挂看板）。
- ProjectsV2 **仅 GraphQL**（REST 无写入端点）；issue 的 `node_id` 经 REST
  `GET repos/{org}/{repo}/issues/{n}` 获取；新建看板 `createProjectV2` 需 org node_id。
- 单选字段更新：`updateProjectV2ItemFieldValue`（input 含 projectId/itemId/fieldId +
  `value: {singleSelectOptionId}`；`projects.sh status` 已封装）。

### 11.5 新仓看板初始化（并入发布 SOP）

新建仓库（publish-sop §2）时同步执行：

```bash
S=~/.dsh/skills/mars-hpcc-github
bash $S/scripts/projects.sh ensure <repo>     # 缺看板则建（标题=仓库名）
bash $S/scripts/projects.sh seed <repo>       # 建三个跟踪 issue（含标签）并挂看板、置 Todo
```

存量仓库首次纳入时同样执行 `ensure` + `seed`（已有看板/issue 会跳过，幂等）。

## 12. Gitee 镜像发布（双仓库，2026-12-23 确立）

mars-hpcc 生态仓库一律**双仓库提交**：GitHub（本技能全文规范）+ Gitee 镜像
（`gitee.com/mzyuan-metax/<repo>`，与 GitHub 同名同源）。

### 12.1 范围（用户约定红线）

| 同步 | 不同步 |
|---|---|
| 代码分支（全部 refs/heads）、tag、Release（标题/正文） | **项目管理相关**：GitHub Projects 看板、跟踪 issue（version-status / known-issue / plan）、issues——一律不镜像到 Gitee |

- §0.8 / §11 的 Projects 回写约定**仅 GitHub 侧生效**；Gitee 侧无对应动作，也不得在
  Gitee 建跟踪 issue / 看板类内容。
- 内容规范与 GitHub 完全一致：同一份树、同一套 commit / notes / README 红线
  （§0–§6 同等适用，audit.sh 门禁同等先跑）。

### 12.2 操作要点

- **remote**：`gitee` = `git@gitee.com:mzyuan-metax/<repo>.git`（SSH；新机器先
  `ssh-keyscan -t rsa,ed25519 gitee.com >> ~/.ssh/known_hosts`）；remote 缺失时由脚本补加。
- **工具**：`scripts/sync-gitee.sh [仓库目录] [--no-releases | --force | --skip-audit | --no-create]`
  ——补 remote →（仓库不存在且有 token 时自动创建：名称同名、描述取 GitHub About、公开）→
  推全部分支 + tag → 按 tag_name 对齐、补建 Gitee 缺失 Release（标题/正文与 GitHub 同）。
- **凭据**：Gitee token 经环境变量 `GITEE_TOKEN` 或 git credential store
  （`protocol=https host=gitee.com`）；GitHub token 经 credential store
  （host=github.com）。token 不落命令行、不入库（§0.4）。
- **Release 附件**：Gitee 官方 API **完整支持**上传/列表/下载/删除（2026-12-23 实测，
  端点与约束详见 `references/gitee-release-api.md`）；单文件上限 **100MB**——超限附件
  无法上传，默认处置为 Release 正文挂 GitHub 附件链接（Pages 等替代方案见参考文档 §4）；
  脚本本地预检、超限跳过并列出待处置。GitHub 侧附件仍按 §2 上传。
- **建仓 API**：命名空间自动探测——`GET /orgs/{owner}` 有 `login` 即组织 →
  `POST /orgs/{org}/repos`，否则个人 → `POST /user/repos`（JSON body：name / description /
  private=false；token 走 query `access_token`），需 token 含 user_info 权限；org 建仓需
  该 token 账号为 org 成员（mzyuan-metax 为 Gitee 组织，id 17605498，2026-12-23 实测）。
- **Release API**：完整 CRUD + 附件（列表/创建/更新/删除 + 附件上传/列表/下载/删除，
  实测见 `references/gitee-release-api.md`）；创建 form 必填 `target_commitish`
  （tag 对应 commit SHA）；附件上传为 multipart（`file` 字段），下载 302 重定向须跟随。
- **强制推送**：`--force` 仅用于重写式发布，前置检查同 §9.13（forks=0、并发修改核对）。
- **审计门禁**：`*-mars` 移植仓推送前必过 audit.sh；`mars-hpcc-agents` 资产库例外
  （含 gpu-specs / mars-metax-* 有意内容，入库门禁为 sync-sanitize.sh）。

### 12.3 发布 SOP 增补（并入 §7）

GitHub 推送 + Release 完成后追加一步：

```bash
S=~/.dsh/skills/mars-hpcc-github
bash $S/scripts/sync-gitee.sh <repo目录>        # 分支+tag+Release+附件(≤100MB)一键镜像
# 超 100MB 附件：脚本列出待处置清单——按 references/gitee-release-api.md §4 处置
#（默认策略：Release 正文挂 GitHub 附件链接）
```

Gitee 侧**不**执行 Projects 回写（§11 仅 GitHub）。
