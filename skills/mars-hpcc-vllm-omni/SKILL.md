---
name: mars-hpcc-vllm-omni
description: 维护 vllm-omni-mars 仓库（vllm-omni 多模态插件 → Mars HTHPCC）：12/12 patch 原样保留约定、host 时代匹配硬约束（omni 必须配时代一致 host 独立 venv）、0.30 线五处转换修复、探针+生成循环 e2e 验证、推送卫生（PYTHONDONTWRITEBYTECODE）。触发词：vllm-omni-mars 维护、vllm_omni 插件、omni 0.30 栈、host 时代匹配、omni 探针。
---

# mars-hpcc-vllm-omni —— vllm-omni-mars 仓库维护

> 维护 `mzyuan-metax/vllm-omni-mars`（vllm-omni 多模态插件 → Mars HTHPCC）。
> 纯 Python 插件 wheel（~63KB），依赖 **时代匹配的 vllm_mars host**（独立 venv）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/vllm-omni-mars（main=0.35 线〔128409e+docs〕；版本分支 v0.30.0-dev / v0.34.0-dev / v0.35.0-dev；0.32 基线由 tag 保留） |
| 提交形态 | 孤儿单提交（信息 `vllm-omni 0.30.0`，作者 pytorch-mars <dev@pytorch-mars.org>，92 文件） |
| wheel | `vllm_omni_mars-0.30.0+gabb79a.hpcc3.10.2.6.torch2.13.0-py3-none-any.whl` |
| 版本线 | 0.30 / 0.32 / 0.34 / 0.35 全建分支并真机验证（0.35 线：H3 矩阵 + Music3 + Ref2VA，2026-12-24） |

## 依赖关系

**核心约束（硬）**：**omni 栈必须配套时代一致的 host + vllm_mars（独立 venv）**——
0.32 omni 骑 0.35 host 失败（`VllmConfig.use_v2_model_runner` 不存在，vllm-core API 漂移，
非转换缺陷）；插件侧对 vllm_mars 0.35 的探测全部健康，破坏面只在 host API。
**运行依赖**：vllm_mars（时代匹配版：0.30 线配 vllm_mars 0.30）、hcoplib、vllm-omni 上游树。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-vllm` | vllm_mars 迁移管线（host 侧来源） |
| `mars-hpcc-hcoplib` | 算子底座 |
| `mars-hpcc-offline-build` | 离线真机部署 runbook |
| `mars-hpcc-github` | 发布规范（孤儿单提交/红线审计） |

## 移植经验（0.30 线实践）

1. **patch 保留约定**：12/12 patch 原样保留（逐符号 `git show v0.30.0:<path>` 核实存在且签名一致）。
2. **版本线差异**：joy_image 回移植在 0.30 线**必须保留**（0.32 才进上游 PR #4112）；
   thinker capture patch 0.30 必需（0.32 上游已修）；minimax_h3 的 h3_sync_patch 保留。
3. **元数据改动 6 处**：setup.py fixed_version_scheme、pyproject 版本号、common.txt
   transformers 区间（以该版本官方实测为准）、README/installation 版本号。
4. **deploy YAML rebase**：以对应版本上游为基线重叠加 mars 块（恢复上游项 + 保留 mars 块：
   GPU 布局/TP/devices 重映射/hpcc 段）；纯 mars 编排 YAML 保留。
5. **红线修复**：`VLLM_OMNI_METAX_*` → `VLLM_OMNI_MARS_*`（43 处/13 文件）；
   `grep -riE "<厂商标识>"` = 0（含二进制 .pyc 核查）。
6. **单测重写**：deploy resolution 测试从旧 factory 包装契约改为 `_DEPLOY_DIR` 模块属性替换契约
   （旧测试在源树上同样失败，非转换引入）；现 6 passed, 2 skipped（GPU 用例）。
7. **host 侧五处转换修复**（vllm_mars 0.30 真机构建，详见 mars-hpcc-vllm 0.30 线）：
   -maxmregcount→-maxrregcount、184 处 __builtin_mxc_*→__builtin_htc_*、
   libmcruntime→libhcruntime、VLLM_METAX_*→VLLM_MARS_*（49 处）、macamem→hcmem。

## 构建

host 侧（vllm_mars 0.30）：`build_vllm_030.sh`（仿 0.35 build_vllm.sh：cu-bridge 环境 +
`USE_PRECOMPILED_KERNEL=0` + `MAX_JOBS=32` + `SETUPTOOLS_SCM_PRETEND_VERSION=0.30.0+g<sha>`）。
插件侧：纯 Python，setup.py 打包即可（版本后缀内嵌分支 sha）。

## 测试与验证

- **探针**：0.30 全栈独立 venv 探针 **12/12 全绿（probe_rc=0）**、CLI rc=0
  （插件补丁全部挂载、VLLM_OMNI_MARS_* env 生效）。
- **一键契约 runner（2026-12-25 入库）**：`bash mars/tests/run_all.sh`（vllm+vllm_omni
  导入 + `vllm_omni.platform_plugins` entry-point 注册核验 + 插件目标模块 + hcoplib
  兼容 + CLI）；真机终验 ALL PASS；镜像至 v0.30.0-dev 线。bring-up 坑：0.30 线无
  `vllm_omni.models`/`vllm_omni.patches` 模块（模型/补丁面在插件包与 entry-point
  承载）——探针改 entry-point + 目标模块核验。
- **生成循环 e2e**：dummy e2e 通过（OMNI030_E2E_OK；脚手架 omni-e2e/）。
- **模型覆盖**（v0.32.0，82 模型族）：已覆盖 5（qwen3_omni/qwen3_tts/wan2_2/minimax_h3/joy_image）、
  部分 59、未覆盖 18；0.30 比 0.32 少 11 族。
- **平台分派注意**：platform.py 的 is_cuda() 返回 True → 按平台分派的模型会选中 nvidia CUDA
  融合层（有 native 兜底但未验证）——覆盖矩阵中逐模型定性。

## 推送卫生（真实教训）

首次推送曾被污染（本地 pytest/compileall 再生 `__pycache__` 混入 + 新测试 docstring 含厂商
token 被 pytest 断言重写 .pyc 捕获）→ 干净推送替换。**今后本地检查一律
`PYTHONDONTWRITEBYTECODE=1`，推送前核验文件数/pyc/红线（含二进制）**；
远端 fresh clone 独立复核（文件数/pyc 0/红线 0/新 token 就位）。

## SDK 兼容

换 SDK：host 侧 vllm_mars 需同 SDK 重编（五处转换修复族在新 SDK 上重新核查）；
探针 12/12 + 生成循环 e2e 作门禁；新版本线（0.34/0.35rc1）建分支后按 0.30 线 SOP 走。

## 0.35 线真机验证与坑（2026-12-24 反哺）

1. **MiniMax-H3 视频矩阵**：单卡/双卡 TP2/Ref2VA 共 22/22 + 4/4 真机通过（t2va / fl2va 首帧 /
   首+尾帧 / ref2va 图 / 图+音口型；5/10/15s；多分辨率）。双卡重负载（15s、960×960）加速
   1.48–1.55×，轻负载 0.90×（TP 通信开销）回退单卡层式 offload。
2. **MiniMax-Music3 音乐**：双卡（stage0→GPU0、stage1→GPU1）11/11 例通过（中/英歌词、8s/20s、
   wav/mp3、SSE 流式、并发、4 负向校验）。**坑**：默认单卡 `minimax_music3.yaml` 的 gmu 按
   140 GB 参考卡标定（stage-1 0.2 ≈12.8 GiB < ≈19.6 GiB 权重）→ 64 GiB 卡 stage-1 静默卡死
   超时；必须 `--deploy-config minimax_music3_2gpu.yaml`（0.85/0.6）或上调 stage-1 gmu。
   **流式契约**：`stream=true` 返回 SSE `speech.audio.delta` base64 分块（25 fps / 8s 窗口）+
   `speech.audio.done`，非裸字节流；`max_new_tokens` = 帧预算（25 帧/秒）。
3. **Qwen3-TTS 缺口**：compile 模式 MRv2 MTP graph capture 失败、eager 模式缺 Talker-MTP frame
   （请求 500）→ 0.35.0rc1 Mars 栈不可部署，待 Mars 侧补 eager frame 或上游修复。
4. **模型库盘点口径（用户约定）**：框架注册表不支持的模型（LLM/GGUF/布局不匹配）**不做真机
   实测**，仅按四态记录原因；覆盖清单用四态（支持/不支持/初判不支持/转支持），
   覆盖率 =（支持+转支持）/（支持+转支持+不支持），「初判不支持」不计分母。
5. **规范文件落点**：逐项四态清单 `mars/docs/SERVICE-API-ITEMS.md`、移植史/已知问题/差异/上游
   追踪 `mars/docs/`、基准原始数据 `mars/benchmarks/raw/`、性能台账 `mars/PERF.md`、Demo
   案例 `mars/samples/<案例>/`、详细步骤 `mars/QUICK_START.md`、环境快照 `mars/ENV.md`；
   根 README 中英双版（main：README.md 英文默认 + README_CN.md），版本分支单版英文。

## 待验证 / 已知缺口

- [ ] Qwen3-TTS eager Talker-MTP frame：Mars 侧补丁或上游修复后复测 0.35.0rc1（现象：eager 请求 500「Eager Talker-MTP frame missing」）
- [ ] MiniMax-Music3 单卡路径：上调 stage-1 gmu（>0.3）能否在 64 GiB 单卡起服务并生成（假设待实测）
- [ ] SD1.5 diffusers 适配器权重加载布局问题（根目录当单文件检查点）：跟进上游修复后复测
- [ ] 跨项目复现后拟晋升为平台技能的候选经验：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
