---
name: mars-hpcc-flash-mla
description: 维护 flash-mla-mars 仓库（DeepSeek FlashMLA 1.0.1 → Mars HTHPCC，基于 FlashAttention-2 2.6.3 + hctlass）：fp16/bf16、MTP≥1、paged kvcache（block size=2^n）、hctlass 源码依赖、孤儿单提交发布。触发词：flash-mla-mars 维护、FlashMLA Mars、MLA 注意力移植、paged kvcache hctlass。
---

# mars-hpcc-flash-mla —— flash-mla-mars 仓库维护

> 维护 `mzyuan-metax/flash-mla-mars`（tag v1.0.1）——FlashMLA 1.0.1 在 HTHPCC 的移植，
> **基于 FlashAttention-2（2.6.3）实现，依赖 HPCC 工具链与 hctlass**。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-mla-mars（tag v1.0.1，12-19 已发布；main 单分支） |
| 提交形态 | 孤儿单提交 `Port FlashMLA to Mars HTHPCC`（规范化后 `4f5dcc6`；初始 `76fdfc7`）+ main 增量提交（Conventional） |
| 工作树 | dsh-space `flash-mla-mars-work/FlashMLA/`（README 中英双版十节；AGENTS.md 八节 + 测试覆盖明细 + 审计记录） |
| mars/ 结构 | 已按 §6A 扩展：README/QUICK_START/ENV/PERF/benchmarks/docs（PORT-HISTORY/KNOWN-ISSUES/PORT-DIFF/UPSTREAM-TRACK）/reports（ops+api 四态清单）/samples（mla_decode_demo）/tests（三套件 + run_all.sh）/scripts（install_deps.sh）/requirements.txt/README.orig.md |

## 依赖关系

**运行依赖**：HTHPCC GPU；HPCC 开发工具链；**hctlass 已 vendored 于 `csrc/hctlass/`**
（构建无需外部下载——与早期「SDK 分发渠道获取」口径的差别：源树已内置）；
hpcc 版 PyTorch 与 Triton（wheel 包，2.1+；验证基线 torch 2.13 + hcTriton 3.6）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-flash-attention` | 底座 FA2 2.6.3 移植（工具链适配经验共享；MLA 内核自带 instantiations，不依赖 FA2 预生成 kernel 库） |
| `mars-hpcc-dev-libraries` | hctlass 库知识 |
| `mars-hpcc-qwen-sparse-attn` | 同族稀疏注意力（厂商 QSA 实现 Adapted from FlashMLA） |

## 移植经验

1. **实现基座**：FlashMLA 语义由 FA2（2.6.3）内核基座 + hctlass 模板承载——MLA
   （Multi-head Latent Attention）的 paged kvcache 解码路径（dense + sparse）与
   sparse prefill 均走 `flash_mla_cuda` 扩展（flash_fwd_mla / flash_fwd_sparse_mla /
   flash_fwd_prefill 内核族，htcore1000/1500 分目录 instantiations）。
2. **支持面**（README 口径）：fp16/bf16；Multi-Token Prediction ≥1（s_q=1/2/4 实测）；
   paged kvcache block size = 2^n（n≥0，实测 1..256）；causal/varlen；页表置换不变。
3. **hctlass 依赖**：vendored 于 `csrc/hctlass/`；`.gitmodules` 的 NVIDIA cutlass
   条目为遗留占位（未使用，勿 checkout）。
4. **FA2 splitkv trap 结论不外推**：flash-attention-mars 实证 FA2 `flash_fwd_splitkv_kernel`
   在 htcore1000 全 config ATU trap；**FlashMLA 的 split-KV MLA 内核族
   （compute_attn_1rowblock_splitkv_mla / flash_fwd_splitkv_mla_kernel）不 trap**
   ——真卡 dense/sparse decode（num_splits>1 调度）实测正常。不同内核模板谱系与
   launch 参数，结论互不适用。

## 编译

cu-bridge 链（同 flash-attention-mars 口径）：

```bash
export HPCC_PATH=/your/hpcc/path
export CUDA_HOME=$HPCC_PATH/tools/cu-bridge   # 或编译器包装目录（bin/nvcc、bin/gnu → cucc 包装器）
export PYTORCH_NVCC=$CUDA_HOME/bin/nvcc
export HPCC_CLANG_PATH=$HPCC_PATH/htgpu_llvm/bin
export LD_LIBRARY_PATH=$HPCC_PATH/lib:$HPCC_PATH/htgpu_llvm/lib:$HPCC_PATH/ompi/lib:$LD_LIBRARY_PATH
export PATH=<venv>/bin:$PATH                  # ninja 必须可见（见已知坑 1）
cd FlashMLA && python setup.py bdist_wheel    # 22 TU（6 host + 16 kernel），约 10-20 分钟
```

**已知坑（2026-12-25 真机实证）**：

1. **ninja 不在 PATH → distutils 回退丢 per-file `--offload-arch`**：torch 找不到
   ninja 回退 distutils 后端，该路径不经过 setup.py monkey-patch 的
   `_write_ninja_file`，全部 kernel 丢 `--offload-arch`，cucc 按默认目标编译 →
   htcore1000 专用 tile（如 m64n16）被按 htcore1500 编 → cute 模板
   `CopyAtom rank-mismatch` / `Mismatched Ranks` 编译失败。规避：venv `bin/` 入
   PATH，构建前 `command -v ninja` 自检。
2. **htcc 拒绝 nvcc 专属 flag** → 经 cu-bridge `cucc` 翻译；`PYTORCH_NVCC` 指向
   nvcc 包装器而非裸 htcc。
3. **lib_dir 层级解析**：setup.py 以 `Path(CUDA_HOME).parent.parent/"lib"` 定位
   `libhcblas.so`——CUDA_HOME 层级决定解析位置，确保该处有 SDK libhcblas.so。
4. hctlass 模板 kernel 编译较重：`taskset -c 0-7 nice -n 10`、`MAX_JOBS=8`、
   nohup+detached+轮询（防 ssh 长连接超时）。

## 测试与验证（功能测试闭环，2026-12-25）

- **一键 runner**：`bash mars/tests/run_all.sh`（GPU1 + flock 排队 + HPCC_PATH 自动
  export + 日志设备名泛称化；相对路径自检；per-file timeout；SUMMARY 落
  mars/tests/logs/）。
- **三套件 71/71 全过**（真卡 Mars GPU / htcore1000）：
  - `test_00_env.py`（3）：导入/版本/设备冒烟；
  - `test_mla_ops.py`（49）：dense paged-kvcache 算子对拍——fp16/bf16 × block
    1/4/16/64/128/256 × MTP s_q=1/2/4 × causal/varlen × 页表置换不变 × 尾块部分
    有效 × NaN padding 不泄漏；vs fp32 torch 参考 cos_diff < 1e-5（out/lse）；
  - `test_mla_api.py`（19）：get_mla_metadata 契约/legacy 弃用面/错误面；
    flash_mla_with_kvcache dense+sparse 数值对拍、显式 scale、fp8 拒绝、cp 守卫、
    dtype/shape 契约；flash_mla_sparse_fwd bf16 三输出对拍 + 无效索引 + 契约错误。
- **上游测试**：`tests/test_flash_mla.py`（全量 checkin 网格，耗时长）保留原样。
- **sparse 语义契约（真卡实证，docstring 未明说处）**：
  - decode/prefill `indices` = 扁平 kvcache（num_blocks×block_size 行）**物理行索引**
    （-1 无效），**不走页表**（dense 才走）；prefill 取 kv head 0 切片（h_kv=1 良定义）。
  - prefill `lse` = **自然对数** logsumexp（docstring "2-based" 与实测不符）；
    `max_logits` = **base-2 域**（scores×sm_scale×log2e 行最大值）。
  - decode `lse` = 自然对数（与 dense 一致）。
- **测试参考侧口径**：paged kvcache 参考实现必须先 `reshape(-1, h_kv, d)` 展平为
  token 行再 `[rows]` 索引——用 token 行索引直接索引 4 维缓存的 block 维是语义
  错误且可越界（OOB → ATU trap，hcruntime 被禁用后续全灭）；块置换构造用
  `new[q]=old[argsort(perm)[q]]` + `new_table=perm[old_table]`（双重置换会错置
  数据、误读 NaN 区）。
- **metadata 卫生**：`get_mla_metadata` 返回元数据字段 5–7 未初始化（kernel 只写
  0–4，消费端只读 0–4）——确定性断言仅限字段 0–4。
- **性能基线**（2026-12-25，dense decode，单卡）：65–71 TFLOPS（h_q=64/128，
  bf16/fp16，sk 4096–32768，≈29% 峰值）；h_q=16 档 24.5 TFLOPS；block size
  1/64/256 差 <1%；MTP s_q=2 无惩罚。SDK 无 MLA 同计算基线（HCFLASH/FA2 为
  MHA 口径）——绝对值 + 条件记录（mars/PERF.md）。dispatch 调优候选已登记
  （同谱系 +18~38% 模式，未启动）。
- **Demo**：`mars/samples/mla_decode_demo/`（ALL PASS，结果文件在案）。
- **四态清单**：算子 6/9（66.7%）、API 7/12（58.3%）；不支持项均为上游谱系功能面
  （sparse prefill fp16 / backward / fp8 kvcache / CP 功能路径未实测 / 预留参数），
  无平台能力缺口；无初判不支持/转支持条目。

## 更新说明

- v1.0.1（12-19 发布）：孤儿单提交；setup.py 含 hpcc 适配。
- 2026-12-25（main 增量）：远端规范化对齐（提交信息 + hctlass RTC 守卫宏命名修复，
  离线构建不激活、无行为影响）；HEAD 重建 wheel（修 ninja PATH 坑）；功能测试闭环
  （mars/tests 71 例 + runner 实跑门禁）；mars/ 扩展（docs/reports/samples/benchmarks/
  scripts）；README 中英双版；性能基线登记。

## SDK 兼容

换 SDK：底座 FA2（flash-attention-mars）需同 SDK 重编；hctlass 模板内核 ABI 复核
（vendored 于树内，随树编译）；重跑 `mars/tests/run_all.sh` 真卡门禁。厂商参照
wheel flash_mla-1.0.1 可作行为 oracle。htcore1500 架构 kernel 已编入 wheel，
运行时验证待 htcore1500 真卡。

## 待验证 / 已知缺口

- [x] ~~功能测试闭环口径~~（已回填 2026-12-25：mars/tests 三套件 71/71 + runner 门禁 + 四态清单）
- [x] ~~sparse 语义契约~~（已回填：物理行索引/head-0/lse 自然对数/max_logits base-2，真卡双假设对拍实证）
- [x] ~~FA2 splitkv trap 是否外推 MLA splitkv~~（已回填：不外推，MLA splitkv 真卡正常）
- [ ] **htcore1500 架构运行时验证**：kernel 已编入 wheel（m64n32 dense + m64n16 sparse），无 htcore1500 真卡未实测；验证条件：htcore1500 卡上重跑 run_all.sh 全套
- [ ] **CP（context parallel）功能路径**：cp_world_size>1 需多 GPU/多 rank 环境；守卫参数面已实证，功能路径待多卡实测
- [ ] **host dispatch 调优**：本仓 instantiations 多 tile 配置（m16/m32/m64 × n16/n32）按 seqlen_q 阈值固定选 tile；同谱系 dispatch config selector + per-shape 表模式候选收益 +18~38%（纯 host 改动）；验证条件：24 形状网格 + 重复取中位；风险：selector 分支须严格匹配已生成 TU（未实例化 config → 链接期 undefined symbol）
- [ ] **metadata 字段 5–7 零填充**：上游 kernel 卫生问题（未初始化显存残留）；一行改动候选（消除非确定性），需重编 + 回归，或作上游回馈
- [ ] 上游 1.0.1 谱系后续 patch 级更新追踪（UPSTREAM-TRACK；上游 main 已 2026-09 breaking 改版，不同步）

---

## 附：平台技能反哺建议（②类，目标 `mars-hpcc-offline-build`，双写由 lead 执行）

**torch 扩展构建 ninja PATH 坑（跨项目可复用，2026-12-25 flash-mla-mars 实证）**：

- 现象：torch extension 项目（setup.py monkey-patch `_write_ninja_file` 注入
  per-file `--offload-arch` 类自定义 ninja 规则）在构建环境 PATH 缺 ninja 时，
  torch 回退 distutils 后端——该路径**不经过** `_write_ninja_file`，自定义 ninja
  规则全部失效（本案例：per-file offload-arch 丢失 → cucc 按默认目标编 →
  模板编译失败）。
- 通用规避：构建前 `command -v ninja` 自检；venv `bin/` 入 PATH；构建日志出现
  `Falling back to using the slow distutils backend` 即此坑。
- 适用条件：凡 setup.py/torch cpp_extension 依赖 monkey-patch ninja 生成逻辑的
  移植项目（flash-mla-mars 实证；flash-attention-mars 同族结构潜在同坑）。