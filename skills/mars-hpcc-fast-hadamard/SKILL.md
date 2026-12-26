---
name: mars-hpcc-fast-hadamard
description: 维护 fast-hadamard-transform-mars 仓库（Dao-AILab fast-hadamard-transform 1.1.0 → Mars HTHPCC，纯 CUDA extension 经 cu-bridge）：FORCE_BUILD 离线构建、scipy 参考全 dtype/维度验证、移植测试套件 115 用例（算子 5/5、API 6/6）；已知限制=20N/28N/40N autograd 反向≠真实梯度（上游缺陷，基矩阵非对称）。触发词：fast-hadamard-mars、fast_hadamard_transform 维护、Hadamard 变换算子 Mars。
---

# mars-hpcc-fast-hadamard —— fast-hadamard-transform-mars 仓库维护

> 维护 `mzyuan-metax/fast-hadamard-transform-mars`（Dao-AILab/fast-hadamard-transform v1.1.0
> → Mars HTHPCC）。纯 CUDA extension（快速 Walsh–Hadamard 变换）、无厂商 fork——移植全在构建层。
> 详细指南见 mars-hpcc-agents 仓库 `hpcc-ai/fast-hadamard-transform-mars/README.md`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/fast-hadamard-transform-mars |
| 发布 | Release v1.1.0（当前无 wheel 附件，可补） |
| wheel | `fast_hadamard_transform-1.1.0-cp312-cp312-linux_x86_64.whl`（无 +mars 戳，上游口径） |
| 真机 wheel 归档 | `/home/test/fast-hadamard-wheels/`（2026-12-23 起为 HEAD 构建；`.20261217.bak` 为旧档） |
| 真机构建源码 | `/home/test/fast-hadamard-head-src/`（与仓库 HEAD 逐位一致，md5 全文件核对） |
| 真机测试 venv | `/home/test/fa-venv`（torch 2.13.1+hpcc / scipy 1.18.1 / pytest 9.2.0 / einops 0.8.2 / Python 3.12.11） |
| 提交形态 | 孤儿单提交 `Port Fast-Hadamard-Transform to Mars HTHPCC`（tag v1.1.0 锚定）；后续增量走 Conventional Commits（test:/docs:） |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（基线 2.13+mars，cp312）；scipy（仅测试参考，kernel 不需要）。
**构建依赖**：HPCC SDK（htcc/cu-bridge）；编译器包装目录 `<fa-cudir>`（bin/nvcc、bin/gnu → cucc）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **零源码适配**：cu-bridge（nvcc→cucc→htcc）翻译 nvcc 专属 flag
   （--expt-relaxed-constexpr、--use_fast_math、-gencode、--threads）。
2. **构建开关**：`FAST_HADAMARD_TRANSFORM_FORCE_BUILD=TRUE`——**离线必须**，
   否则 setup.py 从 GitHub 下载预编轮失败。

## 编译

```bash
export CUDA_HOME=$HOME/fa-cudir
export HPCC_PATH=/opt/hpcc
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ompi/lib:$HPCC_PATH/lib:$HPCC_PATH/lib64:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
export FAST_HADAMARD_TRANSFORM_FORCE_BUILD=TRUE
python setup.py bdist_wheel -d dist
```

## 测试与验证

```bash
pip install scipy pytest einops   # 测试参考依赖
pytest mars/tests/test_hadamard_mars.py -q   # 移植测试套件：115 passed（2026-12-23 真机）
pytest tests/ -q                              # 上游套件：51 passed
```

**真机验证状态（2026-12-23 收尾）**：移植套件 115/115、上游套件 51/51（Mars GPU 真卡，
GPU1+flock 排队）；覆盖率：算子 5/5（100%）、函数 API 6/6（100%）——
清单 `mars/reports/ops-coverage.md` / `api-coverage.md`，测试代码 `mars/tests/test_hadamard_mars.py`。

## 已知限制（真机实证）

1. **20N/28N/40N autograd 反向 ≠ 真实梯度（上游 v1.1.0 缺陷，移植原样复现）**：
   基矩阵 had_20_will / had_28_will / had_40_tpal（Williamson/TPAL 构造）**非对称**
   （非对称元素 300/588/1520 处），但接口 backward 注释假设「变换矩阵对称、转置即自身」
   复用前向 kernel → 返回 M·dout 而非 M^T·dout（实测偏差 ~5.6，fp32 dim=80）。
   主算子（Sylvester）与 12N（had_12_paley）基矩阵对称，反向正确（对拍误差 0）。
   上游测试未覆盖 N 变体反向，故缺陷上游不可见。钉住用例
   `test_nvariant_backward_known_gap_20n`（上游修复后会失败提示重评）。
2. dtype 仅 float32/float16/bfloat16（kernel 模板仅三型，float64 显式报错）；
   仅 CUDA 设备（CPU 张量显式报错）；维度上限：主算子 32768、12N/20N/28N/40N
   分别 12288/20480/28672/40960（log_N≤10，smem/寄存器预算）——均 TORCH_CHECK 显式报错。
   **根因归属（2026-12-24 修正，commit 8f78dde）**：以上全部为上游 v1.1.0 实现范围/设计
   约束，**非 Mars 平台限制**——Mars GPU 硬件支持 FP64，真机实证 torch 2.13.1+hpcc
   float64 GPU 张量运算正常（256×256 fp64 matmul+sum 通过）；fp64 报错来自上游
   TORCH_CHECK（csrc/fast_hadamard_transform.cpp:18-30 分派宏 + :79 等五入口），
   如需 fp64 属功能扩展（新增 double 模板实例化）。另：入口 dim%8 断言位于隐式补零
   之后（:93-95），任意用户维度可达，不构成不支持项。

## 测试编写坑（2026-12-23 实战）

1. **N0 阶参考矩阵必须以 kernel 表达式为真值**：`csrc/code_gen.py` 的
   had_12_paley/had_20_will/had_28_will/had_40_tpal 与 `fast_hadamard_transform_special.h`
   的 `hadamard_mult_thread_*` 表达式一致；手抄易错（曾把 H_12 抄成另一个正交矩阵、
   H_28/H_40 抄错数行——正交性自检 M@M^T=nI 发现不了「不同的合法 Hadamard 矩阵」，
   必须与 kernel 表达式逐元素 diff）。
2. **N 变体维度契约**：launcher 只分派 log_N=2..10（精确维度 N0×2^k）；其余维度走
   「补零到 4×N0 的倍数 → kernel 内零填充到 N0×2^k → 截断」语义。直调/参考对拍用
   精确维度；参考断言 `dim % N0 == 0 且 dim/N0 为 2 的幂`。
3. **主算子补零语义**：C++ 先补到 8 的倍数，kernel load_input 对超出 params.dim 的
   位置零填充 → 等价于「补到 ≥max(dim,8) 的 2 的幂 → 变换 → 截断」。
4. **参考矩阵设备匹配**：scipy 构造的 H 必须 `.to(device, dtype)` 到输入同侧
   （CPU/GPU 错配直接 RuntimeError；`torch.from_numpy` 默认 float64，须显式 fp32）。
   dim=32768 的 scipy float64 瞬态 ~8.6GB CPU RAM（本机 2TB 无压力；构造后即释放）。
5. **atol 按单位尺度输出标定**（上游 scale=1/sqrt(dim)）：大尺度输出（如 scale=2）
   的 fp16/bf16 用例仅靠舍入即超 atol——判据用「fp32 参考舍入到原生 dtype 的量化误差」
   作基准（kernel_err < 2×量化误差 + atol），与上游口径等价且免二次物化参考矩阵。
6. **Kronecker 结构**：N 变体 kernel 有效矩阵 = H_N0 ⊗ H_P（元素布局 e = c·P + q，
   N0 为高位轴）；unit-vector 重建有效矩阵可对拍验证（误差 0）。

## SDK 兼容

换 SDK 复核 cu-bridge flag 翻译与 --use_fast_math 数值行为；重跑两套 pytest 作门禁。

## 性能优化波次（2026-12-26 轮 #22 闭环）

- **mars/PERF.md 在位**：Hadamard 核时延基线（batch=8）——全 dtype/N **0.020–0.039 ms**
  （时延与精度解耦）；vs 矩阵参考对拍差 = 舍入类入档。
- API 口径入档：签名 `(x, scale=1.0)`（归一化经 scale=N**-0.5，无 normalize 关键字）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
