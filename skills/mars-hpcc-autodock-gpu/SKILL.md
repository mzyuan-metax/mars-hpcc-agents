---
name: mars-hpcc-autodock-gpu
description: 维护 autodock-gpu-mars 仓库（AutoDock-GPU CUDA 分子对接流水线 v1.6 → Mars HTHPCC）：设备端仅 5 文件 ~15 行（mov.b64→memcpy/ulong→uint64_t/死 curand 依赖移除/MAPPED_COPY 关）、host 端零源码改动（89 处 cuda* 经 cu-bridge 映射）、warp 逻辑不变（32-lane 分组归约真卡探针实证）、上游参考 .dlg 结果级 oracle（1stp 全局最小 0.02 kcal/mol 内）、REPRO 构建逐位确定矩阵。触发词：autodock-gpu-mars 维护、AutoDock Mars、分子对接 Mars、docking GPU Mars、autodock 128wi。
---

# mars-hpcc-autodock-gpu —— autodock-gpu-mars 仓库维护

> 维护 `mzyuan-metax/autodock-gpu-mars`（tag v-main-hpcc3.10.2.6）——AutoDock-GPU
> （独立 CUDA 分子对接流水线）→ Mars HTHPCC。上游 develop @ `e28e631`（= v1.6-21，
> BASE_VERSION=v1.6）。**设备端改动仅 5 文件 ~15 行；host 端零源码改动**（89 处 cuda*
> 运行时调用点经 cu-bridge 兼容头映射 wcuda* 包装）；**warp 逻辑不变**——32-lane 分组
> 归约语义经真卡探针验证（策略 A）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/autodock-gpu-mars |
| 上游基线 | autodock-gpu develop @ e28e631（v1.6-21；上游 tag 分支不自动移植，仅显式要求时建） |
| Mars 版本标识 | `autodock-gpu1.6-hpcc3.10.2.6`（仓内唯一载体） |
| 分支 | main（上游 develop @ e28e631 基线 + Mars 适配，tag v-main-hpcc3.10.2.6）+ **1.6**（上游 tag v1.6 @ e63e6f6 基线 + 同款适配，tag v1.6-hpcc3.10.2.6；版本分支制备 2026-12-24） |
| 交付形态 | 可执行（bin/autodock_gpu_128wi + bin/adgpu_analysis；NUMWI 档位） |
| 工作树 | dsh-space `autodock-gpu-mars-work/AutoDock-GPU/` |

## 依赖关系

**构建依赖**：Mars GPU 驱动 + HTHPCC SDK 3.10.2.6 + cu-bridge（CUDA_HOME=fa-cudir：
bin/nvcc→cucc 包装、include/ 桥头、lib64/libcudart.so→libhcruntime.so、libcuda.so→
libruntime_cu.so）+ GCC≥9 + GNU make。单 TU 设备编译（kernels.cu include 9 个 .cu）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | cu-bridge 构建 + 真卡纪律 |
| `mars-hpcc-gpu-specs` / `mars-hpcc-dev-cpp` / `mars-hpcc-dev-runtime` | 平台底座（warp64 探针结论已反哺 gpu-specs） |
| `mars-hpcc-github` | 仓库/发布规范 |

## 移植经验（核心资产）

1. **设备端 5 文件 ~15 行**：内联 PTX `mov.b64` ×2 → memcpy；legacy `ulong` ×4 →
   uint64_t；死 curand 依赖移除（-lcurand + include）；`MAPPED_COPY` 禁用（common/
   defines.h——上游非 mapped 路径 plain cudaMalloc+cudaMemcpy copy-back 完整实现且使用，
   零语义风险：整数计数器 + 确定性流）；Makefile 链接闭包 `-lhccompiler` + `-no-pie` +
   HTHPCC include 路径。
2. **链接三坑（Makefile.Cuda 已固化）**：① `__hcRegisterVar`/`DSO missing` → 补
   -lhccompiler（cu-bridge 设备注册运行时所在；kernels.o 引用 __hcRegisterFatBinary/
   __hcRegisterVar/__hcPushCallConfiguration + wcuda* 包装）；② `relocation R_X86_64_32
   against '.bss'` PIE 错 → -no-pie（kernels.o 非 PIC）；③ host 编译 hc_runtime_types.h
   找不到 → IFLAGS 补 `-I$HPCC_PATH/include/hcr -I$HPCC_PATH/include`（桥头引入
   hc_runtime_types.h/hc_runtime.h，不在 g++ 默认路径）。
3. **TARGETS= 弃 NVIDIA -gencode 扇出**：经 cu-bridge 设备代码面向原生 Mars 架构单次
   编译；cu-bridge 亦接受 -use_fast_math/--ptxas-options=-v/-std=c++11/-gencode（忽略）。
4. **进度表哨兵值非缺陷（上游设计，勿"修"）**：calcenergy.cu 对盒外配体原子加 +16777216.0f
   （2^24）墙惩罚 + 初始种群全盒均匀随机 → 小盒大配体系统（3ce3：40×54×40 盒 37 原子）
   初始几乎全带惩罚；AutoStop 表跳过 ≥2^24 → 早期代显示哨兵（16777216 kcal/mol、
   "0 samples"）直至 GA 把种群拉入盒内（尖锐相变后真实统计）。上游未修改代码在任何
   平台同行为。
5. **结果对比须计 LS 率差**：默认 lsearch_rate=100（每代全实体局部搜索）；上游参考
   .dlg 为不同配置（6% LS 率）生成——3ce3 Mars 均值深 ~0.55 kcal/mol 归因于此。
6. **评估预算启发式封顶**：`--nev N` 只降预算；匹配显式预算须 `--heuristics 0 --nev <N>`。
7. **REPRO 构建 = 确定性工具非生产配置**（~38× 慢，单线程梯度内串行化）：REPRO+--seed
   → 逐位一致科学输出（100/100 每 run 能量相同；仅命令行 echo 与墙时文本差异）；plain
   构建 ±0.01 kcal/mol run-to-run 抖动（浮点 atomics）；REPRO fast-math vs no-fast-math
   → 单 run 差至 ~0.43（GA/LS 轨迹混沌放大 LSB）但分布均值差 <0.03 → **无系统性
   fast-math 偏差**（-use_fast_math 保持上游默认）。
8. **warp64 探针 8 测试（真卡）**：32-lane mask = 独立 32-lane 组（段相对 shuffle 寻址）；
   half-warp/partial-warp 参与安全；策略 A 5 步蝶形归约双组正确；64-lane 全 mask + 6 步
   变体（策略 B）验证为 fallback。NUMWI=32（32 线程块）在 64-lane wave 上经探针安全，
   推荐 64/128/256。
9. **GPU 纪律**：严禁与外部负载共卡（queue-block 创建可无限 Retrying 循环）——ht-smi
   先查 + ~60s 轮询；gpu-run.sh -g N 是每任务卡数 token 非卡索引（物理卡由应用
   --devnum 选，从 1 起）。
10. **1ac8 捆绑配体资产缺陷**：首行 ATOM 78 字符（解析器需 ≥80）→ 补一尾随空格
    （纯空白修复，PORT-DIFF §3.2 / KNOWN-ISSUES A.8）。

## 编译

```bash
./mars/scripts/build_mars.sh 128    # NUMWI ∈ {32,64,128,256}，默认 128
# 产物：bin/autodock_gpu_128wi + bin/adgpu_analysis
```

## 测试与验证

- **Oracle（结果级，vs 上游 4 参考 .dlg，nrun=100；RANKING 表与 Estimated Free Energy
  双解析器交叉一致）**：3ce3 Mars 均值 -11.25±0.34 vs 参考 GPU -10.67±0.50（分布一致，
  LS 率差归因；同结合模式族）；**1stp 预算匹配（--heuristics 0 --nev 2500000）：全局
  最小 0.02 kcal/mol 内、均值 0.08 内**（套件最强结果级一致）；5 系统全扫（1ac8 刚性
  配体单簇/3tmn 6 簇/7cpa 19 簇——物理范围有效，无墙惩罚垃圾）；
- **确定性/数值口径矩阵**（3ce3 --seed 42；plain/REPRO/REPRO+no-fast-math）：REPRO×2
  100/100 逐位一致；plain ±0.01 抖动；fast-math 无系统偏差（见经验 7）；
- 冒烟（3ce3 nrun=1/ngen=100/psize=50）：物理有效、seed 依赖（-8.82/-11.17/-11.47）；
- 设备枚举/运行时：Cuda device 枚举、内存查询、kernel launch、cudaMemcpyToSymbol/
  FromSymbol（__constant__ GpuData）全通；CLI 覆盖清单 mars/reports/cli-coverage.md；
- 对比工具 mars/tests/compare_dlg.py + 套件 run_oracle.sh + 数值口径 run_numcal.sh。

## 已知限制 / 边界

- OpenCL 路径、TENSOR=ON wmma 路径、OpenMM 插件变体、SYCL 变体、Windows 工程：未移植
  ——「初判不支持→暂缓」四态登记（mars/docs/KNOWN-ISSUES.md + cli-coverage）；
- MAPPED_COPY 禁用（managed 内存路径未行使；plain malloc+memcpy 为交付配置）；
- 常规构建浮点 atomics 非逐位可复现——确定性研究用 REPRO 编译选项和/或 --seed
  （整数梯度默认路径固定 seed 下确定）；
- 上游参考 .dlg 配置差（LS 率 6% vs 默认 100）——结果级对比须计此差（见经验 5/6）。

## 更新说明

- 2026-12-24：**v1.6 版本分支制备完成**（分支 1.6 + tag v1.6-hpcc3.10.2.6，本地制备待推送）。
  基线核对法：`git diff v1.6 e28e631` 仅 10 文件（全 host/OpenCL/python）——适配面 6 文件
  （cuda/ 3 + performdocking.h + defines.h + Makefile.Cuda）与测试资产两基线**逐字节一致**
  → main 适配 1:1 重放，host 仍零改动。真卡验证：构建 BUILDEXIT=0；5 系统 oracle 全 rc=0；
  1stp 预算匹配全局最小差 0.01 kcal/mol（GPU 参考）；REPRO 3ce3 --seed 42 ×2 → 100/100
  逐位一致；stderr 零 HCR。**性能测量新纪律**（已反哺 mars-hpcc-offline-build）：固定预算
  基准未钉 --devnum 时墙时可被争用夸大 ~53×（180.5s vs 空闲钉卡 3.37s，复现 2 次）——
  钉空闲卡 + 复跑 + 吞吐交叉核对后才可发布性能数据。
- 2026-12-24：v-main-hpcc3.10.2.6 发布（可执行形态）；维护技能建立。warp64 32-lane
  掩码裁决与 32-lane 模式 2/2 晋升已反哺 mars-hpcc-gpu-specs（RSI 通道）。

## SDK 兼容

以 hpcc SDK 3.10.2.6 校准（cu-bridge 链接闭包 -lhccompiler/-no-pie 口径）；kernels.o
非 PIC 与 -no-pie 绑定 htcc 代码生成特性——工具链升级须复验链接闭包与 warp64 探针。
