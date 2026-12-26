---
name: mars-hpcc-flash-prefill
description: 维护 flash-prefill-mars 仓库（FlashPrefill 1.0 → Mars HTHPCC 栈，纯 Python+hcTriton）：6 项源码适配、免 cu-bridge 的 py3-none-any 构建、隔离 venv 安装、dense 参考对拍验证与 hcTriton 后端缺口规避；功能测试闭环（算子 11/11 + API 9/14）。触发词：flash-prefill-mars、FlashPrefill 维护、flash_prefill Mars、块稀疏 prefill 算子。
---

# mars-hpcc-flash-prefill —— flash-prefill-mars 仓库维护

> 维护 `mzyuan-metax/flash-prefill-mars`（qhfan/FlashPrefill main@baa6120 → Mars HTHPCC）。
> 纯 Python + Triton 包（4 类 Triton kernel：块均值/块打分/阈值选块/块稀疏 flash 前向），
> 无 csrc/native extension——**不需要 cu-bridge 编译链**，wheel 为 py3-none-any。
> 详细指南见 mars-hpcc-agents 仓库 `hpcc-ai/flash-prefill-mars/README.md`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-prefill-mars（孤儿单提交基线 + tag v1.0.0 + release；后续增量 Conventional Commits：chore/style/test/docs） |
| wheel | `flash_prefill-1.0.0+mars<SDK版本>-py3-none-any.whl`（约 11.8KB） |
| 基线提交 | 孤儿单提交 `Port FlashPrefill to Mars HTHPCC`（作者 flash-prefill-mars <dev@flash-prefill-mars.org>）；远端曾被规范化重写（force update），增量提交前须 `git fetch` 比对并对齐 |
| 镜像 | Gitee `gitee.com/mzyuan-metax/flash-prefill-mars`（sync-gitee.sh；tag 已存在时推送被拒属正常——先核对两侧 tag SHA 一致即可） |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（hcPyTorch）+ hcTriton（基线 3.6.0+mars）；Python 3.12。
**构建依赖**：setuptools（任何有 setuptools 的机器可构建，无需 GPU）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机 venv 安装运行 runbook（本包安装模式即其范式） |
| `mars-hpcc-dev-frameworks` | hcTriton 后端知识（tl.sum 缺口、autotune 行为背景） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（6 项适配）

1. **fla.utils 内联化**：上游依赖 flash-linear-attention（离线不可得）→ `flash_prefill/_compat.py`
   等价内联（autocast_custom_fwd = torch.amp.custom_fwd(device_type='cuda')；contiguous 透传）。
2. **包更名 ops → flash_prefill**：避免顶层命名空间冲突；patches/ruler 导入同步。
3. **移除 torch.compile 装饰器**（deal_output_score/normalize_scores）：mars torch inductor 不完整
   （`ImportError: cannot import name 'hpcc' from torch._inductor.config`）→ 回退 eager，语义一致。
4. **bf16 tile tl.sum 缺口绕行**：hcTriton 对 bf16 tile 的 tl.sum lowering 失败（fp16 正常）
   → compute_mean_vector(_varlen) 改 fp32 累加，store 隐式回转。
5. **autotune 配置裁剪**：Q_TILE=K_TILE=128 且 num_stages>=4 的配置带（每 kernel 4 配置、
   两 kernel 共 8）在 Mars GPU private memory 溢出（5–6KB/thread > 4KB）→ 剔除该 band
   （sweep 72 配置证实其余全好）。
6. **死导入清理**：删 `from numpy import dtype`。

## 编译

```bash
cd <tree-root> && python3 setup.py bdist_wheel -d dist
```

**离线真卡机安装**（不污染共享 venv）：

```bash
~/fa-venv/bin/python -m venv --system-site-packages ~/venv-prefill
~/venv-prefill/bin/pip install --no-index --no-deps <wheel>
export HPCC_PATH=/opt/hpcc PATH=/opt/hpcc/bin:$PATH
export LD_LIBRARY_PATH=/opt/hpcc/ompi/lib:/opt/hpcc/lib:/opt/hpcc/lib64
export PYTHONPATH=$HOME/fa-venv/lib/python3.12/site-packages   # 借共享 venv 的 torch/hcTriton
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
```

注意：`--system-site-packages` 只暴露基座解释器 site-packages，不含 fa-venv 的——必须 PYTHONPATH 显式带上。
**HPCC_PATH 门槛（关键坑）**：Mars 版 torch `USE_HPCC = bool(os.getenv("HPCC_PATH"))`——任何测试/运行
脚本必须在 `import torch` **之前** export HPCC_PATH（`mars/tests/*` 文件头已内置
`os.environ.setdefault("HPCC_PATH", "/opt/hpcc")`；`mars/tests/run_all.sh` 导出全套环境）。

## 测试与验证（功能测试闭环，2026-12-24）

**主套件 `mars/tests/`**（一键 `bash mars/tests/run_all.sh`，先 test_api 后 test_ops；
GPU 经 `flock -w 7200 ~/.gpu-test.lock` 排队，默认 CUDA_VISIBLE_DEVICES=1）：

- `test_api.py`（10/10 PASS）：包导出/入口签名与默认值/autograd forward-only/
  `deal_output_score`、`normalize_scores`（含 -inf 与全无效行）、`get_cu_tile_seqlens`
  对**独立循环参考**逐值对拍（主机端 helper  device 无关，可 CPU 快跑）/`_compat` 装饰器/
  `block_size==k_stride` 断言/native+varlen 入口 smoke（有限、写入调用方缓冲、无梯度图）。
- `test_ops.py`（12/12 PASS）：dense 参考对拍——阈值放宽到全选（alpha=0/window 全覆盖/sink=0/
  last_n≥tile 数）→ 块稀疏 kernel 必须还原 dense causal attention（fp32 数学参考）。
  判过：输出全有限，max|diff| fp16 ≤ 2e-2、bf16 ≤ 5e-2。矩阵：native S∈{256,512,1024}、
  D∈{64,128}、block∈{64,128}、MHA/GQA(Hq8/Hk2)、min_budget top-k 路径；varlen 2–3 条打包
  序列（384/256、512/256/128、256/256）+ 默认阈值 sanity 2 例。
- 真卡实测（12-24）：native fp16 9.77e-4 / bf16 7.81e-3、GQA(Hq8/Hk2,D128) fp16 1.95e-3、
  varlen fp16 9.77e-4~1.95e-3 / bf16 7.81e-3，全 PASS；与 12-18 首轮数据一致（数值确定性复现）。
- `tests/test_flash_prefill_mars.py` 为 12-18 首轮脚本（历史入口，新套件为其超集）。

**覆盖率结论**：算子 11/11（8 Triton kernel + 3 主机端 helper）覆盖率 100%、
函数 API 9/14 支持率 64%（不支持项逐条含原因：backward 上游未实现 / torch.compile 栈限制 /
patches·ruler·mllm 离线依赖缺失）。清单：`mars/reports/ops-coverage.md`、`mars/reports/api-coverage.md`。

**耗时口径**：hcTriton autotune 编译重——12 用例（约 10 组新 autotune sweep）真机约 15 分钟；
长任务 `nohup ... & disown` + 短 ssh 轮询日志（python stdout 重定向文件为块缓冲，中途无输出属正常，
以进程存活 + ht-smi GPU 利用率判断在跑）。

## 更新说明

- 2026-12-24：功能测试闭环——`mars/tests/` 套件（api 10 + ops 12 全 PASS）、覆盖率清单入
  `mars/reports/`、`mars/` 目录规范文件（PROMPT.md/requirements.txt/scripts/install_deps.sh/
  README.orig.md）、README 十节化 + 功能节覆盖率结论、AGENTS.md 测试覆盖明细；
  全树 GPU 型号规范化（X201 → Mars GPU，含源码注释与 setup.py 元数据）；
  构建产物移出 git 跟踪（.gitignore）；release v1.0.0 wheel 附件替换为按 HEAD 重建版。
- v1.0.0（12-18 发布）：孤儿单提交 + tag + release + wheel 一次完成；真卡全绿后发布。

## 已知坑（本仓实证）

1. **构建产物入库 + 元数据红线**：首个孤儿提交曾把 `__pycache__/build/dist/egg-info` 一并提交，
   其中元数据含 GPU 型号——审计（audit.sh 全树扫描，含文件系统未跟踪文件）不过。规避：
   `.gitignore` + `git rm -r --cached`，且**本地陈旧构建目录也要删**（audit.sh 扫文件系统，
   gitignore 不豁免）；wheel 重建后同步替换 release 附件（先 DELETE 旧 asset 再上传）。
2. **远端规范化重写后本地 tag 失联**：远端 force-update 重写孤儿提交后，本地 tag v1.0.0 仍指旧
   提交（远端已无此对象）。规避：`git fetch` 比对 → `git reset --hard origin/main` →
   `git tag -f v1.0.0 <新基线SHA>`（tag 停在发布提交，增量提交在其后）；Gitee tag 已同步则
   sync-gitee.sh 的 tag 推送被拒属正常，核对两侧 SHA 一致即可。
3. **HPCC_PATH 门槛**（见上）：测试脚本不 export 则 torch 以 CPU/非 hpcc 模式初始化，行为全错。
4. **主机端 helper 可 CPU 单测**：deal_output_score/normalize_scores/get_cu_tile_seqlens  device
   无关——对独立循环参考的对拍可在 CPU 快跑（无 autotune 编译），GPU 只留给入口 smoke 与算子对拍。

## 已知限制与 SDK 兼容

仅前向（上游固有 no_grad）；torch.compile 不可用（栈限制）；bf16 tl.sum 后端缺口仍在；
大 tile 高 stage autotune 配置被裁（后端修复后可恢复）；算子约束——自注意力 prefill
（key_len==query_len）、varlen 路径 block_size==k_stride、native 路径 block_size 建议 2 的幂。
fp32 直入路径未验证（上游定位 fp16/bf16；fp32 tl.dot 精度语义未取证）。
HCR `private memory` 告警 → 先疑 autotune 大 tile 配置（单配置 sweep 排查）。
换 SDK：版本后缀随 SDK；重跑 `mars/tests/run_all.sh` 复核 tl.sum 与 autotune 限制是否变化。

## 性能优化波次（2026-12-26 轮 #25 闭环）

- **mars/PERF.md 在位**：块稀疏 prefill 核基线（b1h8s4096d128 bf16）——**3.921 ms =
  17.5 TFLOPS eff ≈ FA4 级上限带**（与 flash-attn-4-mars 21.16 TFLOPS 同族）；vs
  SDPA 稠密参照 187.2 TFLOPS = **核类别差 10.7×** 入档防误读（flash_prefill 价值面
  = 块稀疏/budget 语义非裸速）；budget 扫描面待补。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
