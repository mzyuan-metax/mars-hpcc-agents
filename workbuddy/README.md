# workbuddy/ —— workbuddy 专家包

存放 workbuddy 平台的专家包（expert packages）。

## 现状

本机（WSL2）暂无 `~/.workbuddy/` 目录；`skills/mars-hpcc-convert` 中引用的
`maca-mars-port` 方法论技能（`~/.workbuddy/skills/maca-mars-port/`）在 workbuddy 侧，
其核心结论已固化进本仓库 `skills/mars-hpcc-convert`（两栈同源同构、命名空间前缀替换）。

## 收录规范

- 一个专家包一个子目录，含包说明（用途、适用平台、安装方式）；
- 与 DSH 技能内容重叠时，以 DSH 技能（skills/）为权威版本，workbuddy 包注明对应关系；
- 安装说明给出可复制提示词/命令（与根 README 风格一致）。