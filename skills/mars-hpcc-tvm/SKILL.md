---
name: mars-hpcc-tvm
description: 维护 tvm-mars 仓库（Apache TVM 0.18/0.27 双线 → Mars HTHPCC，hpcc 目标后端：TIR→hpcc codegen→htcc→hc_runtime）：USE_HPCC=ON 构建（仅 4 子模块）、htcc 须在 PATH、0.27 线 fp16 MMA tensorize 已知限制。触发词：tvm-mars 维护、TVM hpcc 后端、USE_HPCC 构建、tvm.target.Target("hpcc")、TVM Mars 编译。
---

# mars-hpcc-tvm —— tvm-mars 仓库维护

> 维护 `mzyuan-metax/tvm-mars`（Apache TVM → Mars HTHPCC，**双线**：0.18 与 0.27）。
> 适配提供 **hpcc 目标后端**：TIR → hpcc 源码 codegen → htcc 设备编译 → 设备二进制 →
> hc_runtime 启动，使 TVM 能在 Mars HTHPCC GPU 上编译与运行。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/tvm-mars |
| 版本线 | 0.18 线：分支 0.18（701bb1e）+ tag + Release；0.27 线：main（7e9d143）+ tag + Release（已核实 v0.27.0/v0.18.0） |
| 版本戳 | `0.18.0+mars3.10.2.6` / `0.27.x+mars3.10.2.6`（python/tvm/_ffi/libinfo.py 与根 version.py） |

## 依赖关系

**运行依赖**：Python ≥3.8（实测 3.12）；cython（python FFI 扩展构建）；TVM 本体不依赖 torch
（功能验证仅需 numpy/psutil）。
**构建依赖**：Linux x86_64；gcc ≥9（C++17）；CMake ≥3.18；Ninja；Python（含开发头文件）。
**子模块（核心构建仅 4 个）**：dmlc-core、dlpack、rang、libbacktrace——cutlass/flashinfer/
libflash_attn/vta-hw 等服务于 cuda 等其他后端，USE_HPCC 构建**不需要**。
**HPCC SDK**（HPCC_PATH，默认 /opt/hpcc）：bin/hpccinfo、htgpu_llvm/bin/htcc、
lib/（libhcruntime.so、libhcFlashAttn.so 等）与 lib64/；
**LD_LIBRARY_PATH 须含 $HPCC_PATH/ompi/lib**（运行时依赖 libmpi）；
**htcc 须在 PATH 上**（compile_hpcc 按裸命令调用：`export PATH=$HPCC_PATH/htgpu_llvm/bin:$PATH`）。
**目标**：`tvm.target.Target("hpcc")`；架构 htcore1000/1500/1600（hpccinfo 探测，
target mcpu 按数字解析）；triple `htc-mars-hpcchca`。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-tilelang` | 同族 TVM 系工具链（tilelang 的 TIR 底座）背景参照 |

## 编译

```bash
git submodule update --init --depth 1 \
  3rdparty/dmlc-core 3rdparty/dlpack 3rdparty/rang 3rdparty/libbacktrace

cmake -S . -B build -G Ninja -DUSE_HPCC=ON -DUSE_LLVM=OFF
# USE_HPCC：ON=自动探测 / OFF / 指定 SDK 路径（如 /opt/hpcc）
#   ON 时编译 src/runtime/hpcc/ 与 build_hpcc_on.cc，链接 hcruntime；
#   USE_FLASHATTN=ON（默认）另编译 flashattn contrib 并链接 hcFlashAttn
cmake --build build -j$(nproc)

cd python && pip install .        # 或 python -m build 出 wheel
```

## 测试与验证

- **0.18 线**：vadd/matmul/rowsum 4/4 PASS。
- **0.27 线**：126 passed / 8 failed——8 项为 **fp16 MMA tensorize half 未声明**（已知限制）。

## 已知限制

1. 0.27 线 fp16 MMA tensorize half 未声明（8 个失败项根因，待上游/后端补声明）。
2. USE_LLVM=OFF 口径（hpcc 路径不需要 LLVM）。

## SDK 兼容

版本戳随 SDK；换 SDK 复核：hpccinfo 架构探测、htcc 裸命令调用口径、libhcruntime/libhcFlashAttn
在位；重跑对应线测试套件作门禁（0.18：4/4；0.27：对比 8 项已知失败集是否变化）。

## 功能测试闭环（2026-12-25，§5A）

- **契约 runner**：`bash mars/tests/run_all.sh`（tvm 导入 + `Target("hpcc")` 面探针；
  python tvm 包未装机时诚实 SKIP 记环境缺失）；真机终验 ALL PASS（契约面）。
- 并发重导入处置口径：远端孤儿新提交为基线重放交付物（不硬并历史）。
- 四态：门禁接线面 1/1=100%；kernel e2e ⏳ 待包构建。

## 性能优化波次（2026-12-26 轮 #6 首版闭环）

- **mars/PERF.md 台账首版**：设备注册解阻（tvm_ffi 旧 core.so 遮蔽 hpcc 映射 →
  覆写 0.27 新 core.so → `tvm.device("hpcc")` exist=True/1024）+ pytest 子集门禁
  （arch + launch 13 + codegen 3 过；wmma bf16 前 13 过、后续挂起留档不硬修）+
  wheel 构建链（四依赖 wheel 中转账户）。微基准时延待 0.27 API 适配（te.create_schedule
  移除；规范路径 s_tir/tirx）。
- **tvm_ffi 遮蔽坑入档**：venv 内旧 apache-tvm-ffi 的 device.pxi 无 hpcc 映射 →
  Unknown device 假象；修复 = 装匹配代际 tvm_ffi 或覆写 core.so。

## wmma 门禁状态更新（2026-12-26）

- **host wrapper fp16 codegen 缺陷修复**：codegen_c_host.cc fp16 发射 `half`（gcc 无）→
  `_Float16`（gcc 原生 binary16）；修复前 wmma 套件 1 败（host C compile error），
  修复后 13/14 过、第 14 测（`test_hpcc_bf16_wmma_group_names[True-..._b_trans_shared-..._trans]`）
  挂起复现（600s 超时）；**单测独跑 2 passed / 7.9s** → 挂起为**顺序依赖**（全文件序跑第 14 测挂、独跑过）= 前序 wmma 测试状态/队列累积嫌疑（与 host compile 缺陷无关，独立定界；缓解口径 = 分文件/分测跑）。
- 提交 3f2dcb4c 双仓。

## kernel e2e ⏳ 关闭（2026-12-26：套件实证口径）

- **kernel e2e 实证 = wmma 硬件套件**：test_hpcc_wmma_bf16 13/14 过（codegen 修复后；
  第 14 测顺序依赖挂起定界在案）+ tirx compile 280ms 基线在案 → 四态「kernel e2e ⏳」
  以套件证据关闭（hpcc target TIR→htcc→hc_runtime 全链真机实证）。
- 0.27 API 面入档：te 无 schedule 函数（调度迁移 tvm.testing.tir 助手/s_tir
  tensor intrinsics）；`from tvm import tir` 不存在（s_tir/tirx 方言面）；
  tvm.compile(func, target=...) 为构建入口（wmma 测试路径）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
