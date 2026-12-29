# live-usage-wsl —— Live Usage 插件（WSL 数据源补丁版）备份

Orca 社区插件 **Live Usage**（状态栏/侧栏实时显示 agent decode 速度、缓存命中、TTFT、逐回合 token）的
**WSL 数据源补丁版**备份。原版市场插件在 Windows 桌面端运行、只扫 **Windows 本机** 的 agent 会话
日志（`~/.dsh/sessions` 等）；本部署的 agent 活动全在 WSL，故原版恒显「Live: --」。本副本把扫描根
改指向 WSL home，面板即读到 WSL 内 DSH 会话的实时数据。

## 来源与补丁

- 上游：`apple-ouyang/orca-live-usage` v1.0.0（作者仓 commit `06bed07f49d910ac2a49e7f957231bce42a5cc4f`，
  市场安装 contentHash `b78e44a6473b81527b8b4be85b2f47d0fbec87fb6e32c20d6883966a1cea11ad`）。
- 唯一改动（`index.mjs` activate 一行）：

  ```js
  activeController = createLiveUsageController(orca, { home: '//wsl.localhost/Ubuntu-26.04/home/yuanmingzhuo' })
  ```

  插件扫描器 `scanner.mjs` 本就支持 `options.home` 注入（`options.home ?? homedir()`），且其 DSH 匹配
  模式 `~/.dsh/sessions/*/<sid>/session.v<N>.jsonl(.zstd)` 与 WSL 的 v4 嵌套布局天然吻合——故仅改根路径。
- 验证：插件自带 `node --test index.test.mjs` 全过；`orca plugin validate` 通过；安装后面板实证
  读到 WSL DSH 会话实时数据（15 回合、decode/TTFT/逐回合 token 明细）。

## 安装 / 回滚（Windows 侧执行；WSL 侧 orca CLI 到不了插件服务）

Windows CLI：`<Orca 安装目录>\resources\bin\orca.exe`（或 Windows 侧 PATH 上的 orca）。

```powershell
# 安装（首次会打印 fingerprint，按提示 --approve）
orca plugin install C:\Users\LABEL\orca-plugins\live-usage-wsl
# 回滚
orca plugin uninstall local.live-usage
# 恢复市场原版（扫 Windows 本机，对 WSL agent 无效）
orca plugin install apple-ouyang/orca-live-usage
```

## 已知限制

- 文件夹安装不随市场自动更新；Orca 或插件原生支持 WSL 后应卸本副本装回市场版。
- `\\wsl.localhost` 走 9P 跨系统读文件，轮询略慢（插件有文件数上限 + mtime/size 缓存）；必要时调大
  设置项 `pollIntervalSeconds`（默认 10s）。
- DSH 会话日志不报缓存指标 → 面板「缓存命中」显 0.0%、「近期费用」显「——」属数据源特性，非扫描故障。
- 本副本生效前提：Windows 端能通过 `\\wsl.localhost\Ubuntu-26.04` 访问该 WSL 发行版（发行版运行中）。

备份日期：2026-12-29 · 备份人：mars-devops