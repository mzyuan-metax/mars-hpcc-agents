---
name: mars-hpcc-onnxruntime
description: 维护 onnxruntime-mars 仓库（ONNX Runtime 1.12.0 → Mars HTHPCC）：CUDA EP 经 cu-bridge 编译 + 新增 HPCC 契约面（HPCCExecutionProvider/OrtHPCCProviderOptions/AppendExecutionProvider_HPCC）、HPCC EP 复用上游 CUDA EP 实现零改动、第三方依赖离线本地化（pybind11/abseil）、功能测试闭环（run_all.sh 六步 61/61 + 契约面 14/14 + custom.op C++ 双验证）。触发词：onnxruntime-mars 维护、ONNX Runtime Mars、HPCCExecutionProvider、OrtHPCCProviderOptions、ORT EP 移植。
---

# mars-hpcc-onnxruntime —— onnxruntime-mars 仓库维护

> 维护 `mzyuan-metax/onnxruntime-mars`（tag/Release v1.12.0）——ONNX Runtime
> （microsoft/onnxruntime，推理运行时 + EP 架构）→ Mars HTHPCC。
> 上游 v1.12.0 源码直移 + 构建系统适配 + **HPCC 契约面新增**。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/onnxruntime-mars（main 基线 + 1.12.0 版本分支） |
| Mars 版本标识 | `onnxruntime1.12.0-hpcc3.10.2.6`（VERSION_NUMBER）；wheel 本地段经 PEP 440 规范化 `+onnxruntime1.12.0.hpcc3.10.2.6`（pip install 实测可解析） |
| 目标栈 | htcore1000 |
| 工作树 | dsh-space `onnxruntime-mars-work/push-tree/` |

## 依赖关系

**构建依赖**：HPCC SDK（htcc/cu-bridge）；第三方依赖**离线本地化**：
pybind11 v2.6.2、abseil 20211102.0。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真机构建方法论 |
| `mars-hpcc-dev-apps` | HpccRT/ONNX Runtime + HpccEP 应用面背景 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（契约面设计——核心）

1. **HPCC EP 复用上游 CUDA EP 实现**：`core/providers/cuda/` 内部分区/融合/内存池
   逻辑**零改动**（内部 EP 名仍为 `CUDAExecutionProvider`），对外以 HPCC 名注册与暴露。
2. **契约面挂载点**（新增 HPCC 名的位置）：
   - `provider_bridge_ort.cc`：`OrtSessionOptionsAppendExecutionProvider_HPCC`；
   - `provider_registration.cc`：按名注册分支 + 枚举名解析；
   - `onnxruntime_c_api.cc` + `onnxruntime_c_api.h`：`OrtHPCCProviderOptions` 结构 + C API；
   - `constants.h` + `provider_api.h`：EP 名常量 `kHpccExecutionProvider`
     （**两处定义**，与上游 `kCudaExecutionProvider` 同模式，缺一即编译错误）；
   - `onnxruntime_pybind_state.cc`：Python `providers=[...]` 分发（HPCC 分支复用 CUDA 工厂）；
   - `cuda/symbols.txt`：主库导出符号表（含 AppendExecutionProvider_HPCC）；
   - `get_execution_providers.cc`：可用 EP 列表（HPCC 条目 USE_CUDA 门控）。
3. **编译链**：CUDA EP 经 cu-bridge（nvcc→cucc→htcc）与 CUDA 命名兼容层编译到 Mars GPU。

## 编译

离线真机构建（cu-bridge 链）；第三方依赖离线本地化（pybind11/abseil 源码包）；
构建口径见工作树 AGENTS.md §4。

## 测试与验证

功能测试闭环（2026-12-25，§5A 五类覆盖，本项目涉及**函数 API** 类——HPCC EP
复用上游 CUDA EP 零改动，无自有算子面，算子类不写占位）：

- **一键 runner**：`bash mars/tests/run_all.sh`（GPU1 + flock + HPCC_PATH 自动
  export + 报告落盘 /tmp；六步 t01 env 探针 → t02 EP 契约 → t03 provider
  options → t04 e2e 对拍 → t05 核心 API → t06 custom.op）。
- **终验 61/61 ALL PASS**（2026-12-25）：EP 注册/枚举/分发 12、provider
  options 设置+回读+导出符号 15、CPU vs HPCC 对拍 7（add diff=0、INT8 QDQ
  code 级 parity diff=0、gemm TF32 累加域 ~1e-3 cos=1）、核心 API 16、
  custom.op 3（C++ 注册数值 + AppendExecutionProvider_HPCC C++ 会话 + stderr 门禁）。
- **四态清单**：HPCC 契约面 **14/14=100%**；扩展保留字段面 0/11（厂商图编译
  no-op，契约兼容接受）；BF16 端到端 ⏳（ORT 1.12 Python 绑定局限，C API 枚举
  在位）不计分母；摘要 `mars/reports/`、逐项 `mars/docs/`。
- **特征化口径**：get_providers 显示内部 EP 名（CUDAExecutionProvider）+ CPU
  回退 = 文档化契约（KI-ORT-01）；保留字段 Python dict 路径拒绝（上游 1.12
  FromProviderOptions 拒未知键；整型字段仅 C 结构体路径）。
- **测试侧修复经验**：INT8 QDQ 图须 scale-only + 零点位 int8 dtype（float
  零点 = 类型错误，CPU EP InvalidGraph）；cos_min=1.0 过严（浮点余弦
  0.9999999 显示 1.000000）——精确性由 atol/rtol 项承载。
- e2e 全尺寸模型结论（resnet50/vgg16/yolov5/unet/bert）见仓内 AGENTS.md §6。

## 更新说明

- v1.12.0（12-21 发布）：上游源码直移 + 构建适配 + HPCC 契约面；发布时曾按旧描述模板
  带 GPU 型号，已按 §9.17 教训二次修正（发布前必须重载技能）。

## SDK 兼容

cu-bridge 编译面随 SDK 升级复核；契约面（HPCC 名注册/导出符号）为自有 API，
跨 SDK 稳定；换 SDK 重跑 EP 注册 + 推理验证。

## 性能优化波次（2026-12-26 轮 #13 闭环 CPU EP 面）

- **mars/PERF.md 在位**（push-tree 克隆提交）：CPU EP 面基线 test_add session
  7.4 ms / run 6.4 µs、test_add_dyn 8.5 / 5.1 µs（venv-ort，ort 1.12.0）。
- **bf16/fp16 MatMul CPU EP NOT_IMPLEMENTED 口径入档**（ORT 1.12 实测）——混合精度
  matmul 面必须走 HPCC EP 或消费方软件 GEMM 路径；HPCC EP 面待驱动态恢复补录。
- 复现：`source ort-port/env.sh && python mars/benchmarks/mars_perf.py`。

## bf16 面定界（2026-12-26 探针）

- **bf16 MatMul 双 EP 均不支持（已知限制定界）**：CPU EP = NOT_IMPLEMENTED
  （MatMul bf16 kernel 缺失）；HPCC EP = `Numpy_type 256 can't be converted to
  MLDataType`（ORT 1.12 numpy-IO 路径不识别 ml_dtypes bf16）。torch-IOBinding
  路径未探（venv-ort 无 torch）= 后续候选；ORt 升级候选。BF16 ⏳ 转已知限制。

## 待验证 / 已知缺口

- [x] **功能测试闭环（2026-12-25）**：runner 六步 61/61 ALL PASS；契约面
  14/14=100%；TF32 累加域特征与 cupy KI-CUPY-01 跨项目互证（晋升计数 +1：
  「平台 fp32 GEMM=TF32 级，对拍须 TF32 域容差或 fp64 严格口径」——cupy /
  tilelang / onnxruntime 三项目同型，达 ≥2 晋升门槛，候选入
  mars-hpcc-dev-frameworks 缺口队列）。
- [ ] BF16 端到端：C API 路径构造 bf16 tensor（ORT 1.12 Python 绑定局限；
  ONNX_TENSOR_ELEMENT_DATA_TYPE_BFLOAT16 枚举在位）。
- [ ] NCCL 多卡集合 / CUDA Graph / 设备显存 IOBinding 未验证路径（按需）。
- [ ] 审计误报库经验：上游 ORT 树 upsample.cc 插值变量名 X211/X221/X212 触发
  X 系型号检查、csharp/readme.md dotnet SDK 版本号触发 README SDK 检查——
  大型上游树审计的已知误报面（定性入库，不改上游原文）。
