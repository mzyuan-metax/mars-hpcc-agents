---
name: mars-hpcc-convert
description: 把沐曦 MXMACA(maca) 软件栈的开源框架源码自动迁移为 Mars HTHPCC(hpcc) 软件栈源码。基于「两栈同源同构、唯一差异是命名空间前缀(mc/mx/maca→hc/ht/hpcc)」的结论，提供可执行的符号替换 CLI(scan/apply/verify)。触发词：maca 源码迁移、maca 转 hpcc、MXMACA 移植、maca2hpcc、把 maca 框架源码改成 hpcc、开源框架源码迁移、metax 源码换 mars。
---

# mars-hpcc-convert —— maca 源码 → hpcc 源码迁移

把沐曦 MXMACA(maca) 侧的开源框架源码，机械迁移为 Mars HTHPCC(hpcc) 侧的对应源码。

核心结论（源自 `maca-mars-port` skill 的完整论证）：

> **Mars 的 HTHPCC(hpcc) 与沐曦的 MXMACA(maca) 是同一套 CUDA 兼容生态的命名空间换皮版本**。
> 编译器、运行时 API、算子库、框架适配、通信/管理/推理工具一一对应，唯一实质差异是
> `hcFaiss`（mars 侧独有）。因此迁移 = 系统化的前缀/命名替换 + 按包的构建脚本调整，**而非重写**。

本 skill 把上述「替换」动作固化成一个可执行的 CLI（`maca2hpcc`），配套方法论说明见
`maca-mars-port` skill（`~/.workbuddy/skills/maca-mars-port/`）。

## 触发场景

- 用户给出一个 maca 开源框架的源码目录/仓库，要求产出 hpcc 侧对应源码
- 用户说「把 maca 源码迁移成 hpcc」「MXMACA 移植到 HTHPCC」「maca 换 hpcc 命名」
- 需要把 `mc*/mx*/maca*` 符号批量改成 `hc*/ht*/hpcc*`

## 与 maca-mars-port 的分工

| skill | 角色 |
|---|---|
| `maca-mars-port` | **方法论/知识库**：映射表、SOP、落地案例（vLLM）、常见坑 |
| `mars-hpcc-convert`（本 skill） | **可执行工具**：把映射规则变成能跑的 `scan/apply/verify` CLI |

动手迁移时，两个一起用：先读 `maca-mars-port` 理解「改什么、为什么」，再用本 skill 的 CLI
「批量执行 + 回查」。

## CLI 用法

工具：`maca2hpcc`（全局命令，入口 `~/.local/bin/maca2hpcc` → `scripts/migrate.py`）

```bash
maca2hpcc scan   <源码目录>            # 盘点 maca 符号，输出改动清单（只读，安全）
maca2hpcc apply  <源码目录>            # 执行替换 + 重命名 .maca/.mcfb 文件
maca2hpcc apply  <源码目录> --dry-run  # 只打印将做的改动，不落盘（强烈建议先跑）
maca2hpcc verify <源码目录>            # 回查残留 maca 符号
```

依赖：纯标准库 Python 3（无第三方依赖），在任意有 Python 3 的机器可跑。

## 替换规则（核心）

规则固化在 `references/rules.json`，分两类，按「先长后短」严格排序：

### 1. 精确字符串替换（exact，先执行）

| maca | hpcc |
|---|---|
| `__builtin_mxc_*` | `__builtin_htc_*`（编译器内建，如 `_rcpf`；先到 SDK 头文件确认对应内建存在） |
| `MXMACA` | `HTHPCC` |
| `metax` / `Metax` | `mars` |
| `mxcc` | `htcc` |
| `maca_kernellib` / `maca_mathlib` / `maca_mathlib_host` | `hpcc_kernellib` / `hpcc_mathlib` / `hpcc_mathlib_host` |
| `mxgpu_llvm` | `htgpu_llvm` |
| `/opt/maca` | `/opt/hpcc` |
| `/dev/mxcd` | `/dev/htcd` |
| `MACA_PATH` / `MACA_CLANG_PATH` | `HPCC_PATH` / `HPCC_CLANG_PATH` |
| `-maca-path` / `-maca-link` / `-maca-device-lib` / `-maca-host-lib` | `-hpcc-path` / `-hpcc-link` / `-hpcc-device-lib` / `-hpcc-host-lib` |
| `-Xmaca-device-linker` | `-Xhpcc-device-linker` |
| `use_existing_maca` | `use_existing_mars` |
| `.maca` / `.mcfb` | `.hpcc` / `.hcfb` |
| `maca`（后不接小写字母，`not_followed_by: "[a-z]"`，保护 macaw/macaque 等单词） | `hpcc` |
| `mx-smi` / `mx-diagease` / `mx-report` | `ht-smi` / `ht-diagease` / `ht-report` |

### 2. 前缀替换（prefix，后执行，正则边界匹配）

| maca | hpcc |
|---|---|
| `mc`（词首 + 后接大写字母） | `hc` |
| `mx`（词首 + 后接大写字母） | `ht` |

`mc` → `hc` 命中 `mcError_t`、`mcInit`、`mcDeviceGet`、`mcStreamCreate`、`mcBLAS`/`mcDNN`/`mcCUB` 等。
`mx` → `ht` 命中 `mxDevice`、`mxStream` 等（注意 `mxcc` 已被 exact 规则先处理）。

### 3. 明确不替换（CUDA 兼容语义，务必保留）

`cuda`、`cucc`、`CUDA`、`CUDA_PATH`、`CUCC_PATH`、`cu-bridge`、`sm_80`、`threadIdx`、
`blockDim`、`warpSize`、`__device__`/`__host__`/`__global__`、`__threadfence*`、`mtreg`/`streg`。

## 迁移 SOP（6 步）

1. **拿源码**：用户提供 maca 开源仓库地址（`git clone`）或本地源码目录。
2. **先 scan**：`maca2hpcc scan <dir>` 盘点改动面，确认改动范围合理。
3. **dry-run 预演**：`maca2hpcc apply <dir> --dry-run` 预览改动清单。
4. **执行替换**：`maca2hpcc apply <dir>` 正式替换 + 重命名。
5. **回查**：`maca2hpcc verify <dir>` 确认无残留；对全大写 `MC_*`/`MX_*` 宏常量人工审查（见下）。
6. **改写构建脚本 + 对齐依赖**：CLI 只做命名替换；构建入口、环境变量、依赖版本需人工对齐
   （详见 `maca-mars-port` skill 的 vLLM 落地案例）。

## 已知边界与坑（必须人工处理，CLI 不覆盖）

1. **全大写 `MC_*`/`MX_*` 宏常量不会被自动替换**（如 `MC_ERROR_VALUE`、`MCCL_XXX`）。
   原因：全大写 `MC`/`MX` 前缀极易误伤普通词（`MATCH`/`MAX`/`MIX`）。这类符号需人工逐个
   确认后替换：`MC_` → `HC_`、`MX_` → `HT_`、`MCCL` → `HCCL`。
   > 但注意 `MCCL` 是集合通信库名，迁移后应为 `HCCL`（对应关系见 maca-mars-port）。
2. **构建脚本的环境变量口径**需人工核对：`HPCC_PATH`、`HPCC_CLANG_PATH`、
   `CUCC_PATH=$HPCC_PATH/tools/cu-bridge`、`CUDA_PATH=/root/cu-bridge/CUDA_DIR`、
   `CUCC_CMAKE_ENTRY=2` 等（不同包口径不同，见 maca-mars-port 案例）。
3. **依赖版本对齐**：hpcc 侧对应包的已发布版本号可能与 maca 侧文档不一致（文档/发布节奏问题），
   移植时以 hpcc 侧已发布的实际口径为准，照搬 maca 的 `setup.py`/`requirements` 版本号可能装不上。
4. **反向移植 hcFaiss**：若源码含 `hcFaiss`（mars 独有），反向迁回 maca 无对应库，需另行实现。
5. **编译测试需真机**：本机无 maca/hpcc SDK 与编译器时，只能做「替换正确性」验证（scan/verify），
   编译/运行验证需在装有 hpcc SDK 的真机（`/opt/hpcc` + `htcc`）上执行。
6. **编译器内建函数 `__builtin_mxc_*` → `__builtin_htc_*`**（已入规则表，2026-12-16）：
   旧栈编译器内建（如 `__builtin_mxc_rcpf` 快倒数）在 hpcc 工具链有对应内建
   （SDK `include/common` 提供，如 `__builtin_htc_rcpf`）。遇到新的 `__builtin_mxc_*`
   符号先到 SDK 头文件确认对应 `__builtin_htc_*` 存在，再扩规则。
7. **混合大小写厂商名残留**（如 `author="Metax PyTorch Team"`，torchvision-mars 案例）：
   `Metax` 已入规则表；apply 后仍须做一次**大小写不敏感**全树审计
   （`grep -rn -i "metax\|maca\|沐曦"`），人工清零后才能推送。
8. **自然语言单词误伤**（macaw/macaque/macadamia 等 ImageNet 类别名，torchvision-mars 案例）：
   `maca` 规则已带 `not_followed_by: "[a-z]"` 负向先行断言根治；对**非 git 目录**仍建议
   apply 前备份、apply 后抽查数据/文档文件；git 克隆可直接 `git checkout --` 还原误伤文件。
9. **Python 3.12 + setuptools ≥ 82 构建兼容**（apex-mars/torchvision-mars 均踩）：
   老源码 `setup.py`/构建模块常 `from pkg_resources import ...`——新版 setuptools 已不带
   `pkg_resources`。改 `importlib.metadata` + `packaging.version` 即可，属迁移源码的一部分。

## 交付检查清单

- [ ] `maca2hpcc scan` 盘点完整，改动范围符合预期
- [ ] `maca2hpcc apply --dry-run` 预演无误伤
- [ ] `maca2hpcc apply` 执行后 `verify` 无残留
- [ ] 大小写不敏感全树审计（metax/maca/沐曦/mxgpu）零残留（ImageNet 类别名等合法词除外）
- [ ] 目录/文件名含厂商标识的已清理（如 `maca_tools/`→`hpcc_tools/`）
- [ ] 全大写 `MC_*`/`MX_*`/`MCCL` 符号已人工审查并替换
- [ ] 构建脚本环境变量为 hpcc 口径
- [ ] 依赖版本对齐 hpcc 侧已发布范围
- [ ] 未引入 maca 独有而 hpcc 无对应的能力
- [ ] （真机）编译通过 + 最小可用性验证通过

## 常见问题

- **误伤普通词**：`scan` 里出现 `compute`/`maximum`/`memory` 的命中，说明边界正则失效，检查规则。
- **macaw/macaque 等自然语言词**：`maca` 规则已带 `not_followed_by: "[a-z]"`（2026-12-16 起），
  正常不会再命中；若用旧规则集跑过，git 克隆直接 `git checkout --` 还原误伤文件。
- **混合大小写残留**（`Metax`/`Metax-C500` 等）：`Metax`/`Metax-C500` 已入规则表；
  apply 后务必大小写不敏感全树审计兜底。
- **全大写宏没替换**：这是设计行为（防误伤），人工审查替换。
- **verify 有残留**：多为全大写宏或构建脚本里的路径，逐个人工确认。
- **py3.12 编译报 `No module named 'pkg_resources'`**：新版 setuptools 已移除，
  把 `from pkg_resources import ...` 改 `importlib.metadata` + `packaging.version`（见坑 9）。
- **想改规则**：编辑 `references/rules.json`（注意保持 exact 里「长 token 在前」的顺序；
  可选 `not_followed_by` 负向断言，引擎已支持）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
