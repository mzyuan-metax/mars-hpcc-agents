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
| 仓库 | mzyuan-metax/vllm-omni-mars（main=128ac50〔0.32 线〕、v0.30.0-dev=abb79a7） |
| 提交形态 | 孤儿单提交（信息 `vllm-omni 0.30.0`，作者 pytorch-mars <dev@pytorch-mars.org>，92 文件） |
| wheel | `vllm_omni_mars-0.30.0+gabb79a.hpcc3.10.2.6.torch2.13.0-py3-none-any.whl` |
| 新版本线 | 0.34.0 / 0.35.0rc1 进行中（分支未建，12-18 核实） |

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

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
