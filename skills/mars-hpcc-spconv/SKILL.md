---
name: mars-hpcc-spconv
description: 维护 spconv-mars 仓库（SpConv 2.1.0 空间稀疏卷积库 → Mars HTHPCC）：pccm/cumm 代码生成架构与目标栈不兼容（直接构建否决）→ 纯 PyTorch 原语后端重写 backend.py、行为契约取证（oracle 对拍）、Python API 层零改动；功能测试闭环（CPU 参考路径 CSR 编码契约 + GPU 双轨对拍 + API 面逐函数验证）、双权重布局陷阱、厂商 Python 层缺陷定界。触发词：spconv-mars 维护、SpConv Mars、稀疏卷积移植、backend.py 重写、SECOND VoxelNet CenterPoint、spconvcpu CSR、 indice pairs 编码。
---

# mars-hpcc-spconv —— spconv-mars 仓库维护

> 维护 `mzyuan-metax/spconv-mars`（main 基线 + 2.1.0 版本分支；孤儿单提交，tag v2.1.0）
> ——traveller59/spconv 空间稀疏卷积库（3D 检测域：SECOND/VoxelNet/CenterPoint
> 模型族的稀疏算子面，Apache 2.0）→ Mars HTHPCC。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/spconv-mars（main 基线 + 2.1.0 版本分支；孤儿单提交，tag v2.1.0） |
| Mars 版本标识 | `spconv2.1.0-hpcc3.10.2.6`（AGENTS 版本线 / wheel 本地版本段 / Release 附件三处一致；README 禁） |
| 移植形态 | **纯 PyTorch 原语后端**（spconv/backend.py 替换编译扩展）——无编译扩展、无 JIT、无架构相关内核 |
| Python API 层 | 与行为契约**逐文件零改动**（与厂商参照 wheel 逐文件 diff 验证，仅 backend 不同） |
| 测试记录 | `mars/tests/run_all.sh` 一键闭环 + `mars/reports/` 四态清单 |

## 依赖关系

**运行依赖**：Mars 版 torch（纯 PyTorch 原语后端——无需设备编译链）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | §7.2 厂商 wheel 取证四件套 + 路线决策树方法论 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（路线决策）

**不是符号盲替换型迁移**：上游 2.1.0 的 pccm/cumm 代码生成架构与目标栈编译链不兼容
（pccm 生成模板依赖 NVIDIA 专有构造：32-lane warp PTX、CUTLASS MMA、cuBLAS/cuDNN
调用面；htcc/cu-bridge 仅 flag 级翻译、无 PTX 指令级翻译；air-gapped 无生成链依赖），
**直接构建路线已否决**。实际方法：

1. **行为契约取证**：对目标 wheel 解包，勘察模块清单、native 扩展符号面、
   Python API 面、kernel map 数据结构（out_in_map 形状/方向/填充约定），
   以同输入 oracle 对拍确定语义（gather-GEMM 配对、权重展开序、转置映射）。
2. **纯 PyTorch 后端重写**：按契约实现 `spconv/backend.py` 全部函数签名——kmap 构建 /
   implicit-GEMM 前向与反向 / 池化 / 体素化 / 稠密化 / 哈希工具 / CPU 参考路径——
   **保持调用方（Python API 层）零改动**。
3. **双轨验证**：vs 独立稠密卷积参考 + vs 行为契约参考实现；fp32 严格路径与 fp16 路径
   分别对拍。

## 编译

纯 Python 包（无编译扩展）——pip 安装即用；Python API 层上游原样。

```bash
python setup.py bdist_wheel   # 纯 Python wheel，本地版本段 = mars 标识
pip install --no-deps --no-build-isolation --force-reinstall dist/spconv-*.whl
```

## 功能测试闭环（2026-12-25 确立）

`mars/tests/run_all.sh` 一键入口（GPU1 + flock；相对路径 `$HERE/../..` 自检，
位置不对 rc=4）：

| 轨道 | 内容 |
|---|---|
| cpu | CSR 参考路径用例（`cpu_cases.py` 双 venv 跑）→ `cpu_verify.py` vs 稠密 fp64 参考（恒跑）+ vs 厂商 oracle npz（`--vendor`）；含 dgrad/wgrad 对 dense autograd |
| gpu oracle | `gpu_cases.py` 双 venv 跑（同输入 npz）→ `compare_runs.py` 对拍（容差 2e-2 覆盖厂商 TF32 舍入；voxelize 语义缺口报告不门禁） |
| gpu dense | `test_dense_ref.py` vs 独立稠密 torch 参考（严格 fp32，`NO_TF32=1`；含 2D 路径、体素化标准语义） |
| api surface | `test_api_surface.py` 逐函数验证（backend 原语 + Python 模块 + functional + utils + 张量 API） |

**判读口径**：稠密 fp64 参考 1e-4（fp32 累加差）；厂商 oracle 2e-2；
maxpool/to_dense 精确 0。行序可能不同的对拍用**坐标 join / 集合比较**
（厂商 CPU 路径行序约定与移植不同，见下）。

## 关键契约与坑（真卡实证）

1. **双权重布局**（契约取证必须分路径）：GPU pytorch 模块权重
   `[Co, Kd, Kh, Kw, Ci]`（LEGACY_V1 layout mode）；CPU 参考路径（spconvcpu）
   权重 `[Kd, Kh, Kw, Ci, Co]`。稠密参考转换按路径区分，混用必错。
2. **权重展开序奇偶分支**：模块层对奇数 kernel volume 用 kd 最快列序、
   偶数用 kw 最快列序（`permute+reshape` 决定）；kmap 列序须配对
   （配对正确时与稠密参考误差 ~1e-16）。
3. **CPU 参考路径 CSR 编码**：`getIndicePairs` 条目编码
   `(input_row << 20) | kernel_slot`（组内按 slot 排序，跳洞；subm 分支
   以 k//2 为有效 padding；batch 列入 key；转置映射 = 前向伴随 scatter）。
   `indiceConv/indiceConvBackward/indiceMaxPool*` 对称解码；
   **`indiceConvBackward` 的权重梯度须 reshape 回调用方布局**（5D
   `[Kd,Kh,Kw,Ci,Co]`），否则 autograd 形状契约破坏。
4. **`kernel_hash` 契约**：spatial offsets 窄于 coords（[M,3] vs [N,4]）时
   保留 batch 列、空间偏移相加（oracle 探针验证；零偏移下 kernel_hash ==
   基础 hash）。哈希值为自有 FNV-1a 实现，**不与参照后端逐位一致**
   （契约是行为一致，非哈希位一致）。
5. **转置/逆卷积配对**：必须与对应降采样共享 `indice_key`，且输入为该
   降采样的输出张量（喂错张量 → implicit-GEMM shape 错乱）。
6. **`to_dense` 仅 CUDA**：CPU 路径在厂商 Python 层 raise NotImplementedError。
7. **`spvoxelize(feats, coords, counts)`**：backend 级 per-voxel sum 包装；
   点云级 point2voxel 高层入口未在 functional 导出（上游注释掉），
   点→体素映射用 `voxelize_forward_cuda`（标准 per-voxel sum 语义）。
   `points_to_voxel_*` 工具族签名与厂商 native 分叉（厂商为缓冲区式
   in-place 内核签名，本移植为 numpy 参考形态；wheel 内无内部调用方，
   初判不支持 ⏳ 待深挖）——点→体素勿依赖该族。
8. **fapply 系模块契约**：激活/norm/crop/collate 经 `fapply` 读
   `input.stride`/`spatial_range`，输入类型是 `spconv.tensor.SparseTensor`
   （非 `SparseConvTensor`——后者 `__init__` 中 stride 赋值被注释掉）。
9. **`convert_transposed_out_in_map` in-place 契约**：上层预分配
   `[num_rows, K]` 全 -1 张量传入填充。
10. **`GPUHashTable` 双构造模式**：`(keys, vals)` 与 `(capacity:int)` 并存；
    排序+searchsorted 后端（insert 即全量重建，确定性）。
11. **stage1/stage2 kmap 参数缺口**：stage2 签名不含 stride/padding，以
    stage1 第二返回值 `[stride, padding]` 小张量传递。

## 厂商 Python 层缺陷定界（零改动契约 → 不修，如实复现 + 文档化）

| 缺陷 | 现象 | 处置 |
|---|---|---|
| 模块级 CPU 转置卷积 | 缓存 pairs 指向原始 fine 行而 features 为 mid 行 → 越界（厂商 native 同崩） | backend 原语层验证转置语义（getIndicePairs transpose + indiceConv vs dense conv_transpose3d）；KI-2 |
| CPU k3s2p1 行序 | 移植字典序 vs 厂商内部序（坐标集合一致） | 坐标 join/集合比较对拍；KI-9 |
| 逆卷积模块断言 | `indice_pair_num.shape[0] == prod(kernel_size)` 限制 coarse 行数 | 测试按契约设计（单 batch 满粗体素）；KI-4 |
| fapply 类型契约 | 激活/norm/crop 读 `.stride`，SparseConvTensor 无该属性 | 按 SparseTensor 契约调用；KI-3 |
| ToBEVConvolution.forward | stride 转浮点 → float 索引 index_select（厂商同错） | 实例化门禁 + 前向探针不门禁；KI-7 |

**定界方法**（可复用）：同一用例双 venv 跑——两侧同错 = 厂商层缺陷（如实
复现）；仅移植侧错 = 移植 bug（修 backend）。

## 已知限制/边界

- **voxelize/devoxelize 语义契约缺口**：参照实现精确语义（counts 解释、
  输出行序）探针不可完全判定；本移植实现标准语义（按体素求和/角点加权
  散射，字典序行序），独立可用、自洽性已验证，与参照不逐位一致（KI-1，
  初判不支持 ⏳ 待深挖）。
- **性能非等价**：纯 PyTorch 原语实现无 tensor core 定制 kernel 优化，
  吞吐低于原生实现；功能/精度等价（fp32 严格路径 1e-7~1e-5）。
- **hashmap（非 on-the-fly）模式**：默认 `hashmap_on_the_fly` 完整支持；
  `hashmap` 模式 lookup 为尽力实现（KI-5）。
- **ifsort/GatherScatter/FetchOnDemand 数据流**：默认 ImplicitGEMM 完整
  支持；其余数据流工具函数自洽尽力实现（KI-6）。
- **generative 卷积路径**：尽力实现未对拍（KI-8）。
- **无数值量化内核**：上游 2.1.0 版本线不含 INT8/FP8 卷积内核；
  `utils/quantize.py` 为坐标体素量化（纯 numpy）。

## SDK 兼容

纯 PyTorch 后端随 torch 走，无 SDK 编译面；换 torch 版本重跑双轨对拍即可。

## 待验证 / 已知缺口

- [x] CPU 参考路径 CSR 编码（slot 编码 + subm + batch 列 + 转置映射）：
  2026-12-25 真卡验证——subm/ds/maxpool/inverse 与厂商 oracle 逐位一致
  （max_abs=0），与稠密 fp64 参考 ~1e-7；dgrad/wgrad 对 dense autograd
  通过；k3s2p1 行序差异定界（KI-9）。
- [x] 2D 路径（SubMConv2d/SparseConv2d/inverse/transpose）：2026-12-25
  真卡验证——稠密 conv2d 参考对拍 + 厂商 oracle 对拍 + API 面逐函数
  验证通过（转支持 ⬆️）。
- [x] devoxelize 反向（corner 加权散射梯度）：2026-12-25 修复
  `_devoxelize_backward`（per-point block + index_add_）后 cuda==cpu
  一致 + 语义参考通过。
- [ ] voxelize/devoxelize 参照精确语义（counts 解释、行序约定）：
  需厂商管线上下文或更多探针；当前标准语义自洽（KI-1）。
- [ ] BEV 模块（ToBEVHeightCompression/ToDenseBEVConvolution）精确输入
  契约：需 mmdet3d 检测管线上下文判定（KI-7）。
- [ ] 跨项目复现候选：「native→纯 PyTorch 后端移植的双权重布局陷阱 +
  双 venv 缺陷定界法」——来源 spconv-mars；复现计数 +1（候选晋升
  `mars-hpcc-offline-build`）。