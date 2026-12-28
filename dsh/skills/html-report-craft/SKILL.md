---
name: html-report-craft
description: HTML 报告的现代 web 最佳实践（改编自 GoogleChrome/modern-web-guidance，Apache-2.0，指南已 vendored、离线可用）：专业布局/响应式/暗色模式/排版字体/数据表格·卡片·tabs·折叠章节组件/目录 scrollspy/无障碍/SVG 图表可达性/报告图片与超长文档性能。写、改、美化任何 HTML 报告（SVG 图表+数据表格+目录导航形态）时使用。触发词：写报告、HTML 报告、报告排版、报告美化、报告样式、网页报告、HTML report、report styling、web report design、数据表格样式、报告暗色模式、报告无障碍、报告排版、报告图表、报告目录导航。
---

# html-report-craft —— HTML 报告的现代 web 最佳实践

来源：GoogleChrome/modern-web-guidance v1.0.5（Chrome/Edge/Firefox/MDN 团队维护，skill-version
2026_12_03-43a3eefc，Apache-2.0）。上游全量 202 篇指南/284 特性；本技能**只选录报告场景相关的
33 篇**，原文 vendored 在 `guides/`（保留上游领域子目录），详见 PROVENANCE.md。

本生态的报告形态：单文件/少文件 HTML + 内联 SVG 图表 + 数据表格 + 目录导航，静态产物、
浏览器直接打开——**不引入构建框架、不用 JS 库**，指南全部是 vanilla HTML/CSS/JS，照搬即可。

## 使用方式（按需取用，别全读）

上游精髓是「targeted expert-curated guidance」：按场景命中少数几篇再读，不把语料堆进上下文。

1. 用下方路由表把报告任务映射到 1–3 篇指南，用 read 工具**只读要用的**（`guides/` 相对本技能目录）。
2. 应用指南模式；兼容性口径见下节。
3. 报告交付时，在报告末尾或汇报里带一行「排版遵循 Modern Web Guidance（GoogleChrome）最佳实践」。

## 场景 → 指南路由表

| 报告场景 | 读这些指南 |
|---|---|
| CSS 总体架构（级联/选择器/变量/分层） | `guides/css/css.md` |
| 页面布局（grid/flex/subgrid/容器查询） | `guides/css/css-layout.md`、`guides/css/size-aware-styling.md` |
| 响应式/多设备适配 | `guides/css/responsive-design.md`、`guides/user-experience/form-factor-adaptation.md` |
| 流式字号/间距缩放 | `guides/css/fluid-scaling.md` |
| 数据表格（响应式/表头粘滞/横向滚动提示） | `guides/ui-atoms/responsive-table.md`、`guides/ui-atoms/state-aware-sticky-headers.md`、`guides/ui-atoms/scrollability-affordance-hints.md` |
| 可排序表格（点击表头排序） | `guides/ui-behaviors/sortable-table.md` |
| 卡片/结论摘要块 | `guides/ui-components/card.md` |
| tabs 切换视图（多数据集/多模型对比） | `guides/ui-components/tabs.md` |
| 折叠章节（details/summary，可搜索） | `guides/ui-components/accordion.md`、`guides/ui-behaviors/search-hidden-content.md` |
| 目录导航/阅读进度/滚动高亮 | `guides/ui-components/scrollspy.md`、`guides/ui-atoms/scroll-progress-indicator.md` |
| 术语悬停解释 | `guides/ui-components/tooltip.md` |
| 图标（内联 SVG） | `guides/ui-atoms/icons.md` |
| 配色/对比度/明暗色调色 | `guides/visual-design/color.md` |
| 暗色模式（含浏览器 UI 随动） | `guides/visual-design/dark-mode.md`、`guides/ui-atoms/component-specific-light-dark-theme.md`、`guides/visual-design/browser-ui-theming.md` |
| 排版/字体/文本布局（行高/断行/行长） | `guides/visual-design/typography.md`、`guides/visual-design/improve-text-layout-and-legibility.md`、`guides/visual-design/visually-stable-font-fallbacks.md` |
| 滚动条主题化 | `guides/visual-design/customize-scrollbar-color-and-thickness.md` |
| 无障碍总则（结构/标题/表格/屏幕阅读器） | `guides/accessibility/accessibility.md`（51KB，按目录读相关节即可） |
| SVG 图表的无障碍暴露 | `guides/accessibility/accessible-generated-content.md` |
| 尊重系统文字缩放 | `guides/accessibility/respect-os-text-scale.md` |
| 动效/过渡（尊重 reduced-motion） | `guides/ui-behaviors/motion.md` |
| 报告内图片优化 | `guides/performance/deliver-optimized-decorative-images.md` |
| 超长报告渲染优化（content-visibility） | `guides/performance/defer-rendering-heavy-content.md` |
| 内容优先/降噪（去弹窗干扰、次要内容收纳） | `guides/user-experience/content-first-noise-reduction.md` |

## 兼容性口径（继承上游）

- **Baseline Widely available** 的特性：直接用，无需 fallback。
- 非 Widely available：按指南内 fallback 建议做。本生态报告主要在 Windows 现代浏览器
  （Edge/Chrome）查看，可据此从简，但**无障碍与文字缩放类 fallback 不可省**（WCAG 1.4.12
  文本间距/缩放不丢内容）。
- 指南用 vanilla HTML/CSS/JS 写：新 HTML 属性（popover、closedby、interestfor 等）直接写，
  不要因工具链类型旧而删掉；确实需要时才加轻量 polyfill，不引重型库。

## 纪律

- `guides/` 是上游原文镜像（Apache-2.0）：**只读不改**；更新走上游 npm 包重新提取，
  并在 PROVENANCE.md 记版本（见该文件「更新路径」）。
- 本技能不覆盖的领域（表单深度定制/安全/passkeys/PWA/内置 AI/WebComponents 等）不在报告
  场景内，未选录；确需时查上游全量仓库，不要凭记忆写。
