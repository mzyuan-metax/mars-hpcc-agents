# flash-attention-mars —— 移植与编译指南

> 拿到本文档 + Mars HTHPCC SDK 环境即可编译与测试运行；SDK 版本差异见文末兼容说明。

## 基本信息

| 项 | 值 |
|---|---|
| 上游源 | FlashAttention-2 v2.6.3（Dao-AILab/flash-attention） |
| 我方仓库 | mzyuan-metax/flash-attention-mars（分支 main 基线 + 2.25.2 版本分支） |
| 已发布版本 | 2.6.3（Release 含 5 附件：主包 + 4 子包 wheel） |
| wheel | `flash_attn-2.6.3+torch2.13-cp312-cp312-linux_x86_64.whl`（839MB） |
| 形态 | 源码全量编译（预生成 kernel + cu-bridge 链） |
| 含子包 | csrc/ 下 4 个独立 wheel：fused_dense_lib-2.6.3 / xentropy_cuda_lib-0.1 / dropout_layer_norm-0.1 / rotary_emb-0.1 |

## 移植经验

1. **迁移定性**：两栈同源同构，迁移 = 边界感知命名迁移 + 按包构建脚本对齐，**而非重写**。
   覆盖类别：前缀/符号/编译器宏/运行时头目录/GPU 架构名/CUTLASS 移植库名/flash C-API 类型名。
2. **转换工具**：`mars-hpcc-convert` 技能 CLI（scan/apply/verify）；权威规则表在
   `mars-hpcc-vllm` 技能 `references/rules.json`；本包专属案例见
   `mars-hpcc-convert` 技能 `references/flash-attention-mars-case.md`。
3. **GPU 架构名**：统一为 htcc 合法的 `htcore1000/1500`（`--offload-arch`、架构宏、
   `tools/generator/full_kernels/` 目录、CMake target 名一致转换）。
4. **铁律案例**：子包源码含厂商子串（如 EMACallback 的 "MACa"）必须重命名
   （→ ExponentialMovingAverageCallback，含 yaml `_target_` 同步），全树复扫 0 命中。
5. **验证状态**：verify 全绿（源栈命名残留 0）；宿主 C++ 编译通过；全量 442 kernel 编译通过。

## 编译经验

**前置**：HPCC SDK（`/opt/hpcc`：htcc/cu-bridge/hcblas/hcruntime/hctlass）；
torch `2.13.0+mars`（cp312，隔离 venv）；cmake/ninja/make/gcc。

**环境变量**：

```bash
export HPCC_PATH=/opt/hpcc
export CUCC_PATH=$HPCC_PATH/tools/cu-bridge
export HPCC_CLANG_PATH=$HPCC_PATH/htgpu_llvm/bin
export CUCC_CMAKE_ENTRY=2                 # cu-bridge CMake 模拟服务
export CUDA_PATH=<包装目录，见下>
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3   # 关键：无 GPU 时架构探测 3s 超时防挂起
export PATH=$CUDA_PATH/bin:$HPCC_CLANG_PATH:$HPCC_PATH/bin:$CUCC_PATH/tools:$CUCC_PATH/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/lib:$HPCC_PATH/htgpu_llvm/lib:$HPCC_PATH/ompi/lib:$LD_LIBRARY_PATH
```

**编译器包装目录（关键坑）**：SDK 的 `cu-bridge/bin/gnu` 缺 `gnu_wrapper`、`bin/nvcc` 不存在
（真实命令是 `cucc`）。建包装目录让 `nvcc`/`gnu` 指向 `cucc`：

```
<fa-cudir>/bin/nvcc   # exec /opt/hpcc/tools/cu-bridge/bin/cucc "$@"
<fa-cudir>/bin/gnu    # exec /opt/hpcc/tools/cu-bridge/bin/cucc "$@"
<fa-cudir>/include    # -> cu-bridge 头（__macro_htcc.h、cuda_fp16.h 等）
```

**主包构建**：

```bash
make kernel MHA_NUM_JOBS=<并行度>     # 预生成 442 个 GPU kernel → build_kernel/*.a
python setup.py bdist_wheel           # 宿主扩展 + 链接 .a + torch → wheel
```

**构建坑**（实机踩过）：

1. **htcc 无 GPU 挂起**：编译时探测 native 架构，无 GPU 且 `HTCC_TOOLCHAIN_PROGRAM_TIMEOUT<=0` 会挂起
   → 必须设超时（如 3）。
2. **内存颠簸**：442 个重型 CUTLASS kernel（hdim 最高 256），单编译单元峰值数 GB；
   并行 ≥3 即可能 swap thrash/OOM。全量编译需 ≥32GB 机器；低内存降 `MHA_NUM_JOBS=1`
   或编子集冒烟 `make kernel HDIM=64 DTYPE=fp16 MHA_NUM_JOBS=2`。
3. **lib_dir/libhcblas 路径**：`setup.py` 的 `lib_dir = Path(CUDA_HOME).parent.parent / "lib"`
   随目录层级解析——确保解析结果指向 `/opt/hpcc/lib`（如 `ln -s /opt/hpcc/lib $HOME/lib`）。
4. **mock nvcc**：`cu-bridge/CUDA_DIR/bin/nvcc` 是 mock（仅过 cmake 探测）；真实编译走 `cucc→htcc`。

**4 子包独立构建**（纯源码，不依赖 `make kernel`；需整棵树就位——fused_dense 读
`../../flash_attn/__init__.py` 取版本号）：

```bash
export CUDA_HOME=<fa-cudir> HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:/opt/hpcc/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200 MAX_JOBS=16
export PYTORCH_NVCC=$CUDA_HOME/bin/nvcc
export CORE_MODULE_HPCC_VERSION=<SDK版本>   # 产出 +mars<SDK版本> 后缀
cd csrc/<子包> && python setup.py bdist_wheel -d <输出目录>
```

- PATH 无 ninja 时回退串行 distutils（layer_norm 57 单元：串行 ~40min vs ninja 并行 ~6min）。
- 仅 fused_dense_lib 需源码改动（见下）；其余三子包 cu-bridge 正常翻译 flag，零源码修改。

**fused_dense_lib 的 Mars 适配**：

1. hcBLAS 版本编码 = `MAJOR*10+MINOR`（如 10），与 cuBLAS `MAJOR*10000+…` 不可比——
   原 `#if CUBLAS_VERSION >= 11600` 会把整个 cublasLt 融合路径预处理掉 → 改 `#if defined(CUBLAS_VERSION)`。
2. hcblasLt `DGELU_BGRAD`/`DRELU_BGRAD` epilogue 在 X201 数值错误（vs autograd diff≈2.1）
   → 改 ATen 实现（逐元素 act′ → at::mm → dz.sum(0)）；relu pre_act 位掩码实测行主序 [B,out] LSB-first。

## 测试运行

- **主包真卡测试**：前向（non-causal/causal）、反向梯度、bf16/fp16 对比参考
  `softmax(QKᵀ/√d)V`，精度一致（fp16 `max|diff|≈5e-4`）。
- **4 子包冒烟**：`tools/test_fa_subs.py`（`python test_fa_subs.py [子包...]`，缺省全部），
  50/50 全通过（fp16/bf16/fp32 vs torch 参考；判例：rotary fp16 ≈1.6e-3、xentropy fp32 loss ≈1.9e-6、
  layer_norm hidden=1024 fp16 fwd ≈1.9e-3、fused_dense wgrad 相对差 ≈2.6e-4）。

## 更新说明

- 2.6.3 主线 + 2.25.2 版本分支；Release 于 12-18 重建为 5 附件（含 4 子包，真卡冒烟 50/50）。
- 铁律修复：EMACallback 重命名（历史提交曾含厂商子串，以孤儿提交重写方式清理）。

## 相关技能

| 技能 | 角色 |
|---|---|
| `mars-hpcc-convert` | 边界感知迁移 CLI + 本包迁移案例 |
| `mars-hpcc-vllm` | 权威规则表（rules.json）与迁移管线 |
| `mars-hpcc-offline-build` | 离线真卡机 venv 编译运行 runbook |

## SDK 版本兼容注意

- 版本后缀随 SDK：`CORE_MODULE_HPCC_VERSION=<SDK版本>` 控制 `+mars<SDK版本>` 后缀；
  换 SDK 重编需同步更新 torch 主版本匹配（本包验证基线：SDK 3.10.2.6 + torch 2.13.0+mars）。
- 检查清单：① `ht-smi` GPU/驱动；② `$HPCC_PATH/htgpu_llvm/bin/htcc` 在位；
  ③ cu-bridge conf.json flag 翻译表（`-gencode`/`--threads`/`--use_fast_math` 等）；
  ④ hcblas/hctlass 库与头在位；⑤ 小内存机器先编子集冒烟再全量。
- 已知限制（随版本复核）：hcblasLt DGELU/DRELU_BGRAD epilogue 不可用（ATen 绕过）；
  dropout_layer_norm 仅预编译 14 个 hidden 宽度（256…8192）。