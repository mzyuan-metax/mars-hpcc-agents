# PROVENANCE —— html-report-craft 溯源

- **源仓库**：https://github.com/GoogleChrome/modern-web-guidance （Google Chrome / Microsoft Edge /
  Mozilla Firefox / MDN 团队 + web 社区维护）
- **取材**：npm 包 `modern-web-guidance@1.0.5`（2026-12-28 经 `npm pack` 取 tarball 解包；
  skill-version `2026_12_03-43a3eefc`）
- **许可**：Apache-2.0（`LICENSE` 原文随附；`THIRD_PARTY_NOTICES` 随附）
- **改编方式**：指南原文 vendored（`guides/` 保留上游领域子目录，未改一字）；上游面向
  Claude/Cursor/Codex 等 agent 的 CLI search/retrieve 工作流（SKILL.md + gen/ 嵌入索引 +
  search.mjs，需 npx/网络）**未采用**，替换为本技能中文 SKILL.md 的文件路由——dsh 不在上游
  安装器目标 agent 列表内，且全量安装（202 指南 + 嵌入索引）不符合 token 效率。
- **选录范围**：33/202 篇，聚焦 HTML 报告场景（布局/响应式/视觉设计/暗色模式/排版字体/
  表格·卡片·tabs·折叠组件/目录 scrollspy/无障碍/SVG 图表可达性/图片与超长文档性能）。
  未选录领域：forms、security、privacy、pwa、built-in-ai、wasm、webmcp、js、html 总则、
  performance 总则，及装饰性视觉（webgl/3d/complex-shapes 等）。

## 更新路径

1. `npm pack modern-web-guidance@latest --pack-destination /tmp/mwg`，解包。
2. 对照新版指南清单复核选录范围（报告场景新增指南可增补；上游改写则整体替换对应文件）。
3. 覆盖 `guides/` 相应文件 + 更新 LICENSE/THIRD_PARTY_NOTICES + 在本文件记录新版本号与日期。
4. 若需入库资产库（mars-hpcc-agents/skills）：走 `scripts/sync-sanitize.sh` 同步 + 脱敏门禁
   （本技能为外部 Apache-2.0 内容，无内部敏感信息，门禁应直接通过）。
