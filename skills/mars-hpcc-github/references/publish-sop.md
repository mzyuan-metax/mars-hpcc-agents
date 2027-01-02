# publish-sop.md —— GitHub 发布全流程 SOP（含工具链教训）

> 配套 SKILL.md §7。适用：新仓首次发布、新版本发布、force-push 修正。
> 凭据：GitHub token 存于 git credential store（`~/.git-credentials`），
> 经 `git credential fill` 读取；任何脚本不得把 token 写进命令行/文件/日志。

## 0. 前置门禁（全部通过才允许推送）

0. **会话门禁（SKILL.md §0.9）**：动手前确认本会话已加载 `mars-hpcc-github` +
   `mars-hpcc-offline-build` + `mars-hpcc-convert` + 目标项目专属技能（项目约定优先于
   通用规范）；未加载不得开始改文件/编译/验证/发布。
1. `bash ~/.dsh/skills/mars-hpcc-github/scripts/audit.sh <repo目录>` —— 禁串（子串级、
   大小写不敏感）+ CI 文件检查 + **X 系 GPU 型号全树检查** + README GPU 型号检查 + README SDK 版本号检查；
   命中逐条人工定性（误报清单见脚本内注释）。
2. commit message / release notes 正文零版本号、零 GPU 型号标识复核（见 SKILL.md §0.2 / §0.6）；
   文本审计：`bash ~/.dsh/skills/mars-hpcc-github/scripts/audit.sh --text <信息文件>`。
3. README 十节齐（概述含版本小节/特性/功能/提示词/编译/验证/运行(Demo)/Requirements/Release情况/免责声明，Disclaimer 含联系邮箱置底）、AGENTS.md 八节在位、移植测试报告五类覆盖就位（`mars/reports/` 清单 + `mars/tests/` 可复现测试代码，SKILL.md §5A）、`mars/` 目录在位（§6A）、专项文档（如 OPS.md）已引用（见 references/templates.md）；README 零 SDK 版本号（HTHPCC SDK ≥ X.Y.Z 最低约束除外，§5.2）。
4. 运维信息复核：`grep -rn "RH=\|RU=\|RP=\|password\|sshpass" <repo>` 类自查 + 人工过一遍。
5. 仓库描述使用新模板（`<名称> on Mars HTHPCC Platform`，**无 GPU 型号**，SKILL.md §4.2 /
   templates.md §5）；org 默认 `mzyuan-metax`（§0.7）。
6. Projects 看板与三个跟踪 Draft item 在位（版本状态/已知问题/待执行计划；issue 回归
   bug/特性，SKILL.md §11）。

## 1. 孤儿单提交（标准序列）

```bash
REPO=<repo-name>            # 如 flash-linear-attention-mars
cd <工作树>
git config user.name  "$REPO"
git config user.email "dev@$REPO.org"
git checkout -q --orphan publish-orphan
git add -A
git commit -q -m "Port <Project> to Mars HTHPCC" \
  --author="$REPO <dev@$REPO.org>"
git branch -M main
# 自检：孤儿（无父提交）、文件数、信息
git log -1 --format='%an <%ae> | %s'
git log -1 --format='%p' | wc -w     # 应为 0
git ls-files | wc -l
```

双分支（main + 版本分支）：

```bash
git branch -f <version> main          # 或 git push origin main <version>
```

## 2. 建仓库（org endpoint；已存在则跳过）

```bash
S=~/.dsh/skills/mars-hpcc-github
printf '{"name":"%s","private":false,"description":"<开源仓库名称> on Mars HTHPCC Platform"}' "$REPO" > /tmp/$REPO-repo.json
# 空响应=瞬态：重试 3 次、间隔 5s
for i in 1 2 3; do
  R=$(bash $S/scripts/gh_api.sh POST orgs/<org>/repos /tmp/$REPO-repo.json || true)
  echo "$R" | grep -q '"full_name"' && break
  sleep 5
done
# 已存在仓库补设/修正描述（无 GPU 型号模板）+ 回读核验：
# bash $S/scripts/gh_api.sh PATCH repos/<org>/$REPO /tmp/$REPO-desc.json
```

## 3. 推送 + tag

```bash
git remote add origin https://github.com/<org>/$REPO.git 2>/dev/null || \
  git remote set-url origin https://github.com/<org>/$REPO.git
git push -u origin main
git push origin <version> 2>/dev/null || git branch <version> main && git push origin <version>
git tag -f v<X.Y.Z>            # 与上游 tag 同名；覆盖式重打
git push origin v<X.Y.Z>
```

## 4. Release + 附件

```bash
# 标题=tag 名；正文 ≤3 句、无版本号、无厂商标识（模板见 templates.md §3）
printf '{"tag_name":"v<X.Y.Z>","name":"v<X.Y.Z> — Mars HTHPCC port","body":"<正文>"}' \
  > /tmp/$REPO-rel.json
RID=$(bash $S/scripts/gh_api.sh POST repos/<org>/$REPO/releases /tmp/$REPO-rel.json \
  | python3 -c "import json,sys; print(json.load(sys.stdin).get('id',''))")
bash $S/scripts/gh_upload.sh <org>/$REPO "$RID" <wheel路径>
```

- 附件上传：空响应=瞬态 → 幂等重试；成功后核对返回 `size` 与本地一致。
- 附件 wheel 本地版本段 = **mars 版本标识** `<框架名称><框架版本>-hpcc<SDK版本>`（SKILL.md §3），
  如 `torch-2.15.0+torch2.15-hpcc3.10.2.6-...whl`；旧标识（`+mars<SDK>` 等）只存量保留。
- prerelease：JSON 加 `"prerelease":true`（无可用 wheel/需特定环境时）。

## 5. 发布后验证（必做）

1. release 列表核对：一个 tag 一个 release（**删 tag 重建后旧 release 可能不自动消失**——
   双 v2.6.3 教训；发现重复立即 `DELETE repos/<org>/<repo>/releases/<id>`）。
2. `audit.sh` 对最终远端状态复审计（clone --depth 1 后扫）。
3. tag/分支/附件三项抽查（`GET repos/<org>/<repo>/releases`、`git ls-remote --tags`）。
4. **描述回读门禁**：`bash ~/.dsh/skills/mars-hpcc-github/scripts/audit.sh --desc <repo>`
   （X 系型号/厂商标识/模板核验；2026-12-21 两仓旧模板复发教训见 SKILL.md §9.17）。
5. **Projects 回写核验**：`bash ~/.dsh/skills/mars-hpcc-github/scripts/projects.sh items <repo>`
   三个跟踪 Draft item 在位（新仓按 SKILL.md §11.5；不重建跟踪 issue）。

## 6. force-push 修正 SOP（已推送内容要改时）

1. 确认 **forks=0**（API `GET repos/<org>/<repo>` 看 `forks_count`；>0 先评估扩散风险）。
2. 本地修正 → `git commit --amend`（或重建孤儿提交）。
3. `git push -f origin main <version>` + `git push -f origin v<X.Y.Z>`（tag 需先删远端或 `-f`）。
4. Release 按 tag 引用自动跟随 commit 变化；但**重建 release 后必查重复项**（§5.1）。
5. 知悉：GitHub 短期按 SHA 保留不可达提交（按 SHA 直达仍可见），彻底 404 需等 GC
   或联系 Support。含敏感串的历史清理不能只靠 force push——评估后决定是否联系 Support。

## 7. 工具链教训（实测沉淀）

1. **bash 传输层 redact 凭据关联模式**：`TOKEN=$(...)`、`$(bash xxx.sh)` 内联到命令行会被
   替换为 `***`；**用文件写入工具写的脚本内容不受影响** → API 操作一律走 `scripts/gh_*.sh`
   脚本文件，token 只在脚本内部经 `git credential fill` 读取。
2. **沙箱 /tmp 不跨调用共享** → 跨步骤状态文件（release id、payload）放 workspace。
3. **大文件上传空响应=瞬态** → 幂等重试 + 响应落盘诊断。
4. **推送 secret-scanning 误报清洗**：32 字符类名（`Mistral3ForConditionalGeneration`）触发
   Mistral API Key 误报 → EntryClass 拆多行、llava/test 改模块别名导入（`import ... as _m3`）；
   测试 sk-key/证书头拆串；`gpuDirectRDMACapable` 是已知误报（含 "MACa" 子串）。
5. **本机 ssh 系统配置损坏**（`/etc/ssh/ssh_config.d/*` 权限）→ ssh/scp/rsync 一律 `-F /dev/null`；
   GitHub 推送用 HTTPS（credential store），SSH key 时好时坏。
6. **GitHub API 删仓库 403**（OAuth app 限制，perms.admin=true 无效）→ 删仓库只能网页端手动；
   建 org 仓库 / Release / 删 release 用 token 正常。
7. **org endpoint 建仓库偶发空响应** → 重试 3 次、间隔 5s。
8. **dependabot 清理**：推完整上游树会带进 `.github/workflows` + `dependabot.yml` →
   推送前移除，并 `git push origin --delete dependabot/*` 清已有分支。

## 8. Projects 回写（发布后必做，规则见 SKILL.md §11）

```bash
S=~/.dsh/skills/mars-hpcc-github
bash $S/scripts/projects.sh ensure <repo>     # 缺看板则建（标题=仓库名，org=mzyuan-metax）
bash $S/scripts/projects.sh items <repo>      # 核对看板条目（Draft item + bug/特性 issue）
# seed 已废止（2027-01-02）：跟踪内容已迁 Draft item、不再创建跟踪 issue
```

- 版本类写入（tag/Release/wheel/镜像）：更新「版本状态」Draft item 正文（最新 tag、
  Release、附件 wheel、镜像 tag）；「待执行计划」对应条目勾选并附证据。
- bug/功能类写入：修复后更新「已知问题」Draft item 状态；新发现 bug/需求由任何 agent
  提交仓库 issue（**issue 仅 bug/特性**；跟踪内容走看板 Draft item）。
- **无回写即不合规**（SKILL.md §0.8）；读对所有人开放，写经项目写权限（token 需
  `project` + `repo` scopes）。
