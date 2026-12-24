---
name: mars-hpcc-torchaudio
description: 维护 torchaudio-mars 仓库（pytorch/audio 2.4.1 → Mars HTHPCC）：sox 链接 stub 陷阱（运行需环境真实 libsox.so）、cmake 4.x USE_OPENMP=0、TORCHAUDIO_SOX_SRC_DIR 离线构建、CUCTC GPU 解码对拍验证。触发词：torchaudio-mars 维护、torchaudio Mars 编译、CUCTC 解码、libsox stub、torio ffmpeg。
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
| wheel | `torchaudio-2.4.1+mars<SDK版本>torch<torch版本>-cp312-...whl`（8 个 .so） |
| 版本后缀 | `AUDIO_BUILD_HPCC_VERSION="<SDK版本>torch<torch版本>"` |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（基线 2.13+mars）；Python 3.12 venv；sox effects/io 后端
需环境真实 `libsox.so`（见移植经验 2）。
**构建依赖**：HPCC SDK（htcc/cu-bridge 含 cmake_hpcc/make_hpcc/ninja_hpcc 包装器、`ffmpeg/` torio 后端）；
cmake ≥3.15（**4.x 需 USE_OPENMP=0**）、ninja；可选 sox-14.4.2 源码（离线）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-libraries` | hcBLAS/hcDNN 等音频算子依赖库背景 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（相对上游的改动）

1. **`tools/setup_helpers/extension.py` 两处**（仅有的源码级改动）：
   - `CUDA_HOME` → `-DCUDA_TOOLKIT_INCLUDE`：`enable_language(CUDA)` 不把 CUDA include 目录
     传给 CXX 目标，而 TorchAudioHelper.cmake 依赖该变量；
   - `TORCHAUDIO_SOX_SRC_DIR` → `-DFETCHCONTENT_SOURCE_DIR_SOX_SRC`：离线跳过 sox 网络下载。
2. **sox stub 陷阱（重要）**：仓库内 `third_party/sox/` 的 `libsox.so` 是**仅用于链接的 stub**
   （全部函数返回 -1/NULL），运行时调用会段错误。**sox effects 与 sox io 后端需要环境提供真实
   `libsox.so`**（用与头文件同版本的 sox 源码 `./configure && make`，取 `src/.libs/libsox.so.*`
   复制/链接为 libsox.so 放 LD_LIBRARY_PATH 或 torchaudio/lib/）。官方发行 wheel 同样依赖环境 libsox。
3. **OpenMP 关闭**：cmake 4.x 下 `USE_OPENMP=0`——FindOpenMP 的 CUDA 探测与 cucc 不兼容；
   CPU kernel 无 OpenMP 并行（torch 侧并行不受影响）。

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
# libtorchaudio_sox / pybind11_prefixctc / _torio_ffmpeg / libtorio_ffmpeg
```

## 测试与验证

```bash
pip install --no-index --find-links <wheels-dir> dist/torchaudio-*.whl
CUDA_VISIBLE_DEVICES=0 python test_torchaudio_mars.py   # 脚本随本仓存档
```

真卡全过（sox 项需环境真实 libsox.so）：扩展加载无异常；**CUCTC GPU 解码 vs 纯 torch CTC 贪心
参考 token 序列完全一致（2/2）**；wav 往返 3.0e-8；sox effects（speed/gain）采样率 16000→12800；
kaldi fbank (T,23)；functional.resample (1,8000)。

## 已知边界

1. sox effects/io 依赖环境真实 libsox.so（仓库内为链接 stub）。
2. 视频解码扩展（pyav/torchcodec 后端）未构建（构建机无对应依赖）。
3. libsox 分发策略待定。

## SDK 兼容

换 SDK 复核：① cu-bridge cmake_hpcc/make_hpcc/ninja_hpcc 包装器；② ffmpeg/ 目录结构；
③ AUDIO_BUILD_HPCC_VERSION 随新 SDK 更新；④ 重跑 test_torchaudio_mars.py 全 6 项（CUCTC 一致性为核心判据）。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
