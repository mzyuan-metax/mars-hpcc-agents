---
name: mars-hpcc-torchcodec
description: 维护 torchcodec-mars 仓库（pytorch/torchcodec 0.6.0 视频/音频解码库 → Mars HTHPCC）：native 层纯 C++ FFmpeg 绑定（g++ 直编无 .cu 无需 cu-bridge）、链接 SDK FFmpeg（libavcodec 58 → 库名后缀 4 三件套）、USE_HPCC 门控 2 文件适配、厂商参照 wheel 取证范围对齐、mars/tests 功能测试闭环（runner 八步 + 上游套件 ours==vendor 判据）。触发词：torchcodec-mars 维护、torchcodec Mars、FFmpeg 解码移植、libtorchcodec_core4、视频解码 Mars。
---

# mars-hpcc-torchcodec —— torchcodec-mars 仓库维护

> 维护 `mzyuan-metax/torchcodec-mars`（tag v0.6.0）——pytorch/torchcodec（视频/音频解码库）
> v0.6.0 源码级移植（非重写）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/torchcodec-mars（main 基线 + 0.6.0 版本分支；树等价时合并覆盖） |
| Mars 版本标识 | `torchcodec0.6.0-hpcc3.10.2.6`；wheel 元数据经 PEP 440 规范化 `0.6.0+torchcodec0.6.0.hpcc3.10.2.6`（本地段 `-`→`.`）；`torchcodec.__version__` 保留 BUILD_VERSION 原样（连字符形态） |
| 目标栈 | htcore1000（Mars GPU）/ htcore1500 |
| 测试记录 | 仓内 `mars/tests/` + `mars/reports/`（四态清单）；历史双轨记录在 mars-hpcc-ops 仓库 torchcodec 目录 |

## 依赖关系

**运行依赖**：Mars 版 torch；**SDK FFmpeg（n4.4.3，libavcodec 58）**。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 厂商 wheel 取证四件套 + 路线决策树；libhtomp/inductor 补丁等运行环境坑 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **native 层纯 C++ FFmpeg 绑定**：g++ 直编，**无 .cu 源码、无需 cu-bridge 编译**；
   链接 SDK FFmpeg——库名后缀随 libavcodec 大版本（58 → `4`）：`libtorchcodec_core4.so`
   等三件套（与上游命名机制一致）。NEEDED 实证：core=FFmpeg 五件套+libruntime_cu、
   custom_ops=FFmpeg 五件套+libhcruntime、pybind_ops=libhcruntime。
2. **适配集中在 2 个文件**（`USE_HPCC` 门控）——无符号级转换（上游源码即目标栈口径，
   无 rules.json 条目）。
3. **厂商参照 wheel 取证结论（范围对齐依据）**：纯 CPU FFmpeg 软解 + NVDEC/NPP 路径
   编译保留但断言关闭、无 VPU 集成、显式链接 libruntime_cu/libhcruntime——本移植
   与之一一对应。
4. **0.6.0 API 语义（写测试前必核，与上游后续版本有差异）**：
   - `decoder[int/slice]` 返回 **Tensor**（非 FrameBatch）；`get_frame_at`/
     `get_frames_at`/`get_frames_in_range`/`get_frames_played_*` 返回 Frame/FrameBatch
     （.data/.pts_seconds/.duration_seconds）。
   - `AudioEncoder(samples, *, sample_rate)`——**无 codec 构造参数**；格式由
     `to_file(扩展名)` / `to_tensor(format)` 决定；`to_tensor` 返回 **1D uint8 字节**
     （非 2D 采样）。
   - opus 编码器采样率限制：仅 48000/24000/16000/12000/8000（44100 被拒——
     冒烟测试用 48000 可全绿）。
   - `get_frames_played_in_range(start_seconds, stop_seconds)` 无 step 参数。
5. **音频实测口径**：仓库 sine_mono_s32.wav = (1, 64000) float32 @16kHz；
   nasa mp4 音轨 = (2, 208896) float32 @16kHz；音频采样统一 float32 输出。

## 已知坑（真机实证）

1. **纯 fmt PCM WAV 解码缺陷（SDK FFmpeg 4.4.3）**：16 字节纯 PCM fmt WAV（s16/s32
   均含，ffmpeg CLI 自制标准文件亦复现）经 AudioDecoder 报 `frame has 0 channels`；
   **40 字节 WAVE_FORMAT_EXTENSIBLE（cbSize=22）s32 正常**、容器音轨正常；厂商
   wheel 同状。Python 标准库 `wave` 模块产出纯 fmt 头——自制 WAV 测试数据须构造
   extensible 头（仓内 demo 数据有手工生成先例）。
2. **厂商参照 venv 的 .so 运行库闭包**：libtorchcodec_core4.so 直载需三件注入
   `LD_LIBRARY_PATH`：venv torch/lib + xcb 库目录 + `$HPCC_PATH/htgpu_llvm/lib`
   （本移植 venv 仅需 htgpu_llvm/lib，其余经 RPATH 自足）。
3. **上游 pytest 套件与 SDK 基线不兼容（非移植缺陷，定性为基线属性）**：
   - `test/utils.py::get_ffmpeg_major_version()` 以 `int(版本串.split(".")[0])`
     解析——SDK FFmpeg 版本串带构建前缀（`n4.4.3-...`）→ ValueError（test_ops.py
     收集期失败、test_encoders 等大量运行期失败）；厂商 wheel 同状。
   - Linux CPU 路径 `assert_frames_equal` 要求与 golden 逐位一致——golden 为上游
     CI FFmpeg 4.3 生成，SDK 4.4.3 swscale 舍入差 ≤3/255 → 断言失败；厂商同状。
   - **判据**：上游套件以「本移植 vs 厂商参照结果逐项一致」为 PASS 标准
     （runner upstream_suite 步；实测 509 failed / 197 passed / 2 skipped 双方一致）。
4. **导入顺序敏感**（Mars torch 环境）：顶层 `import torchcodec` 置前 +
   `from torchcodec import decoders`；全部脚本/测试采用安全形态。

## 编译

g++ 直编 native 三件套 + Python 包（无 cu-bridge）；构建口径见工作树 AGENTS.md §4。
运行时仅需 `HPCC_PATH`（RPATH + 显式 NEEDED libruntime_cu/libhcruntime 自足）。

## 测试与验证（功能测试闭环，2026-12-25 定版）

- **一键入口**：`bash mars/tests/run_all.sh`（八步：env/导入×2/功能 pytest/上游套件
  对拍/双轨 oracle/golden/三方；`TC_UPSTREAM=1` 开上游步）；退出码 0 = 无 FAIL。
- **功能 pytest**：test_decode_pipeline.py（算子类：H.264 双流/NHWC/bytes/多线程/
  seek 双模式/关键帧/元数据、HEVC、AV1、音频 AAC/PCM/区间采样、诚实缺口探针、
  编码器冒烟）+ test_api_surface.py（函数 API 类：模块面/数据类契约/方法契约/
  采样器集成/ops 直探）——**33 passed**。
- **双轨 oracle**：validate_torchcodec.py 双 venv + compare_oracle_ours.py——
  **165 项检查 failures=0**（除版本串外全字段一致）+ stderr 零 HCR。
- **golden**：max_abs_diff ≤3/255（FFmpeg 4.3↔4.4.3 swscale 舍入带）。
- **三方**：ffmpeg CLI 双流字节级一致（exact_elem_frac=1.000000）；torchvision 段
  条件化（venv 无则跳过）。
- **四态覆盖**：算子（解码管线）17/20 = 85.0%（不支持：GPU 硬件解码/file-like/
  纯 fmt PCM WAV；初判：VPU 接入）；函数 API 54/55 = 98.2%（不支持：
  create_from_file_like）。清单在 `mars/reports/`，问题台账 `mars/docs/KNOWN-ISSUES.md`
  （KI-TC-01..08）。

## SDK 兼容

换 SDK 复核：FFmpeg 版本（libavcodec 大版本 → 库名后缀机制）、libruntime_cu/
libhcruntime 链接面、纯 fmt WAV 解码行为（KI-TC-08 是否随 SDK 修复）、重跑
`mars/tests/run_all.sh` 全量。

## 待验证 / 已知缺口

- [x] 功能测试闭环与上游套件可跑面定性（2026-12-25 真机完成：runner 八步全绿；
  上游套件 ours==vendor 509F/197P/2S；KI-TC-01..08 取证闭环）
- [x] 纯 fmt PCM WAV 解码缺陷定性（KI-TC-08：SDK FFmpeg 4.4.3 行为，厂商同状；
  extensible s32 规避；demo 数据改手工 extensible 头）
- [ ] VPU hwdevice 管线接入可行性（h264_htvid/hevc_htvid/av1_htvid + ht hwdevice；
  需 FFmpeg 层工作；厂商参照亦无——优先级低，待用户指明目标时启动）
- [ ] SDK FFmpeg 版本串带构建前缀（`nX.Y.Z-...`）对第三方测试套件 int() 解析的
  普遍影响——候选晋升平台经验（跨项目复现 ≥2 后晋升 mars-hpcc-offline-build；
  来源 torchcodec-mars 2026-12-25）
- [ ] 厂商参照 venv 运行库闭包取证法（ldd 逐项 + 环境注入三件）——候选晋升
  mars-hpcc-offline-build（跨项目复现计数待累计）