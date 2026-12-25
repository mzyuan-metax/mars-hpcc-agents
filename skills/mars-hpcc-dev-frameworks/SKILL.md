---
name: mars-hpcc-dev-frameworks
description: Mars HTHPCC 上层的 AI 框架适配与调优：hcPyTorch（PyTorch 2.0/2.1/2.4/2.6 + Python 3.8/3.10，torch.cuda 映射与兼容边界、精度对比工具 start_record/gen_report、TF32 与 NCHW 环境变量）、hcApex（FusedDense/FusedLayerNorm/FusedRMSNorm 等融合算子）、hcTriton（Triton 2.1/3.0，pipeline=basic/basic-prefetch/cpasync、autotune 持久化）。触发词：hcPyTorch、hcApex、hcTriton、torch.cuda、torch.distributed、apex、FusedLayerNorm、Triton pipeline、TRITON_AUTOTUNE_CONFIG_PATH、PyTorch 精度对比。
---

# mars-hpcc-dev-frameworks —— 框架适配（hcPyTorch / hcApex / hcTriton）

> 源手册：`X系列_通用计算GPU_hcPyTorch用户指南_CN_V09.docx`、`hcApex用户指南_CN_V03.docx`、`hcTriton用户指南_CN_V02.docx`（`D:\WorkSpace\mars-user-books\`）。
> 各手册摘要与大纲见 `references/hcpytorch.md`、`references/hcapex.md`、`references/hctriton.md`。

**定位**：hcPyTorch 给 PyTorch 增加 HTHPCC 后端（CUDA API 兼容层，运行时落到 hc_runtime），hcApex/hcTriton 在 hcPyTorch 之上提供融合算子与 Triton 编译/调优。兼容目标是与官方用法一致，但**设备能力模拟 `sm_80`、并非原生 CUDA**。

## 真机校准状态（3.10.2.6）

- 真机 `<真机IP>` 的 `/opt/hpcc` 安装包中**未包含** hcPyTorch / hcApex / hcTriton 的 wheel 或已安装包：`/opt/hpcc/wheel` 仅有 `ht_exporter-3.10.2.6-py3-none-any.whl`；系统 `python3` 与 `/opt/conda` 的 Python 均 `ModuleNotFoundError: No module named 'torch'`。
- 因此本 skill 的版本矩阵、安装命令与兼容边界仍以 CN_V09 / CN_V03 / CN_V02 手册为依据，**尚未在本轮真机校准中验证**。在真机使用前，请先按 §1 获取并安装整套匹配的 wheel（或使用预装镜像），再执行验证命令；Python 版本以真机 `python3 --version` 为准并与 wheel 后缀匹配。
- 真机 `/opt/hpcc/tools` 下目前只有 `communication`、`cu-bridge`、`cut_stat`、`hccl`、`hcSanitizer` 等目录；若使用 `torch.utils.cpp_extension`，按 §1 检查 `/opt/hpcc/tools/cu-bridge/bin/cucc` 是否存在。

## 一、安装与验证（三者通用）

- 前置：X 系列 GPU + 驱动 + HTHPCC SDK（`/opt/hpcc`）；Python 版本必须匹配 wheel。
- wheel 来源：解压 `hpcc-pytorch${pytorch_version}-py${python_version}-${HPCC_version}-${arch}.tar.xz`，得到 `torch-*.whl`、`flash_attn-*.whl`、可选 `torchvision`/`torchaudio`/`apex`/`triton` wheel；也可直接用预装镜像。
- 通用安装：`python -m pip install <name>-*.whl`；卸载 `python -m pip uninstall torch|apex|triton`。

| 组件 | 版本矩阵 | 验证命令 |
|---|---|---|
| hcPyTorch | PyTorch 2.0.0 / 2.1.2 / 2.4.0 / 2.6.0，Python 3.8 / 3.10（2.6 仅 3.10） | `python -c "import torch; print(torch.ones(2).cuda())"` → `tensor([1., 1.], device='cuda:0')` |
| hcApex | hcApex 0.1，随 hcPyTorch 2.0.0 / 2.1.2 / 2.4.0 / 2.6.0 编译，Python 3.8 / 3.10 | `python -c "import apex"` |
| hcTriton | Triton 2.1.0 / 3.0.0，Python 3.8 / 3.10 | `python -c "import triton"` |

- 系统：hcPyTorch < 2.4.0 支持 Ubuntu 18/20/22、CentOS 8/9；>= 2.4.0 支持 Ubuntu 20/22、CentOS 8/9；x86_64 / Arm。
- **cu-bridge**：仅 PyTorch Extension / `torch.utils.cpp_extension` 需要；解压到 `/opt/hpcc/tools/`，检查 `/opt/hpcc/tools/cu-bridge/bin/cucc` 是否存在。它**不要求安装 CUDA Toolkit**。
- Docker 镜像已预装对应组件（例如 `htx201-torch2.0-py38-hc2.23.0.6-ubuntu20.04-x86_64.container.xz`），hcApex 依赖的 hcPyTorch 场景优先用镜像。

## 二、hcPyTorch 关键行为

### 1. 兼容范围
- 官方原生接口在 `torch`、`torch.nn`（含 Conv/RNN/Dropout、functional）、`torch.Tensor`/视图、`torch.amp`、`torch.autograd`、`torch.cuda` 的流/事件/显存/随机数、`torch.distributed`、`torch.optim`、`torch.fft/linalg/sparse`、`torch.profiler`、`torch.utils.data` 等章节标记为「支持」。
- `torch.cuda` **部分支持**：`get_arch_list()` 返回 `['sm_80']`；`get_device_capability()` 返回 `(8, 0)`；`get_gencode_flags()` 返回 `-gencode compute=compute_80,code=sm_80`；`get_device_name/properties` 返回 HTHPCC 设备实际信息（不是 NVIDIA 型号）。
- `torch.backends.cuda.sdp_kernel(...)`：文档注明**目前仅支持 `enable_math=True`**。
- `torch.cuda.nvtx`：支持 `mark` / `range_push` / `range_pop`；`jiterator._create_jit_fn` / `_create_multi_output_jit_fn` **不支持**。

### 2. 环境变量（默认值与本机差异）
| 变量 | 作用 |
|---|---|
| `PYTORCH_DEFAULT_NCHW` | 设置后，4D Tensor 从 CPU 搬运到 device 时**不再自动改为 `channels_last`(NHWC)**，恢复官方默认搬运行为。默认 hcPyTorch 会改 layout（为性能）。 |
| `TORCH_ALLOW_TF32_CUBLAS_OVERRIDE` | 设置后 `torch.backends.cuda.matmul.allow_tf32` 默认变为 `True`（原本默认 `False`）。 |
| `PYTORCH_ALLOW_CUDA_CUDNN_TF32` | 设置后 `torch.backends.cudnn.allow_tf32` 默认变为 `True`（原本默认 `False`）。 |

> 精度敏感任务保持 TF32 关闭；性能任务按需开启，并固定开关状态做对比。

### 3. PyTorch 精度对比工具（逐算子定位误差）
接口（来自 `hpcc_tools`）：
- `start_record(enabled=True, output_dir=..., record_level=2, record_stack=True, record_input=True, record_output=True, op_range=[], api_list=[], skip=0, process_group=None, ranks=[])`：开启记录。`record_level` 2/1/0 = 完整 Tensor / 摘要（dtype、shape、stride、max/min）/ 不 dump；`op_range` 为 `[起始, 结束]` 的前闭后开区间，元素形如 `torch.nn.Conv1d.6.fwd`，`None` 表示不限制该边界。
- `record(...)`：上下文管理器，参数同 `start_record`。
- `record_switch(enabled)`：运行中开关。
- `gen_report(dir0: str, dir1: str, output_dir: str = "./")`：比较两台设备（或 CPU）的 record 目录，生成 Excel：逐 Tensor 的 dtype/shape/最大最小值、`diff1`（相对误差）、`diff2`（标准差）及 Python 调用栈。

**流程**：device0（参考，CPU/CUDA）与 device1（HPCC）分别 record → `gen_report` 比较 → 误差大时调大 `skip` 粗定位、再降 `skip` 与缩小 `op_range` 精确定位到具体算子。`skip=10` 表示每 10 个 op 记一次。

**限制（避坑）**：
- 两次 record 必须算子数量与顺序一致；先消除随机性/算法差异干扰；分布式须在 `init_process_group` 之后启动。
- 只记录 Python 侧算子；一个 Python op 对应多个 C++ 算子时只记最后一个 C++ 输出；直接调 `torch._C._VariableFunctions` / `_TensorBase` 无法记录。
- 不支持：反向单独记录（必须带前向）、通信原语、`torch.jit.script` 的 ScriptModule/ScriptFunction、稀疏/量化/NestedTensor、`torch.Tensor.__getitem__`、部分原位算子（`setitem`、`_amp_foreach_non_finite_check_and_unscale_`）及 `torch.tensor/empty/empty_like/empty_strided/empty_quantized` 构造类；子进程/子线程不记录。
- 工具与 PyTorch 版本绑定；只能记 Python op，性能会下降且文件很大，预留磁盘。
- CUDA 侧使用需从 `torch-*.whl` 解压出 `hpcc_tools` 并拷到 `$(pip show torch | grep Location | awk '{print $2}')`。

## 三、hcApex 支持范围

当前发布为 hcApex 0.1，**以官方 Apex 兼容用法为目标但只支持部分接口**；文档列出的以下接口均为「支持」：
- `apex.fused_dense.FusedDense`
- `apex.transformer.functional.FusedScaleMaskSoftmax`
- `apex.transformer.functional.fused_apply_rotary_pos_emb` / `fused_apply_rotary_pos_emb_cached` / `fused_apply_rotary_pos_emb_thd`
- `apex.normalization.FusedLayerNorm` / `FusedRMSNorm` / `MixedFusedLayerNorm` / `MixedFusedRMSNorm`
- `apex.contrib.layer_norm.FastLayerNorm`

未列出的 Apex 接口不要假设已适配；先 `import apex` 后在目标机实测。

## 四、hcTriton 扩展与调优

- 基本用法与官方 Triton 兼容（大部分场景直接参考官方文档）。
- **`triton.Config` 的 `pipeline`**（仅 `triton.language.dot` 在 `for` 循环场景）：
  - `basic`：基本 pipeline；
  - `basic-prefetch`：在 basic 上增加数据预取，**寄存器压力更大**，用于缓解访存延迟；
  - `cpasync`：用 `cp.async` 从 global 直接拷到 shared，不经寄存器中转。
  - 写法差异：Triton 2.1 为 `triton.Config({...}, ..., pipeline="basic", ...)`；Triton 3.0 为 `triton.Config({... , 'pipeline': "basic", ...}, ...)`。
- **`triton.autotune` 结果持久化**：
  - `export TRITON_ENABLE_PERSISTENT_AUTOTUNE_CONFIGS=1`
  - 可选 `export TRITON_AUTOTUNE_CONFIG_PATH=<dir>`；默认存到 `$HOME/.triton/cache/configs`。
  - 后续运行优先读取缓存，跳过 tune 阶段。
- **`TRITON_DISABLE_SWIZZLE`**：默认 OFF；`=1` 关闭 shared memory swizzle（排查 bank conflict/正确性问题时可试）；`unset TRITON_DISABLE_SWIZZLE` 恢复。

## 五、常见坑

1. 把 `torch.cuda.*` 当作真实 CUDA：设备能力固定模拟 8.0，`get_device_name` 返回 HPCC 卡名；依赖 sm_90 特性或 CUDA 专属库的代码不能直接跑。
2. 没装 cu-bridge 却用 `torch.utils.cpp_extension` → 编译失败；装了 cu-bridge 不需要再装 CUDA Toolkit。
3. 升级 PyTorch/hcPyTorch 后混用旧 `hpcc_tools` 或旧 wheel → 版本必须成套匹配。
4. 4D Tensor 布局被默认改成 channels_last，导致与 CUDA 结果或自定义 kernel 的 layout 假设不一致 → 用 `PYTORCH_DEFAULT_NCHW` 固定。
5. TF32 默认关闭，但一旦设了 `TORCH_ALLOW_TF32_CUBLAS_OVERRIDE=1` 或 `PYTORCH_ALLOW_CUDA_CUDNN_TF32=1`，精度会变化，对比实验要统一环境。
6. 精度对比工具开了 skip 只能说明「区间内有误差」，不能定位到具体 op；最终需 `skip=0` 或缩小 `op_range`。
7. hcApex 仅保证文档列出的融合算子；Triton pipeline 的 `basic-prefetch` 可能因寄存器 pressure 反而变慢，需实测 autotune。

## 六、相关 skills

| 需求 | skill |
|---|---|
| C++ kernel、`<<<>>>`、线程模型 | `mars-hpcc-dev-cpp` / `mars-hpcc-dev-runtime` |
| 底层 hc* API 与同步语义 | `mars-hpcc-dev-runtime` |
| hcBLAS/hcDNN 等库 | `mars-hpcc-dev-libraries` |
| 多卡训练通信 | `mars-hpcc-dev-hccl` |
| HpccRT、vLLM、量化与部署 | `mars-hpcc-dev-apps` |
| 性能剖析与时间线 | `mars-hpcc-dev-profiling` |

## 待验证 / 已知缺口
- [ ] `torch.einsum` 3D 无批操作数在 hpcc 后端结果错误（超界 17×；matmul/bmm/4D/CPU 均正确；htPyTorch einsum lowering 缺口）——测试参考改用 matmul/bmm 规避；跨项目晋升计数 1/2（block-sparse KI-BSA-02；flash-moba 批同族互证待复核）；验证条件：einsum 3D vs matmul 对拍 + 后端修复后复验；来源：block-sparse-attn-mars
- [ ] masked-load 无 `other` 的尾块未定义面模式：厂商 Triton 核逐行保留形态中 `tl.load(mask=xmask)` 无 `other`——尾行（N%BLK≠0）归一化除零/未定义值入 Gram 求和，跨调用不确定（run1 vs run2 实证；池化/int8/尺度不受影响、公开面满块稳定）；凡「厂商 Triton 核逐行保留 + 尾块归一化/除法」形态项目应列为探针面；验证条件：尾块构造用例双跑对比；来源：spargeattention-mars KI-SP08
- [ ] hcPyTorch 默认 TensorExpr fuser 融合核引用 `mcr/hc_runtime.h`（SDK 无此头、正确前缀 `hcr/`）→ 融合编译失败；规避=关 texpr fuser；验证条件：融合核触发路径 + SDK 头文件修复后复验；来源：xformers-mars KI-XF-09
- [ ] hcTriton tl.trans 独立 store 路径缺口：上游规范 kernel（transpose 模式，`tl.trans(b)` 直接 store）在 mars 后端结果错乱；`tl.dot(a, tl.trans(b))` 操作数路径正常（rel 5.6e-07）；flagtree/triton-mars 双安装交叉实证为后端血统级缺口（非下游合并回归）；验证条件：hcTriton 版本 + transpose kernel 单测；来源：flagtree-mars KI-FT-01（xfail 跟踪 + diag_transpose_gap.py 诊断固化，缺口消失自动告警转支持）
- [ ] hcTriton bf16 tile 级 `tl.sum` lowering 缺口：MLIR→LLIR `unrealized_conversion_cast i16→bf16` 失败——bf16 tile 直接 `tl.sum` 编译失败（fp16 同构代码正常）；规避 = `tl.sum(x.to(tl.float32), axis=...)` fp32 累加（算子内绕行已实证）；验证条件：bf16 tl.sum 最小 kernel 真卡对拍 + 后端修复后复验；来源：flash-prefill-mars（ops-coverage 实证；新代码勿对 bf16 tile 直接 tl.sum）
- [ ] hcTriton `hpcc.shfl.sync` op 未注册（MLIR→LLIR 翻译层）——主登记在 `mars-hpcc-dev-cpp`「待验证 / 已知缺口」（跨项目 2/2 已晋升平台级：flash-kda + flash-linear-attention）；本技能跟踪 hcTriton 侧验证条件：触发边界最小 kernel 矩阵测绘（bf16/fp32 tile 乘积 feeding tl.trans/tl.dot 布局转换路径）

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
