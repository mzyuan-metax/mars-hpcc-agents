---
name: mars-hpcc-diffsynth
description: 维护 DiffSynth-Studio-mars 仓库（DiffSynth-Studio 扩散模型推理/训练框架 2.2.5 → Mars HTHPCC，零源码修改特例）：上游设备中立纯 PyTorch、移植=依赖栈对齐+离线环境+真卡验证；注意力后端自动探测（FA3 顶替 FA4 生态位、进程间非确定 ±1/255）、mars_dist_groups 插件解锁多卡 CFG 1.55x/SP 1.43x、inductor/flex 性能为负默认不启用、SD1.5/Wan2.1 管线冒烟实证。触发词：DiffSynth-Studio-mars 维护、DiffSynth Mars、扩散框架 Mars、Wan2.1 t2v Mars、SD1.5 Mars。
---

# mars-hpcc-diffsynth —— DiffSynth-Studio-mars 仓库维护

> 维护 `mzyuan-metax/DiffSynth-Studio-mars`（tag/Release v2.2.5）——DiffSynth-Studio
> （扩散模型推理/训练框架，上游 modelscope/DiffSynth-Studio commit 7731c85）→ Mars HTHPCC。
> **零源码修改特例**：上游设备中立（纯 PyTorch、无 CUDA 扩展、无厂商栈标识 token），
> 移植工作 = 依赖栈对齐 + 离线环境 + 真卡验证；本仓增值 = 文档 + `mars/` 统一目录
> （reports/tests/scripts/PROMPT/requirements/plugins）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/DiffSynth-Studio-mars |
| 上游基线 | modelscope/DiffSynth-Studio commit `7731c85`（版本 2.2.5；上游 git 无 v2.x tag，版本以 PyPI/commit 为准） |
| Mars 版本标识 | `diffsynth2.2.5-hpcc3.10.2.6` |
| 分支 | main（基线）；tag v2.2.5 |
| 工作树 | dsh-space `DiffSynth-Studio-mars/` |
| mars/ 目录 | README.orig 备份 / PROMPT.md / requirements.txt（单一事实源）/ reports（五类覆盖 + attention-backends + quant-attn-deep-eval）/ tests（一键复跑 run_all_tests.sh 13/13）/ scripts（env.sh + install_deps.sh）/ plugins（mars_dist_groups.py） |

## 依赖关系

**目标栈**：hcPyTorch 2.13（torch.cuda 原生兼容）、hcTriton 3.6、flash-attention-mars 2.6.3、
hccl。**依赖映射**（全现成 wheel，离线 --no-index 安装）：torchvision-mars 0.25.0 /
flash-attn-3-mars（v3.1.0 为 HCFLASH 原生内核代际，装后自动优先级高于 FA2）/
torchaudio-mars 2.4.1 / bitsandbytes-mars（INT8 GEMM 经 hcBLASLt 适配头）/
torchao 0.16+（int8 可用，int4 需 mslk 不可用）/ entropack 0.1.10（GPU 编解码不可用→eager 回退）。
**不接**：FA4（flash_attn.cute，CuTe DSL 依赖 NVIDIA 工具链；等价能力 FA3 覆盖）、
sageattention/spargeattention/flashinfer（深度评测严重负加速 0.05x/0.07x/JIT 失败→不接入，
结论入 mars/reports/quant-attn-deep-eval.md）、deepspeed（训练 extra 待移植，训练并行
备选 FSDP2 原生路线）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡环境底座 |
| `mars-hpcc-torch` | 框架级移植方法论（本仓为「应用层零修改」特例） |
| `mars-hpcc-flash-attention` / `mars-hpcc-triton` / `mars-hpcc-torchvision` / `mars-hpcc-torchaudio` | 依赖栈 |
| `mars-hpcc-github` | 仓库/发布规范 |

## 移植经验（核心资产）

1. **注意力后端自动探测链**：缺省优先级 `customized_fa_kernel → FA4 → FA3 → FA2 →
   xformers → torch`；仅装 flash-attention-mars 自动选 FA2；加装 flash-attn-3-mars 后
   自动切 FA3（顶替 FA4 生态位）；FA4 探测 flash_attn.cute 不存在自动跳过。
2. **FA3 进程间非确定**：同 seed 同输入跨进程生成均值漂移 ±1/255（扩散混沌放大 bf16
   舍入差，内核层非位确定）——需可复现输出用 `DIFFSYNTH_ATTENTION_IMPLEMENTATION=
   flash_attention_2`（FA2≡SDPA 位一致，136 TFLOPS@S=14040）。
3. **多卡并行解锁（mars/plugins/mars_dist_groups.py）**：hcPyTorch c10d→hccl 两处缺口
   （new_group(device_id) SIGSEGV；init_device_mesh→split_group SIGSEGV）——参考 USP 的
   `new_group(ranks)` 模式，插件剥离 device_id 以 new_group 等价建模 (cfg, sequence) 网格，
   零上游源码修改；Wan2.1 2 卡实测 CFG 1.55x / Ulysses SP 1.43x。
4. **inductor/flex 性能为负**：torch.compile 链路正确（与 eager 位一致）但小层前向 ~200x
   慢；flex causal ~3000x 慢于 SDPA——验证通过、默认不启用（生产 SDPA/FA2/FA3）。
5. **WanVideoPipeline 重定向陷阱**：`from_pretrained` 默认 `redirect_common_files=True`
   会重定向 T5/VAE 权重到转换版 safetensors 仓库；离线只有原始仓库时 glob 落空
   （"Cannot detect the model type. File: []"）→ 传 `redirect_common_files=False`。
6. **import 硬依赖 modelscope**：core 顶层 import 链入——离线环境必须装 modelscope +
   modelscope-hub（本地路径模型不触发下载，但 import 即需要包）。
7. **libmpi.so.40**：hcPyTorch 全局依赖 MPI——LD_LIBRARY_PATH 必含 /opt/hpcc/ompi/lib。
8. **entropack 默认 lowvram 为 entropack_int8raw**：Mars 上走 eager 回退（无 cupy），
   dynamic 模式小层 ~7.6x 减速——建议 vram_config 用 disk offload 或 torchao int8 /
   bitsandbytes-mars NF4。
9. **长序列/roofline 基线**（mars/OPS.md）：matmul 224/240 TFLOPS=93%、SDPA@Wan 形状
   136=57%、带宽 1419 GB/s；SD1.5 launch-bound、Wan MFU ~28%（注意力占步时 ~35%）。

## 编译

纯 Python 安装无编译。离线真卡口径：conda-py312（官方 hpcc-pytorch 包 .layerspec）→
venv → 离线装 Mars 栈 wheel（--no-index --find-links）→ 通用依赖 → `pip install
--no-index --no-deps .`。运行环境 `mars/scripts/env.sh` 固化（HPCC_PATH/CUCC_PATH/
HPCC_CLANG_PATH/LD_LIBRARY_PATH/DIFFSYNTH_MODEL_BASE_PATH/DIFFSYNTH_SKIP_DOWNLOAD）；
模型权重布局 `$DIFFSYNTH_MODEL_BASE_PATH/<model_id>/<repo 文件结构>`。

## 测试与验证

- **管线冒烟**：SD1.5 t2i 512×512 bf16 单卡 175 ms/step（50 步 8.8s，峰值显存 2.50GB，
  语义正确）；Wan2.1-T2V-1.3B t2v 832×480 tiled 33 帧 1.5 s/step（峰值 23.81GB）；
- **注意力对拍**：FA2 vs SDPA 6 组 maxdiff=0（位一致）；hcTriton kernel（RoPE/sigmoid_affine）
  对拍通过；FA3 冒烟通过（20 步 ~4s）；
- **量化**：torchao int8（rel ~1e-2）/ entropack eager / bitsandbytes-mars NF4/FP4
  （序列化往返 maxdiff=0）；
- **一键复跑**：`bash mars/scripts/run_all_tests.sh` 13/13 PASS（含 2-GPU CFG/SP）；
  **runner wrapper（2026-12-25 入库）**：`bash mars/tests/run_all.sh`（flock + GPU 旋钮
  DIFFSYNTH_TEST_GPU/DIFFSYNTH_TEST_GPUS——套件原硬编码 device 0 与 GPU1 纪律冲突，
  旋钮化零行为变化；env.sh set -u 未预设 LD_LIBRARY_PATH 崩由 wrapper 预置修复）；
  2026-12-25 真机复跑 13/13 PASS；README 中英双版 + AGENTS §6A；
- **覆盖清单**：算子 12/17=71%、函数 API 8/10=80%（mars/reports/）；CLI/服务/Web 三类不适用。

## 已知限制 / 边界

- FP8 硬件门控（Mars GPU 无 FP8 MMA：fp8 路径/DeepGEMM fp8/fp4 不可用，相关模型走 bf16）；
  INT8 量化不受影响且已验证；
- entropack GPU 编解码（cupy RawKernel）不可用→eager 回退（kernel cu-bridge 实做为潜在
  净增益候选，需先解决 cupy 替身，未立项）；
- torchao int4_w4a16 不可用（mslk>=1.0 真包未公开发布）→ 4-bit 走 bitsandbytes-mars；
- 待移植/待调研：deepspeed 训练路径、LoRA/全参训练真卡验证、ComfyUI 集成、其余模型管线
  扩展、FSDP2/EP 扩展验证、长序列 dense FA 效率提升（57%→~90% 需 SDK 侧优化）、
  INT8 W8A8 DiT 真规模实测。

## 更新说明

- 2026-12-23：仓库建成并发布 v2.2.5（此前 Features「移植树完成，仓库未建」状态关闭）；
  维护技能建立。同日深度评测批次（注意力后端集成调研 + 量化稀疏真卡评测 + 性能归因 +
  多卡解锁）入 mars/OPS.md 与 reports/。

## SDK 兼容

以 hpcc SDK 3.10.2.6 + hcPyTorch 2.13 校准；依赖栈 wheel 均带 mars SDK 后缀——栈升级
须复验注意力后端探测链与管线冒烟（run_all_tests.sh 为回归门禁）。

## 性能优化波次（2026-12-25 轮 #2 已闭环）

- **mars/PERF.md 台账在位**：roofline 微基准复跑（matmul 224.1 TFLOPS=93% /
  SDPA@Wan 135.7=57% / conv 87.6 / 带宽 1406 GB/s=96%）+ 管线步时（SD1.5 175 ms/step、
  Wan2.1 1.5 s/step）+ 后端对比（FA2≡SDPA 位一致；FA3 ~145 TFLOPS 但进程间非确定）+
  多卡（CFG 1.55x / SP 1.43x）+ 生产路径定界（SDPA/FA2；compile/flex 与量化稀疏不启用）。
- 复现：`mars/tests/perf_micro.py` + `run_all.sh`。
- 队列位置：性能优化波次 #2 已闭环（队列见 `.norm-work/PERF-OPT-BACKLOG.md`，除 vLLM-mars）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
