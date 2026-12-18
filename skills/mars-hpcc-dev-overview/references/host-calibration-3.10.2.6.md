# 真机环境校准：HTHPCC 3.10.2.6（2×Mars X201，离线）

> 校准时间：2026-12-17；真机：`<真机内网IP>`（用户 `test`，Ubuntu 22.04.5 LTS，内核 5.15.0-119，x86_64，完全离线）
> 校准范围：以真机实际安装的 **3.10.2.6** 为准，核对用户手册（CN_V02/V08 等）中的工具、运行时 API、库、框架与应用的可用性与版本差异。

## 1. 平台概况

| 项 | 实测值 |
|---|---|
| SDK 版本 | `3.10.2.6`（`/opt/hpcc/Version.txt`；`/opt/hpcc` 为软链 → `/opt/hpcc-3.10.2`） |
| 驱动/管理 | `ht-smi version: 3.100.2`（`/usr/bin/ht-smi`）；驱动目录 `/opt/htdriver`；`ht-smi` 显示 BIOS 1.38.5.0 |
| GPU | 2× **Mars X201**（`0000:8a:00.0`、`0000:8b:00.0`），每卡 65536 MiB（`hcDeviceProp.totalGlobalMem` = 68283269120 ≈ 63.6 GiB） |
| 编译器 | `htcc version 1.0.0 (a4e493749b)`，Target `x86_64-unknown-linux-gnu`，`InstalledDir=/opt/hpcc-3.10.2/htgpu_llvm/bin`；同目录有 `htfortran`、`flang-new`、`lld`、`llvm-*`、`mlir-*` |
| 设备节点 | `/dev/htcd` |
| 环境脚本 | `/etc/profile.d/hpcc.sh`：`HPCC_PATH=/opt/hpcc`、`PATH=$HPCC_PATH/bin:$HPCC_PATH/htgpu_llvm/bin:$PATH`、`LD_LIBRARY_PATH=$HPCC_PATH/lib:$HPCC_PATH/ompi/lib:${LD_LIBRARY_PATH:-}` |
| Runtime 版本 | `hcRuntimeGetVersion=3100`、`hcDriverGetVersion=3100`、`hcRuntimeGetFullVersion → (3100, branch=2, build=6)`；头文件 `#define HPCCRT_VERSION 3000` |
| 设备实测 | 104 MP、CC 10.0、warpSize=waveSize=64、每块共享 64 KiB、每块最多 1024 线程、每 SM 最多 2048 线程、L2 8 MiB、cooperativeLaunch=1、managedMemory=1、unifiedAddressing=1 |
| 机器现状 | 两个 vLLM Worker 进程常驻（每卡占用约 28 GiB 显存）；`ht-smi` 正常 |

> 同机还存在旧 `/opt/maca`（→ `/opt/maca-3.5.3`）；使用 HPCC 时以 `/opt/hpcc` 与 `HPCC_*` 环境为准，勿混用 Maca 环境变量/库路径。

## 2. 工具与样例（实测存在）

- `/opt/hpcc/bin`：`hpccinfo`、`hcTracer`（Version 3.10.2.6-45b5573）、`ht-diagease`、`ht-report`、`htvs`、`hcclras`、`htgdrcopy`、`mars-fabricmanager`、`hthpcc-sdk-install.sh`、若干 `get_*_info.*` 脚本。
- `/opt/hpcc/ffmpeg/bin`：`ffmpeg`、`ffprobe`（**直接运行缺系统库 `libxcb-shm.so.0`**，需补依赖）。
- `/opt/hpcc/samples`：
  - `0_Introduction`：`vectorAdd`、`vectorAdd_hcrtc`、`asyncExec`、`asyncMemcpy`、`asyncMemset`、`dynamicParallelism`、`graph`、`osccaCrypto`、`pinnedMemory`、`profilerScope`、`sharedMemory`、`simpleIPC`、`simpleMultiGpusProcess`、`singleProcessMultiGpus`、`soma`、`unifiedMemory`
  - `3_HPCC_Features`、`7_hcDNN_Libraries`、`8_hcBLAS_Libraries`、`9_hcFft_Libraries`、`10_hcSPARSE_Libraries`、`hccl_tests`、`Common`
- 样例编译模式（`make` 已验证）：`htcc -x hpcc -offload-arch native <src.cpp> -o <out> --hpcc-path=/opt/hpcc`

## 3. 真机编译/运行验证结果

| 验证项 | 结果 |
|---|---|
| `samples/0_Introduction/vectorAdd` | 编译通过、运行输出 `Test PASSED` / `HPCC Sample Done` |
| `samples/0_Introduction/dynamicParallelism` | 编译通过、运行输出 `dynamic parallelism test passed`（尽管 `hcDeviceProp.arch.hasDynamicParallelism == 0`） |
| 自写 `calib_check.cpp`（版本/设备属性/属性枚举/错误字符串/kernel 内 `warpSize`/`hcMemcpy3DPeerParms`） | 编译运行通过，详见 `mars-hpcc-dev-runtime/references/version-calibration-3.10.2.6.md` |
| `luid_test.cpp`（调用 `hcDeviceGetLuid`） | 编译通过、**链接失败**：`undefined reference to 'hcDeviceGetLuid'`（该符号未导出） |

## 4. 已安装库与组件清单

| 组件 | 真机 3.10.2.6 状态 |
|---|---|
| `libhcruntime.so` | 存在（639 个 `hc*` 导出符号；180/181 文档 API 已导出） |
| HCCL | `libhccl.so` + `hccl.h`（`HCCL_MAJOR=2, MINOR=30, PATCH=4` → **2.30.4**）；头文件 50 个 `hccl*` 函数（含 `*Ext`、`hcclCommSplit/Shrink/Finalize`、`hcclCommRegister`、`hcclGather/Scatter`、`hcclMemAlloc/Free` 等手册外接口） |
| 计算库 | `libhcblas.so`（HCBLAS 1.0）、`libhcdnn.so`（HCDNN 1.1.1）、`libhcfft.so`（1.0.0）、`libhcrand.so`（HCRAND 1.0.0）、`libhcsolver.so`（HCSOLVER 1.0.0）、`libhcsolverIt.so`、`libhcsolverMg.so`、`libhcsparse.so`、`libhcjpeg.so`、`libhctensor.so`、`libhctlassEx.so`、`libhcpti.so`、`libhtvpu.so`、`libhtshmem_host.so`、`libhcFlashAttn.so` |
| 剖析 | `libhcToolsExt.so`、`libhcToolsExt_lite.so`；`hcProfiler*` 12 个运行时 API 已导出 |
| 头文件目录 | `hcblas hcdnn hcdnnLt hcfft hcrand hcsolver hcsolverIt hcsparse hccub hcjpeg hcpti hctensor hctlass hctlassEx hcflashinfer hcmpp hckl htshmem htsml htkw hcr hccl hcc hcctrl` 等 + `cub/`、`cute/`、`thrust/` |
| **未安装** | `hcFaiss`、`hcEigen`、`hcDF`、`hcPy`（无对应头文件/库）；hcPyTorch/hcApex/hcTriton（无 torch，`/opt/hpcc/wheel` 仅 `ht_exporter-3.10.2.6-py3-none-any.whl`）；HpccRT/HpccConverter/HpccPrecision/HpccQuantizer/HpccRT-LLM/vLLM 适配/ModelZoo（无 `/opt/hpcc-ai`）；hcProfiler 独立工具/GUI 与 hcTracer-Viewer（Win 端另行获取） |
| Python | 系统 `python3` 与 `/opt/conda` 均未安装 torch；`ht_exporter-3.10.2.6` wheel 在 `/opt/hpcc/wheel` |

## 5. 各 skill 的校准结论（索引）

| Skill | 校准结论 | 详见 |
|---|---|---|
| `mars-hpcc-dev-runtime` | **181/181 文档 API 在 3.10.2.6 头文件存在**；180 个导出，`hcDeviceGetLuid` 未导出不可用；2 个签名更正（`hcMemcpy3DPeer*`）；274 个文档外 API 已分类归档；环境变量核对通过 | `references/version-calibration-3.10.2.6.md`、`references/api-3.10.2.6-not-in-doc.md` |
| `mars-hpcc-dev-cpp` | `htcc -x hpcc -offload-arch native` 可用；`warpSize=64` 实测；动态并行样例通过（arch 标志位不可靠）；X201 规格实测 | 本 skill `SKILL.md`「真机校准」 |
| `mars-hpcc-dev-libraries` | 14 个库中 10 个已安装（hcBLAS/hcDNN/hcFFT/hcRAND/hcSOLVER/hcSolverIT/hcSPARSE/hcJPEG/hcCUB(头)/hcThrust(头)）；hcFaiss/hcEigen/hcDF/hcPy 未安装 | 本 skill `SKILL.md`「真机校准」 |
| `mars-hpcc-dev-hccl` | 2.30.4 安装；50 个头文件函数，手册外新增 `*Ext`、comm split/register、gather/scatter、mem alloc 等 25 个 | 本 skill `SKILL.md`「真机校准」 |
| `mars-hpcc-dev-overview` | 平台/工具/样例清单已核对；ffmpeg 缺 `libxcb-shm.so.0`；`/opt/hpcc`→`/opt/hpcc-3.10.2` | 本文件 + `SKILL.md` |
| `mars-hpcc-dev-profiling` | `hcTracer` 3.10.2.6 可用；`libhcToolsExt.so` 存在；`hcProfiler*` API 导出；hcProfiler GUI 未在真机 | 本 skill `SKILL.md`「真机校准」 |
| `mars-hpcc-dev-frameworks` | 真机无 torch / wheel，本轮无法校准，仍以手册为准 | 本 skill `SKILL.md`「真机校准状态」 |
| `mars-hpcc-dev-apps` | 无 HpccRT 等推理套件；VPU 库/头存在未跑链路；FFmpeg 缺运行库；`htfortran` 存在；无 torch | 本 skill `SKILL.md`「真机校准状态」 |

## 6. 复现/重新校准

```bash
ssh test@<真机内网IP>            # 凭据由使用者按会话提供，不写入仓库
source /etc/profile.d/hpcc.sh
cat /opt/hpcc/Version.txt        # 3.10.2.6
htcc --version | head -2
ht-smi | head -25
# 运行时 API 导出符号核对
nm -D --defined-only /opt/hpcc/lib/libhcruntime.so | awk '$2=="T"{print $3}' | sort -u > /tmp/hcruntime_syms.txt
# 版控校准程序
htcc -x hpcc -offload-arch native scripts/calib_check.cpp -o calib_check --hpcc-path=/opt/hpcc && ./calib_check
```
