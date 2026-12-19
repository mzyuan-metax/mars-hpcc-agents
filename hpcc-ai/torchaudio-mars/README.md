# torchaudio-mars —— 移植与编译指南

> 拿到本文档 + Mars HTHPCC SDK 环境即可编译与测试运行；SDK 版本差异见文末兼容说明。

## 基本信息

| 项 | 值 |
|---|---|
| 上游源 | pytorch/audio 2.4.1 |
| 我方仓库 | mzyuan-metax/torchaudio-mars（Release v2.4.1） |
| 已发布版本 | 2.4.1 |
| wheel | `torchaudio-2.4.1+mars<SDK版本>torch<torch版本>-cp312-...whl`（8 个 .so） |
| 形态 | 源码编译（cu-bridge cmake 入口），仅 2 处构建辅助脚本改动 |
| 验证环境 | Mars X201、HPCC SDK 3.10.2.6、Python 3.12 venv + Mars PyTorch |

## 移植经验（相对上游的改动）

1. **`tools/setup_helpers/extension.py` 两处**（仅有的源码级改动）：
   - `CUDA_HOME` → `-DCUDA_TOOLKIT_INCLUDE`：`enable_language(CUDA)` 不会把 CUDA include
     目录传给 CXX 目标，而 `TorchAudioHelper.cmake` 依赖该变量；
   - `TORCHAUDIO_SOX_SRC_DIR` → `-DFETCHCONTENT_SOURCE_DIR_SOX_SRC`：离线构建跳过
     sox 网络下载。
2. **sox stub 陷阱**：仓库内 `third_party/sox/` 的 `libsox.so` 是**仅用于链接的 stub**
   （全部函数返回 -1/NULL），运行时调用会段错误。**sox effects 与 sox io 后端需要环境
   提供真实 `libsox.so`**（用与头文件同版本的 sox 源码 `./configure && make` 构建，
   取 `src/.libs/libsox.so.*` 复制/链接为 `libsox.so` 放入 `LD_LIBRARY_PATH` 或
   `torchaudio/lib/`）。官方发行 wheel 同样依赖环境提供 libsox。
3. **OpenMP 关闭**：cmake 4.x 下 `USE_OPENMP=0`——FindOpenMP 的 CUDA 探测与 cucc 不兼容；
   CPU kernel 无 OpenMP 并行（torch 侧并行不受影响）。
4. **版本后缀**：`AUDIO_BUILD_HPCC_VERSION="<SDK版本>torch<torch版本>"`
   （最终 wheel 版本 = version.txt + "+mars" + 该值）。

## 编译经验

**前置**：HPCC SDK（htcc、`tools/cu-bridge` 含 `cmake_hpcc`/`make_hpcc`/`ninja_hpcc` 包装器、
`ffmpeg/` torio 后端）；cmake ≥3.15（4.x 需 `USE_OPENMP=0`）、ninja；可选 sox-14.4.2 源码（离线）。

```bash
export HPCC_PATH=/opt/hpcc
export HPCC_CLANG_PATH=$HPCC_PATH/htgpu_llvm/bin
export CUCC_CMAKE_ENTRY=2                  # cmake 走 cu-bridge 入口
export CUCC_TARGETS=htcore1000
export FFMPEG_ROOT=$HPCC_PATH/ffmpeg/      # torio ffmpeg 后端（single 路径，不联网）
export CUDA_HOME=$HPCC_PATH/tools/cu-bridge
export USE_OPENMP=0
export PATH=$VIRTUAL_ENV/bin:$HPCC_PATH/ffmpeg/bin:$HPCC_PATH/tools/cu-bridge/tools:$HPCC_PATH/bin:$PATH
export LD_LIBRARY_PATH=$HPCC_PATH/ffmpeg/lib:$HPCC_PATH/ffmpeg/thirdparty/lib:$HPCC_PATH/htgpu_llvm/lib:$HPCC_PATH/lib:$HPCC_PATH/ompi/lib:$VIRTUAL_ENV/lib/python3.12/site-packages/torch/lib:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3
export MAX_JOBS=32
export AUDIO_BUILD_HPCC_VERSION="<SDK版本>torch<torch版本>"
export TORCHAUDIO_SOX_SRC_DIR=/path/to/sox-14.4.2   # 离线构建必须

python setup.py bdist_wheel
# 产物 8 个 .so：_torchaudio / _torchaudio_sox / libctc_prefix_decoder / libtorchaudio /
# libtorchaudio_sox / pybind11_prefixctc / _torio_ffmpeg / libtorio_ffmpeg
```

## 测试运行

```bash
pip install --no-index --find-links <wheels-dir> dist/torchaudio-*.whl
CUDA_VISIBLE_DEVICES=0 python test_torchaudio_mars.py   # 脚本已随本目录存档
```

真卡实测全部通过（sox 项需环境真实 libsox.so）：

| 项目 | 判过标准 | 实测 |
|---|---|---|
| 扩展加载（libtorchaudio + libctc_prefix_decoder） | 无异常 | PASS |
| CUCTC GPU 解码 vs 纯 torch CTC 贪心参考 | token 序列完全一致 | PASS（2/2） |
| wav 往返（save→load） | 采样率一致、max\|diff\| < 1e-4 | 3.0e-8 |
| sox effects（speed/gain） | 采样率 16000→12800、数值有限 | PASS |
| kaldi fbank | 形状 (T,23)、有限 | PASS |
| functional.resample | 形状 (1,8000)、有限 | PASS |

## 更新说明

- v2.4.1（12-16 发布）：CUCTC 与参考一致；libsox 分发策略待定（仓库内 stub 仅链接用）。

## 相关技能

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-libraries` | hcBLAS/hcDNN 等音频算子依赖库背景 |

## 已知边界与 SDK 兼容注意

1. **sox effects / sox io 后端**依赖环境真实 `libsox.so`（见移植经验 2）。
2. **视频解码扩展**（pyav/torchcodec 后端）未构建（构建机无对应依赖）。
3. 换 SDK 版本检查清单：① cu-bridge 的 `cmake_hpcc`/`make_hpcc`/`ninja_hpcc` 包装器在位；
   ② `ffmpeg/` 目录（bin/lib/thirdparty/lib）结构；③ `AUDIO_BUILD_HPCC_VERSION` 随新 SDK 更新；
   ④ 重跑 test_torchaudio_mars.py 全 6 项作为门禁（CUCTC 一致性为核心判据）。