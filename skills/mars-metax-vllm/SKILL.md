---
name: mars-metax-vllm
description: 将 vLLM 官方仓库新版本适配/迁移到 vLLM-metax（沐曦 MetaX MACA 栈）。涵盖 MetaX 适配架构（vllm_metax 平台插件包 + patch 猴子补丁层 + csrc 原生扩展 + MACA 构建契约）、upstream-first 标准升级流程（delta 提取、阶段顺序、移除优先补丁审查）、上游已完成对齐时的快速迁移路径，以及推送 fork 分支的做法。触发词：vLLM 升级、vllm-metax 适配、MetaX 迁移、vLLM 版本对齐、vLLM-metax 版本迁移、metax 适配、vLLM-metax 分支。
---

# mars-metax-vllm —— vLLM 官方仓库 → vLLM-metax 适配

把一个 vLLM 官方版本（https://github.com/vllm-project/vllom 应为 vllm-project/vllm，tag `vX.Y.Z`）适配为
vLLM-metax（https://github.com/MetaX-MACA/vLLM-metax）可运行的形态：新建/对齐版本线，或校验已完成的适配，
并推送到用户 fork。mars(HTHPCC) 侧的二次迁移见 `mars-hpcc-vllm` skill；通用 maca→hpcc 符号替换工具见 `mars-hpcc-convert` skill。

## 适用场景

- 把 vLLM 官方版本 X 适配到 vLLM-metax（建立/对齐 `v0.X.Y-dev` 线）
- 校验某个 vLLM-metax 状态与某个官方版本的对齐完整性
- 将已对齐版本推送到用户 fork（mzyuan-metax/vLLM-metax）
- 理解 MetaX 适配层的构成（改了什么、加了什么、删了什么、为什么）

## 仓库与版本模型

| 仓库 | 地址 | 角色 |
|---|---|---|
| vLLM 官方 | https://github.com/vllm-project/vllm | 上游基线（tag `vX.Y.Z`） |
| vLLM-metax 原始 | https://github.com/MetaX-MACA/vLLM-metax | MetaX 适配（权威源，勿直接推送） |
| 用户 fork | https://github.com/mzyuan-metax/vLLM-metax | 迁移结果推送目标 |
| vLLM-mars | git@github.com:mzyuan-metax/vLLM-mars.git | mars(hpcc) 侧仓库，见 `mars-hpcc-vllm` skill |

- **版本号 = vLLM 版本号**：vllm-metax 发布说明为 "aligned with vLLM v0.X.Y"。
- **分支模型**（MetaX 官方约定）：
  - `master`：跟踪最新 vLLM 版本（2026-12-14 起已对齐 v0.35.0）；
  - `v0.X.Y-dev`：按版本的维护线（现存 v0.9.1-dev … v0.33.0-dev；**v0.31.0 被官方跳过**，README 有注）；
  - `releases/v0.X.Y` + tag `v0.X.Y`：正式 release 线（目前 tag 到 v0.29.0）；
  - `upgrade/v0.X.Y`：升级某版本的临时工作分支。
- 版本演进由 "[update] sync code with v0.X.Y" 类提交驱动（把插件代码与某个官方版本整体对齐）。
- dev 分支不是 master 的祖先（独立维护线）；release 分支从对应 dev 线整理而来。

## 适配架构（MetaX 适配到底是什么）

vLLM-metax **不是 vLLM 的完整 fork**，而是通过 vLLM 官方插件机制
`[project.entry-points."vllm.platform_plugins"]`（pyproject.toml）注册的 **树外平台插件包**；
官方 `vllm` 包仍是运行时依赖（包内 `vllm.` 引用约 2058 处 vs `vllm_metax.` 约 457 处）。
适配面（实测 official v0.33.0 / v0.35.0 对比，详见 references/adaptation-map.md）：

1. **包改名与布局**：`vllm/` → `vllm_metax/`；官方 `vllm/platforms/*` 被单文件 `vllm_metax/platform.py`
   取代（实现 `vllm.platforms.interface.Platform`，MACA 设备探测，`MacaPlatform`/`MxsmlMacaPlatform` 类族）。
2. **覆盖/扩展层**：`registry/`（CustomOp、量化配置注册）、`_custom_ops.py`/`_dummy_ops.py`、
   `device_allocator/`、`utils/mccl.py`（MCCL 封装）、`third_party/pymxsml.py`（MXSMLEX/NVML 兼容绑定）、
   `third_party/fa_interface.py`。
3. **patch/ 猴子补丁层**：`vllm_metax/patch/`（bugfix/、enhancement/、AUDIT.md）——运行时重定向/替换 vllm 内部实现；
   MetaX 的 patch-upgrade skill 要求「移除优先」审查（能删则删、能用官方扩展点则换、最后才保留并说明）。
4. **models/**：本地自有模型（各带 `SPEC.md` + `metax/` 子目录，如 deepseek_v4、deepseek_v41、qwen4_exp、
   minimax_m3、glm5next、step3p5、cosyvoice2）+ 保留的上游模型；按 MACA 能力裁剪支持矩阵。
5. **MoE/fused_moe**：MACA 设备调优配置（`model_executor/layers/fused_moe/configs/`，
   device_name=MXC500/550/588/600、MXN300、Device_4000），专家实现（masked_int8_moe、
   batched_w4a8_deep_gemm_moe、int8_source_pack、source_packed_dispatch、deepep_chunking、
   deepep_fixed_geometry、fp32_router_gemv、minimax_m3_nvfp4 等）、online_rotation。
6. **attention**：`v1/attention/` 下 MACA 后端（cp_utils、registry、mla/ 等）；官方 CUDA/ROCm/CPU/XPU 后端被移除。
7. **csrc 原生层**：MACA 算子与绑定（`csrc/quickreduce/`、`csrc/libtorch_stable/`（stable ABI）、
   `csrc/quantization/w8a8/fp8/metax/`、`csrc/attention/*`），构建为 `vllm_metax._C_stable_libtorch`、
   `vllm_metax._moe_C_stable_libtorch`、`vllm_metax.cumem_allocator`。
   内核 provider 二选一：`mcoplib`（`USE_PRECOMPILED_KERNEL=1`，预编译内核库，版本锁定）vs
   `source`（`=0`，本地源码编译）——两种 provider 下 csrc 都要完整覆盖。
8. **构建契约**：
   - `setup.py`：`from torch.utils.cpp_extension import MACA_HOME`（MACA 版 torch 提供）、
     `cmake_maca` 可执行文件、`-DUSE_MACA=1`、`get_maca_version()` 读 `MACA_AI_VERSION` 或
     `$MACA_PATH/Version.txt`、wheel 版本本地后缀 `maca{version}`；
   - `requirements/maca.txt` + `maca_private.txt`（vendor 依赖，如 `mcoplib==0.4.16+...maca3.10.1.11...`）；
   - `env.sh`：`MACA_PATH=/opt/maca`、`CUCC_PATH=${MACA_PATH}/tools/cu-bridge`、
     `CUDA_PATH=${HOME}/cu-bridge/CUDA_DIR`、`CUCC_CMAKE_ENTRY=2`、PATH/LD_LIBRARY_PATH 含 `mxgpu_llvm`；
   - `docker/vllm_metax.Dockerfile` + `docker/build_image.sh`。
9. **vendor 依赖版本口径**：如 `torch==2.13.0+metax3.10.1.3`（MACA 版 torch，本地后缀 `+metax{SDK版本}`）、
   `mcoplib==...+maca3.10.1.11...`（`+maca{SDK版本}`）。
10. **相对官方的移除项**：`.buildkite/`、`benchmarks/`、大部分 `.github` CI（换成
    `vllm_metax_tests.yaml`/`daily_tests.yaml`）、CPU/XPU/ROCm/TPU 后端（`_cpu_ops.py`、`_xpu_ops.py`、
    `_aiter_ops.py`）、NVIDIA device_communicators（pynccl、symm_mem、flashinfer、custom_all_reduce 等）、
    数百个 NVIDIA fused_moe 调优配置（被 MXC* 配置替代）、文档裁剪。
11. **仓内 agent 工具链**：`.agents/skills/`（vllm-metax-upgrade、common-sense、csrc-upgrade、patch-upgrade、
    registry-upgrade、attention-upgrade、model-adaptation、environment-check、independent-review、
    vllm-metax-branch-port、vllm-metax-model-trim）+ `.agents/agents/` + `AGENTS.md`。
    **这是 MetaX 官方详细规则，动手升级前先读对应 SKILL.md**（本 skill 是其操作化摘要 + fork 工作流）。

## 标准升级流程（新版本 X）

0. **冻结参照**：旧官方 tag/commit、新官方 tag、vLLM-metax 基线 commit（`git rev-parse`）；
   记录本次的 MACA 芯片与支持矩阵、内核 provider（mcoplib/source）。
1. **提取 MACA delta**：
   `python3 scripts/classify_delta.py --upstream <旧官方树> --metax <旧metax树> --out delta.json`
   产出三类清单：双方共有但不同（=MACA delta 候选）、metax 独有（新增）、upstream 独有（移除/未覆盖）。
2. **upstream-first 重建**（MetaX common-sense 的核心规则）：对每个被覆盖模块，
   **从新官方版本的完整实现出发，重新施加第 1 步的 MACA 差异**；禁止在旧 metax 文件上直接打补丁。
   保留上游结构/命名/空白/注释，改动放在最窄边界，必要差异用 `NOTE(metax):` 注释说明；
   最终结果再与官方目标逐文件对 diff，每个保留差异都要能解释。
3. **阶段顺序**（vllm-metax-upgrade 约定，不可跳跃）：
   `platform → registry → attention → framework（含 csrc 全量）→ models → patch（移除优先审查）→ validation`。
   框架四阶段全部完成前不得进入 models；模型 smoke/e2e 只在最后的 validation 阶段跑。
4. **构建/环境对齐**：setup.py、requirements/maca*.txt（依赖版本以 MACA 侧实际发布口径为准，
   不要照搬文档版本号）、env.sh、CMakeLists.txt、docker。
5. **验证**：`pre-commit run --all-files`；`python3 -m compileall` 全量语法检查；
   MACA 真机上安装 + import smoke + 模型 e2e/批量推理；无法验证的分支明确标注 unverified。
6. **分支与推送**：建立/对齐 `v0.X.Y-dev`（或更新 master），推送 fork：
   `git push https://github.com/mzyuan-metax/vLLM-metax.git <sha>:refs/heads/v0.X.Y-dev`。

## 快速路径（上游已完成对齐时）

MetaX master 经常已完成对最新官方版的对齐（如 2026-12-14 的 v0.35.0）。此时不要重复造轮子：

1. **校验对齐**：`classify_delta.py` 对比 `<官方 X 树>` vs `<metax master 树>`，diff 画像应与历史版本一致
   （实测基线：v0.33.0 → 137 个共有差异文件、127 个 metax 独有、788 个 upstream 独有；
   v0.35.0 → 138/116/844；差异集中在 models、model_executor、v1、distributed、csrc、构建文件）。
   若出现数百个「计划外」共有差异文件，说明对齐基线不是 X，停下排查。
2. **切分支推 fork**：`git push <fork-url> <master-sha>:refs/heads/v0.X.Y-dev`。
3. **记录证据**：把校验命令、SHA、diff 画像存入迁移记录。

## 验证清单

- [ ] delta 提取完成；每个 metax 改动/新增/移除文件都有归属（覆盖模块/新增/裁剪）
- [ ] upstream-first：覆盖模块基于新官方完整实现重建，而非旧文件打补丁
- [ ] 阶段顺序满足（框架阶段先于 models；validation 最后）
- [ ] `pre-commit run --all-files` 通过；`compileall` 通过
- [ ] （真机）安装 + e2e/批量推理通过；unverified 项已列出
- [ ] fork 分支已推送，SHA 已记录

## 资源

- `references/adaptation-map.md` —— 适配面详细地图 + 0.33/0.35 实测基线数据
- `scripts/classify_delta.py` —— delta 提取/对齐校验工具（upstream vs metax 树对比分类）
- vLLM-metax 仓内 `.agents/skills/*/SKILL.md` —— MetaX 官方详细规则（权威）
- `mars-hpcc-vllm` skill —— metax 适配完成后的 hpcc 侧二次迁移
- `mars-hpcc-convert` skill —— 通用 maca→hpcc 符号替换 CLI