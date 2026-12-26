---
name: mars-hpcc-bitsandbytes
description: 维护 bitsandbytes-mars 仓库（bitsandbytes 0.45.2 k-bit 量化库 → Mars HTHPCC）：上游源码直移+构建系统适配（非符号重写）、纯 ctypes 共享库不链接 torch、INT8 GEMM 经 cublasLt→hcBLASLt 适配头落 IMMA 路径、build_mars.sh 构建 + verify_mars.py 双轨验证 + mars/tests 功能测试闭环（算子/API/优化器 122 项）。触发词：bitsandbytes-mars 维护、bitsandbytes Mars、4-bit 量化 Mars、LLM.int8 移植、NF4 FP4 量化。
---

# mars-hpcc-bitsandbytes —— bitsandbytes-mars 仓库维护

> 维护 `mzyuan-metax/bitsandbytes-mars`（tag/Release v0.45.2）——bitsandbytes
> （k-bit 优化器与矩阵乘法库：LLM.int8()、8-bit 优化器、8/4-bit 量化）→ Mars HTHPCC。
> 上游源码直移 + 构建系统适配，**非符号重写**（不适用 convert 的 scan/apply/verify）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/bitsandbytes-mars（main 基线 + 0.45.2 版本分支；两分支树等价，测试以 main 覆盖） |
| Mars 版本标识 | `bitsandbytes0.45.2-hpcc3.10.2.6`（版本源 `bitsandbytes/__init__.py` 的 `__version__`） |
| 目标栈 | htcore1000（构建目标经 `CUCC_TARGETS` 指定） |
| 工作树 | dsh-space `bitsandbytes-mars-work/repo-bitsandbytes-mars/` |

## 依赖关系

**运行依赖**：Mars 版 torch（API 面消费方）；原生库为**纯 ctypes 共享库（不链接 torch）**。
**构建依赖**：HPCC SDK（htcc/cu-bridge/hcBLASLt/hcSPARSE/hccub）；`$HOME/fa-cudir` 包装目录
（nvcc/gnu → cucc）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机构建方法论（厂商参考包取证四件套/双轨验证/cu-bridge 链） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **原生库落点**：INT8 GEMM 经 SDK 的 cublasLt→hcBLASLt 适配头落到 hcBLASLt（IMMA 路径）；
   稀疏 matmul 落 hcSPARSE；CUB 落 SDK 的 hccub（**保留 `namespace cub`**）。
2. **Python API 面与上游 0.45.2 对齐**；少量适配点带 "Mars HTHPCC adaptation" 注释
   （`triton/triton_utils.py`、`functional.py`、`autograd/_functions.py`、`csrc/` 原生源码）。
3. **构建双轨**：上游构建文件（CMakeLists/setup.py/pyproject，NVIDIA 路径）原样保留；
   Mars 路径走 `build_mars.sh`（cu-bridge 编译 + wheel）。
4. **wheel/HEAD 对应关系核实**（功能测试前置）：真机同步树与 HEAD 逐文件 diff
   （排除 .git/构建产物）+ 已装 .so 与构建树 md5 比对；一致即免重建，差异记录日志。

## 编译

```bash
export HPCC_PATH=/opt/hpcc
export CUDA_HOME=$HOME/fa-cudir        # nvcc/gnu -> cucc 包装器目录
export PATH=$CUDA_HOME/bin:$HPCC_PATH/htgpu_llvm/bin:$HPCC_PATH/bin:$PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=1200
export CUCC_TARGETS=htcore1000         # 目标架构（多架构逗号分隔）
# 构建：build_mars.sh（cu-bridge 编译原生库 + 打 wheel）
```

## 测试与验证

- `verify_mars.py`：双轨验证探针（vs torch 参考 + 独立量化 oracle），45 项。
- `mars/tests/`：功能测试闭环（一键 `bash mars/tests/run_all.sh`）——
  `test_ops.py`（算子 37 项）/ `test_api.py`（函数 API 20 项）/ `test_optim.py`
  （优化器 20 项）；KNOWN-FAIL 机制 = 厂商参照对照取证后的已记录缺陷，不阻断套件。
- `tests/`：上游测试套件原样保留（未改动）。
- 覆盖率清单：`mars/reports/ops-coverage.md`（算子 24/28）、
  `mars/reports/api-coverage.md`（函数 API 82/121）；算子明细 `mars/ops/`。

### 测试运行坑（批 2 实证，2026-12-24）

1. **不要在源码树目录里跑测试**：源码树 `bitsandbytes/`（无 .so）会 shadow 已装
   wheel → `lib=None` → AttributeError。把脚本拷到中立目录（如 /home/test）再跑，
   或用 run_all.sh（其已将 verify_mars.py 拷入临时目录）。
2. **`pgrep -f`/`pkill -f` 会匹配 ssh 自身命令行**（与 AGENTS 禁 pkill -f 同族）：
   杀远端进程用 ht-smi Process 段或先 `ps` 取 PID 再精确 kill。
3. **GPU 锁排队**：共享机 `flock -w 7200 /home/test/.gpu-test.lock <cmd>`；多工作线
   并发时排队属正常（等待期间可做文档/清单工作）。
4. **API 用法契约**（测试代码易错点）：
   - `int8_vectorwise_quant` 返回的 stats = **行 absmax**（dequant 侧乘 1/127），
     不是 absmax/127；
   - `double_quant(threshold>0)` 会把 outlier 列拆到 COO、qrow 对应列置零——对拍
     全列反量化须用 threshold=0；
   - `vectorwise_mm_dequant` 是**矩乘结果的反量化**（输入为 int8_linear_matmul 的
     int32 结果 + A/B 行 max），不是逐元素反量化；
   - `gemv_4bit(A, qB.t(), state=...)`：A 为 `[1, K]`，B 传**转置码**；
   - `bnb.matmul(A, B)`（MatMul8bitLt）B 为线性布局 `[N, K]`（out = A@B^T）；
   - `quantize`/`dequantize` legacy 对：dequantize 第一参数是**量化后的张量**；
     判据用上游契约 mean diff（非 max rel）；
   - `SGD`/`LARS` 族必须 `momentum>0`（否则 NotImplementedError，上游设计）；
   - `create_normal_map` 需 scipy（ImportError 守护）——测试按可选依赖 SKIP；
   - `get_paged(..., device=...)` 须传带 index 的 `torch.device("cuda", 0)`（字符串
     "cuda" 无 .index）。
5. **缺陷定性三分法**（失败项取证）：参考侧伪差（TF32 等）/ 实现缺陷（厂商参照
   对照：同调用厂商正确 → 本作缺陷）/ 上游缺陷（厂商参照同款错误 → 记录不修）。
   本轮实证：`gemv_4bit` 本作缺陷（厂商 rel≈2.6e-4 vs 本作 rel≈0.90，仅 1-D 快速
   路径）；`LARS32bit`/`LARS` KeyError 'lars'（更新注册表缺条目）、`AdEMAMix32bit`
   NaN、`SwitchBackLinearBnb` 引用未导出 `matmul_mixed` —— 三者厂商同款 = 上游缺陷。

## 已知缺陷台账（功能测试闭环后）

| 项 | 定性 | 影响面 |
|---|---|---|
| `gemv_4bit` 数值错误 | 本作实现缺陷（待 kernel 级取证，疑似执行模型适配缺口） | 仅 matmul_4bit 1-D 快速推理路径；2D 主路径/量化反量化不受影响 |
| `LARS32bit`/`LARS` KeyError 'lars' | 上游缺陷（注册表缺口） | LARS 32bit 与 8-bit blockwise 变体不可用；`LARS8bit`（static）可用但收敛慢（trust-ratio 裁剪，算法特性） |
| `AdEMAMix32bit` NaN | 上游缺陷（算法发散） | 仅 32bit 变体；`AdEMAMix8bit` 可用（慢收敛） |
| `SwitchBackLinearBnb` | 上游缺陷（未导出 matmul_mixed） | 该模块不可用；主 int8 契约 Linear8bitLt 不受影响 |
| triton 模块 / research FP8 | 有意禁用 / 硬件门控 | 原生路径为主，功能无损失 |

## 更新说明

- v0.45.2（12-21 发布）：上游源码直移 + 构建系统适配；纯 ctypes 共享库形态。
- 12-24 功能测试闭环：122 项（117 PASS / 2 SKIP / 3 KNOWN-FAIL / 0 FAIL）；
  算子覆盖 24/28=85.7%、函数 API 82/121=67.8%；mars/ 目录规范就位
  （PROMPT/DEPS/reports/ops/tests/scripts/README.orig）；commits 9d4e774+903c9a9。

## SDK 兼容

cu-bridge flag 翻译与 hcBLASLt IMMA 路径随 SDK 升级复核；`CUCC_TARGETS` 按目标 GPU 世代
（htcore1000/1500）调整；换 SDK 重跑 verify_mars.py + `mars/tests/run_all.sh` 全套。

## 性能优化波次（2026-12-26 轮 #15 闭环）

- **mars/PERF.md 在位**：INT8 GEMM 4096³ = **0.450 ms = 305.6 TFLOPS(int8)**（hcBLASLt IMMA 路径）；小形状面待补。

## gemv_4bit 取证闭环（2026-12-26）

- **缺陷定性**：`kgemm_4bit_inference_naive` fused 内核 = **htcc 工具链级误编译**
  （kernels.cu 与上游 0.45.2 逐字节一致；fp16+bf16 同错 rel≈0.72–0.74、确定性、
  配对别名模式；厂商工具链同源码正确）——非源码适配缺陷。
- **修复**：mars 门控 fallback（`_is_hpcc_runtime()` → dequantize_4bit + torch
  matmul；stride 规则遵上游契约布局）；附带修复 1-D 输出形状别名。
- **验证**：test_gemv_4bit **192 passed / 0 failed**（修复前 192 failed）；4bit 回归
  **243 passed / 0 failed**；直探针 rel 1.7e-4~1.9e-3。
- 工具链误编译族登记 SDK 迭代清单（与 sglang 激活核 libdevice 符号族同族）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
