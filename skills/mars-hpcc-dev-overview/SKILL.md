---
name: mars-hpcc-dev-overview
description: Mars HTHPCC 软件栈总览与平台运维技能：X 系列 GPU（曦云/沐曦同源命名）的软件栈组成、驱动与 SDK 安装、/opt/hpcc 目录与环境变量、htcc 编译器、Docker/K8s/虚拟化（SRIOV/sGPU）、ht-smi/ht-report/ht-exporter/ht-diagease/htvs/Warm Reset 等工具，以及 37 份用户手册的索引与 hc→cuda 命名对照。二进制项目的 *.run 打包/安装/卸载约定（纯净安装卸载、/opt/<项目名>、前置驱动与 SDK、profile.d 环境变量）见 references/binary-package-install.md。触发词：mars-hpcc-dev-overview、HTHPCC 安装、/opt/hpcc、htcc、ht-smi、htvs、ht-diag、warm reset、mars 驱动、曦云、X201、X204、htgpu、二进制打包、run 包、安装脚本、卸载脚本、纯净安装、纯净卸载。
---

# mars-hpcc-dev-overview —— X 系列 GPU / HTHPCC 软件栈总览与平台工具

Mars 的 GPU 软件栈名为 **HTHPCC**（HPC-Tools on High Performance Computing & Communications），面向 X 系列通用计算 GPU（X201/X204 等，白牌同源硬件）。编程接口与 CUDA 几乎一一对应，仅命名空间不同。

## 核心命名对照（写代码/查文档必用）

| CUDA / 常规叫法 | Mars HTHPCC 对应 |
|---|---|
| CUDA Toolkit / nvcc | HTHPCC SDK / `htcc`（`-x hpcc`） |
| CUDA Runtime（`cuda*`、`cuda_runtime.h`） | `hc_runtime`（`hc*`、`hc_runtime.h`） |
| CUDA Driver（`cu*`） | `hc*` 驱动 API（同名 `hc` 前缀；`hcCtx*` 等） |
| nvrtc | `hcrtc.h`（`hcrtcCreateProgram`/`CompileProgram`/`GetCode`） |
| cuda-gdb / compute-sanitizer | 部分对应 `hcProfiler`/`hcTracer`/trap handler（见下） |
| cuBLAS / cuDNN / cuFFT / cuRAND / cuSOLVER / cuSPARSE | `hcBLAS` / `hcDNN` / `hcFFT` / `hcRAND` / `hcSOLVER` / `hcSPARSE` |
| cuSolverIT / AMGX / CUB / Thrust / Eigen | `hcSolverIT` / `hcCUB` / `hcThrust` / `hcEigen` |
| cuDF / Faiss / cuJPEG | `hcDF` / `hcFaiss` / `hcJPEG` |
| CuPy | `hcPy`（兼容 NumPy，模块用法 `cp.*` 风格） |
| NCCL | `HCCL`（`hccl*`，见 `mars-hpcc-dev-hccl`） |
| PyTorch+CUDA / Apex / Triton | `hcPyTorch` / `hcApex` / `hcTriton`（见 `mars-hpcc-dev-frameworks`） |
| TensorRT / ONNX Runtime CUDA EP | `HpccRT`（ONNX Runtime 的 HPCC Execution Provider） |
| nvidia-smi / dcgm-exporter / nvidia-bug-report | `ht-smi` / `ht-exporter` / `ht-report` |
| nvlink | **MarsLink**（D2D 互联总线） |
| CUDA_VISIBLE_DEVICES | `HPCC_VISIBLE_DEVICES` |
| `__global__`/`__device__`/`__shared__`/`__constant__` | 同名（专有语法，`htcc` 编译） |
| warpSize = 32 | **waveSize = 64** |

> 同源生态里沐曦 MXMACA（maca，`mc*`/`mx*`/`maca*`）与 Mars HTHPCC 是同一套架构的命名空间换皮（详见 `maca-mars-port` / `maca2hpcc` skills）。

## 软件栈分层

1. **驱动层**：`mars.ko` 内核模块、固件；设备节点 `/dev/mxcd`、`/dev/dri`；`ht-smi` 管理；虚拟化（SRIOV / VF / sGPU / htGVM）。
2. **语言/编译器层**：`htcc`（基于 LLVM，`mxgpu_llvm`→`htgpu_llvm`），C/C++ 扩展 + `<<<>>>`。
3. **运行时 API 层**：`hc_runtime`（见 `mars-hpcc-dev-runtime` skill）与 C++ 设备语言扩展（见 `mars-hpcc-dev-cpp`）。
4. **库层**：hcBLAS/hcDNN/hcFFT/hcRAND/hcSOLVER/hcSPARSE/hcCUB/hcThrust/hcEigen/hcSolverIT/hcFaiss/hcJPEG/hcDF（见 `mars-hpcc-dev-libraries`）。
5. **通信层**：HCCL（见 `mars-hpcc-dev-hccl`）。
6. **框架层**：hcPyTorch/hcApex/hcTriton/hcPy（见 `mars-hpcc-dev-frameworks`）。
7. **工具**：ht-smi、ht-report、ht-exporter、ht-diagease、htvs、hcProfiler、hcTracer、Warm Reset（见下与 `mars-hpcc-dev-profiling`）。
8. **应用**：HpccRT 推理、AI 训练、科学计算、VPU 视频编解码、FFmpeg（见 `mars-hpcc-dev-apps`）。

## 安装与环境（要点）

- 默认安装路径：`/opt/hpcc`（**仅支持默认路径**）。
- 典型环境变量：
  ```bash
  export HPCC_PATH=/opt/hpcc
  export PATH=$PATH:/opt/hpcc/htgpu_llvm/bin:/opt/hpcc/bin
  ```
- 用户需加入 `video` 组（访问设备）：`sudo usermod -a -G video <user>`；安装完用 `hpccinfo` 验证。
- 依赖：`libmsgpackc2`、`libelf1`、`libnuma1`、`libssl1.1`；`gcc/g++/libstdc++/cmake/make`；`htvs` 还需 FUSE。
- 安装包：驱动 `mars-driver-htx201-x.x.x.x-deb-x86_64.run`；SDK `hpcc-sdk-htx201-x.x.x.x-deb-x86_64.tar.xz`（解压后 `hthpcc-sdk-install.sh`、`deb/` 等）。
- 设备在位检查：`lspci | grep 2020`（回显含 2020 的行数=GPU 数）；驱动加载：`lsmod | grep mars`。
- 构建示例：`htcc vecAdd.cpp -o vecAdd`；Makefile 使用 `HOST_COMPILER ?= htcc`、`HTCC := htcc`、`HTCCFLAGS := -x hpcc`、`HPCC_PATH ?= /opt/hpcc`。
- **真机测试环境（已校准）**：`<真机IP>`（用户 `test`，Ubuntu 22.04.5，内核 5.15，**完全离线**），2× Mars X201、驱动/`ht-smi` 3.100.2、SDK **3.10.2.6**（`/opt/hpcc` → `/opt/hpcc-3.10.2`）。登录后先 `source /etc/profile.d/hpcc.sh`（自动设置 `HPCC_PATH`、`PATH`、`LD_LIBRARY_PATH`），编译命令 `htcc -x hpcc -offload-arch native app.cpp -o app --hpcc-path=/opt/hpcc` 已在真机验证。
- 本机（Windows 开发机）没有 Mars GPU/驱动/SDK，只能编写代码与查阅手册；运行/验证请到上述真机（或同类 Linux + `/opt/hpcc` 环境）。

详情：`references/install-driver.md`、`references/quickstart.md`、`references/platform-overview.md`、`references/htcc-compiler.md`、`references/host-calibration-3.10.2.6.md`（真机实测清单：工具/库版本、样例、缺失组件）。

## 工具速查

| 工具 | 用途 | 参考 |
|---|---|---|
| `ht-smi` | 查询 GPU 信息（版本/温度/利用率/功耗/频率）、配置开关、固件升降级、RAS、拓扑、VM/sGPU 切分、HTSML/Pyhtsml 库（真机 3.100.2：显示 2×Mars X201、HPCC Version 3.10.2.6，位于 `/usr/bin/ht-smi`） | `references/ht-smi.md` |
| `ht-report` | 一键收集环境/日志用于问题上报（`ht-report` 命令选项丰富，支持容器内使用） | `references/platform-overview.md`（用户指南工具章节） |
| `ht-exporter` | 集群监控指标导出（Prometheus 拉取；wheel 包或容器镜像部署；间隔默认 10000ms；可自定义 counters.csv） | `references/ht-exporter.md` |
| `ht-diagease` | 一键诊断：PCIe、MarsLink、内存、电源功耗、GPU 压测；辅助监控模式；不支持虚拟化/sGPU 环境；须独占设备 | `references/ht-diagease.md` |
| `htvs` | 验收测试套件（AppImage 封装）：PCIe 带宽/眼图、显存带宽、算力、压力测试（如 `htvs dashboard -d 0,1 -p 2,3,4`、`htvs stress --htcore`） | `references/htvs.md` |
| `Warm Reset` | 不重启主机在线复位 GPU：RAS 非可纠正错误、VBIOS 更新、MarsLink 异常、hang/无响应；有 MarsLink 互联时群组内所有卡一起复位；跨主机需同时操作 | `references/warm-reset.md` |
| `hcProfiler` | 可视化性能剖析（Windows GUI + Linux 采样，链接 `libhcToolsExt.so`；SOL/RoofLine/Memory/Computing/Scheduling 指标） | `mars-hpcc-dev-profiling` skill |
| `hcTracer` | 运行期活动追踪（Runtime API / Kernel / HCTX 标签），输出 `tracer_out-<pid>.json`，用 hcTracer-Viewer 查看 | `mars-hpcc-dev-profiling` skill |

## 虚拟化 / 容器 / K8s（用户指南）

- **Docker GPU 挂载**（Mars HTHPCC，2026-12-17 真机实测）：容器须传入 `/dev/dri`（渲染节点）+ `/dev/htcd`（管理设备；MetaX 旧栈为 `/dev/mxcd`）+ `--group-add video`。两种写法：
  - **全部挂载**（与宿主机一致）：
    ```bash
    docker run -itd --name test --restart=always \
      --device=/dev/dri --device=/dev/htcd --device=/dev/infiniband \
      --privileged=true --group-add video --network=host \
      --security-opt seccomp=unconfined --security-opt apparmor=unconfined \
      --shm-size 100gb --ulimit memlock=-1 \
      -v /mnt/data:/models <IMAGE>
    ```
  - **部分挂载**（指定卡；card0/card1 对应两卡，renderD128/129 为其渲染节点）：
    ```bash
    docker run -itd --name test --restart=always \
      --device=/dev/dri/card0 --device=/dev/dri/card1 \
      --device=/dev/dri/renderD128 --device=/dev/dri/renderD129 \
      --device=/dev/fuse --device=/dev/htcd \
      --group-add video --cap-add SYS_ADMIN \
      --security-opt seccomp=unconfined --security-opt apparmor=unconfined \
      --shm-size 100gb --ulimit memlock=-1 \
      -v /mnt/data:/models <IMAGE>
    ```
  - 容器内 `ht-smi`：`/opt/htdriver/bin/ht-smi`（驱动容器）或 `/usr/bin/ht-smi`（部分镜像）。
- **vLLM-mars Qwen4 镜像**（部署示例）：`cr.metax-tech.com/public-library-wb/vllm-mars:0.35.0-torch2.13-py312-ubuntu24.04-amd64`
  （基础 hpcc-pytorch torch2.10→2.13+mars；vllm 0.35.0+empty + hcoplib 0.4.17 + vllm_mars 0.35.0；含 Qwen4Moe/Qwen4-35B-A3B 支持；
  torchcodec 视频解码所需 libxcb-shm/shape/xfixes 已打入 `/opt/xcb-libs` 并入 `LD_LIBRARY_PATH`）。
  按上述挂载 GPU + `-v <权重目录>:/models` 启动后，容器内：
  `vllm serve /models/<model> --served-model-name <name> --tensor-parallel-size 2 --trust-remote-code --max-model-len 4096 --gpu-memory-utilization 0.92 --enforce-eager --port 8000`。
  Dockerfile 与离线构建流程见真机 `/home/test/vllm-mars-image-build/context/`（bind-mount wheels，不占镜像层）。

### 二进制项目打包 / 安装 / 卸载约定（`*.run` 包，适用于所有二进制分发项目）

- **原则**：安装纯净（全部依赖进 `/opt/<项目名>`，不污染 `/opt/hpcc`、`/usr/local`、用户 dotfile）、卸载纯净（按 `install-manifest.txt` 逐项删除，带标记块的环境变量整体移除）、自包含（离线可装）、可审计（安装清单 + 日志）。
- **目录**：`/opt/<项目名>/{bin,lib,include,share}` + `env.sh` + `uninstall.sh` + `install-manifest.txt` + `.installed` + `install.log`。
- **前置依赖**：包内 `preflight.sh` 检查驱动 `/opt/htdriver`（`ht-smi`、`lsmod | grep mars`）与 SDK `/opt/hpcc`（`htcc --version`）；缺失时打印引导（先装官方驱动/SDK `.run`/`.tar.xz`）并中止，不静默跳过、不自动安装系统级组件。
- **生命周期**：项目 `build.sh` 构建 → `pack.sh` 生成自解压 `.run`（shell + tar.xz payload，命名 `<项目>-<版本>-hpcc<SDK版本>-x86_64.run`）→ 用户下载执行安装 → `cd /opt/<项目名> && sudo ./uninstall.sh` 卸载。
- **环境变量**：只写 `/etc/profile.d/<项目名>.sh` 一个位置，带 `# >>> <项目名>-mars ... >>>` / `# <<< ... <<<` 标记块；卸载删块（块删空则删文件），不改 `~/.bashrc`。
- **验收**：安装后 `ldd bin/*` 无 `not found` + 最小真卡样例通过；卸载后目录/环境变量/profile.d 块零残留，重装行为一致。
- 完整规范（pack.sh/install.sh/uninstall.sh 细节、清单格式、红线）：`references/binary-package-install.md`。

### AI 框架镜像打包分发规范（vllm-mars / sglang-mars 等通用）

- **命名**：`registry.cn-shanghai.aliyuncs.com/insi-tech/<框架名>-mars:<框架版本>-<SDK版本>-torch<torch版本>-py<python版本>-<镜像OS>-<架构>`
  - 仓库地址 `registry.cn-shanghai.aliyuncs.com`，命名空间 `insi-tech`；框架名带 `-mars` 标识（vllm-mars、sglang-mars…）。
  - tag = AI框架版本-SDK版本-torch版本-python版本-镜像操作系统-操作系统架构(amd64/arm64)；**发布候选加 `-rc<时分>` 后缀**（如 `...-amd64-rc1839`，时分=打包时 Asia/Shanghai HHMM）。
  - 实例：`registry.cn-shanghai.aliyuncs.com/insi-tech/vllm-mars:0.35.0-hpcc.ai3.10.2.6-torch2.13-py312-ubuntu24.04-amd64-rc1839`
- **离线镜像**：
  - 保存+压缩：`docker save <registry镜像> | xz > <框架名>-<tag>.tar.xz`（128 核机可用 `xz -T0` 加速，产物仍是标准 .xz，`xz -d` 可解）。
  - 加载：`xz -d -k < <框架名>-<tag>.tar.xz | docker load`
  - 推送：`docker login registry.cn-shanghai.aliyuncs.com`（账户 1406046087@qq.com）后 `docker push <registry镜像>`
- **气隙注意**：真卡机（<真机IP>）**到 registry.cn-shanghai.aliyuncs.com 不可达**（DNS 可解析、TCP 出口受限，与 cr.metax-tech.com 同）→ 在真机 `docker save` 制作离线镜像 → scp 到可访问 registry 的机器 → `docker load` → `docker push`。推送不在真机执行。
- **Kubernetes**：离线 `mars-gpu-extensions` Helm Chart（`mars-gpu-k8s-package.*.tar.gz`，Helm ≥3.x）；安装后节点带 `mars-tech.com/gpu` 等资源标签；节点维护：`kubectl cordon` + 移除 `mars-tech.com` 标签，恢复用 `kubectl uncordon`。
- **虚拟化**（驱动安装指南）：SRIOV（Flat 模式 / VF 透传）、sGPU 切分（显存配额、算力配额 `vcore`/`vmemory`、timeslice 调度）、htGVM 内核驱动；VM 内使用注意 BIOS/内核参数与 VF 限制。

## 手册索引（37 份 docx）

原始位置：`D:\WorkSpace\mars-user-books\`；提取文本：`D:\WorkSpace\session-2026-12-17-mars-skills\extracted\`。
每份手册的"概述+大纲+符号索引"已归档到各 skill 的 `references/`：

| 手册 | 归属 skill / 文件 |
|---|---|
| 用户指南 V14、驱动安装 V02、快速上手 V10、htcc 编译器 V04 | `mars-hpcc-dev-overview/references/`：platform-overview / install-driver / quickstart / htcc-compiler |
| ht-smi V06、ht-exporter V05、ht-diagease V03、htvs V13、Warm Reset V03 | `mars-hpcc-dev-overview/references/` 同名文件 |
| HTHPCC 运行时 API 参考 V02、运行时 API 编程指南 V08 | `mars-hpcc-dev-runtime`（全量） |
| HTHPCC C++ 编程指南 V04 | `mars-hpcc-dev-cpp/references/cpp-guide.md` |
| hcBLAS、hcDNN、hcFFT、hcRAND、hcSOLVER、hcSolverIT、hcSPARSE、hcCUB、hcThrust、hcEigen、hcFaiss、hcJPEG、hcDF、hcPy | `mars-hpcc-dev-libraries/references/<lib>.md` |
| HCCL 编程指南 V07 | `mars-hpcc-dev-hccl/references/hccl-programming.md` |
| hcPyTorch V09、hcApex V03、hcTriton V02 | `mars-hpcc-dev-frameworks/references/` |
| hcProfiler V04、hcTracer V04 | `mars-hpcc-dev-profiling/references/` |
| AI 推理 V11、AI 训练 V05、科学计算 V03、VPU 编程指南 V05、FFmpeg V02 | `mars-hpcc-dev-apps/references/` |

## 相关 skills 路由

| 需求 | skill |
|---|---|
| 运行时 API（hcInit/hcMalloc/hcStream/hcEvent/内存池/图/动态并行/MPS/环境变量） | **`mars-hpcc-dev-runtime`**（全量 181 API + 指南） |
| C++ 设备语言扩展、协作组、warp/原子/数学/纹理、执行配置 | `mars-hpcc-dev-cpp` |
| 计算/数学库（BLAS/DNN/FFT/SOLVER/SPARSE/CUB/Thrust/Faiss/JPEG/DF/Py…） | `mars-hpcc-dev-libraries` |
| HCCL 集合通信/点对点/环境变量调优 | `mars-hpcc-dev-hccl` |
| hcPyTorch/hcApex/hcTriton | `mars-hpcc-dev-frameworks` |
| hcProfiler/hcTracer | `mars-hpcc-dev-profiling` |
| HpccRT 推理、训练、科学计算、VPU、FFmpeg | `mars-hpcc-dev-apps` |
| maca→hpcc 源码迁移 | `maca2hpcc` / `maca-mars-port` |
| 3.10.2.6 真机安装清单/版本校准 | `references/host-calibration-3.10.2.6.md` |
| 二进制项目 `*.run` 打包 / 安装 / 卸载约定（纯净安装卸载、驱动与 SDK 前置检查、/opt/<项目名>、profile.d 环境变量） | `references/binary-package-install.md` |

## 待验证 / 已知缺口

- [ ] cuFile/GDS 全栈缺失（决定性死路定界，真机七项核查）：/opt/hpcc 无 libcufile / cufile.h / ldconfig 条目 / gdscheck-gdsio、无 nvidia-fs 内核模块、无 /dev/nvidia-fs、`find /opt/hpcc -iname "*cufile*"` 全树零命中；hc_runtime 181 API 无存储/GDS 面；GDS 依赖厂商专有内核模块=不可移植面；影响面=GDS 存储直读类全部死路（cudf/kvikio GDS 路径、mooncake NVMe-oF、lmcache GDS 后端、rapidsmpf 磁盘 shuffle 路线 A）；规避=kvikio CompatMode POSIX/本地 IO 路径（`CUDF_KVIKIO_REMOTE_IO=OFF` / cuFile 编译开关关闭）；来源：rapidsmpf-survey-work 真机核查（2026-12-24）
- [ ] htkw type:21 队列块 teardown 争用（GAPS #25，③驱动/运行时层）：对端进程活动
  上下文在位触发创建超时重试风暴 → 无超时等待、进程不可自行终止；门控配方与行级
  定界证据在 `mars-hpcc-sdk-patches`（`recipes/htkw-queueblock-teardown-contention.md` +
  `probes/probe-htkw-queueblock-contention/`），详条见 `mars-hpcc-dev-runtime` 技能缺口节；
  来源：vllm-mars issue #4 → mars-torch RSI 反哺派单（2026-12-28）
- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
