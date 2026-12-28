# dsh/ —— DSH 相关包

存放 DeepSeek Harness（DSH）相关的插件包与平台经验文档。

| 文件/目录 | 内容 |
|---|---|
| `dsh-skills-experience.md` | **DSH 技能体系经验总结**：技能机制、编写 8 规则、19 技能生态盘点、演进史、适配规则要点 |
| `dsh-feishu-assistant/` | **DSH 飞书助手插件**：会话监督卡片/审批提问卡片/回复路由与回复模式/机器人菜单快捷操作（盘点·回复·状态）/自动续跑/P2P 私聊/本地记忆/首次运行自动配置；自带 README 与 90 用例冒烟测试 |
| `skills/html-report-craft/` | **DSH 报告写作技能备份**：改编自 GoogleChrome/modern-web-guidance（Apache-2.0）——33 篇报告场景指南 + 中文场景路由 SKILL.md；运行副本在 `~/.dsh/skills/html-report-craft/`，此处为资产库备份（来源与更新路径见其内 PROVENANCE.md） |
| `<插件包目录>/` | DSH 插件/bundle 包（按 bundle 规范：package.json + cordis.patch.yml + docs/ 等） |

## 插件包收录规范

- 遵循 DSH bundle 结构（参考 dsh-doc 技能的 plugin-development 文档）；
- 注明兼容的 DSH 版本（`engines.dsh`）；
- 含配置项的插件提供 example 配置，真实凭据不入库。