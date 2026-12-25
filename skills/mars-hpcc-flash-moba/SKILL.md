---
name: mars-hpcc-flash-moba
description: 维护 flash-moba-mars 仓库（mit-han-lab flash-moba 2.0.0 MoBA 块混合注意力 → Mars HTHPCC 深度移植）：SM80→htcore 64-lane/16x16x16 执行模型适配、行统计跨 lane 归约升级、gather tensor 替代方案（SDK cute 缺 make_gather_tensor）、功能测试闭环（mars/tests 五文件 293 例 + 四态清单）。触发词：flash-moba-mars 维护、MoBA 注意力移植、flash_moba Mars、块混合注意力。
---

# mars-hpcc-flash-moba —— flash-moba-mars 仓库维护

> 维护 `mzyuan-metax/flash-moba-mars`（tag v2.0.0）——mit-han-lab/flash-moba 2.0.0
> （FlashMoBA：Mixture of Block Attention，FlashAttention-2 衍生 cute/cutlass 代码
> + fused block top-k + triton mean-pool）→ Mars HTHPCC 深度移植。
> **改的是执行模型，不只是标识符**（同 block-sparse-attn 家族）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-moba-mars（tag v2.0.0，12-19 已发布；main 单分支） |
| 上游 | mit-han-lab/flash-moba 2.0.0（上游唯一 tag；main 领先 4 提交为 sm8x smem OOM 修复类，未同步——本移植 smem 重切分已自解决同类问题） |
| 构建基线 | HPCC SDK 3.10.2.6 + torch 2.13 + Python 3.12 |
| 工作树 | dsh-space `flash-moba-mars-work/flash-moba/`（AGENTS.md 为权威详情） |
| Mars 版本标识 | `flash-moba2.0.0-hpcc3.10.2.6`（wheel 本地段 `+mars3.10.2.6`） |

## 依赖关系

**运行依赖**：Mars 版 torch（2.13+mars）。
**构建依赖**：HPCC SDK（htcc/cu-bridge/hctlass）；编译器包装目录 `<fa-cudir>`
（bin/nvcc、bin/gnu → cucc）。
**测试依赖**：triton（hcTriton 官方 wheel，`flash_topk_mean_pool` 需要）+ einops；
隔离 venv `~/venv-moba`（--system-site-packages 自 fa-venv 解释器创建），运行时
`PYTHONPATH=<fa-venv>/lib/python3.12/site-packages` + `HPCC_PATH=/opt/hpcc`
（HPCC_PATH 必须先于 import torch）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-block-sparse-attn` | 同族执行模型重写经验（64-lane/16x16x16 适配清单可复用） |
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-cpp` | 设备端 C++/cute 编程基础 |

## 移植经验（执行模型适配，同族清单 + MoBA 特有）

1. **MMA atoms**：`SM80_16x8x16_*` → `HPCC_16x16x16_*`（SDK cute atoms，ThrID=64；
   csrc/flash_moba 与 csrc/flash_topk 的 traits 都要改）；ALayout==BLayout==CLayout →
   QK^T 累加器直接作 P@V A 操作数，m16n8 寄存器重排消失（convert_layout_acc_Aregs 恒等；
   bwd dQaccum 的 (4,1,2)->(4,2,1) reshape 移除）。
2. **线程模型**：`kNThreads = kNWarps*64`；warp 相对索引全改（tidx/32→tidx/64、
   lane%16、lane/16、dropout 块 16x32→16x16 tile 粒度）。
3. **行统计（MoBA 特有重点）**：softmax row max/sum 按共享行 lane 归约
   （{r,r+16,r+32,r+48}、Partialreduce64），shuffle 掩码加宽 64 位；
   smem 行统计布局改为**每行单槽**（NVIDIA 布局是 4 个 per-lane 部分槽）——单槽装不下
   4 个不同部分值，故 reduce_sum 从 thread-local partial 升级为全跨 lane 归约，
   并移除 epilogue 对 row_sum 的第二次 quad_allreduce（否则已归约的和被乘 4）。
   4 个共享行的 lane 持有相同归约结果，smem 开销减半。
4. **gather tensor 替代**：SDK cute 缺 `make_gather_tensor`/`IndexedGather`
   （CUTLASS 3.5+ 特性）——MoBA kernel 经缓存索引列表 gather Q/dO/Otmp/dQaccum 行，
   用可移植的 `gather_copy_to`/`gather_copy_from` helper 替代。dQaccum atomicAdd 经
   dQ MMA 自身 partition_C of identity tensor 寻址（16x16 atom 布局精确）。
5. **smem 拷贝**：LDSM atoms → DefaultCopy（SDK LDSM 模拟仅服务 64-lane warp 的
   lane<32）；warpcontiguousN（硬编码 m16n8 ValLayout=2）→ make_tiled_copy_B/C。
6. **cp.async**：Has_cp_async=false（SDK 同步模拟）；fence/wait 退化 no-op。
7. **smem 重切分**：64KB/块硬约束——逐 hdim tile 表（fwd/bwd/topk）；hdim32 bwd 必须
   kBlockM=128（kBlockM=64 使 gmem-copy atom 退化 ATOM_M=1、htcore 上反向梯度错误）。
8. **dQaccum/Oaccum gmem-copy grids**：以 kNThreads 参数化（列数 kBlockKSmem/4）；
   gcd 变体破坏 swizzle 兼容性已回退。
9. **dropout**：philox 按 16x16 tile + tile 内列位置键定（布局无关），offset 无
   per-thread 项 → fwd/bwd 模式一致；`mul.wide.u32 '=l'`（htcc 无 64 位 asm 约束）→
   64 位 C++ 乘法。
10. **其余**：`__grid_constant__` 不支持 → 参数按值传递；cutlass→hctlass（捆绑子模块
    不用）；SDK cute 无 `TiledMMA::tile_size_mnk<>()` → TiledShape_MNK；setup.py
    FLASH_MOBA_FORCE_BUILD + htcc 拒绝选项去除。

完整 14 项对照表：仓库 `mars/docs/PORT-DIFF.md`。

## 编译

cu-bridge 链（同 block-sparse-attn 口径）：`CUDA_HOME=<fa-cudir>` + HPCC_PATH +
htgpu_llvm/bin PATH + ompi/lib LD_LIBRARY_PATH + HTCC_TOOLCHAIN_PROGRAM_TIMEOUT；
FORCE_BUILD 类开关防预编轮下载。编译限核 `taskset -c 0-7 nice -n 10`；htcore 内核
编译较重，长任务 nohup+detached+轮询。

## 测试与验证（功能测试闭环，2026-12-25）

**一键复现**：`bash mars/tests/run_all.sh`（GPU1 + flock 共享锁；HPCC_PATH/PYTHONPATH
自动 export；MOBA_SMOKE=1 缩减网格）。五文件套件，真机全绿 **293 passed / 1 skipped /
2 xfailed**：

| 文件 | 结果 | 覆盖 |
|---|---|---|
| test_00_env | 4/4 | 环境门禁 |
| test_10_attn_ops | 75/75 | attn fwd/bwd 64 例受控网格（上游 2x/3x 门控）+ LSE 行统计 + SDPA 独立对拍 + dropout 无偏性/位一致 + deterministic 多 split + varlen/MQA/causal 边界 + 手工 CSR gather |
| test_20_topk_ops | 163+1skip | topk 128 例精确对拍 + 块选择性质 + varlen sort + CSR epilogue + mean-pool fp16（bf16 条件跳过） |
| test_30_api | 20/20 | 公开入口/助手/autograd/自定义 op fake 分派/原始 op 位一致/组合等价/错误契约 |
| test_40_exec_model | 31+2xfail | warp64/smem 探针 + hdim 覆盖网格 {32..256} + 前向位确定性 + dense 行统计 |

**四态覆盖率**：算子 10/13=76.9%、函数 API 18/23=78.3%（`mars/reports/`；初判不支持
不计分母）。对拍参考 = fp32 稀疏参考（attention_moba_sparse_ref）+ 上游门控 +
torch SDPA 独立对拍 + LSE 校验。

### 行为取证结论（真机实证，2026-12-25）

- **softcap/alibi 前向硬编码关闭（上游 v2.0.0 同款）**：前向 launch 模板
  `Is_softcap=false, Has_alibi=false`——softcap 会把 softmax 尺度替换为 softcap 但
  tanh 限幅缺失（语义破坏、输出改变、API 不报错）；alibi 无效果（逐位不变）。
  API 层 TORCH_CHECK 门控为编译期宏（FLASHMOBA_DISABLE_*，setup.py 未定义）。
  上游测试以 parametrize 关闭二者（非 API 门控）。→ 四态「不支持」，行为文档化测试。
- **hdim 224/256 反向 dQ 数值错误**（前向/dK/dV 正确 ~5e-4，dQ 0.75–1.17；causal 均现；
  d≤192 全对含非 8/32 倍数）——初判不支持待深挖（KI-MOBA-07）；上游活动测试网格亦止于
  160（192–256 行被上游注释）。疑似 hdim256 bwd tile (16,32,1) 的 dQaccum 路径
  （kNThreads=64 列覆盖/swizzle 兼容性或 224→256 predication 交互）。
- **CSR col_offsets 为 (batch, head, column) 字典序全局偏移**（非每 (b,h) 归零；
  列内行升序）。手工构造 CSR 按此布局。
- **generate_qkv 返回 detached 叶子**（`q_unpad.detach().requires_grad_()`，上游语义）：
  梯度对返回的 unpadded 叶子取（经 padded 输出），不回传原始 padded q/k/v。
- **S_dmask 为 test-only 语义**（上游文档 "not guaranteed to be correct"）：MoBA gather
  行方案下部分位置垃圾/NaN（p 写回 local_tile+partition_C 无 gather 寻址，结构与上游
  逐行一致）；dropout 验证用无偏性 + 位一致重复，不依赖 S_dmask 读回。
- **causal 对齐 = 逐 batch 实际长度的右下对齐**（construct_local_mask 用 sk_b−sq_b）；
  自建参考/SDPA 掩码勿用 padded max 长度（曾因此错 3.83）。torch SDPA bool 掩码
  约定 True=masked（与直觉相反）——用 float 掩码（0/−inf）避歧义。
- **chunk_size/lg_block_n 进注意力内核须 64 倍数**（topk 阶段任意）；
  **softmax_scale**：公开路径 None→1/√headdim，原始 op 按字面（0.0 非默认哨兵）。
- **triton mean-pool bf16**：hcTriton MLIR→LLIR codegen 缺口（工具链侧，kernel 源码
  与上游一致）——fp16 为 topk 管线默认。
- **HCFLASH bwd SDK 侧 trap**：SDK 原生库 flash_bwd_dot_do_o_kernel 在 seqlen≥1024
  dense 形状 ATU fault（illegal memory access）——性能基线只能取 HCFLASH 前向；
  反向基线缺位记 SDK 限制（平台经验，反哺候选见下）。

## SDK 兼容

深度绑定 SDK cute atom 与 hctlass——换 SDK 复核 HPCC_16x16x16 atom、gather 替代路径、
64KB smem 限制；重跑真卡功能测试（`mars/tests/run_all.sh`）作门禁。

## 性能基线（2026-12-25 首测）

SDK 同口径第一基线 = HCFLASH dense 前向（libhcFlashAttn.so 经 flash_attn_3 ctypes）；
MoBA 块稀疏 fwd/bwd 绝对值 + 稠密同 kernel 对照（块稀疏收益如实记）。详见仓库
`mars/PERF.md` + `mars/benchmarks/results/`。基线不是上限：host dispatch / per-shape
tile 表 / grid layout 调优空间待评估（参考 flash-attention-mars 的 MHA_FWD_CFG 经验）。

## 待验证 / 已知缺口

- [ ] **hdim 224/256 反向 dQ 数值错误深挖**（KI-MOBA-07）：现象=dQ maxdiff 0.75–1.17
  （前向/dK/dV 正确）；假设=hdim256 bwd tile (16,32,1) dQaccum copy grid
  kNThreads=64 列覆盖/swizzle 兼容性，或 d=224 predication（224→256 tile）与 dQaccum
  padding 行交互；验证条件=真机 hdim256 bwd dQaccum copy grid 探针 + 与
  flash-attention-mars 同 hdim 反向对照；涉及版本=main（SDK 3.10.2.6）。
  转支持后走 §5A 流程（xfail XPASS ⇒ 更新清单）。
- [ ] **HCFLASH bwd ATU trap 平台定界**：SDK flash_bwd_dot_do_o_kernel seqlen≥1024
  dense trap——是否 num_splits/shape 门控（参考 split-KV ATU trap 家族）待平台侧确认；
  影响：HCFLASH 反向基线缺位。反哺候选 → `mars-hpcc-dev-libraries`（HCFLASH 节）。
- [ ] **host dispatch / tile 调优空间评估**：MoBA fwd/bwd 当前为基线 tile 表；
  per-shape 表 / grid layout / lg_block_m 策略调优未做（基线不是上限）。验证条件=
  benchmark 扫描 + 真卡复测；参考 flash-attention-mars host dispatch 经验（前向 +38% 级）。
- [ ] **跨项目晋升候选（平台经验，②类反哺）**：① SDK cute 缺 make_gather_tensor/
  IndexedGather → gather_copy helper 替代（block-sparse-attn + flash-moba 2/2 复现，
  晋升 `mars-hpcc-dev-cpp`/gpu-specs 正文待审批窗口）；② LDSM 模拟仅 lane<32 →
  DefaultCopy（同族 2/2）；③ htcc 无 '=l' 64 位 asm 约束 → C++ 乘法（raft/autodock/
  flash-moba ≥3 项目复现，晋升候选）。
- [ ] 本技能「真卡验证口径」与仓库 `mars/tests/run_all.sh` 的同步机制：技能只记结论，
  复现入口以仓库 runner 为准（runner 改动后实跑门禁）。