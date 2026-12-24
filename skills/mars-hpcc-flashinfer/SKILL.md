---
name: mars-hpcc-flashinfer
description: 维护 flashinfer-mars 仓库（FlashInfer LLM 推理内核库 0.2.6 → Mars HTHPCC）：CUTLASS→hcTlass 替换、cpp_extension FFI→tvm-ffi、nvcc→cucc→htcc 编译链、htcore 多架构 AOT fatbin（*_htcore1000/1500.cuh 原生 kernel 头）、attention 主路径 fa2 后端。触发词：flashinfer-mars 维护、FlashInfer Mars、推理内核库移植、hcTlass 替换、tvm-ffi FFI、AOT fatbin 多架构。
---

# mars-hpcc-flashinfer —— flashinfer-mars 仓库维护

> 维护 `mzyuan-metax/flashinfer-mars`（tag v0.2.6）——FlashInfer（LLM 推理内核库：
> 注意力/fused-MoE/采样）以上游 v0.2.6 为基线的源码移植，非二进制重打包。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/flashinfer-mars（main 基线 + 0.2.6 版本分支；tag v0.2.6） |
| Mars 版本标识 | `flashinfer0.2.6-hpcc3.10.2.6`（version.txt） |
| wheel | `flashinfer-0.2.6+flashinfer0.2.6.hpcc3.10.2.6-cp312-...whl` |
| 目标栈 | htcore1000/1500/1600（AOT fatbin 多架构；X201=htcore1000、X203=htcore1500） |
| 工作树 | dsh-space `flashinfer-mars-repo/` |

## 依赖关系

**运行依赖**：Mars 版 torch；**apache-tvm-ffi**（FFI 运行时，tvm_ffi.load_module 加载
AOT/JIT 产物）；hcTlass（3rdparty/hcTlass/ 内置）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-convert` | 转换 CLI（scan/apply/verify） |
| `mars-hpcc-offline-build` | 离线真机构建（cu-bridge 包装、venv、真卡验证） |
| `mars-hpcc-github` | 发布规范（孤儿单提交、禁串审计、README/AGENTS 模板） |
| `mars-hpcc-tilelang` | tvm-ffi 生态背景（同源 TVM FFI 机制） |

## 移植经验（核心适配四件）

1. **CUTLASS → hcTlass**（HPCC CUTLASS 端口，`3rdparty/hcTlass/`）。
2. **torch.utils.cpp_extension pybind FFI → tvm-ffi**（`apache-tvm-ffi` 运行时依赖，
   `tvm_ffi.load_module` 加载 AOT/JIT 产物）。
3. **编译链 nvcc → cucc → htcc**（cu-bridge）；设备端宏 `USE_HPCC`、
   `-D__FAST_HALF_CVT__`、`-mllvm -marsgpu-disable-bsm-offset=0` 等由 JIT/AOT 公共
   flags 注入（`flashinfer/jit/core.py`）。
4. **内核按 htcore 架构实例化**：`*_htcore1000.cuh` / `*_htcore1500.cuh` 等原生 kernel 头；
   **attention 主路径为 fa2 后端**（无 sm90/fa3 路径）。

## 编译

cu-bridge 链 + AOT fatbin 多架构（htcc）；构建口径见工作树 AGENTS.md §4。

## 测试与验证

- 真机功能验证（注意力/fused-MoE/采样内核面）；构建说明 README、注意事项与已知限制 AGENTS.md。
- Release 附件为预编译 wheel（fi-release-notes 口径）。

## SDK 兼容

AOT fatbin 按 htcore 世代编译（1000/1500/1600）——换 SDK/新 GPU 世代需补对应架构实例化；
tvm-ffi 版本与 hcTlass 面随 SDK 升级复核。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
