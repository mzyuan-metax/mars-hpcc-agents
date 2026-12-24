---
name: mars-hpcc-flash-moba
description: 维护 flash-moba-mars 仓库（mit-han-lab flash-moba 2.0.0 MoBA 块混合注意力 → Mars HTHPCC 深度移植）：SM80→htcore 64-lane/16x16x16 执行模型适配、行统计跨 lane 归约升级、gather tensor 替代方案（SDK cute 缺 make_gather_tensor）。触发词：flash-moba-mars 维护、MoBA 注意力移植、flash_moba Mars、块混合注意力。
---

# mars-hpcc-flash-moba —— flash-moba-mars 仓库维护

> 维护 `mzyuan-metax/flash-moba-mars`（tag v2.0.0）——mit-han-lab/flash-moba 2.0.0
> （FlashMoBA：Mixture of Block Attention，FlashAttention-2 衍生 cute/cutlass 代码
> + fused block top-k + triton mean-pool）→ Mars HTHPCC 深度移植。
> **改的是执行模型，不只是标识符**（同 block-sparse-attn 家族）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flash-moba-mars（tag v2.0.0，12-19 已发布） |
| 上游 | mit-han-lab/flash-moba 2.0.0 |
| 构建基线 | HPCC SDK 3.10.2.6 + torch 2.13 + Python 3.12 |
| 工作树 | dsh-space `flash-moba-mars-work/flash-moba/`（AGENTS.md 为权威详情） |

## 依赖关系

**运行依赖**：Mars 版 torch（2.13+mars）。
**构建依赖**：HPCC SDK（htcc/cu-bridge/hctlass）；编译器包装目录 `<fa-cudir>`
（bin/nvcc、bin/gnu → cucc）。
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
   用可移植的 `gather_copy_to`/`gather_copy_from` helper 替代。

## 编译

cu-bridge 链（同 block-sparse-attn 口径）：`CUDA_HOME=<fa-cudir>` + HPCC_PATH +
htgpu_llvm/bin PATH + ompi/lib LD_LIBRARY_PATH + HTCC_TOOLCHAIN_PROGRAM_TIMEOUT；
FORCE_BUILD 类开关防预编轮下载。

## 测试与验证

- 真卡功能测试（Mars GPU）：前向/反向 vs 参考实现，精度判据同 FA 族。
- 工作树 AGENTS.md 为权威验证数据载体。

## SDK 兼容

深度绑定 SDK cute atom 与 hctlass——换 SDK 复核 HPCC_16x16x16 atom、gather 替代路径、
64KB smem 限制；重跑真卡功能测试作门禁。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
