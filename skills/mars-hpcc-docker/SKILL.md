---
name: mars-hpcc-docker
description: 构建与发布 Mars HTHPCC AI 推理 Docker 镜像（vllm-mars / vllm-omni-mars / sglang-mars / llamacpp-mars）的完整方法论：mars-hpcc-docker 仓库结构（一镜像一目录 Dockerfile+build.sh+README+AGENTS）、air-gapped 真机离线构建（禁 BuildKit syntax 行、bind-mount 用构建上下文相对路径 + 大物料 rsync 暂存、debs-toolchain 必留 gcc 勿用 build-essential、驱动仅 umd + SDK -f + ldconfig、pip 全离线 --no-index --find-links --no-deps、torch/triton 先装）、镜像 tag 命名（[框架版本含SDK]-torch-py-OS-ARCH-RC日时分、禁+号、RC=非官方镜像标识、原生 C++ 栈省略 torch/py 字段）、验证门禁（GPU 冒烟设备节点版 + 导入探针 + 生成 e2e、e2e 脚本带 __main__ 守卫）、crane 推送流程（真机 docker save → rsync 回传 → crane push 免 docker load → 推完即释放工作机、ACR 无跨仓库 blob mount、~4MB/s）、真机坑（ssh 必 -F /dev/null、GPU 争用 htkw ringbuf -110、勿中途 kill GPU 进程否则队列创建残留超时、ht-smi warm reset、物料 /mnt/data1 软链）、sglang 镜像 flashinfer 兼容层 stub 生成器 + GDN smem stages=1 + cu-bridge nvcc shim + triton backend + disable-cuda-graph + skip-warmup、vllm-omni 派生镜像、llamacpp 原生栈。触发词：mars-hpcc-docker、推理镜像构建、镜像发布、ACR 推送、离线镜像构建、sglang 镜像、vllm 镜像、llamacpp 镜像、镜像 tag 命名、crane push、GPU 容器设备节点、flashinfer 兼容层、镜像验证门禁。
---

# mars-hpcc-docker —— Mars HTHPCC AI 推理 Docker 镜像构建与发布

把各 AI 框架（vLLM / vLLM-Omni / SGLang / llama.cpp）的 Mars HTHPCC 移植产物
（预编译 wheel / 二进制 + 依赖闭包）打包成**离线 Docker 镜像**，在 air-gapped GPU 真机上
构建、真卡验证、推送阿里云 ACR 的完整流程与踩坑。仓库 = `mzyuan-metax/mars-hpcc-docker`。

## 0. 定位与分工

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 上游：air-gapped 机**编译项目源码**（无 docker）；本技能用其**预编译产物**打镜像 |
| `mars-hpcc-vllm` / `mars-hpcc-sglang` / `mars-hpcc-llamacpp` / `mars-hpcc-vllm-omni` | 上游：各框架**源码移植**；本技能打包其产物 |
| `mars-hpcc-hcoplib` / `mars-hpcc-triton` / `mars-hpcc-torch` | 上游：算子库 / 编译器 / torch 的 wheel 来源 |
| `mars-hpcc-github` | 仓库 GitHub 侧规范（README 十节 / AGENTS / 红线审计） |
| `mars-hpcc-dev-overview` | 平台运维（ht-smi / warm reset / 驱动 SDK 安装 / Docker GPU 挂载） |
| **本技能** | **镜像打包 / 离线构建 / 验证门禁 / ACR 推送 / 真机 GPU 坑** |

## 1. 环境拓扑

| 角色 | 说明 | 网络 |
|------|------|------|
| 工作机 | git 仓库、物料准备、crane 推送 ACR | 有外网 |
| 构建机（真机） | Mars GPU 真机（2×X201），`docker build` 在此 | **air-gapped**（含 ACR 公网/VPC 均不可达） |
| ACR | `registry.cn-shanghai.aliyuncs.com/insi-tech`（VPC 内网 `registry-vpc.` 前缀） | 仅工作机可达 |

- 构建机 ssh **必须 `-F /dev/null`**（其系统 ssh_config 损坏）：
  `ssh -F /dev/null -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null test@<构建机>`
- 构建机 docker data-root 在独立数据盘（`/mnt/data2/docker`）；物料在 `/mnt/data1/pkgs`（SDK/驱动）
  + `/mnt/data1/mars-hpcc-docker-materials`（wheel/tar/脚本；`~/mars-hpcc-docker-materials` 是指向其的软链，
  build.sh 默认路径与 `docker save` 输出经软链自动落到数据盘）。
- 长任务（构建/推送/验证）一律 `nohup setsid ... &` detach + 日志轮询（ssh 断连不影响）。

## 2. 仓库结构与镜像分层

```
mars-hpcc-docker/
├── README.md / AGENTS.md      # 入口（十节规范）/ 运维手册（约束/过程/踩坑/台账）
├── tools/                     # 辅助：fetch_jammy_debs.py、requirements 生成、make_flashinfer_mars_compat.py
├── vllm-mars/                 # 每个镜像目录同构：
├── vllm-omni-mars/            #   Dockerfile + build.sh + README.md + AGENTS.md
├── sglang-mars/               #   + debs/（系统离线 deb，随仓库）
└── llamacpp-mars/             #   + 各镜像 AGENTS.md 记专属踩坑与发布台账
```

镜像分层（自底向上，骨架层各镜像逐字一致 → 同机 BuildKit 层复用）：

| 层 | 内容 |
|----|------|
| 基础 | `ubuntu:22.04`（工作机 `crane pull` → `docker save` 离线包 → 真机 `docker load`） |
| 系统工具 | curl/vim/wget + 运行库（离线 deb；`tools/fetch_jammy_debs.py` 抓，剔除基础镜像已有包） |
| Python | conda py3.12（HPCC 官方发行，SDK 配套 `.layerspec/conda-py312-x86_64.tar`）→ /opt/conda |
| GPU 驱动 | Mars 驱动**用户态**（`htdriver-install.sh -m umd`）→ /opt/htdriver |
| SDK | HPCC SDK（`hthpcc-sdk-install.sh -f`，llvm+umd+tools 全用户态）→ /opt/hpcc + ld.so.conf + ldconfig |
| 深度学习底座 | pytorch-mars + triton-mars（预编译 wheel） |
| 框架栈 | 各框架 wheel + 依赖闭包（requirements 精确 pin） |
| 工具链 | gcc/g++/make（triton-mars 运行时 JIT **必需**）+ 媒体库 |

## 3. 离线构建要点（硬性，违反即失败）

1. **Dockerfile 禁写 `# syntax=docker/dockerfile:1` 行**——BuildKit 会去 Docker Hub 拉前端，
   air-gapped 必炸。直接用经典 builder 语法。
2. **bind mount source 用构建上下文相对路径**（BuildKit 不解析宿主机绝对路径）：
   `RUN --mount=type=bind,src=${WHEELS_DIR},dst=/mnt/wheels,ro`，其中 `WHEELS_DIR` 是
   build.sh 暂存进上下文的相对目录（`wheels/`、`materials/` 等，gitignored）。大物料由
   build.sh `rsync` 暂存进上下文，**不进 git、不进 context tar 的 COPY**。
3. **`COPY` 仅用于小文件**（debs / xcb-libs / requirements / 兼容层生成器）。
4. **debs-toolchain 层必留**（gcc/g++/make/libc6-dev + libjpeg/libpng/libxcb/libfreetype）：
   triton-mars 运行时 JIT 编译 host C 模块需要 C 编译器，缺失 → vllm/sglang 引擎初始化段错误。
   **勿用 `build-essential` 元包**（perl-base 精确版本冲突），直接装 gcc/g++/make/libc6-dev。
5. **驱动只装用户态**（`-m umd`，仅 htsmt 等）；内核驱动由宿主机提供，切勿容器内装
   `mars-linux`/dkms 包。SDK 装完写 `/etc/ld.so.conf.d/hpcc.conf` + `ldconfig`。
6. **pip 全离线**：`pip install --no-index --find-links <wheel目录> --no-deps -r <requirements>`，
   依赖以 requirements 文件精确 pin（真机验证过的闭包），禁止解析期联网。**torch/triton 先装**
   （`--no-deps`），闭包随后（已装同版本被 pip 跳过）。
7. **e2e/验证脚本必须带 `if __name__ == "__main__":` 守卫**——vllm/sglang spawn 子进程会
   re-import 主模块，无守卫会无限递归 spawn。

## 3.5 镜像打包规范（2026-12-23 更新）

> 用户 2026-12-23 更新，适用于所有后续镜像制作（含重建）。与仓库根 AGENTS.md §2.5 同步。

1. **工作目录 `/workspace`**：所有镜像 Dockerfile 设 `WORKDIR /workspace`，进入容器
   默认落在 `/workspace`（`docker run -it <镜像>` 直接得到工作 shell）。
2. **制作与同步分离（两步）**：镜像制作（构建 + 验证）完成即结束本步，镜像留构建机 +
   台账记「待同步」；**同步上传（save→传输→crane push→ACR）只在用户明确说「同步镜像」
   时执行**，制作完成不得自行推送。
3. **版本选择 = 框架性能最优配置 + 先同意后制作**：制作前先给出该框架性能最优的配置
   版本（引擎/分支/关键 flag + 实测依据）供用户确认；**用户同意后才开始制作**。
4. **基础包齐备（自动可编译环境）**：镜像须自带可编译环境（gcc/g++/make 工具链）+
   curl/vim/wget，并核查补齐其他常用基础包。**已知缺口**：llamacpp-mars 原为精简底座
   无工具链层——自本规范起补 `debs-toolchain`（与 vllm/sglang 同源）；其余镜像制作时
   按 `ldd`/运行需求核查缺包。

## 4. 镜像 tag 命名

```
[AI框架版本(含SDK版本)]-torch版本-python版本-镜像操作系统-操作系统架构-RC日时分
```

例：`insi-tech/vllm-mars:0.35.g17de166.hpcc3.10.2.6-torch2.13-py312-ubuntu22.04-amd64-RC200022`

- **框架版本含 SDK 版本**（`hpcc3.10.2.6`）；wheel 本地版本 `+` → tag 渲染为 `.`（OCI 禁 `+`）。
- **`RC日时分` = 非官方镜像标识**（`RC$(TZ=Asia/Shanghai date +%d%H%M)`，真机是 UTC 务必转北京时间）；
  同框架同日多次构建 RC 不同即不同 tag。
- **派生镜像**（vllm-omni-mars 基于 vllm-mars）tag 前缀与基础镜像一致，仅框架名 + RC 不同。
- **原生 C++ 框架（llama.cpp）省略 torch/python 字段**（不依赖即不声明）：
  `1.2.0.hpcc3.10.2.6-ubuntu22.04-amd64-RC201015`。
- 镜像内组件版本必须与 tag 声明一致；组件升级同步升 tag，不复用旧 tag。

## 5. 验证门禁（构建后、打 tag 推送前，从严）

GPU 直通**不用 `--gpus`**（构建机 docker 无 GPU runtime），用显式设备节点：

```bash
docker run --rm --device /dev/htcd --device /dev/dri/renderD128 --device /dev/dri/renderD129 \
  --shm-size=16g <镜像> python -c "
import torch; assert torch.cuda.is_available()
x = torch.randn(256,256,device='cuda'); print('GPU matmul ok:', float((x@x).sum()))"
```

判过标准：① 容器内 `torch.cuda.is_available()` 为 True 且 matmul 正常；② 框架导入探针全绿
（版本与 tag 一致）；③ 各镜像 README 的生成 e2e 通过（LLM 生成 / 多模态生成，小模型即可）。
逐项验证数据记各镜像 AGENTS.md。

## 6. 推送流程（工作机执行）

构建机无外网 → `docker save` 回传工作机 → crane 推送：

```bash
# 真机导出（tar 落 /mnt/data1 物料目录）
docker save <镜像>:<tag> > /mnt/data1/mars-hpcc-docker-materials/<框架>-<tag>.tar
# rsync 回工作机 → crane push（DOCKER_CONFIG 指向含 ACR 凭据的配置目录）
DOCKER_CONFIG=<凭据目录> crane push <工作机>/x.tar <registry>/<ns>/<框架>:<tag>
# 推完即释放：crane push 成功后立即删工作机 tar（镜像本体留真机）
```

- **`crane push` 直接消费 `docker save` 的 tar，无需 `docker load`**（crane 无 daemon：解析
  tar 的 layer/manifest 直推 registry）。工作机无需运行 docker。
- **ACR 不支持跨仓库 blob mount**（mount API 401）——派生镜像与基础镜像共享的 layer 在不同
  仓库间**不复用**，派生镜像推送会重传全部共享层。实测带宽 ~4MB/s，11GB 约 45 分钟。
  推送顺序：先基础镜像，后派生镜像。
- 大镜像用后台 job + 轮询日志；推送后 `crane ls <registry>/<ns>/<框架>` 确认 tag 存在。
- 凭据经环境变量/本地未跟踪配置注入，**严禁写入仓库**（仓库会推送/共享）。

## 7. 真机 GPU 环境坑（血泪，务必遵守）

1. **GPU 争用 → htkw ringbuf 创建超时**：机器有其他并行负载（扩散训练/pytest）时，
   `htkwCreateQueueBlock ioctl ... timeout, Retrying` 反复出现（用户态），对应内核
   `HTCD ... create ringbuf failed, -110 (ETIMEDOUT)`（`dmesg`，UMD 无限重试）。队列创建对
   负载敏感——**验证前先看 `ht-smi` 进程表避开重负载时段**；torch 对照同样出现但重试可 succeed。
2. **勿中途 kill GPU 进程**：timeout/强杀 GPU 进程会留下队列/上下文残留状态，** subsequent 该卡上
   的队列创建（含简单 `torch.cuda.Stream()`）会 htkw 超时忙重试**；kill 掉卡住的进程后可恢复。
   验证脚本用自然超时/正常退出，不要 `pkill -f`（会匹配 ssh 自身命令行把会话杀掉，exit 255；
   用 `ss -ltnp` 找 pid 再 kill）。
3. **warm reset**（GPU hang/不响应/未知异常，用户授权 + 双卡空闲时执行）：
   `sudo ht-smi -r -y -i <gpuId>`（逐卡；`-i` 必填）。复位后 `ht-smi` 确认回到基线显存。
4. 共享真机：`HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3`（共享/繁忙 GPU 上 htcc 探测 GPU 会挂起，封顶之）。

## 8. 各框架镜像要点

### sglang-mars（最复杂，兼容层是关键设计）
- **独立底座**（不基于 vllm-mars）：sglang 线 pin transformers 5.19.0，与 vllm-mars 0.35 线
  5.25.1 互斥；不需要 vllm 栈（省 ~8GB）。骨架层与 vllm-mars 逐字一致（BuildKit 层复用）。
- **flashinfer mars 兼容层**：sglang 0.5.x 急切引用比 mars flashinfer 0.2.6 更新的 API
  （52+ 子模块 + 28+ 顶层符号：fused_moe.core / moe_ep / autotuner / comm.mnnvl / cute_dsl.* /
  fp4_quantization / fast_decode_plan...）。`tools/make_flashinfer_mars_compat.py` 在**镜像构建时**
  运行：扫描 sglang 全部 flashinfer 引用 → 缺失子模块生成 stub 文件（.py 需转包时自动转换并
  **重写其相对导入 `.xxx`→`..xxx`**）→ 缺失顶层符号在 flashinfer/__init__.py 追加 stub。
  stub = 元类对象（可继承/可调用/可作装饰器，真实使用抛 NotImplementedError）。幂等（marker）。
  - 坑：重打包 sglang-kernel 时模块目录是 `sgl_kernel/`（短名）而 dist-info 是 `sglang_kernel-*`
    （长名）——拷错目录会产出只有元数据的坏 wheel；重打包后必须验证内容 + 容器内 import。
  - 坑：顶层符号收集正则要允许缩进（`^\s*from flashinfer import`，急切导入多在 if/try 块内）。
- **运行 flags**（镜像 ENV + 部署参数）：
  - ENV `SGLANG_SKIP_SGL_KERNEL_VERSION_CHECK=1`：上游要求 flashinfer≥0.7.2 / sglang-kernel≥0.4.9，
    mars 栈 0.2.6/0.4.4——官方逃生口跳过版本门禁（移植版已守护全部厂商路径）。
  - ENV `SGLANG_GDN_CHUNK_H_NUM_STAGES=1`：**GDN（gated delta net / 线性注意力）内核 smem 适配**——
    Qwen3.5/3.8 hybrid SSM 的 `chunk_gated_delta_rule_fwd_kernel_h_blockdim64` 默认 num_stages=2
    需 69632B，超 Mars X201 硬限 65536B（无 opt-in 余量）→ OutOfResources 调度器崩溃；stages=1
    减半流水线缓冲（~38KB） fits。该内核有 env 旋钮（SGLANG_GDN_CHUNK_H_BV/NUM_WARPS/NUM_STAGES）。
    （vllm-mars 无此问题——其 Qwen3.5 GDN 走 hcoplib 原生算子，非 triton FLA。）
  - ENV `HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3`（见 §7.4）。
  - 部署：`--attention-backend triton`（flashinfer backend 需新 API，mars 路径 = triton-mars kernel）
    `--disable-cuda-graph`（mars 不支持 graph capture）`--skip-server-warmup`（避开繁忙宿主机预热
    阶段 ringbuf 抖动；首个真实请求承担 JIT）。
- **sglang-kernel JIT 需 cu-bridge nvcc shim**：`sgl_kernel_jit_*` 算子运行时经 `<CUDA_HOME>/bin/nvcc`
  JIT 编译（toolchain 对 mars 无特例，恒返回 nvcc）。mars 无 NVIDIA nvcc → 镜像内放 shim 到
  `/usr/local/cuda/bin/nvcc`（设 HPCC_PATH/CUCC_PATH/HPCC_CLANG_PATH/CUDA_PATH 后 `exec cucc "$@"`；
  cucc 随 SDK 装在 `/opt/hpcc/tools/cu-bridge/bin/`）。无 shim 时首个触发 JIT 的请求崩调度器。
- 版本线选择：1.0.0 线 flashinfer 依赖面过大（58 模块/197 处）；0.5.23 线经真卡 e2e 验证发布。
  换线 = 换 wheel + 重生成 requirements。

### vllm-omni-mars（派生镜像）
- 基于 vllm-mars 镜像叠加 vllm_omni + vllm_omni_mars + omni 闭包增量（omni-wheels/）。
- 时代匹配硬约束（vllm-omni 教训）：omni 版本线必须配套时代一致的 host vllm-mars。
- diffusion e2e：`vllm-omni serve ... --omni --diffusion-offload-config`，t2i 走
  `POST /v1/images/generations`（响应 `data[0].b64_json`）。

### llamacpp-mars（原生 C++ 栈）
- 精简底座（无 conda/torch/编译器层）：ubuntu + 系统 deb + 驱动 umd + SDK 运行库 + 预编译二进制
  （`~/llama-mars/build-cmake/bin/`：llama-cli/server/bench/quantize/test-backend-ops + libggml*.so）。
- 二进制 RPATH 指向构建机 SDK 布局 → 镜像内补 `ln -s /opt/hpcc /opt/hpcc-3.10.2` 兼容软链；
  自带库经 `ENV LD_LIBRARY_PATH=/opt/llama` 解析。
- 验证门禁：test-backend-ops（`-b HPCC0 -b CPU`，基线 28015/28015 ops）+ 小模型 GPU/CPU 对拍推理。
- tag 省略 torch/python 字段（见 §4）。

## 9. 文档与发布规范

- README 十节规范（概述含版本小节/特性/功能/提示词/编译/验证/运行(Demo)/Requirements/Release情况/免责声明）+ AGENTS.md 载体 +
  红线（禁厂商标识 / README 禁 GPU 型号编号 / 免责声明固定文案含邮箱）——一律按
  `mars-hpcc-github` 技能执行。
- 发布台账：根 AGENTS.md §7 + 各镜像 AGENTS.md「发布记录」（tag / 组件版本 / 验证 / digest / 日期）。
- 镜像 tag 与组件版本对应关系、验证证据、digest 全部入台账。

### 9.1 发布镜像必同步更新 mars-hpcc-docker（2026-12-29 老板常设规矩）

**每次发布新镜像必须同时更新 mars-hpcc-docker 仓库**——不仅仅只是维护 docker 脚本：

1. **版本 README**：放对应框架目录下（如 `sglang-mars/`），命名
   `框架-版本-README`（老板例：`SGLANG-0523-README.md`、`SGLANG-100-README.md`），
   **六节结构**（2026-12-31 老板规范细化：**通篇分序号/分点总结、别大段文字**——
   描述性内容一律序号化/条目化）：
   1. 版本特性（该版本要点/基线/关键修复）
   2. 拉取镜像（ACR 引用 + tag + digest）
   3. 启动容器（docker run 完整命令，含设备挂载/关键 env）
   4. 推理服务——**全部支持的启动方式**（不是单个示例运行命令）：按镜像
      **实际支持**哪几种全列上（分序号、每方式=服务启动命令+简述；普通推理
      serve / MTP 投机解码 / DFlash 等——支持哪几种列哪几种、**不支持的别列**；
      示例模型如 Qwen4-35B-A3B、后续按模型更换；运行说明文档要全）
   5. 性能测试（C1 1K/1K 命令 + 终端真实输出）
   6. 注意事项（已知限制/踩坑/门控）
2. **主 README 清单节**：根 `README.md` 增设「全部已发布 ACR 框架镜像清单」节，
   表格列 = `框架 | 版本 | ACR 镜像引用 | digest | Tag/Release | 日期 | 状态`；
   每次发新镜像同步加行（状态含「待同步」态，与 §3.5 两步纪律一致）。
3. **双仓推送 + audit**：README 红线口径同仓内既有约定（禁厂商标识/GPU 型号等，
   按 `mars-hpcc-github`）；推送走双仓惯例。

**发布闭环挂接点**：镜像发布 SOP（§3.5 制作 → §5 验证 → §6 推送 → 台账）在「推送/
台账登记」之后**追加一步「docker 仓同步」**：版本 README 落框架目录 + 主 README
清单节加行 + 双仓推送——三步未做完不算发布闭环完成。

首做范例：sglang 0.5.23/1.0.0 两版本由框架线出成品（item 89 线），成品 README
路径与结构可作后续模板参照。

## 10. 已知限制 / 边界

- 镜像内仅用户态驱动；宿主机必须已装配套 Mars 内核驱动。
- 厂商 kernel 特性 flag（hcoplib/hctlassEx 融合路径）默认关闭（dormant），核心服务不依赖。
- sglang flashinfer 兼容层的 stub 特性（FP4 量化 / TRTLLM MoE / MNNVL 通信等）在 mars 不可用
  （调用抛 NotImplementedError）；核心 LLM 服务路径（triton backend）不依赖。
- sglang-omni-mars（omni/语音/TTS 多阶段运行时）搁置：需 sglang 1.0.0 基座（mars 未 e2e 验证）
  + torchaudio/torchcodec/flashinfer/onnxruntime 多项版本缺口解决，无参照线，是大工程。
- ACR 删除 tag 需阿里云控制台/API 权限（registry 推拉凭据删不了 tag）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
