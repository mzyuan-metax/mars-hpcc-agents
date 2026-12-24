---
name: mars-hpcc-torchaudio
description: 维护 torchaudio-mars 仓库（pytorch/audio 2.4.1 → Mars HTHPCC）：sox 链接 stub 陷阱（运行需环境真实 libsox.so）、cmake 4.x USE_OPENMP=0、TORCHAUDIO_SOX_SRC_DIR 离线构建、CUCTC GPU 解码对拍验证（9 类用例 + nbest>1 上游缺陷定界）、运行环境三件固化（真实 libsox/xcb 库/libhtomp）、mars/tests 功能测试闭环与上游套件可跑面。触发词：torchaudio-mars 维护、torchaudio Mars 编译、CUCTC 解码、libsox stub、torio ffmpeg、torchaudio 功能测试。
---

# mars-hpcc-torchaudio —— torchaudio-mars 仓库维护

> 维护 `mzyuan-metax/torchaudio-mars`（pytorch/audio 2.4.1 → Mars HTHPCC）。
> 仅 2 处构建辅助脚本改动，其余上游原样。
> 详细指南见 mars-hpcc-agents 仓库 `hpcc-ai/torchaudio-mars/README.md`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/torchaudio-mars |
| 发布 | Release v2.4.1 |
| wheel | `torchaudio-2.4.1+mars<SDK版本>torch<torch版本>-cp312-...whl`（8 个 .so + 独立 torio 包） |
| 版本后缀 | `AUDIO_BUILD_HPCC_VERSION="<SDK版本>torch<torch版本>"` |
| 分支 | main（上游 main 基线+适配）+ 2.4.1（版本分支）；README 中英双版仅 main |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（基线 2.13 线）；Python 3.12 venv；sox effects/io
后端需环境真实 `libsox.so`（见移植经验 2）。
**构建依赖**：HPCC SDK（htcc/cu-bridge 含 cmake_hpcc/make_hpcc/ninja_hpcc 包装器、
`ffmpeg/` torio 后端）；cmake ≥3.15（**4.x 需 USE_OPENMP=0**）、ninja；
可选 sox-14.4.2 源码（离线）。
**测试依赖**（上游套件子集）：pytest/expecttest/parameterized（离线 wheelhouse）；
sox CLI（环境 sox 源码构建产物 `src/sox` 补 PATH 作 oracle）。
**技能依赖**：`mars-hpcc-offline-build`（离线底座）、`mars-hpcc-github`（发布规范）、
`mars-hpcc-audit`（审计门禁）、`mars-hpcc-dev-libraries`（算子库背景）。

## 移植经验（相对上游的改动）

1. **`tools/setup_helpers/extension.py` 两处**（仅有的源码级改动）：
   - `CUDA_HOME` → `-DCUDA_TOOLKIT_INCLUDE`：`enable_language(CUDA)` 不把 CUDA include 目录
     传给 CXX 目标，而 TorchAudioHelper.cmake 依赖该变量；
   - `TORCHAUDIO_SOX_SRC_DIR` → `-DFETCHCONTENT_SOURCE_DIR_SOX_SRC`：离线跳过 sox 网络下载。
2. **sox stub 陷阱（重要）**：仓库内 `third_party/sox/` 的 `libsox.so` 是**仅用于链接的 stub**
   （全部函数返回 -1/NULL），运行时调用会段错误。**sox effects 与 sox io 后端需要环境提供真实
   `libsox.so`**（用与头文件同版本的 sox 源码 `./configure && make`，取 `src/.libs/libsox.so.*`
   复制/链接为 libsox.so 放 LD_LIBRARY_PATH 或 torchaudio/lib/）。官方发行 wheel 同样依赖环境 libsox。
   **真实库行为判据**：gain -6dB 效应幅值比 ≈0.5 且输出有限（stub 会异常/异常值）——已固化为
   `mars/tests/test_env_probe.py` 探针。
3. **OpenMP 关闭**：cmake 4.x 下 `USE_OPENMP=0`——FindOpenMP 的 CUDA 探测与 cucc 不兼容；
   CPU kernel 无 OpenMP 并行（torch 侧并行不受影响）。

## 运行环境三件（2026-12-25 功能测试固化，env_mars.sh 自动探测）

torchaudio 导入/运行链除 torch 外依赖环境三件，缺一即整套测试失败：

1. **真实 libsox.so**（stub 陷阱，见移植经验 2）——sox 源码构建产物置 LD_LIBRARY_PATH；
2. **SDK ffmpeg 库 + xcb 库**——`_torio_ffmpeg.so` 链接 SDK libav*（58/56/7 系列），且经
   libavdevice 依赖 `libxcb-shm.so.0` 等 xcb 库；缺失症状 `Failed to initialize FFmpeg
   extension. Tried versions: ['6','5','4','']`（DEBUG 日志见 xcb 缺失）。SDK ffmpeg CLI
   亦缺 xcb 库（与 whisperx-mars 同源坑）；
3. **libhtomp.so**——实在 `$HPCC_PATH/htgpu_llvm/lib`；非交互 shell 不读 profile.d →
   须显式 LD_LIBRARY_PATH。

`mars/tests/env_mars.sh` 固化全部路径探测（HPCC_PATH 自动 export、venv 探测、sox/xcb/
sox CLI 候选目录、GPU 锁），测试/运行前 source 即可。

## 编译

```bash
export HPCC_PATH=/opt/hpcc HPCC_CLANG_PATH=$HPCC_PATH/htgpu_llvm/bin
export CUCC_CMAKE_ENTRY=2 CUCC_TARGETS=htcore1000
export FFMPEG_ROOT=$HPCC_PATH/ffmpeg/ CUDA_HOME=$HPCC_PATH/tools/cu-bridge
export USE_OPENMP=0
export PATH=$VIRTUAL_ENV/bin:$HPCC_PATH/ffmpeg/bin:$HPCC_PATH/tools/cu-bridge/tools:$HPCC_PATH/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ffmpeg/lib:$HPCC_PATH/ffmpeg/thirdparty/lib:$HPCC_PATH/htgpu_llvm/lib:$HPCC_PATH/lib:$HPCC_PATH/ompi/lib:$VIRTUAL_ENV/lib/python3.12/site-packages/torch/lib:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3 MAX_JOBS=32
export AUDIO_BUILD_HPCC_VERSION="<SDK版本>torch<torch版本>"
export TORCHAUDIO_SOX_SRC_DIR=/path/to/sox-14.4.2   # 离线必须
python setup.py bdist_wheel
# 产物 8 个 .so：_torchaudio / _torchaudio_sox / libctc_prefix_decoder / libtorchaudio /
# libtorchaudio_sox / pybind11_prefixctc / _torio_ffmpeg / libtorio_ffmpeg（后两个在 torio 包）
```

## 测试与验证（mars/tests 功能测试闭环）

**一键入口**：`bash mars/tests/run_all.sh`（TA_BENCH=1 追加 CUCTC 吞吐基准）；
上游套件子集：`bash mars/tests/run_upstream.sh`（TA_UPSTREAM_GPU=1 追加 GPU 子集）。
GPU 模块经 `flock -w 7200 /home/test/.gpu-test.lock` 排队 + GPU1 钉卡；
runner 相对路径自检（`$HERE/../..` 必须是仓库根）+ 改动后必实跑（§5A 门禁）。

**模块与判过**（2026-12-25 真机全过，run 8 overall PASS）：

| 模块 | 判过标准 |
|---|---|
| test_env_probe | 版本 mars 标识；扩展加载；**libsox 行为探测=REAL**；torio 扩展可初始化 |
| test_cuctc（GPU） | 9 类用例 GPU token 序列 == 纯 torch 贪心参考（回归基线/最小词表/结构化多 batch/全 blank/变长/重复合并/nbest 面/长序列/blank_skip_threshold） |
| test_io | wav 双后端往返 <1e-4；int16 量化界；切片逐位；多声道；torio flac 读回 <1e-3、aac/ogg 写；StreamReader 帧数 ±10%；mp3 面探测 |
| test_sox_effects | speed 采样率换算/gain 幅值比/reverse 逐样本/链/多声道/文件路径/错误面（无真实 libsox 全组条件跳过） |
| test_ops_cpu | kaldi 6 项 + functional 40 项 + transforms 11 项深度断言（linalg 族 5 项平台约束条件跳过） |
| test_api_surface | API 面清点分级 DEEP/SURFACE/GAP/ENV_LIMITED（输出 [API] 行供报告解析） |

**覆盖率结论**（四态清单 mars/reports/）：算子 61/66=92.4%（5 项 linalg 族平台约束
不支持）；函数 API 118/124=95.2%（6 项不支持原因具体；65 项环境受限不计分母）。

**上游套件可跑面**（run_upstream.sh，真机实证合计通过 3169 项，零项归因移植缺陷）：
- 可跑：functional/autograd/transforms/io/sox_effect（sox CLI oracle 322/330）/utils/
  backend（sox 面）/cuda_ctc_decoder_test（GPU 3/3）；
- 环境受限 skip/失败归因：kaldi 二进制 oracle 缺失（compliance ~1250 skip）、
  soundfile 依赖缺失（backend 2144 fail）、平台 torch 无 CPU LAPACK/MAGMA
  （linalg 族 ~89 fail）、编码面（apply_codec flac/mp3 + sox 格式库 ~154 fail）、
  GPU 严格容差（lfilter/convolve(1D)/preemp assertEqual ~20 fail，GPU-CPU 相对差
  1e-4~1e-3，fftconvolve/batch 路径一致）；
- 测试依赖离线装法：`pip install --no-index --find-links <wheelhouse> pytest
  expecttest parameterized`（wheelhouse 备料见 mars/ENV.md）。

**存档脚本**：`CUDA_VISIBLE_DEVICES=1 python test_torchaudio_mars.py`（6 项判据，
真卡全过；sox 项需环境真实 libsox.so）。

## 已知边界与平台约束（2026-12-25 定界）

1. sox effects/io 依赖环境真实 libsox.so（仓内 stub）；本环境 sox 构建无
   FLAC/lame 格式库 → sox 后端 flac/mp3 不可用（wav/aiff/voc 内建格式正常）；
   torio ffmpeg 路径 flac/aac/ogg 可用、**mp3 编码器缺失**（SDK ffmpeg 无 libmp3lame）。
2. 视频解码扩展（pyav/torchcodec 后端）未构建（构建机无对应依赖）。
3. libsox 分发策略待定。
4. **平台 torch CPU 无 LAPACK**（GPU eig 需 MAGMA，构建未含）→ frechet_distance/
   rtf_evd/rtf_power/mvdr_weights_* 不可用（平台约束，非移植缺口）。
5. **CUCTC nbest>1 上游缺陷**：`_cuda_ctc_decoder.py` 对每样本无条件取 range(nbest)
   个假设，有效假设数 < nbest 时 IndexError（上游测试仅 nbest=1 未覆盖该路径）。
   **nbest=1 为推荐口径**；移植保真不修上游。
6. **griffinlim 重建保真低**且迭代不稳定（形状/有限性/batch 一致性正常；440Hz 正弦
   corr 0.09~0.41 随 n_iter 波动）——高保真谱重建用 inverse_spectrogram（相位已知时
   corr 0.99999994）。待深挖（平台 torch stft/istft 与 GL 迭代交互）。
7. **GPU 严格容差面**：lfilter/convolve(1D)/preemp-deemp GPU 路径与 CPU 参考相对差
   1e-4~1e-3（上游 assertEqual 级测试不过）；fftconvolve（5e-7）/batch convolve（0.0）
   一致。精度敏感调用方须知悉。
8. CPU 参考解码器 ctc_decoder 依赖 flashlight-text（环境未提供）→ 对拍参考为纯 torch
   贪心实现。
9. soundfile 后端不可用（无 libsndfile/离线 wheel）；kaldi_io 需 ark/scp 资产；
   datasets/pipelines/utils.download 需网络。

## SDK 兼容

换 SDK 复核：① cu-bridge cmake_hpcc/make_hpcc/ninja_hpcc 包装器；② ffmpeg/ 目录结构
（含 libav* soname 系列与 xcb 依赖面）；③ AUDIO_BUILD_HPCC_VERSION 随新 SDK 更新；
④ 重跑 `bash mars/tests/run_all.sh` 全量（CUCTC 一致性为核心判据）+
`run_upstream.sh` 子集；⑤ 运行环境三件复核（真实 libsox/xcb/libhtomp 路径）。

## 待验证 / 已知缺口

- [x] ~~CUCTC GPU 解码对拍~~：2026-12-25 扩展至 9 类用例真卡全过（GPU1 钉卡，
  vs 纯 torch 贪心参考 token 序列完全一致）；nbest>1 上游缺陷定界（KI-TA-12）。
- [x] ~~sox 路径行为~~：真实 libsox 下 speed/gain/reverse/链/文件路径全过；上游
  sox_effect 套件经 sox CLI oracle 322/330（8 失败=sox flac/vorbis 格式库缺口）。
- [x] ~~运行环境口径~~：三件固化（真实 libsox 行为判据/xcb 库/libhtomp），
  env_mars.sh 自动探测；torio flac/aac/ogg 写读回验证。
- [ ] griffinlim 重建保真低的根因深挖（平台 torch stft/istft 与 GL 迭代交互假设
  待证；验证条件：对照上游 torch 版本跑同用例）——涉及版本：2.4.1 + torch 2.13 线。
- [ ] mp3 编码面补齐可行性（离线引入 libmp3lame 重建 sox/ffmpeg 的依赖可得性）
  ——涉及版本：环境构建面。
- [ ] GPU 严格容差面（lfilter/convolve(1D) 1e-4~1e-3）是否属可接受精度需与
  上游/平台口径对齐（验证条件：fp64 对照或上游 NVIDIA 卡同用例基线）。
- [ ] 跨项目复现候选（≥2 项目晋升口径）：libsox 真实库行为判据（torchaudio/
  whisperx 已现）、torio/xcb 库依赖（torchaudio/torchcodec/whisperx 同源）——
  复现计数待 mars-hpcc-agents CHANGELOG 追踪。
