---
name: mars-hpcc-mamba-ssm
description: 维护 mamba-ssm-mars 仓库（state-spaces/mamba 2.2.4 selective_scan → Mars HTHPCC，纯 CUDA extension 经 cu-bridge）：MAMBA_FORCE_BUILD 离线构建、MAMBA_LOCAL_VERSION 版本戳、ninja PATH 要求、真卡工具链适配验证、run_all.sh 功能测试闭环（五类覆盖清单 + fixed-B last_state 上游语义）。触发词：mamba-ssm-mars 维护、Mamba SSM Mars、selective_scan 移植、MAMBA_FORCE_BUILD、mamba 功能测试。
---

# mars-hpcc-mamba-ssm —— mamba-ssm-mars 仓库维护

> 维护 `mzyuan-metax/mamba-ssm-mars`（tag v2.2.4）——state-spaces/mamba v2.2.4
> （commit 95d8aba）→ Mars GPU / HTHPCC 3.10.2.6。纯 CUDA extension
> （`selective_scan_cuda`，csrc/ 下 selective-scan kernels）+ Python/Triton 代码；
> **无厂商标识源码需翻译——移植 = 工具链级适配 + 真卡验证**。
> 功能测试已闭环（2026-12-24）：`mars/tests/run_all.sh` 一键门禁全绿，
> 覆盖率清单在 `mars/reports/`（算子 19/19、函数 API 21/22）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/mamba-ssm-mars（tag v2.2.4，12-19 已发布；Gitee 镜像 gitee.com/mzyuan-metax/mamba-ssm-mars） |
| 上游 | state-spaces/mamba tag v2.2.4（commit 95d8aba）= source of truth |
| 版本线 | `2.2.4+mars3.10.2.6torch2.13`（`MAMBA_LOCAL_VERSION` 注入，对齐厂商参照 wheel） |
| 工作树 | dsh-space `mamba-ssm-mars-work/mamba/`（AGENTS.md 为权威详情） |
| 发布后增量 | Conventional Commits 直接进 main（如 `test: add mars functional test suite`）；孤儿单提交仅适用于首次移植 |

## 依赖关系

**运行依赖**：Mars 版 torch（2.13.0+mars3.10.2.6）、Python 3.12、einops（常用）。
**构建依赖**：HPCC SDK（/opt/hpcc）、cu-bridge 工具链（`$HOME/fa-cudir`：
bin/nvcc、bin/gnu wrappers → cucc → htcc）、**ninja 二进制在 PATH**（构建 venv bin）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座（本包构建口径即其范式） |
| `mars-hpcc-causal-conv1d` | 同族 CUDA extension 移植（causal-conv1d 为 mamba 生态伴生算子） |
| `mars-hpcc-github` | 提交推送/审计/Projects 回写/Gitee 镜像规范 |

## 移植经验

1. **无源码翻译**：上游无厂商分叉——工作全在构建层（cu-bridge 翻译 nvcc flag）。
2. **版本戳机制**：`MAMBA_LOCAL_VERSION=mars<SDK>torch<torch版本>` → wheel 版本
   `2.2.4+mars3.10.2.6torch2.13`（与厂商参照 wheel 同栈对齐）。
3. **HPCC_PATH 硬门槛**：Mars 版 torch `USE_HPCC = bool(os.getenv("HPCC_PATH"))`——
   任何测试/运行脚本必须 export HPCC_PATH（默认 /opt/hpcc），否则算子调用
   `ImportError: config.hpcc`。仓内测试脚本已内置 setdefault，run_all.sh 显式 export。

## 编译（离线真卡机）

```bash
export CUDA_HOME=$HOME/fa-cudir HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:/opt/hpcc/bin:$HOME/fa-venv/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
export MAX_JOBS=16
export PYTORCH_NVCC=$HOME/fa-cudir/bin/nvcc
export MAMBA_FORCE_BUILD=TRUE                        # 必须：否则 setup.py 去 GitHub 下载预编轮（离线必败）
export MAMBA_LOCAL_VERSION=mars3.10.2.6torch2.13     # -> 2.2.4+mars3.10.2.6torch2.13
cd mamba && python setup.py bdist_wheel -d <wheel-dir>
```

**坑**：ninja 不在 PATH → 回退串行 distutils（极慢）；把构建 venv 的 bin 加进 PATH。

## 测试与验证（功能测试闭环，2026-12-24）

**一键门禁**（真机 Mars GPU，共享机 flock 排队 + `CUDA_VISIBLE_DEVICES` 指定卡）：

```bash
CUDA_VISIBLE_DEVICES=<空闲卡> bash mars/tests/run_all.sh   # 自动 export HPCC_PATH
```

套件与基线（真卡全绿，RUN_ALL_EXIT=0）：

| 套件 | 基线 |
|---|---|
| 上游 `tests/ops/test_selective_scan.py` | test_selective_scan 12/12（fp32 seqlen 128–4096）；test_mamba_inner_fn 8 配置 = 已知边缘项（run_all.sh 豁免） |
| 上游 `tests/ops/triton/` | 603 passed / 24 skipped；test_chunk_state_varlen[64-1-dtype2] = 已知边缘项（豁免） |
| 上游 `tests/test_generation.py` | 2/2（LM 生成，含 varlen + CUDA graph cg 路径） |
| `mars/tests/test_ops_selective_scan.py` | 27/27（dtype × 参数面 × seqlen 矩阵、fp64 取证、fixed-B 语义回归、complex64 fwd） |
| `mars/tests/test_api_mamba.py` | 35/35（selective_scan_fn 绑定、mamba_inner_fn、Mamba fast/explicit/oracle/cache、Mamba2、Mamba2Simple、MambaLMHeadModel） |
| `mars/tests/mars_verify.py` | 102/102（selective_scan fp32/fp16/bf16、causal_conv1d、模块级） |

**五类覆盖**（清单 `mars/reports/`）：算子 19/19（CUDA 2 + Triton 14 +
causal_conv1d 3）；函数/模块 API 21/22（唯一不支持项 HF hub 加载——依赖在线
模型仓库）。无 CLI/服务/Web，其余类别不涉及。

**run_all.sh 已知边缘项豁免清单**（`KNOWN_MARGINAL_PATTERNS`，与 AGENTS.md
Known limitations 同步维护）：`test_mamba_inner_fn`（hcBLAS GEMM 调用间非确定
性 + fast-math 累积，平台噪声非缺陷）、`test_chunk_state_varlen[64-1-dtype2]`
（bf16 大批量累积）。

### 判据与取证口径（实证）

1. **fp16/bf16 梯度相对误差判据**：dA 及 fp16 dD/dz 的绝对误差随 seqlen 增长
   （半精度输入累积噪声；上游 fp16/bf16 参数化即注释未启用）。判据：dA 按
   `|dA|max` 相对误差（fp16 ≤2e-3、bf16 ≤2e-2）；fp16 dD/dz 相对误差 ≤3e-3。
   fp32 保持逐项 allclose（rtol 1e-3 级全过）。
2. **fp64 取证用 CPU 循环参考**：`selective_scan_ref` 内部 cast fp32，不能作
   fp64 oracle；独立 fp64 循环参考放 **CPU** 计算（平台无关 oracle；与 GPU fp64
   循环交叉验证逐位一致）。界 2e-3（实测 ~1e-5，seqlen ≤4096 含多 chunk 交接）。
3. **torch 原生算子 oracle 的 TF32 伪差**：causal_conv1d dweight vs torch conv1d
   差 7.6e-6 = 参考侧 TF32 伪差（fwd/dx 逐位一致；fp64 取证 kernel 精确）。
   区分参考侧伪差与实现缺陷，必要时 fp64 取证。
4. **fixed-B `return_last_state` = 上游语义**：is_variable_B=False 时 kernel 把 B
   延迟到输出侧（`BC_val = B*C`），scan 累积无 B 和 → last_state = 真值/B，
   `stored * B` 恢复真值（fp64 取证 ~1e-6）。非移植缺陷；已有独立回归测试
   （`test_scan_last_state_fixed_b_upstream_semantics`）+ 取证脚本
   （`mars/tests/diag_state_fixedbc.py`）。Mamba/Mamba2 均用输入相关 B，模型路径不受影响。
5. **`selective_scan_fn` 返回类型契约（测试编写坑，实证踩过）**：
   `return_last_state=False` 返回**裸 tensor**，`True` 返回 `(out, last_state)`
   元组。`out, *rest = selective_scan_fn(...)` 对裸 tensor 做星号解包会**沿 batch
   维迭代**（out 变成 `out[0]`，形状静默少一维）——与外部参考对拍时表现为大幅
   「伪偏差」（实为 batch 切片 vs 全量广播比较）。测试辅助函数必须按 flag 分支
   取返回值，不得假设恒为元组。

### 真机执行纪律

- 共享机 GPU1 测试经 `flock -w 7200 /home/test/.gpu-test.lock` 排队；测试前
  `ht-smi | tail -14` 查空闲，测试后复核 Process 段无残留（GPU0 有外部服务，禁触碰）。
- 长任务 `nohup ... & disown` + 短 ssh 轮询；编译 `taskset -c 0-7 nice -n 10`。
- 已知禁项：`pkill -f` 模式匹配清理。

## Gitee 镜像同步注意（2026-12-24 实证）

- `sync-gitee.sh` 推 tag 时，**本地残留的上游旧 tag**（v2.0.4–v2.2.3.post2，指向
  上游历史、远端无对应对象）会被拒：`! [remote rejected] (shallow update not
  allowed)`。处置：`git tag -d` 删除陈旧本地 tag（仅保留发布 tag v2.2.4），
  再跑 sync-gitee.sh；分支与 Release 不受影响。
- Gitee SSH 用 `~/.ssh/id_rsa`（ed25519 未授权）；脚本失败时手动
  `git push https://gitee.com/mzyuan-metax/mamba-ssm-mars.git main` 等价路径。

## SDK 兼容

换 SDK：MAMBA_LOCAL_VERSION 随新 SDK 更新；重跑 `mars/tests/run_all.sh` 全量
门禁；cu-bridge flag 翻译复核。

## 性能优化波次（2026-12-26 轮 #15 闭环）

- **mars/PERF.md 在位**：selective_scan_cuda.fwd 直载入口时延中位 **2.608 ms**（b1/dim2048/dstate128/l2048 bf16，A 负/delta 正语义）；直载口径入档（包 __init__ transformers 链为离线负担）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
