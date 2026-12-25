---
name: mars-hpcc-flash-attention
description: 维护 flash-attention-mars 仓库（FlashAttention-2 → Mars HTHPCC 栈）：仓库与发布约定、依赖关系、移植经验、442 kernel 预生成构建、host dispatch 调优（前/反向 config selector、per-shape 表、grid layout 默认值）、4 个 fa-subs 子包独立 wheel、真卡验证与已知坑（含 split-KV 前向 kernel ATU trap）。触发词：flash-attention-mars、FlashAttention 维护、fa-subs、fused_dense_lib、xentropy、dropout_layer_norm、rotary_emb 子包、FlashAttention-2 Mars、MHA_FWD_CFG、MHA_BWD_CFG、MHA_DEBUG_FWD_GTYPE、FA2 调优。
---

# mars-hpcc-flash-attention —— flash-attention-mars 仓库维护

> 维护 `mzyuan-metax/flash-attention-mars`（FlashAttention-2 2.6.3，含 csrc/ 下 4 个 fa-subs 子包）。
> 详细移植/编译指南另见 mars-hpcc-agents 仓库 `hpcc-ai/flash-attention-mars/README.md`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-attention-mars（分支 main 基线 + 2.25.2 版本分支） |
| 发布 | Release v2.6.3，**5 附件**：主包 + 4 子包 wheel |
| 主包 wheel | `flash_attn-2.6.3+torch2.13-cp312-...whl`（839MB，含 flash_attn_2_cuda 扩展） |
| 子包 wheel | fused_dense_lib-2.6.3 / xentropy_cuda_lib-0.1 / dropout_layer_norm-0.1 / rotary_emb-0.1（均 `+mars<SDK>torch<ver>` 后缀） |
| 提交形态 | 孤儿单提交 `Port FlashAttention to Mars HTHPCC`（作者 flash-attention-mars <dev@flash-attention-mars.org>） |

## 依赖关系

**上游/运行依赖**：FlashAttention-2 v2.6.3 源码；Mars 版 torch（基线 2.13.0+mars，cp312，隔离 venv）。
**构建依赖**：HPCC SDK（`/opt/hpcc`：htcc、cu-bridge、hcblas/hcruntime/hctlass）、cmake、ninja、make、gcc。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-convert` | 边界感知命名替换 CLI（scan/apply/verify）；本包案例在其 `references/flash-attention-mars-case.md` |
| `mars-hpcc-vllm` | 权威规则表 `references/rules.json`（exact/prefix + DNR） |
| `mars-hpcc-offline-build` | 离线真卡机 venv 编译运行 runbook（本包真卡构建遵循此技能） |
| `mars-hpcc-github` | 发布规范（孤儿单提交/Release/禁串审计） |

## 移植经验

1. **定性**：两栈同源同构，迁移 = 边界感知命名迁移 + 按包构建脚本对齐，非重写。
   覆盖：前缀/符号/编译器宏/运行时头目录/GPU 架构名/CUTLASS 移植库名/flash C-API 类型名。
2. **架构名**：统一 htcc 合法的 `htcore1000/1500`（--offload-arch、架构宏、full_kernels 目录、CMake target 一致转换）。
3. **铁律**：源码含厂商子串必须重命名（案例：EMACallback 含 "MACa" → ExponentialMovingAverageCallback，
   含 yaml `_target_` 同步），全树复扫 0 命中。
4. **fused_dense_lib 专属适配**（其余 3 子包零源码修改）：
   - hcBLAS 版本编码（MAJOR*10+MINOR=10）与 cuBLAS 不可比 → `#if CUBLAS_VERSION>=11600` 改 `#if defined(CUBLAS_VERSION)`；
   - hcblasLt DGELU_BGRAD/DRELU_BGRAD epilogue 在 X201 数值错误（diff≈2.1）→ ATen 回退实现。

## 编译

**主包**（预生成 kernel 模式，重资源）：

```bash
# 编译器包装目录（关键）：cu-bridge/bin/gnu 缺 gnu_wrapper、bin/nvcc 不存在（真实命令 cucc）
# <fa-cudir>/bin/nvcc 与 bin/gnu → exec /opt/hpcc/tools/cu-bridge/bin/cucc "$@"；include/ → cu-bridge 头
export HPCC_PATH=/opt/hpcc CUCC_PATH=$HPCC_PATH/tools/cu-bridge
export HPCC_CLANG_PATH=$HPCC_PATH/htgpu_llvm/bin CUCC_CMAKE_ENTRY=2
export CUDA_PATH=<fa-cudir>
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3   # 关键：无 GPU 时架构探测 3s 超时防挂起
make kernel MHA_NUM_JOBS=<并行度>          # 442 个重型 CUTLASS kernel → build_kernel/*.a
python setup.py bdist_wheel
```

**坑**：① 442 kernel 单编译单元峰值数 GB——全量需 ≥32GB 机器，低内存 `MHA_NUM_JOBS=1` 或
子集冒烟 `make kernel HDIM=64 DTYPE=fp16 MHA_NUM_JOBS=2`；② setup.py 的 lib_dir 随 CUDA_HOME
层级解析——确保指向 /opt/hpcc/lib（如 ln -s）；③ mock nvcc 仅过 cmake 探测，真编走 cucc→htcc。

**4 子包**（纯源码，不依赖 make kernel；需整棵树就位——fused_dense 读 ../../flash_attn/__init__.py 取版本号）：

```bash
export CUDA_HOME=<fa-cudir> HPCC_PATH=/opt/hpcc MAX_JOBS=16
export PYTORCH_NVCC=$CUDA_HOME/bin/nvcc CORE_MODULE_HPCC_VERSION=<SDK版本>
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64
cd csrc/<子包> && python setup.py bdist_wheel -d <输出目录>
```

PATH 无 ninja 时回退串行 distutils（layer_norm 57 单元 ~40min vs ninja ~6min）。

## 测试与验证

- **一键 runner（2026-12-25 入库）**：`bash mars/tests/run_all.sh`（GPU1 + flock +
  子包 PYTHONPATH 自动探测 + 仓库结构自检 + 测毕 ht-smi 复核）；真机终验 ALL PASS
  （subs 50 checks 0 failed + grads 12/12 + gtype4 + bwd_cfg1）。
- **主包**：真卡前向（non-causal/causal）、反向梯度、bf16/fp16 vs 参考 `softmax(QKᵀ/√d)V`（fp16 max|diff|≈5e-4）。
- **4 子包**：`tools/test_fa_subs.py`（缺省全部），50/50 通过（fp16/bf16/fp32 vs torch 参考）。
- 判例：rotary fp16 ≈1.6e-3；xentropy fp32 loss ≈1.9e-6；layer_norm hidden=1024 fp16 fwd ≈1.9e-3；fused_dense wgrad ≈2.6e-4。

## 性能调优（host dispatch config + grid layout，2026-12-24 真卡实测）

FA2 移植的 host dispatch 原先「每 (arch, head_dim) 固定一个 kernel config」并非最优。在 host 层加
config selector 与 grid layout 默认档属于**纯 host 改动**（重编 `hcFlashAttnHostStatic` + 重打扩展约 2 分钟，
**无需重编 442 个 GPU kernel**），是投入产出比最高的调优路径。

| 调优项 | 环境变量开关（env 优先于默认） | 默认策略（main 线） | 真卡收益（fp16，上游口径 24 形状点） | 回退 |
|---|---|---|---|---|
| 前向 config | `MHA_FWD_CFG` | cfg1 = m128n64 4w（hdim64/128）；per-shape 表对 d=64 非 causal S≥8192 选 cfg2（m128n128） | d=128 峰值 102.3→**140.3**（+38%）、causal 102.5→**140.9**；d=64 93.9→**110.8**（+18%）；cfg1 在 24 点中 22 个最优 | `MHA_FWD_CFG=0`（m64n64） |
| grid 布局（grid 维度顺序） | `MHA_DEBUG_FWD_GTYPE`（block_type 0..5） | hdim 64/128 默认 `block_type=4`（原 5） | 平均 **111.2 vs 101.9 TFLOPS（+9.3%）**；causal 收益最大（d=128 c1 S1024 79.3→101.9、S2048 103.3→120.3） | `MHA_DEBUG_FWD_GTYPE=5` |
| 反向 config | `MHA_BWD_CFG` | cfg1：d=128 m32n128 8w、d=64 m16n128 4w（原 d128 m32n64 / d64 m64n64） | fwdbwd d=128 S4096/S8192/S16384 **+36% / +23% / +36%**，d=64 S4096 **+12%** | `MHA_BWD_CFG=0` |

- **正确性**：扫描点 fp32 对拍 maxdiff ≤1.3e-3；bwd cfg1 与 cfg0 梯度逐位 maxdiff ≤1.2e-4（fp16 精度级）；
  g4 布局 24/24 对拍 PASS；`verify_grads.py` **12/12 PASS**（本仓 `mars/tests/verify_grads.py` 已入仓）。
- **对齐结论（同机同次实测）**：调优后 FA2 d=128 **已对齐厂商 HCFLASH 库**（同进程受控均值比 1.001×，
  峰值 140.9 vs 143.8），d=64 领先 HCFLASH 12.5%；相对 Torch 原生 SDPA 均值 **1.05×**（另一受控轮次 1.14×）；
  相对厂商预编译 FA3 二进制（131.5 峰值 / 均值 78.7）大幅领先。
- **调优方法论教训（重要）**：
  - grid 布局单点粗测易误判（早期只测少数点曾误判 gtype=5 最优），须用**全 24 形状网格 + 重复取中位**；
  - hdim64 的 splitkv 只预生成实例化了 m64n64 与 m16n16，给 selector 加未实例化的 config 会导致
    **链接时 undefined symbol**（症状是 import 扩展报 undefined symbol，而非编译错）——
    selector 分支必须严格匹配 `tools/generator/` 已生成的 `.cpp`；
  - 已编译 config 清单以 `tools/generator/full_kernels/<arch>/<kind>/` 与 `run_flash_template/<arch>/<kind>/`
    两侧**交集**为准（kernel `.cpp` 生成但 host run 模板未生成同样会 undefined symbol）。
- **复现资产位置**：`mars/benchmarks/`（扫描脚本与 `data/` 原始 jsonl）、`mars/reports/FA2_FWD_DISPATCH_TUNING.md`、
  `mars/PERF.md`（优化台账）。

## 已知坑补充：split-KV 前向与升级结论

- **FA2 `flash_fwd_splitkv_kernel` 在 htcore1000 上不可用**：以**所有** config（含默认 m64n64 与 m16n16）运行均触发
  `Xnack Error/ATU Fault (0x8)` → illegal memory access。曾尝试加 `MHA_FWD_SPLIT_CFG` selector，已回退。
  这是平台 kernel 层缺陷（同硬件上 SDK HCFLASH 库的 kvcache split-KV 路径无 trap，见 `mars-hpcc-flash-attn-3`）。
  **不要在 FA2 上开放 dense/varlen split-KV 调优**；需要 split-KV 走 HCFLASH kvcache 路径。
- **升级上游版本无性能收益**：上游 2.7.4.post1 / 2.8.3 的公开 Python API 与 2.6.3 一致，Mars 实际执行的 htcore kernel
  逐字节相同，d=64 causal s=16384 实测 −17% → 维持 2.6.3 基线 + 本仓的反向修复与调优。

## 仓库规范化目录（2026-12-24 重整）

本仓已按 `mars-hpcc-github` §6A 重整 `mars/`（`README.md`/`QUICK_START.md`/`ENV.md`/`PERF.md`/`benchmarks/`/`docs/`/`ops/`/`samples/`），
根 README 为英文十节（`README_MX.md` 为源树 README 原样保留），全量测试脚本在 `mars/tests/`。

## 更新说明

- 2.6.3 主线 + 2.25.2 版本分支；Release 重建为 5 附件（铁律修复以孤儿提交重写方式清理历史）。
- 已知限制：hcblasLt DGELU/DRELU_BGRAD 不可用（ATen 绕过，失去单 kernel 融合收益）；
  dropout_layer_norm 仅预编译 14 个 hidden 宽度（256…8192），其它宽度需新增 kernel 文件并登记 setup.py。

## SDK 兼容

版本后缀随 SDK（`CORE_MODULE_HPCC_VERSION`）；换 SDK 复核：cu-bridge conf.json flag 翻译表、
hcblas/hctlass 在位、重跑 test_fa_subs.py 作门禁。

## 待验证 / 已知缺口

- [ ] **htcore1500（X203）同套 dispatch config 调优收益未验证**：当前 config selector 与 table 只对 `Arch::htcore1000` 生效；验证条件：在 X203 真卡上用 `MHA_FWD_CFG=0..3` / `MHA_BWD_CFG=0..1` 扫全网格，确认 m128n64 / m32n128 是否同为最优。
- [ ] **反向更多 tile 档的潜力**：htcore1000 的 bwd hdim64/128 各只预生成了 2 个 config（64x64、16x128 与 32x64、32x128）；验证条件：在生成器配置里增配 m32n32/m64n32 等小 tile 实例化并编译对应 kernel TU，再测 causal 中短序列。
- [ ] **htcore1000 split-KV 前向 ATU trap 根因定位**：`flash_fwd_splitkv_kernel` 全 config trap（HCFLASH 同源码栈的 kvcache splitkv 不 trap）。假设：HCFLASH splitkv 走 `Split` kernel 新模板而开源 FA2 走旧 launch 参数（如 `num_splits` 网格维与 accum 指针初始化差异）；验证条件：对比 `run_mha_fwd` 与 `flash_fwd_splitkv` 的 launch params（block_type、num_splits、softmax_lse_accum 地址）。
- [x] ~~<本技能待真机验证的适配/性能结论>~~（已回填 2026-12-24 dispatch/grid 调优真卡结论）
