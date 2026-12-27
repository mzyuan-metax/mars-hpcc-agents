---
name: mars-hpcc-flash-attention
description: 维护 flash-attention-mars 仓库（FlashAttention-2 → Mars HTHPCC 栈，默认基线 = 2.8.3 调优线 main，2.6.3 调优线保留在分支）：仓库与发布约定、依赖关系、移植经验、442 kernel 预生成构建、host dispatch 调优（前/反向 config selector、per-shape 表、grid layout 默认值）、2.8.3 版本移植法（上游 Python + _abi_shim + 继承 2.6.3 htcore kernel）、4 个 fa-subs 子包独立 wheel、真卡验证与已知坑（含 split-KV 前向 kernel ATU trap、反向 bug 移植侧定界）。触发词：flash-attention-mars、FlashAttention 维护、fa-subs、fused_dense_lib、xentropy、dropout_layer_norm、rotary_emb 子包、FlashAttention-2 Mars、MHA_FWD_CFG、MHA_BWD_CFG、MHA_DEBUG_FWD_GTYPE、FA2 调优、FA2 版本升级、2.8.3 移植、_abi_shim。
---

# mars-hpcc-flash-attention —— flash-attention-mars 仓库维护

> 维护 `mzyuan-metax/flash-attention-mars`（FlashAttention-2 → Mars HTHPCC；
> **默认基线 = 2.8.3 调优线（main，12-27 老板拍板升主；tag v2.8.3-optimized 锚定调优线头部）**，2.6.3 调优线保留在 2.6.3 分支，
> 含 csrc/ 下 4 个 fa-subs 子包）。
> 详细移植/编译指南另见 mars-hpcc-agents 仓库 `hpcc-ai/flash-attention-mars/README.md`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-attention-mars（分支：**main = 2.8.3 调优线（默认基线，12-27 升主）** + 2.6.3 / 2.8.3 / 2.25.2 版本分支；2.6.3 调优线保留在 2.6.3 分支，含 mars/tests/run_all.sh） |
| 发布 | Release v2.6.3（12-18，**5 附件**：主包 + 4 子包 wheel）；v2.6.3-optimized / v2.8.3-optimized（均 12-25 建、**源码形态 0 附件**——tag 承载调优/移植线；v2.8.3-optimized 锚点 12-27 修正（原误挂 2.6.3 树提交），**现锚定 2.8.3 调优线头部（main 头）**，Release 源码指向随之修正；SHA 随文档提交漂移，技能只记 tag 名+线头部；gh 远端复核 2026-12-27） |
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
5. **2.8.3 版本移植方法论（12-25，升级评估全文 `~/dsh-space/fa2-upgrade-work/REPORT.md`）**：
   命名迁移**产不出** 2.7/2.8 的 device kernel 树——Mars 2.6.3 基线不是「上游 + 改名」，
   是 MetaX 自有 htcore kernel 适配（64-lane 执行模型 / host launch-parameter 系统 /
   442 预生成 kernel），上游任何版本都没有；上游 SM80 CUTLASS kernel（mma.sync 等）
   在 Mars 不可运行（cu-bridge 仅 flag 级翻译，无 PTX 指令翻译）。版本 port =
   **上游 Python 原样 + `_abi_shim`（~70 行，把上游 5 函数调用面映射到 Mars host ABI——
   MetaX host C ABI 是上游超集）+ custom_op 默认关闭守卫 + 继承 2.6.3 基线 htcore
   kernel/host C**（三个版本 kernel 逐字节相同）。MetaX-only extras
   （flash_attn_with_kvcache_dequant、s_aux/attn_mask/return_max_logit、
   MHA_INPUT_COLLECTION 等）不在上游 Python 面。真 2.7/2.8 基线重移植 = MetaX
   kernel 工程（新模板上重做 htcore 适配），非命名迁移。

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

## 已知坑补充：split-KV 前向、反向 bug 定界与升级结论（12-25 修订）

- **FA2 `flash_fwd_splitkv_kernel` 在 htcore1000 上不可用**：以**所有** config（含默认 m64n64 与 m16n16）运行均触发
  `Xnack Error/ATU Fault (0x8)` → illegal memory access。曾尝试加 `MHA_FWD_SPLIT_CFG` selector，已回退。
  这是平台 kernel 层缺陷（同硬件上 SDK HCFLASH 库的 kvcache split-KV 路径无 trap，见 `mars-hpcc-flash-attn-3`）。
  **不要在 FA2 上开放 dense/varlen split-KV 调优**；需要 split-KV 走 HCFLASH kvcache 路径。
- **升级结论修订（12-25 实测，替换 12-22 旧口径「升级上游版本无性能收益」）**：**device kernel 层无收益**——
  上游 2.7.4.post1 / 2.8.3 公开 Python API 与 2.6.3 一致，Mars 执行的 htcore kernel 逐字节相同
  （d=64 causal s=16384 未调优 2.8.3 实测 −17% 属 host 层回退）；此前 2.8.3 落后（均值 77.5 vs
  98.0）全部来自**缺 host 调优 + `torch.library.custom_op` 包装开销**。把 2.6.3 主线 3 个 host
  调优文件（fwd/bwd config selector + grid gtype=4）移植进 port-2.8.3 + 启动守卫后：首调
  **570.6→2.10 ms（272×）**（custom_op 首调懒加载 torch._dynamo 致 570.6ms；守卫 =
  `FLASH_ATTN_ENABLE_CUSTOM_OPS` 默认关，torch.compile 时显式开）、峰值 **140.5 TFLOPS**；
  交错 A/B 复核（283→263→native 交错两轮 ×24 点）：2.8.3 调优 vs 厂商原生 **1.049×/1.058×**、
  vs 2.6.3 调优 **1.092×/1.146×** → **调优后 2.8.3 综合均值目前最优**（原生长序列单点峰值
  略高 145.9）。**默认基线 = 2.8.3 调优线**（12-27 老板拍板升为 main，
  __version__=2.8.3；tag v2.8.3-optimized 锚定调优线头部；此前「仓库默认基线仍 2.6.3、
  2.8.3 作对照保留」口径废止），2.6.3 调优线保留在 2.6.3 版本分支。
  数据：`mars/reports/FA2_283_TUNING.md` / `FA2_FAMILY_COMPARISON.md` / `FA2_METRICS_AND_STARTUP.md`。
- **反向 bug 定界（重要：非上游 bug）**：s=8192/d=128/non-causal 梯度错误——根因在 **Mars 移植
  自己的 dispatch 层**（MetaX `is_balance` grid 减半 vs causal-only kernel 配对），**不是上游
  bug，任何上游版本都修不了**；一行 host 门控修复（`flash_launch_parameter.cpp`），真卡 A/B
  **7/12→12/12 PASS**（含 varlen [8192]，因果/对照形状不变）；修复已同步进 2.8.3 线。
  证据：fa2-upgrade-work `REPORT.md` §4 + `mars/reports/CROSS_IMPL_ATTENTION_BENCH_MARS.md` §4。
- **版本谱系补充**：上游**不存在 v2.7.6**；2.7.x 线终点 = v2.7.4.post1（已评估，未发布）。

## 仓库规范化目录（2026-12-24 重整）

本仓已按 `mars-hpcc-github` §6A 重整 `mars/`（`README.md`/`QUICK_START.md`/`ENV.md`/`PERF.md`/`benchmarks/`/`docs/`/`ops/`/`samples/`），
根 README 为英文十节（`README_MX.md` 为源树 README 原样保留），全量测试脚本在 `mars/tests/`。

## 更新说明

- 2026-12-27（RSI 反哺，mars-ops 证据包）：2.8.3 移植线入册（方法论 + 调优对照 + 启动守卫）；
  升级结论修订（device kernel 层无收益 ≠ 综合无收益）；反向 bug 移植侧定界；仓库/发布约定表
  按 12-25 tag/Release 拓扑重写（gh 复核）；v2.7.6 不存在勘误。
  **同日更正（老板拍板 + mars-ops 远端变更，gh 复核）**：默认基线切 2.8.3 调优线并升为 main
  （__version__=2.8.3；tag v2.8.3-optimized 锚点 12-27 修正并锚定调优线头部，Release 指向随之
  修正——SHA 随文档提交漂移，不写死），2.6.3 调优线保留在 2.6.3 分支（前移含 run_all.sh）；
  遗留两件入待验证节（2.8.3 树 runner 暂缺 / README 两处不一致——后者已由 main 头文档提交解决）。
- 2.6.3 主线 + 2.25.2 版本分支；Release 重建为 5 附件（铁律修复以孤儿提交重写方式清理历史）。
- 已知限制：hcblasLt DGELU/DRELU_BGRAD 不可用（ATen 绕过，失去单 kernel 融合收益）；
  dropout_layer_norm 仅预编译 14 个 hidden 宽度（256…8192），其它宽度需新增 kernel 文件并登记 setup.py。

## SDK 兼容

版本后缀随 SDK（`CORE_MODULE_HPCC_VERSION`）；换 SDK 复核：cu-bridge conf.json flag 翻译表、
hcblas/hctlass 在位、重跑 test_fa_subs.py 作门禁。

## 待验证 / 已知缺口

- [ ] **run_all.sh 一键 runner 在 2.8.3 树（新 main）暂缺**：runner 现仅 2.6.3 线在案
  （2.6.3 分支），新 main（2.8.3 树）待移植适配（老板未拍板，mars-ops 12-27 记录）；
  验证条件：2.8.3 树 `bash mars/tests/run_all.sh` ALL PASS。
- [x] **2.8.3 树 README 两处不一致——已解决**（12-27 main 头文档提交：版本表 tag 名修正为
  v2.8.3-optimized + "is not the default branch baseline" 残留句删除；技能侧仅记录，无需再动）。
- [ ] **htcore1500（X203）同套 dispatch config 调优收益未验证**：当前 config selector 与 table 只对 `Arch::htcore1000` 生效；验证条件：在 X203 真卡上用 `MHA_FWD_CFG=0..3` / `MHA_BWD_CFG=0..1` 扫全网格，确认 m128n64 / m32n128 是否同为最优。
- [ ] **反向更多 tile 档的潜力**：htcore1000 的 bwd hdim64/128 各只预生成了 2 个 config（64x64、16x128 与 32x64、32x128）；验证条件：在生成器配置里增配 m32n32/m64n32 等小 tile 实例化并编译对应 kernel TU，再测 causal 中短序列。
- [ ] **htcore1000 split-KV 前向 ATU trap 根因定位**：`flash_fwd_splitkv_kernel` 全 config trap（HCFLASH 同源码栈的 kvcache splitkv 不 trap）。假设：HCFLASH splitkv 走 `Split` kernel 新模板而开源 FA2 走旧 launch 参数（如 `num_splits` 网格维与 accum 指针初始化差异）；验证条件：对比 `run_mha_fwd` 与 `flash_fwd_splitkv` 的 launch params（block_type、num_splits、softmax_lse_accum 地址）。
- [x] ~~<本技能待真机验证的适配/性能结论>~~（已回填 2026-12-24 dispatch/grid 调优真卡结论）
