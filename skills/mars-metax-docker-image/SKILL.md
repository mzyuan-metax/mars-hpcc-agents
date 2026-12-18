---
name: mars-metax-docker-image
description: 阿里云服务器 Docker 镜像迁移。SSH 密码登录阿里云服务器，docker pull 私有仓库镜像，按命名规则 docker tag 改名，docker push 到阿里云 ACR 仓库，迁移后清理释放空间并写日志留痕。触发词：镜像迁移、迁移镜像、docker pull 到阿里云、推送到阿里云仓库、ACR 迁移、docker tag push、私有仓库镜像迁移。
---

# mars-metax-docker-image 阿里云镜像迁移

把一个镜像从「源仓库（Docker Hub / 私有仓库）」迁移到「阿里云容器镜像服务 ACR」。
全程在远程阿里云服务器上执行，本地仅负责 SSH 调度与命名规则判断。

## 触发场景

- 用户说「帮我把 XX 镜像迁移/推到阿里云仓库」
- 用户给出一个私有仓库镜像链接，要求 pull 后改名 push 到 ACR
- 涉及 metax-tech / cr.metax-tech.com 等私有仓库的镜像迁移

## 关键环境信息（已固化在 config.json）

| 项 | 值 |
|----|----|
| 服务器公网 IP | <阿里云服务器公网IP> |
| SSH 用户 | root（密码登录） |
| 存储空间 | 仅约 45GB，**每次只能迁移一个镜像** |
| ACR 公网 | registry.cn-shanghai.aliyuncs.com |
| ACR 内网 | registry-vpc.cn-shanghai.aliyuncs.com |
| ACR 命名空间 | insi-tech |
| 私有仓库 | pub-registry1.metax-tech.com（账户 <registry账户>） |

## 硬性约束（必须遵守）

1. **不允许更改服务器系统配置**。
2. **单镜像迁移**：存储仅约 45GB，每次只迁移一个镜像；迁移完成后必须删除该镜像释放空间，再进行下一个。
3. **工作留痕**：每迁移完成一个镜像，在 `/root/works.log` 追加一行日志，格式：
   `[时间] source=原始镜像链接 target=推送镜像链接 status=成功/失败`
4. **每步都可能失败**：登录失败、pull 失败、push 失败需按错误自行判断处理。
   - 因网络原因 pull 失败 → 可重试；
   - 因镜像过大无法存储 → 不要重试 pull，直接标记失败。
5. 不是每个镜像都能迁移成功，如实上报结果。

## 镜像链接命名规则（核心）

### 仓库名称规则：`框架-标识`

- 框架：vllm / sglang / pytorch 等
- 标识（5 种）：`metax` / `mars` / `lingspeed` / `br` / `无`
  - 标识 `无` = 默认不加标识（如 `vllm`），但**优先询问用户**用哪个标识。
  - 示例：`vllm-metax`、`vllm-mars`、`vllm-lingspeed`、`vllm-br`、`sglang-metax`、`sglang-mars`

### tag 名称规则：`框架版本-软件栈版本-pytorch版本-python版本-系统版本-系统架构-其他标识`

- 通常 pull 链接自带 tag 且符合约定 → **直接使用，无需更改，也无需校验**。
- 若 tag 不符合（如仅为 `latest`、日期）→ 需重新生成 tag，流程见下。

### 三种情景

**情景1：仓库名带标识，仓库名和 tag 都直接用**
```
Pull: pub-registry1.metax-tech.com/ai-release/maca/vllm-metax:0.30.0-maca.ai3.10.0.8-dsv41-torch2.10-py312-ubuntu22.04-amd64
Push: registry-vpc.cn-shanghai.aliyuncs.com/insi-tech/vllm-metax:0.30.0-maca.ai3.10.0.8-dsv41-torch2.10-py312-ubuntu22.04-amd64
```

**情景2：仓库名无标识，仓库名需加标识，tag 直接用**
```
Pull: pub-registry1.metax-tech.com/ai-opentest/release/sglang:1.0.0-maca.ai3.10.0.101-exp-torch2.10-py312-ubuntu24.04-amd64
Push: registry.cn-shanghai.aliyuncs.com/insi-tech/sglang-metax:1.0.0-maca.ai3.10.0.101-exp-torch2.10-py312-ubuntu24.04-amd64
```

**情景3：仓库名和 tag 都不清楚，需进容器探查版本后重新命名**
```
源: mx-devops-acr-cn-shanghai.cr.volces.com/pub-registry1/qwen4:20261205
目标: registry.cn-shanghai.aliyuncs.com/insi-tech/sglang-metax:0.5.21-maca.ai3.11.0.9-torch2.10-py310-ubuntu24.04-amd64-qwen4
```

### 情景3 的 tag 生成步骤（需临时启动容器探查）

1. `docker pull` 镜像；
2. `docker run -it --rm <镜像> bash` 临时启动容器；
3. `pip show torch` 查看 torch 版本（含软件栈版本如 torch2.10、maca3.10）；
4. `pip show sglang-mars`（或对应框架）查看框架版本；
5. `python --version` 查看 python 版本（py310=Python3.10, py312=Python3.12）；
6. `cat /etc/os-release` 查看系统（ubuntu22.04 / ubuntu24.04 / kylinv10 / kylinv11）；
7. `lscpu` 查看架构（x86_64/c86_64→amd64，arm→arm64）；
8. 其他标识 → 提示用户输入；
9. tag 生成后**提示用户确认**，再执行 tag 命名和后续操作。

## 私有仓库带认证的链接

并非所有源链接都来自上述私有仓库，可能带认证信息，例如：

```bash
# 示例1：先登录 cr.metax-tech.com 再 pull
docker login --username=api-cr-cloud-lib-ai-ro@78575726 --password=<token> cr.metax-tech.com
docker pull cr.metax-tech.com/public-ai-release/maca/deepspeed:0.19.0-...

# 示例2：直接 pull（已配置认证）
docker pull pub-registry1.metax-tech.com/ai-release/maca/vllm-metax:0.30.0-...
```

遇到带认证信息的私有仓库，需先 `docker login` 该源仓库再 pull。

### 带 token 源仓库的处理（实战验证）

`cr.metax-tech.com` 是除 `pub-registry1.metax-tech.com` 外的另一个源仓库，使用「用户名 + JWT token」认证，token 会过期。处理方式：

1. 用户提供的命令里若含 `docker login --username=... --password=<token> cr.metax-tech.com`，说明该源仓库不在默认 config 的私有仓库里，需**额外登录**。
2. 标准 CLI 的 `migrate` 子命令只登录 config 里 `private.registry` 指向的仓库；遇到 `cr.metax-tech.com` 这类额外源仓库，需：
   - 方式 A（推荐）：用 `docker_login()` 函数对该 registry 单独登录，再执行 pull；
   - 方式 B：临时写一个脚本（复用 `migrate.py` 的 `build_ssh_client` / `docker_login` / `docker_cleanup` / `migrate_one` 等函数），登录 cr.metax-tech.com 后调用 `migrate_one`。
3. token 为一次性/短期凭证，每次迁移都可能需要用户重新提供新 token。

### 真实迁移耗时参考（2026-12-10 实测）

- 镜像：`vllm-mars:0.27.0-hpcc.ai3.8.2.302-torch2.10-py310-kylinv11-amd64`（约 20+ layer，含 kylinv11 系统）
- 总耗时约 **25 分钟**：pull 约 22 分钟（大头），tag 秒级，push 约 2-3 分钟（大部分 layer 在 ACR 已存在，直接复用）
- pull 阶段非 TTY 下进度条无增量输出属正常，不要误判卡死；耐心等待即可。

## CLI 使用

工具：`acr-migrate`（全局命令，见 scripts/migrate.py）

```bash
acr-migrate config                    # 交互式初始化配置（已预填，一般无需重跑）
acr-migrate test-conn                 # 测试 SSH/Docker/ACR/私有仓库登录
acr-migrate migrate <源镜像> <目标镜像>   # 迁移单个镜像（含清理+日志）
acr-migrate migrate <源> <目标> --dry-run # 只打印命令序列，核对后执行
acr-migrate batch --list mapping.json  # 批量迁移（仍逐镜像+逐个清理）
```

依赖：paramiko（本机托管 Python 已装）。

## 执行流程（脚本内部）

1. paramiko SSH 登录服务器；
2. `docker version` 校验 Docker；
3. 登录 ACR（内网优先，公网兜底）；
4. 登录源私有仓库：config 里的 `pub-registry1.metax-tech.com`（账户 <registry账户>），或用户提供的带 token 的额外仓库（如 `cr.metax-tech.com`）；
5. 迁移前 `docker_cleanup` 清理所有本地镜像释放空间；
6. `docker pull <源>` → `docker tag <源> <目标>` → `docker push <目标>`；
7. 写 `/root/works.log`；
8. 迁移后 `docker_cleanup` 清理；
9. 输出 ACR 公网链接。

## 执行时的职责分工

- **我（对话中的 AI）负责**：命名规则判断（三种情景识别、标识选择询问、tag 生成确认），生成最终的源→目标镜像映射，然后调用 CLI 执行。
- **CLI 负责**：SSH 连接、docker 原子操作、清理、日志留痕。

## 常见问题

- **SSH 失败**：确认 22 端口开放、安全组放行本机出口 IP。
- **ACR 登录失败**：确认命名空间 insi-tech 存在、账号是该命名空间 owner。
- **私有仓库登录失败**：确认账户 <registry账户> 及密码，或源链接自带认证信息需单独 login。
- **pull 超时/失败**：网络原因可重试；镜像过大无法存储则直接失败，不重试。
