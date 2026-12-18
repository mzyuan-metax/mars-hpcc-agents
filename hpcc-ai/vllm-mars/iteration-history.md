# vLLM-mars 迭代历史与经验

> 仓库：`github.com/mzyuan-metax/vLLM-mars`（SSH: git@github.com:mzyuan-metax/vLLM-mars.git）
> 上游：`github.com/MetaX-MACA/vLLM-metax`（沐曦 MACA 侧适配层）
> 方法论技能：`mars-hpcc-vllm`（本仓库 skills/ 有存档）

## 分支一览（截至 2026-12-18）

| 分支 | 源（vLLM-metax） | 提交形态 | 文件数（实测） |
|---|---|---|---|
| `main` | metax `master` | 孤儿单提交 `vllm master` | 1572−24=1548 |
| `v0.30.0-dev` | metax v0.30.0-dev | 孤儿单提交 `vllm 0.30.0` | 1429−24=1405 |
| `v0.32.0-dev` | metax v0.32.0-dev | 孤儿单提交 `vllm 0.32.0` | 1610−24=1586 |
| `v0.33.0-dev` | metax v0.33.0-dev | 孤儿单提交 `vllm 0.33.0` | 1603−24=1579 |
| `v0.35.0-dev` | metax `master`（无对应 dev 分支） | 孤儿单提交 `vllm 0.35.0` | 最新（本地 fork 已建） |
| `0.10.2` | 历史遗留 | — | — |

**文件数校验公式**：`mars 分支文件数 = metax 源树文件数 − 24`（排除 `.github/`×20、
`docker/`×2、`.readthedocs.yaml`、`use_existing_metax.py`）。

## 迭代约定（规则）

1. **源选择**：优先 metax 对应 `v0.X.Y-dev` 分支；无则用 `master`（master 始终对齐最新 vLLM 版本，
   需用 metax 侧 `classify_delta.py` 对比官方 tag 验证对齐画像）。
2. **分支命名**：`v0.X.Y-dev`；`main` 对应 metax master。
3. **提交形态**：孤儿分支 + 单个提交，信息 `vllm 0.X.Y`，作者 `pytorch-mars <dev@pytorch-mars.org>`。
4. **转换**：`scripts/convert.py` + `references/rules.json`（边界感知 exact/camel/prefix + DNR 清单）。
5. **验证**：verify 无残留 → 文件数公式 → compileall → 与上一版分支 diff 全可解释 → 真机编译+e2e。

## 关键迭代记录

### 0.30.0（omni 配套线，12-18 收尾）

- 分支 v0.30.0-dev **重推完成 = 3af142a**（红线 Metax/maca 清零，替换旧 01d2695）；
- 真机构建 5 处转换修复：`-maxmregcount`→`-maxrregcount`、184 处 `__builtin_mxc_*`→`__builtin_htc_*`、
  `libmcruntime`→`libhcruntime`、`VLLM_METAX_*`→`VLLM_MARS_*`（49 处）、`macamem`→`hcmem`；
- 真机 0.30 全栈探针 12/12 全绿，生成循环 dummy e2e 通过（OMNI030_E2E_OK）；
- wheel：`vllm_mars-0.30.0+g3af142a`；配套 vLLM-omni-mars 0.30 线 = abb79a7（已推送）。

### 0.35.0（最新，2026-12）

- 源：metax master；产物 wheel：`vllm_mars-0.35.0+hpcc3.10.2.6.torch2.10.0-cp312-cp312-linux_x86_64.whl`
  （构建实录见技能 `references/compile-test-recipe.md`，含 vllm-metax 阻塞分析）。
- 规则改进项（相对早期分支）：htsml/HCCL/hcoplib/类名/版本后缀转换完善。
- **真机验证（12-16/17）**：e2e PASS（Qwen3.8-Flash-Next-dummy Qwen4Exp 3 层 TP=2）；
  Qwen4-35B-A3B 真实权重 106GB TP=2 + MTP 投机解码跑通、生成连贯（commit 17de166）；
  GitHub Release v0.35.0 + Docker 镜像（insi-tech 命名）。
- 运行时验证与 0.30/0.32/omni 线全貌见 [../frameworks-status.md](../frameworks-status.md) §3。

### 规则演进（rules.json 迭代要点）

- 新增：`MetaXLink→MarsLink`（SDK 头文件对实证）、`metax3→mars3` 版本后缀、
  `MXSML/Mxsml→HTSML/Htsml`（htsml-devel deb 实证，含 pyhtsml wheel）、
  `use_existing_touch→use_existing_torch`（顺带修正上游拼写）。
- DNR 扩充：`MX_SCALE`（Triton MX 浮点格式）、`dsml`（DeepSeek tokenizer 标记）。

## 已知坑（迁移管线）

1. **盲替换损坏 tokenizer 词表**：曾出现 `Obamacare→Obahpccre`；必须用边界感知替换。
2. **依赖版本以 hpcc 侧实际发布为准**（repos.mars-tech.com/r/hpcc-pypi/simple），
   机械转换的版本号需人工对齐。
3. **`-maxmregcount` 未在 htgpu_llvm SDK 找到**——保持原样，真机验证。
4. **MXC500/MXN300 设备名无规则**——保持原样，运行时适配。
5. **全大写 MC_*/MX_* 宏**（MCCL/MCTLASS/MCOPLIB 之外）prefix 规则不处理，需人工审查。
6. **无 hpcc 环境的机器只能做替换正确性验证**，编译与 e2e 必须真机。