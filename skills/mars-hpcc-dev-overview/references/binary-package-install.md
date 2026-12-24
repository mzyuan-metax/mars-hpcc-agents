# Mars HTHPCC 二进制项目打包 / 安装 / 卸载约定

适用对象：以**预编译二进制**分发的 Mars 项目（llamacpp-mars、flash-attention-mars、vllm-mars 二进制分发版、各类 `*-mars` GPU 算子库 wheel 随附的二进制等）。与 Docker 镜像分发（`SKILL.md`「AI 框架镜像打包分发规范」）互补：镜像用于服务端部署，`.run` 包用于裸机/离线机的二进制安装。

## 一、核心原则（红线）

1. **安装纯净**：所有依赖都在项目自己的安装目录内，不向 `/opt/hpcc`、`/opt/htdriver`、`/usr/local`、`/etc/ld.so.conf.d`、`~/.bashrc` 等“全局位置”写入任何文件（唯一例外是驱动/SDK 缺失时的引导安装，见第三节）。
2. **卸载纯净**：卸载脚本按安装清单逐项删除；只删本项目创建的文件/目录/环境变量块，不碰用户数据、不改系统其他配置。
3. **自包含**：一个 `<项目>-<版本>-hpcc<SDK版本>-x86_64.run` 下载即装，不依赖外网、不依赖构建工具链。
4. **可审计**：安装时生成 `install-manifest.txt`（逐项记录安装/修改的路径、环境变量块、快捷方式），卸载脚本以此清单为准。

## 二、目录布局（以 llamacpp-mars 为例）

```
/opt/llamacpp-mars/                    # 项目安装根目录（严格按 /opt/<项目名>）
├── bin/                               # 可执行文件、CLI
├── lib/                               # 自带 .so（含需要随包携带的第三方依赖）
├── include/                           # 头文件（如需）
├── share/                             # 文档、示例、模型配置模板
├── env.sh                             # 环境变量脚本（唯一环境变量入口）
├── install-manifest.txt               # 安装清单（卸载脚本读它）
├── uninstall.sh                       # 卸载脚本（随包安装，供用户进入目录执行）
├── install.log                        # 安装日志（追加写）
└── .installed                         # 安装标记（版本、时间、SDK 版本）
```

- 生活周期：`build.sh`（构建）→ `pack.sh`（打包 .run）→ `<包>.run`（用户下载执行）→ `uninstall.sh`（用户进入安装目录执行）。**`pack.sh` 等打包/发布脚本归入项目 `mars/scripts/`**（仓库目录结构规范见 `mars-hpcc-github` §6A.7）。
- 环境变量**只允许**通过 `env.sh` 提供，格式必须带标记块（见第五节），便于纯净卸载。

## 三、安装前置依赖：驱动（/opt/htdriver）与 SDK（/opt/hpcc）

`.run` 包**依赖**驱动和 SDK，但**不捆绑**它们：

- 包内 `preflight.sh` 必须先检查：
  - 驱动：`/opt/htdriver` 存在且 `ht-smi` 可用（`lsmod | grep mars` 有输出）；
  - SDK：`/opt/hpcc` 存在且 `htcc --version` 可用（默认路径，不支持自定义）。
- 缺失时**打印明确引导**并中止安装，不得静默跳过或让安装产生半成品：
  - 驱动：提示先安装 `mars-driver-<型号>-x.x.x.x-deb-x86_64.run`（见 `install-driver.md`）；
  - SDK：提示先安装 `hpcc-sdk-<型号>-x.x.x.x-deb-x86_64.tar.xz` 解压后的 `hthpcc-sdk-install.sh`。
- 引导不是自动安装：驱动/SDK 属系统级组件，必须由使用者按官方流程显式安装后再运行本包。

## 四、打包脚本（pack.sh，项目侧，脚本放 `mars/scripts/`）

1. 产物收拢：把构建产物 + 运行所需第三方依赖（`ldd` 扫描并复制非系统库到 `lib/`）收进临时 staging 目录，按第二节布局。
2. 生成 `env.sh`、`uninstall.sh`、`install-manifest.txt` 模板、`.installed` 模板（版本从项目 VERSION 文件读取）。
3. 生成自解压 `.run`：外壳是 shell + tar.xz payload（cat 拼接），形如：
   ```
   #!/bin/sh
   # 自解压头：跳过自身 N 行后 tail 出 payload 到临时目录
   tail -n +$SKIP "$0" | tar -xJ -C "$TMPDIR"
   exec "$TMPDIR/install.sh" "$@"
   exit 0
   ...binary payload (tar.xz)...
   ```
4. 命名：`<项目>-<版本>-hpcc<SDK版本>-x86_64.run`（例：`llamacpp-mars-v1.2.0-hpcc3.10.2.6-x86_64.run`）。**包名不得含 `none`/`empty`/`null`/`undefined`/`unknown`/`placeholder`/`tbd` 等不明确占位标识**（仓库规范 `mars-hpcc-github` §3 产物命名卫生）；`pack.sh` 在版本/SDK 变量缺失或未注入时**必须 fail-fast**，不得把 `:-none`/`:-empty` 缺省值写进包名。
5. `pack.sh` 交付前校验：**包名通过占位标识检查（无 none/empty/… 命中，可用 `mars-hpcc-github` `scripts/audit.sh --names <包名>`）**；包内不含绝对路径硬编码到构建机、不含构建临时文件/`.git`、payload 完整性（sha256 写入包尾或随包 `.sha256`）。

## 五、安装脚本（install.sh，包内）

1. `preflight.sh` 通过后，以 root 权限（或 sudo）创建 `/opt/<项目名>`：
   - 若目录已存在且有 `.installed`：默认拒绝覆盖，提示先卸载（提供 `--force` 才覆盖，覆盖前先按清单走一次卸载）。
2. 解包到临时目录，按 manifest 逐项复制到 `/opt/<项目名>`；`chown -R root:root`（或安装用户），文件权限 `755`（bin）、`644`（数据）。
3. **环境变量注入**：向 `/etc/profile.d/<项目名>.sh`（推荐，系统级只读一处）写入**带标记块**的 `env.sh` 调用：
   ```bash
   # >>> <项目名>-mars (managed by /opt/<项目名>/uninstall.sh) >>>
   export <PROJECT>_HOME=/opt/<项目名>
   export PATH="$PATH:/opt/<项目名>/bin"
   export LD_LIBRARY_PATH="/opt/<项目名>/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
   # <<< <项目名>-mars <<<
   ```
   - 卸载脚本删除标记块之间的全部内容；若删除后文件为空则删除该文件。
   - 不修改用户 `~/.bashrc`、`~/.profile`。
4. 生成 `install-manifest.txt`：绝对路径清单（含 `/etc/profile.d/<项目名>.sh`），每行一条，卸载逐行处理。
5. 写 `.installed`（版本/SDK/时间/校验和），打印 `hpccinfo` / `ht-smi` 快速自检结果与“执行 `source /etc/profile.d/<项目名>.sh` 生效”。

## 六、卸载脚本（uninstall.sh，安装在项目目录内）

用户操作：`cd /opt/<项目名> && sudo ./uninstall.sh`。

1. 读 `.installed` 与 `install-manifest.txt`，缺失则报错退出（不猜测删除范围）。
2. 按清单倒序删除：先删 `/etc/profile.d` 标记块（干净移除环境变量），再 `rm -rf /opt/<项目名>`。
3. 校验：卸载后 `echo $PATH` / `echo $LD_LIBRARY_PATH` 无残留、目录不存在；打印卸载摘要。
4. **纯净边界**：不删除驱动/SDK、不删除用户模型/数据目录（若安装时创建了数据软链，只删软链不删目标）。

## 七、验收清单（安装/卸载各一轮）

- [ ] 新机仅装驱动+SDK（无其他依赖）→ 运行 `.run` → 安装成功，`<项目名> --version` 可用；
- [ ] `source /etc/profile.d/<项目名>.sh` 后 `PATH`/`LD_LIBRARY_PATH` 含 `/opt/<项目名>`；
- [ ] `ldd /opt/<项目名>/bin/*` 无 `not found`（所有依赖自包含）；
- [ ] 跑一个最小算子/推理样例通过（见各项目真卡验证章节）；
- [ ] `cd /opt/<项目名> && sudo ./uninstall.sh` → 目录清空、profile.d 块消失、环境变量无残留；
- [ ] 卸载后重装一次，行为一致（幂等性）。

## 八、与其他规范的关系

- 驱动/SDK 安装：`references/install-driver.md`（**不在本包职责内，只做前置检查与引导**）。
- Docker 镜像分发：`SKILL.md`「AI 框架镜像打包分发规范」——镜像与 `.run` 二选一或并存，不互相嵌套。
- 各项目 README 的「编译 / 验证 / 运行」章节：`.run` 包安装后仍需按 README 做功能验证（真卡）。
