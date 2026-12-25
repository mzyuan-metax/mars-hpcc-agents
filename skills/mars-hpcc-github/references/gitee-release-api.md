# Gitee 发行版（Release）与附件 API 调研

> 2026-12-23 实测结论（账号 labelnet，org mzyuan-metax，API v5.4.93）。
> 规范来源：`https://gitee.com/api/v5/swagger_doc`（Gitee OpenAPI Swagger 2.0 全量规格，
> 177 个路径；`/api/v5/swagger` 为交互 UI，`swagger.yml`/`swagger.json` 均 404）。
> 全部端点在 `mzyuan-metax/mars-hpcc-agents` 实测通过（测试用 release 已清理）。

## 1. 结论速记

- **Gitee 官方 API 完整支持发行版 + 附件**：Release 建/查/改/删、附件上传/列表/下载/删除
  全链路可用（此前「Gitee API 不支持附件上传」的结论有误——错因是探测了仓库级
  `/attach_files` 路径；正确路径在 release 之下：`/releases/{release_id}/attach_files`）。
- **附件单文件上限 100MB**（104857600 字节）：恰 100MiB 可通过；300MB 被拒
  （HTTP 400「验证失败：文件大小已超出限制：100 MB」）。服务端读完整流才校验
  （300MB 白传 78s）——**上传前必须本地预检文件大小**。
- 附件下载端点 **302 重定向**到存储层：curl 须 `-L`，urllib 自动跟随。
- 写操作（建/删/上传）必须带 `access_token`（缺失 401）；读列表/下载公开仓库可不带。
- 建仓（org 下）需 token 带 **`groups`** scope（仅 `user_info` 会报
  「401 no 'groups' scope」）。

## 2. 端点清单（实测状态）

| 操作 | 端点（/api/v5 前缀） | 方法/格式 | 实测 |
|---|---|---|---|
| 创建 Release | `/repos/{o}/{r}/releases` | form：`tag_name`* `name`* `body`* `target_commitish`*（分支名或 commit SHA）`prerelease`（可选 bool） | 201 ✅ |
| Release 列表 | `/repos/{o}/{r}/releases` | query：page/per_page | 200 ✅ |
| 最新 Release | `/repos/{o}/{r}/releases/latest` | — | 规格存在 |
| 按 tag 查 | `/repos/{o}/{r}/releases/tags/{tag}` | — | 规格存在 |
| 更新 Release | `/repos/{o}/{r}/releases/{id}` | form：tag_name/name/body/prerelease（**body 必填**，缺则 400「body is missing」；**tag_name 可改**——分支/tag 改名后改挂、id 不变，2026-12-25 实证） | 200 ✅ |
| 删除 Release | `/repos/{o}/{r}/releases/{id}` | query token | 204 ✅ |
| 附件列表 | `/repos/{o}/{r}/releases/{rid}/attach_files` | query：page/per_page/direction | 200 ✅ |
| **附件上传** | `/repos/{o}/{r}/releases/{rid}/attach_files` | **multipart/form-data**：`file`*（query token） | 201 ✅ |
| 附件删除 | `/repos/{o}/{r}/releases/{rid}/attach_files/{aid}` | query token | 204 ✅ |
| 附件下载 | `/repos/{o}/{r}/releases/{rid}/attach_files/{aid}/download` | 302 → 存储 | 200 ✅ |

响应模型：Release = {id, tag_name, target_commitish, prerelease, name, body, author,
created_at, assets[]}；AttachFile = {id, name, size, uploader, browser_download_url}。

> **⚠️ 删 tag 连带删 Release（2026-12-25 实证）**：`git push gitee :refs/tags/<tag>` 删 tag 后，
> Gitee 自动删除该 tag 关联的 Release（列表静默少一条）。因此分支/tag 改名时**必须先 PATCH
> Release 改挂到新 tag、再删旧 tag**；保留名 tag（如 `main`）因超配额只能删建时，删建后须按
> GitHub 同标题/正文重建 Release（`target_commitish`=新 tag SHA）。详见 SKILL.md §9.19/§9.20
> 与 §1A「分支/tag 改名 SOP」。

## 3. 实测数据（2026-12-23）

| 项 | 结果 |
|---|---|
| 100MiB 附件上传 | 201，29s（≈3.4 MB/s 上行），size 上报正确 |
| 100MiB 附件下载 | 200，51s（≈2 MB/s），MD5 与源文件一致 |
| 300MB 上传 | 400 拒绝（「文件大小已超出限制：100 MB」，耗时 78s 后） |
| 删除附件 / 删除 Release | 204 / 204，列表归零 |
| org 建仓 | `POST /orgs/mzyuan-metax/repos`（token 带 groups scope）201 |

## 4. 大文件（>100MB）替代方案

`*-mars` 仓的 wheel 可能超 100MB（如 pytorch-mars 量级），无法作 Gitee 附件上传。
可选处置（按推荐序）：

1. **Gitee Release 正文挂 GitHub 附件链接**（默认策略）：Release 本体（标题/正文/tag）
   镜像到 Gitee，超限附件在正文列 GitHub Release 下载链接；Gitee 定位为代码镜像，
   大二进制以 GitHub 为源。零额外基础设施，sync-gitee.sh 当前行为。
2. **Gitee Pages 静态托管**：wheel 入独立分支经 Pages 发布，Release 正文给 Pages
   下载直链。注意：Pages 需实名认证且新站审核、受仓库容量约束、非所有仓型可用。
3. **Git LFS**：Gitee LFS 有独立容量/单文件约束（未实测），且消费端需 `git lfs`
   支持，对 wheel 分发场景体验差。不推荐。
4. **独立 assets 仓**：wheel 直接入仓（无 LFS），受单仓容量限制（免费版单仓建议
   ≤500MB），历史膨胀不可逆。仅适合小文件集。

## 5. 工具落点

- `scripts/sync-gitee.sh`：Release 同步含附件——按 tag_name 对齐建缺失 Release
  （target_commitish=tag 对应 commit SHA、prerelease 透传）；附件按名去重（幂等）、
  本地预检 100MB（超限跳过并列出待处置清单）；`--no-assets` 可只建本体。
- 凭据：Gitee token 经 `GITEE_TOKEN` 或 git credential store（host=gitee.com）；
  token 需 `user_info` + `groups`（org 建仓）scope。