---
name: mars-hpcc-gasal2
description: 维护 gasal2-mars 仓库（GASAL2 GPU 加速 DNA/RNA 序列比对库 → Mars HTHPCC，上游无 tag 以 main 基线承载）：thread-per-task 模型零 warp 敏感构造（工具链墙全不适用）、源码适配仅 3 文件、上游 4 缺陷受控实证不修（移植保真）、MAX_QUERY_LEN≤768 local memory 边界、score 对拍全模式 100/100。触发词：gasal2-mars 维护、GASAL2 Mars、DNA 序列比对 Mars、Gotoh 算法 Mars、Smith-Waterman GPU。
---

# mars-hpcc-gasal2 —— gasal2-mars 仓库维护

> 维护 `mzyuan-metax/gasal2-mars`（tag v-main-hpcc3.10.2.6）——GASAL2（GPU 加速
> DNA/RNA 序列比对库，nahmedraja/GASAL2）→ Mars HTHPCC。上游无 release tag；移植基线 =
> 上游 main 末端 commit `106d94ee`（2022-07-27）。**kernel 面零改动**：thread-per-task
> 模型、零 warp 敏感构造（无 shfl/shared/syncthreads/atomic/PTX/asm）——64-lane warp、
> 内联 PTX、asm 约束等工具链墙全部不适用。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/gasal2-mars |
| 上游基线 | nahmedraja/GASAL2 main @ 106d94ee（无 tag/无版本号） |
| Mars 版本标识 | `gasal2-main-hpcc3.10.2.6`（main 基线 + SDK 版本承载） |
| 分支 | main（基线） |
| 交付形态 | C 库（libgasal.so/.a + 头文件 + test_prog）；上游无 Python 绑定，本移植不新增 |
| 工作树 | dsh-space `gasal2-mars-work/gasal2-mars/` |

## 依赖关系

**构建依赖**：Mars HTHPCC SDK + cu-bridge 编译链（CUDA_HOME=fa-cudir 包装目录本尊——
**不要软链 cucc/nvcc 进中转目录**，cucc 依赖自身目录定位 conf.json，apex-mars 教训）+
host g++（经 cu-bridge 包装统一编译）。单 .cu 编译单元（裸 Makefile + nvcc，5000 行
模板展开 ~19s）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡编译运行方法论（causal-conv1d/mamba-ssm 同先例路径，本包更简） |
| `mars-hpcc-dev-cpp` / `mars-hpcc-dev-runtime` | htcc 设备端语言扩展 / cuda_runtime 映射参照 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（核心资产）

1. **源码适配仅 3 文件**：gasal.h 硬编码 CUDA 路径（上游 `#include
   "/usr/local/cuda-10.1/.../cuda_runtime.h"`）→ 改相对 include；res.cpp 清理路径
   cudaFree 无效指针（上游潜在缺陷：malloc 非 TB 路径字段未初始化，NVIDIA 靠新堆页
   清零掩盖）→ malloc→calloc；ctors.cpp use-after-free（cigar 释放移到 destroy_host
   之前）。
2. **.cu 单元上游 Makefile 标志原样**：`-Xptxas -Werror --gpu-architecture=compute_20
   --gpu-code=sm_20 --default-stream per-thread` 全部经 cu-bridge conf.json filter 过滤
   或接受（sm_* 架构选择被过滤 → 默认 htcore 目标）。
3. **host .cpp 加 `-Wno-unused-command-line-argument`**：cu-bridge 注入
   `--offload-arch=native` 对 host-only 编译为 unused argument，上游 -Werror 会升级为
   error（上游 -Werror 保留，其余警告零）。
4. **全部单元（含 host）经 nvcc 包装器编译**：cuda_runtime.h → hc_runtime 头链依赖
   工具链自身 include 注入；裸 g++ 需手工铺全 SDK include 链（实测缺 hc_runtime_types.h
   / misc/export_hpcc_api_begin.h）。-lcudart 经 cu-bridge 映射 -lhcruntime；libgasal.so
   另打 rpath=/opt/hpcc/lib64。
5. **short2/uint4/make_short2/make_uint4 向量类型 htcc 原生支持**（冒烟 + 全量比对验证；
   kernel 大量使用 short2 DP 状态与 uint4 traceback 方向寄存器）。
6. **MAX_QUERY_LEN 上限 768**：kernel 每线程局部数组 `short2 global[MAX_QUERY_LEN]`
   （thread-per-task DP）——256/512/768 正常，**≥1024 kernel launch 失败**（error 32
   "memory size or pointer value too large to fit in 32 bit"，与批大小无关）。编译期
   常量，改长需重编译。默认构建 256（上游样例 150bp query 需 ≥152）。
7. **上游 4 缺陷受控实证不修（移植保真原则）**：① WITH_START target_batch_start 错误
   （反向回溯 `gidx+(m-1)` 应为 `gidx-(m-1)`；相同 20-mer 自比对报 (0,14) 必为 (0,0)；
   纯整数逻辑硬件无关）→ 用 WITH_TB（-t）取 start；② 含 N 序列 CIGAR 截断（get_tb.h:101
   停机条件对 'M' 恒加 +match，DP 对 N 细胞计 0 → 回溯提前停止；失败对 23/23 含 N、
   无 N 77/77 精确）→ 无 N 数据 CIGAR 100%，含 N 用 score/end；③ GLOBAL CIGAR
   off-by-one（起点缺 -1 → 消费 qlen+1/tlen+1）→ GLOBAL 用 score；④ 反向互补 kernel
   reverse 部分损坏（nbr_N 把 4-bit nibble 与 N_CODE=78 比较恒假 → 死代码 → <<32/>>32
   UB；Mars GPU 实测 ≥3 词序列首词清零；complement 部分 100% 正确）→ host 侧反转/
   互补后喂入。

## 编译

```bash
MAX_QUERY_LEN=256 bash mars/scripts/build.sh
# 产物：lib/libgasal.a（5.6MB）/ lib/libgasal.so（3.3MB PIC+rpath）/ include/ / test_prog.out
# 可选：N_CODE=0x4E（默认）；N_PENALTY=<int>；SKIP_TP=1
```

## 测试与验证

- **score 对拍全模式 100/100 精确**（vs kernel 移植参考 ref_gasal.py；local 另 vs 独立
  textbook Gotoh 100/100）：local（WITHOUT/WITH_START/WITH_TB/second-best）、semi_global
  （16/16 head×tail 组合 + start + second-best）、global、banded（k=32/64）；
- end 位置 100/100（local/semi/banded）；second-best 100/100（状态机逐位复现）；CIGAR
  （local 无 N）100/100 score+span 精确重放；自定义打分参数 100/100；OpenMP -n 2 100/100；
- API smoke：公开面 34 项全工作（harness_api.cpp --smoke）；上游样例数据前 200 对
  200/200（score + textbook + end）；stderr 零 HCR；GPU 闭环 gpu-run.sh 排队；
- **性能实测**（20K 比对 150bp query，MAX_QUERY_LEN=256）：local 63.1ms（~317K 比对/s，
  ~7.7 G cells/s）；local+CIGAR 77.9ms；global 43.6ms；semi_global 54.4ms；512 持平
  （局部数组 2× 不构成瓶颈）；≥1024 launch 失败（诚实记录边界 768/1024 之间）。

## 性能优化波次（2026-12-26 轮 #32 闭环）

- **mars/PERF.md 在位**：test_prog 墙钟基线——global **16.545 s 墙 / 60.638 ms 内部
  align**、local **0.179 s**；墙钟主导项 = 初始化/GPU 上下文/批构建（非 align 核面）。
- **构建配方双树冲突定界入档**：build.sh（cu-bridge wrapper 全单元）须钉单代 bridge
  根（wrapper CUDA_PATH 默认 fa-cudir 旧代 × cucc 默认根 vllm-build 新代 = wcuda*
  redefinition）；fix = CUDA_PATH 钉 vllm-build/cuda-toolkit。

## 已知限制 / 边界

- MAX_QUERY_LEN ≤ 768（编译期常量）；WITH_START 的 target_batch_start 不可靠（用
  WITH_TB）；含 N 序列 CIGAR 可能截断；GLOBAL CIGAR 多消费 1 碱基（GLOBAL 用 score）；
- 反向互补 GPU kernel reverse 部分损坏（host 侧处理或仅用 complement）；
- KSW 需调用方提供 seed 分数（host_seed_scores；GASAL2 不含 seed 生成——上游 GASAL
  CPU 库职责）；
- semiglobal head=NONE 且 tail=NONE 时 score=MINUS_INF（上游退化语义，参考精确复现；
  其余 15/16 组合语义完整）；banded 为 tile-band 近似（上游 kernel 语义；无 start/
  CIGAR）；无 Python 绑定（ctypes/cffi 薄封装为增量工作，不在本移植范围）。

## 更新说明

- 2026-12-24：v-main-hpcc3.10.2.6 发布（C 库形态）；维护技能建立。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（cu-bridge 过滤 sm_* 架构标志 + -lcudart→-lhcruntime 映射）；
MAX_QUERY_LEN local memory 边界为 htcc 设备特性——工具链升级须复验 768/1024 边界。