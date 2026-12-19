# block-sparse-attn-mars —— 移植与编译指南

> 拿到本文档 + Mars HTHPCC SDK 环境即可编译与测试运行；SDK 版本差异见文末兼容说明。
> **本包是深度移植范例：改的是执行模型，不只是标识符。**

## 基本信息

| 项 | 值 |
|---|---|
| 上游源 | mit-han-lab/Block-Sparse-Attention 0.0.2（FlashAttention-2.4.2 衍生块稀疏注意力 kernel） |
| 我方仓库 | mzyuan-metax/block-sparse-attn-mars（Release v0.0.2 + wheel 附件） |
| 已发布版本 | 0.0.2 |
| wheel | `block_sparse_attn-0.0.2+mars3.10.2.6-cp312-cp312-linux_x86_64.whl`（54MB） |
| 形态 | 深度移植（执行模型重写：SM80 32-lane/16x8x16 → htcore 64-lane/16x16x16） |
| 验证环境 | 2× Mars X201、HPCC SDK 3.10.2.6、torch 2.13、Python 3.12 |

## 移植经验（执行模型适配清单）

Mars htcore warp = **64 lane**、原生 **16x16x16** MMA；上游 kernel 面向 NVIDIA SM80
（32-lane、16x8x16 MMA）。适配点：

1. **MMA atoms**：`SM80_16x8x16_*` → `HPCC_16x16x16_*`（SDK cute atoms，ThrID=64）；
   A/B/C Layout 相同 → QK^T 累加器片段直接作 P@V 的 A 操作数，m16n8 寄存器重排消失。
2. **线程模型**：`kNThreads = kNWarps * 64`；warp 相对索引全改
   （`tidx/32`→`tidx/64`、mask 行 `lane%16`、列段 `lane/16`、dropout 块 16x32→16x64）。
3. **行归约**：softmax max/sum 按共享行的 lane 归约（`{r,r+16,r+32,r+48}`、Partialreduce64），
   shuffle mask 全部加宽到 64 位。
4. **S_dmask 输出**：经 MMA 自身 `partition_C` 写出（layout 精确），并与 legacy `tPgP`
   指针同步推进——**blockmask skip 迭代也必须推进位置**，否则后续 tile 错位。
5. **Dropout**：philox 按元素 16x16 tile + tile 内列位置逐元素施加（layout 无关），
   fwd/bwd 复现相同模式。
6. **反向 dQ 累加**：dQaccum 经 `TiledMmadQ::partition_C` 读写片段；gmem copy 线程布局按 kNThreads 参数化。
7. **Smem 拷贝**：LDSM（ldmatrix）atom → `DefaultCopy`（SDK 的 LDSM 仿真只服务 64-lane warp 的
   lane<32）；`warpcontiguousN` helper（硬编码 m16n8 ValLayout=2）→ 普通 `make_tiled_copy_B/C`。
8. **cp.async**：`Has_cp_async = false`（SDK 同步仿真），fence/wait 退化为 no-op。
9. **共享内存重切分**：X201 仅 64KB smem/block（NVIDIA 128x128 tile 需 ~128KB）——
   按 head dim 重选 tile：hdim32 fwd/bwd (128,64)、hdim64 (64,64)、hdim128 (32,64)；
   所有 TiledMma atom 布局 NS=1。**hdim32 反向必须保持 kBlockM=128**（kBlockM=64 会使
   gmem-copy atom 退化为单 M-pass，反向梯度出错）。
10. **Python 侧契约**：`_get_block_size()` 返回 htcore tile 尺寸；
    `convert_flash_attn_S_to_softmax()` 跳过 NVIDIA m16n8k16 片段散射解码（S_dmask 已自然序）。
11. **cutlass → hctlass**（SDK CUTLASS 移植）；自带 csrc/cutlass 子模块不用。
12. **PTX 可移植化**（htcore 不支持指令 → 位精确可移植 C++）：`cvt.rn.relu.f16x2.f32`、
    `mul.wide.u32`（philox）、`set.le.u32.f16x2`（被逐元素 dropout 重写取代）。
13. **setup.py**：`HPCC_PATH` 下跳过 CUDA>=11.7 门槛（cu-bridge 报告的兼容版本偏低）。

## 编译经验

```bash
export CUDA_HOME=$HOME/fa-cudir        # bin/nvcc,gnu wrappers -> cucc -> htcc
export HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/lib:$HPCC_PATH/htgpu_llvm/lib:$HPCC_PATH/ompi/lib:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3
export BLOCK_SPARSE_ATTN_FORCE_BUILD=TRUE
export FLASH_ATTN_LOCAL_VERSION=mars3.10.2.6   # 可选：+local 版本后缀

python setup.py bdist_wheel -d dist
```

## 测试运行

用裁剪后的上游正确性套件（`block_sparse_tests/{fwd,fwdbwd}`）：

| 套件 | 用例数 | 结果 |
|---|---|---|
| `fwd/full_test.py`（2 dtype × 2 mha/gqa × 3 head dim × 2 seqlen × 3 causal × 2 dropout × 3 稀疏度） | 432 | **432 passed** |
| `fwdbwd/full_test.py`（同网格，前向+反向） | 288 | **288 passed** |

- 判据（上游门禁）：`maxdiff(kernel, fp32-ref) <= 2× maxdiff(fp16-pytorch-ref, fp32-ref)`
  （前向；dq/dk/dv 为 3×）——实测余量宽裕（如 1024x1024 D=128 causal+dropout：
  fwd 0.00098 vs 0.00195；dq/dk/dv 0.00195 vs 0.00195）。
- dropout 比例与请求一致（p=0.17 → 0.172），fwd/bwd 复现相同模式。
- **运行注意**：torch 的 hpcc 集成以 `HPCC_PATH` 为键（`torch._utils_internal.USE_HPCC`）——
  跑测试必须 export `HPCC_PATH=/opt/hpcc`。

## 更新说明

- 0.0.2（12-18 发布，Release + wheel 附件）：深度移植完成版；
  移植工作台与证据在 dsh-space `.bsa-cmp/`（ledger、AGENTS-draft、dist wheel、publish.sh）。

## 相关技能

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-cpp` | 设备端 C++/Cooperative Groups（执行模型重写的编程基础） |
| `mars-hpcc-dev-libraries` | hctlass 库知识（MMA atom 选择） |

## SDK 版本兼容注意

- 本包深度绑定 SDK 的 cute atom 与 hctlass 能力——**换 SDK 版本需复核**：
  ① `HPCC_16x16x16_*` atom 是否仍在位；② LDSM 仿真行为（lane<32 限制）；
  ③ cp.async 同步仿真语义；④ 64KB smem/block 限制（tile 重切分依据）。
- 检查清单：`ht-smi` GPU → SDK cute 头（mma/copy atom）→ hctlass 库 →
  跑 fwd 套件 432 用例作为冒烟门禁。