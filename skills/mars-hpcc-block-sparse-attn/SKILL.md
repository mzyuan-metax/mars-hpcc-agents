---
name: mars-hpcc-block-sparse-attn
description: 维护 block-sparse-attn-mars 仓库（mit-han-lab Block-Sparse-Attention 0.0.2 → Mars HTHPCC 深度移植）：SM80 32-lane/16x8x16 → htcore 64-lane/16x16x16 执行模型重写（MMA atoms/warp 掩码/行归约/dropout/smem 重切分 13 项适配）、432+288 用例真卡验证。触发词：block-sparse-attn-mars、块稀疏注意力维护、BSA 移植、htcore MMA 执行模型重写。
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

## SDK 兼容

深度绑定 SDK cute atom 与 hctlass 能力——**换 SDK 必须复核**：① HPCC_16x16x16_* atom 在位；
② LDSM 仿真行为（lane<32 限制）；③ cp.async 同步仿真语义；④ 64KB smem/block 限制（tile 重切分依据）。
冒烟门禁=跑 fwd 套件 432 用例。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
