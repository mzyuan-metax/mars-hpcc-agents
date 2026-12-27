---
name: mars-hpcc-flashinfer
description: 维护 flashinfer-mars 仓库（FlashInfer LLM 推理内核库 0.2.6 → Mars HTHPCC）：CUTLASS→hcTlass 替换、cpp_extension FFI→tvm-ffi、nvcc→cucc→htcc 编译链、htcore 多架构 AOT fatbin（*_htcore1000/1500.cuh 原生 kernel 头）、attention 主路径 fa2 后端。触发词：flashinfer-mars 维护、FlashInfer Mars、推理内核库移植、hcTlass 替换、tvm-ffi FFI、AOT fatbin 多架构。
---

# mars-hpcc-flashinfer —— flashinfer-mars 仓库维护

> 维护 `mzyuan-metax/flashinfer-mars`（tag v0.2.6）——FlashInfer（LLM 推理内核库：
> 注意力/fused-MoE/采样）以上游 v0.2.6 为基线的源码移植，非二进制重打包。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flashinfer-mars（main 基线 + 0.2.6 版本分支；tag v0.2.6） |
| Mars 版本标识 | `flashinfer0.2.6-hpcc3.10.2.6`（version.txt） |
| wheel | `flashinfer-0.2.6+flashinfer0.2.6.hpcc3.10.2.6-cp312-...whl` |
| 目标栈 | htcore1000/1500/1600（AOT fatbin 多架构；X201=htcore1000、X203=htcore1500） |
| 工作树 | dsh-space `flashinfer-mars-repo/` |

## 依赖关系

**运行依赖**：Mars 版 torch；**apache-tvm-ffi**（FFI 运行时，tvm_ffi.load_module 加载
AOT/JIT 产物）；hcTlass（3rdparty/hcTlass/ 内置）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-convert` | 转换 CLI（scan/apply/verify） |
| `mars-hpcc-offline-build` | 离线真机构建（cu-bridge 包装、venv、真卡验证） |
| `mars-hpcc-github` | 发布规范（孤儿单提交、禁串审计、README/AGENTS 模板） |
| `mars-hpcc-tilelang` | tvm-ffi 生态背景（同源 TVM FFI 机制） |

## 移植经验（核心适配四件）

1. **CUTLASS → hcTlass**（HPCC CUTLASS 端口，`3rdparty/hcTlass/`）。
2. **torch.utils.cpp_extension pybind FFI → tvm-ffi**（`apache-tvm-ffi` 运行时依赖，
   `tvm_ffi.load_module` 加载 AOT/JIT 产物）。
3. **编译链 nvcc → cucc → htcc**（cu-bridge）；设备端宏 `USE_HPCC`、
   `-D__FAST_HALF_CVT__`、`-mllvm -marsgpu-disable-bsm-offset=0` 等由 JIT/AOT 公共
   flags 注入（`flashinfer/jit/core.py`）。
4. **内核按 htcore 架构实例化**：`*_htcore1000.cuh` / `*_htcore1500.cuh` 等原生 kernel 头；
   **attention 主路径为 fa2 后端**（无 sm90/fa3 路径）。

## 编译

cu-bridge 链 + AOT fatbin 多架构（htcc）；构建口径见工作树 AGENTS.md §4。

## 测试与验证

功能测试闭环（2026-12-25，§5A 五类覆盖，本项目涉及**算子 + 函数 API** 两类）：

- **一键 runner**：`bash mars/tests/run_all.sh`（GPU1 + flock 排队 + HPCC_PATH/
  LIBRARY_PATH 自动 export + 仓库结构自检；环境探针 → track 1 → track 2）。
- **track 1（torch 参考套件）58/64 PASS，rc=0**（每 case 独立子进程防 trap 污染）：
  attention 内核族（decode paged / prefill ragged+paged / MLA，f16/bf16 ×
  hd64/128/256/192+128）全数 PASS，max_diff ≤1.8e-3（fp16 2e-2 / bf16 3e-2 容差内）；
  AOT fatbin 套件 4/4（清单 79/79 + htcore1000/1500/1600 三架构标记 + 加载运行）；
  tvm-ffi FFI 套件 5/5（Device('hpcc')/kDLHPCC + DLPack roundtrip）；扩展采样 8/8
  （支持集契约 viol=0 + 确定性复现）；API 面 6/6（rope 变体逐位一致/cascade merge/
  page append/chain_speculative_sampling 契约）。非 PASS 6 项 = 2 SKIP（条件注释）+
  2 文档化 FAIL（OBSERVE 登记）+ 2 门控 trap（预期）。
- **门控观察项（OBSERVE 预期登记）**：gate_fp8_kv_decode OK（软件 dequant 路径
  1.45e-3）；gate_fp8_kv_prefill(_paged) trap（htcore1600 世代能力门控，预期）；
  gate_moe_fp16/fp8w BROKEN（厂商一致 kernel 缺陷）；gate_moe_fp8_input GATED
  （策略门控）；gate_packbits/segment_packbits OK。
- **track 2（厂商 oracle bit 对拍）**：厂商参照 wheel 同套件同输入 dump 对比，
  可比用例 **bit-exact（max_diff=0，torch.equal 逐位一致）**；单侧缺失项记 N/A
  不计分母。
- **四态清单**：算子 18/23=78.3%、函数 API 44/46=95.7%（均不含初判不支持项）；
  摘要 `mars/reports/`、逐项明细 `mars/docs/`、复现入口 `mars/tests/run_all.sh`。
- **已知缺陷（厂商一致，非移植缺陷）**：chunk_gated_delta_rule fi 原生后端非有限
  输出；cutlass_fused_moe sm80 路径 kernel 缺陷（fp8 输入另受策略门控）。
- Release 附件为预编译 wheel（fi-release-notes 口径）。

## SDK 兼容

AOT fatbin 按 htcore 世代编译（1000/1500/1600）——换 SDK/新 GPU 世代需补对应架构实例化；
tvm-ffi 版本与 hcTlass 面随 SDK 升级复核。

## 门控观察项 8 实证定界（2026-12-26 扫描）

- **fp8/int4/mxfp 入口零缺失（清洁门控）**：flashinfer 0.2.6 hpcc 构建 dir() 扫描
  fp8/int4/mxfp 名称 = **空列表**；gemm 面在位（SegmentGEMMWrapper/gemm/rmsnorm 族，
  fp16/bf16 路径）。fp8 prefill 无 flashinfer.fp8 模块。
- 定界结论：门控观察项 8 = **本世代（htcore1000）API 面清洁缺失**（无 fp8 入口 =
  门控如文档有效，非缺陷非崩溃）；fp8 prefill=htcore1600 世代门控口径实证闭环。
- prefill wrapper 契约在位（BatchPrefillWithPagedKVCacheWrapper/Ragged 构造面；
  kv_layout 参数契约 KeyError 为调用侧口径，非库缺陷）。

## 下游消费方实测：sglang 1.0.1 attention 后端解锁面（2026-12-27，sglang-mars 波次 2）

真机探针（CPU-only + boot 实证），为「flashinfer attention 后端能否在 sglang
1.0.1 hpcc 栈解锁」给出符号级定界：

- **attention 面就绪（非阻塞）**：sglang flashinfer backend 核心导入全部在位——
  BatchDecode/PrefillWithPagedKVCacheWrapper、BatchPrefillWithRaggedKVCacheWrapper、
  fast_decode_plan、cascade.merge_state、rope、norm 基础族；AOT fatbin
  （data/aot/ 79 目录）bf16 D=256 decode/prefill 全 swa×logits_cap 变体 +
  gdn_decode/gdn_prefill 在位（hybrid GDN 模型精确 shape 覆盖）。
- **flag 翻转的 boot 杀手（量化/通信面代际差，与 attention 无关）**：
  `SGLANG_IS_FLASHINFER_AVAILABLE=true` 下 sglang 启动即死——
  ① `compressed_tensors_w4a4_mxint4_moe.py:44`（门内无守护）导入
  `flashinfer.fused_moe.convert_to_block_layout` / `trtllm_mxint4_block_scale_moe`
  + `flashinfer.fused_moe.core.*`——本 wheel 的 fused_moe 为**单模块**（无 core
  子包；导出 trtllm_fp8_block_scale_moe / trtllm_fp8_per_tensor_scale_moe +
  sm80/sm100 JIT 生成器；无 MXINT4 Gen API）；② `flashinfer_utils.py:6`
  `flashinfer.comm.mnnvl`（模块缺失）。sglang 1.0.1 量化面期待**新一代
  flashinfer**（fused_moe 包化 + TRT-LLM Gen MXINT4）；TRT-LLM Gen MoE cubin
  SM10x-only，本栈本就不跑 → 解锁价值面仅限 attention 后端。
- **解锁路径（sglang 侧，留后续波次）**：12 处 `if is_flashinfer_available():`
  门控导入清点 → guarded/lazy 化（comm_fusion/muse_spark 已自带守护；
  compressed_tensors scheme + mnnvl_utils 为硬缺口）→ boot 冒烟 → div20 对拍
  → 矩阵 A/B（净收益>0 才切，对照=H1 重调后 triton）。详见 sglang-mars
  mars/PERF.md §9.C。
- 波次 1「0.2.6 早于 sglang 1.0 急切导入面」口径经此**实证成立**（符号级精确化）。

## 待验证 / 已知缺口

- [x] **KI-FI-01 AOT/JIT 产物加载符号缺口（2026-12-25 修复并真机验证）**：ninja link
  只记录 libhcruntime.so 为 NEEDED；cu-bridge 设备宿主桩 `wcuda*`（libruntime_cu.so）
  与 hcTlass 宿主数学 `hc_math_func_host_*`（libhpcc_mathlib_host.so）未链接 →
  dlopen undefined symbol 或首调用 PLT lazy 绑定失败（**按模块随机崩是此缺口指纹**；
  torch 虽加载两库但 RTLD_LOCAL 不救）。修复：`flashinfer/jit/core.py`
  `_preload_cu_bridge_runtime()` 在 `tvm_ffi.load_module` 前 RTLD_GLOBAL 预加载两库
  （幂等；库缺失 no-op）。runner 实跑复现验证。
- [x] **KI-FI-02 JIT 复现三件**：`PYTORCH_NVCC=$CUDA_BRIDGE_DIR/bin/nvcc` +
  `CUDA_HOME=<cu-bridge 包装目录>` + `LIBRARY_PATH=<包装目录>/lib64`——缺任一即 JIT
  构建失败（cu-bridge 原生目录无 lib64/，libcudart.so 仅在包装目录）。
- [ ] gate_fp8_kv_prefill(_paged) device trap：fp8 KV **prefill** 路径为 htcore1600
  世代能力门控（decode 软件 dequant 路径可用）；1600 世代卡上原生路径可行性待验证。
- [ ] **跨项目晋升候选（平台级，计数 1/2）**：「cu-bridge ninja link 只记录
  -lcudart→libhcruntime；设备宿主桩与宿主数学库的 host 符号需 RTLD_GLOBAL 预加载，
  否则按模块随机崩」——flashinfer 首命中；其他 tvm-ffi/cpp_extension 项目复现即晋升
  `mars-hpcc-offline-build`（见 `mars-hpcc-github` §0.11）。
