---
name: mars-hpcc-onnxruntime
description: 维护 onnxruntime-mars 仓库（ONNX Runtime 1.12.0 → Mars HTHPCC）：CUDA EP 经 cu-bridge 编译 + 新增 HPCC 契约面（HPCCExecutionProvider/OrtHPCCProviderOptions/AppendExecutionProvider_HPCC）、HPCC EP 复用上游 CUDA EP 实现零改动、第三方依赖离线本地化（pybind11/abseil）。触发词：onnxruntime-mars 维护、ONNX Runtime Mars、HPCCExecutionProvider、OrtHPCCProviderOptions、ORT EP 移植。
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

- EP 注册核验：`ort.get_available_providers()` 含 HPCC 条目；
- `providers=['HPCCExecutionProvider']`（或 C API Append..._HPCC）会话创建 + 推理；
- custom.op 示例路径验证。

## 更新说明

- v1.12.0（12-21 发布）：上游源码直移 + 构建适配 + HPCC 契约面；发布时曾按旧描述模板
  带 GPU 型号，已按 §9.17 教训二次修正（发布前必须重载技能）。

## SDK 兼容

cu-bridge 编译面随 SDK 升级复核；契约面（HPCC 名注册/导出符号）为自有 API，
跨 SDK 稳定；换 SDK 重跑 EP 注册 + 推理验证。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
