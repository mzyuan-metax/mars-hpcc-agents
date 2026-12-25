---
name: mars-hpcc-block-sparse-attn
description: 维护 block-sparse-attn-mars 仓库（mit-han-lab Block-Sparse-Attention 0.0.2 → Mars HTHPCC 深度移植）：SM80 32-lane/16x8x16 → htcore 64-lane/16x16x16 执行模型重写（MMA atoms/warp 掩码/行归约/dropout/smem 重切分 13 项适配）、432+288 用例真卡验证（2026-12-25 复核 + 扩展抽样 4104 例）、mars/tests 功能测试闭环、ragged blockmask 边界缺陷定界。触发词：block-sparse-attn-mars、块稀疏注意力维护、BSA 移植、htcore MMA 执行模型重写。
---

# mars-hpcc-block-sparse-attn —— block-sparse-attn-mars 仓库维护

> 维护 `mzyuan-metax/block-sparse-attn-mars`（mit-han-lab/Block-Sparse-Attention 0.0.2，
> FlashAttention-2.4.2 衍生块稀疏注意力 kernel → Mars HTHPCC）。
> **深度移植范例：改的是执行模型，不只是标识符**——Mars htcore warp=64 lane、原生 16x16x16 MMA，
> 上游面向 NVIDIA SM80（32-lane、16x8x16）。
> 详细指南见 mars-hpcc-agents 仓库 `hpcc-ai/block-sparse-attn-mars/README.md`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/block-sparse-attn-mars（孤儿单提交 → main + 0.0.2 分支 + tag） |
| 发布 | Release v0.0.2 + wheel 附件 |
| wheel | `block_sparse_attn-0.0.2+mars<SDK版本>-cp312-...whl`（54MB） |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（基线 2.13+mars，cp312）；跑测试必须 `export HPCC_PATH`
（torch 的 hpcc 集成以 HPCC_PATH 为键：`torch._utils_internal.USE_HPCC`）。
**构建依赖**：HPCC SDK（htcc/cu-bridge/hctlass）；编译器包装目录 `<fa-cudir>`。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-cpp` | 设备端 C++/Cooperative Groups（执行模型重写的编程基础） |
| `mars-hpcc-dev-libraries` | hctlass 库知识（MMA atom 选择） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（执行模型适配清单，13 项）

1. **MMA atoms**：`SM80_16x8x16_*` → `HPCC_16x16x16_*`（SDK cute atoms，ThrID=64）；
   A/B/C Layout 相同 → QK^T 累加器片段直接作 P@V 的 A 操作数，m16n8 寄存器重排消失。
2. **线程模型**：`kNThreads = kNWarps*64`；warp 相对索引全改（tidx/32→tidx/64、lane%16、lane/16、dropout 块 16x32→16x64）。
3. **行归约**：softmax max/sum 按共享行 lane 归约（{r,r+16,r+32,r+48}、Partialreduce64），shuffle mask 加宽 64 位。
4. **S_dmask 输出**：经 MMA `partition_C` 写出并与 legacy tPgP 指针同步推进——**blockmask skip
   迭代也必须推进位置**，否则后续 tile 错位。
5. **Dropout**：philox 按元素 16x16 tile + tile 内列位置逐元素施加（layout 无关），fwd/bwd 复现相同模式。
6. **反向 dQ 累加**：经 `TiledMmadQ::partition_C` 读写；gmem copy 线程布局按 kNThreads 参数化。
7. **Smem 拷贝**：LDSM atom → DefaultCopy（SDK LDSM 仿真只服务 64-lane warp 的 lane<32）；
   warpcontiguousN helper（硬编码 m16n8 ValLayout=2）→ 普通 make_tiled_copy_B/C。
8. **cp.async**：`Has_cp_async=false`（SDK 同步仿真），fence/wait 退化 no-op。
9. **共享内存重切分**：64KB smem/block 硬上限——按 head dim 重选 tile：hdim32 (128,64)、hdim64 (64,64)、
   hdim128 (32,64)；atom 布局 NS=1。**hdim32 反向必须 kBlockM=128**（=64 会使 gmem-copy atom
   退化单 M-pass、反向梯度出错）。
10. **Python 契约**：`_get_block_size()` 返回 htcore tile 尺寸；`convert_flash_attn_S_to_softmax()`
    跳过 NVIDIA m16n8k16 片段散射解码（S_dmask 已自然序）。
11. **cutlass → hctlass**；自带 csrc/cutlass 子模块不用。
12. **PTX 可移植化**：cvt.rn.relu.f16x2.f32、mul.wide.u32（philox）、set.le.u32.f16x2 → 位精确可移植 C++。
13. **setup.py**：HPCC_PATH 下跳过 CUDA>=11.7 门槛（cu-bridge 兼容版本报告偏低）。

## 编译

```bash
export CUDA_HOME=$HOME/fa-cudir HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/lib:$HPCC_PATH/htgpu_llvm/lib:$HPCC_PATH/ompi/lib:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3
export BLOCK_SPARSE_ATTN_FORCE_BUILD=TRUE
export FLASH_ATTN_LOCAL_VERSION=mars<SDK版本>   # 可选：+local 版本后缀
python setup.py bdist_wheel -d dist
```

## 测试与验证

裁剪后上游正确性套件（`block_sparse_tests/{fwd,fwdbwd}`）：

| 套件 | 用例 | 结果 |
|---|---|---|
| fwd/full_test.py（2 dtype × 2 mha/gqa × 3 head dim × 2 seqlen × 3 causal × 2 dropout × 3 稀疏度） | 432 | **432 passed** |
| fwdbwd/full_test.py（同网格，前向+反向） | 288 | **288 passed** |

判据（上游门禁）：`maxdiff(kernel, fp32-ref) <= 2× maxdiff(fp16-pytorch-ref, fp32-ref)`
（前向；dq/dk/dv 为 3×）——实测余量宽裕。dropout 比例与请求一致，fwd/bwd 复现相同模式。

**复核与扩展（2026-12-25）**：432+288 复跑通过（同 `-k` 子集网格：nheads=16/batch=1/
sparsity{0,0.3,1.0}/sink1-local3/seqlen{113×203,1024×1024}/mha+gqa）；扩展抽样
**4104 例全过**（fwd 2904：mqa 216 / nheads32+batch2 432 / sparsity{0.1,0.7}×8 seqlen 1536 /
exact-streaming sink64-local256 720；fwdbwd 1200）。`mars/tests/` 功能测试闭环
（run_all.sh 一键：上游复现 + api_surface 24 / numerics 36+1xfail / backward 11 / dropout 12，
ALL SUITES PASSED）；四态清单：算子 12/16（75.0%）、函数 API 9/10（90.0%）。

## API 契约实证（真卡，2026-12-25）

- **`softmax_lse` 为自然对数 logsumexp**（shape (B, H, max_seqlen_q)；nat diff ~1e-6），
  **非** 部分 FA2 构建的 base-2 约定——写参考/下游消费前必须实证。
- **`S_dmask` = exp(score − block-cummax) 符号位编码**（≥0 保留 / <0 丢弃；**非概率值**，
  行和≠1）；p=0 时为空张量（非 None）。归一化校验须经 `normalize`（exp(cummax−lse) 缩放）后做。
- **streaming 语义参数契约**：非 exact 路径 streaming_info 以 **128-块**为单位；exact 路径
  以 **token** 为单位（local 另有 +2 块裕量）；causal 时 kernel 在块级窗口上叠加**逐 token
  causal 裁剪**（v 探针实证：关注集合均值 = 窗口∧裁剪）。blockmask 粒度恒为 128×128 token，
  与 kernel 内部 tile（`_get_block_size`）无关。
- **`replace_ones_with_count` 双版本陷阱**：接口版返回 `(tensor, ones_num)` 元组；
  测试套件 utils 版返回 tensor——跨文件复用前核对签名。
- **exact_streaming 仅前向**（反向 assert）；需反向用 `block_streaming_attn_func`。

## 已知问题与边界（详见仓内 mars/docs/KNOWN-ISSUES.md）

- **KI-BSA-01（待深挖）**：ragged 批大长度差异 + blockmask 列条目超出批 actual_seqlen →
  受影响 q 行**丢失最低索引注意列块**（fwd/bwd 同病）。根因定位：`fwdBlockmask` 的
  `max_block_idx = ceil_div(actual_seqlen_k, n_block_dim)*col_factor` 以 actual_seqlen 限制
  CSR 位置扫描（`bwdBlockmask` 同构）。上游套件 padding 模式仅 ±20 token 浮动 → 既有网格
  不触发。规避：批内长度差保持在块粒度容差内。复现：mars/tests xfail 用例。
- **KI-BSA-02（平台级，已规避）**：`torch.einsum` 3D 无批操作数在 hpcc 后端结果错误
  （(8,203,203)@(8,203,64) fp32 超界 17×；matmul/bmm/4D einsum/CPU 均正确）——测试参考
  一律 matmul/4D。kernel 不经 torch.einsum，不受影响。**跨项目互证**：与 flash-moba 批
  htcore 执行模型经验同批（行归约/MMA atom 重写口径一致）。
- **KI-BSA-03（上游缺陷，不修）**：`bert_padding.unpad_input_for_concatenated_sequences`
  tensor/list 入参均崩溃；替代用 unpad_input/pad_input。
- **不支持面（四态清单）**：exact-streaming 反向（上游未实现）、alibi（API 未暴露）、
  head dim 129–256（kernel 未实例化）、fp8（硬件门控 htcore1600 系列）。

## 性能基线（2026-12-25，fp16 真卡中位数）

- **块稀疏收益真实且随稀疏度/序列长度扩大**：密度 0.3 → 1.20–2.42×、密度 0.1 → 1.54–4.22×
  （相对密度 1.0；S=4096 达 4.22×）。
- 密度 1.0 下 BSA 比同栈 FA2 慢 4.4–8.8×（块掩码 CSR 迭代 + 64KB smem 重切分小 tile 开销）；
  密度 0.1 收窄至 2.1–6.6×。
- **基线不是上限**：host dispatch 调优（config selector + per-shape 表，gpu-specs §14 模式，
  注意力类实测前向 +38%）为首要候选，待阶段 5 评估。台账：仓内 mars/PERF.md。

## SDK 兼容

深度绑定 SDK cute atom 与 hctlass 能力——**换 SDK 必须复核**：① HPCC_16x16x16_* atom 在位；
② LDSM 仿真行为（lane<32 限制）；③ cp.async 同步仿真语义；④ 64KB smem/block 限制（tile 重切分依据）。
冒烟门禁=跑 fwd 套件 432 用例。

## 测试 harness 经验（可复用）

- **v 探针定位关注集合**：q=0,k=0,v=逐 token 常量 → out = 关注集合均值，可反推 kernel 实际
  关注/裁剪行为（KI-BSA-01 与 streaming causal 裁剪均由此定界）。
- **上游套件覆盖盲区审视**：padding 模式宽度（±20 token）会掩盖 ragged 边界缺陷——varlen 类
  项目测试须加大长度差异维度（本次 KI-BSA-01 即此类）。
- **参考实现防坑**：hpcc 后端 3D einsum 不可靠（KI-BSA-02）；fp16 反向噪声大，门控须用
  「pytorch 同 dtype 参考偏差 × 倍数」而非绝对阈值。

## 待验证 / 已知缺口

- [x] 432+288 既有结论复核（2026-12-25 复跑通过 + 扩展抽样 4104 例）——已闭环。
- [ ] **KI-BSA-01 修复验证**：`fwdBlockmask`/`bwdBlockmask` max_block_idx 改用 blockmask 列维度
  或 CSR 实际长度后，全量回归（432+288+mars/tests）+ ragged 大差异专项转 PASS。
- [ ] **streaming 参数语义完整契约**：非套件参数（如非 exact causal (1,2)）的参考不匹配未定界
  （参考实现亦待校准）；验证条件：参数矩阵 × {exact/非 exact} × {causal/非 causal} 对拍。
- [ ] **host dispatch 调优评估**（PERF.md 台账）：密度 1.0 路径 config selector + per-shape 表，
  验证条件：24 形状网格扫描 + 复跑中位。
- [ ] **KI-BSA-02 跨项目晋升**：3D einsum 不可靠已在 BSA 批实证（1/2）；待第二项目复现后晋升
  平台技能正文（mars-hpcc-dev-frameworks / gpu-specs）。