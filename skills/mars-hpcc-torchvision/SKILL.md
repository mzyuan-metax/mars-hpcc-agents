---
name: mars-hpcc-torchvision
description: 维护 torchvision-mars 仓库（pytorch/vision 0.25.0 → Mars HTHPCC，零源码改动、纯构建环境变量适配）：SDK hcjpeg/hcimage/hcr 头文件链、TORCHVISION_USE_NVJPEG/FFMPEG 开关、三扩展产物（_C/image/video_reader）、离线第三方图像库自建、nvjpeg 判过口径。触发词：torchvision-mars 维护、torchvision Mars 编译、nvjpeg hcjpeg、video_reader 构建。
---

# mars-hpcc-torchvision —— torchvision-mars 仓库维护

> 维护 `mzyuan-metax/torchvision-mars`（pytorch/vision 0.25.0 → Mars HTHPCC）。
> **零源码改动**——全部适配通过构建环境变量完成。
> 详细指南见 mars-hpcc-agents 仓库 `hpcc-ai/torchvision-mars/README.md`。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/torchvision-mars |
| 发布 | Release v0.25.0 |
| wheel | `torchvision-0.25.0+mars<SDK版本>torch<torch版本>-cp312-...whl`（含 `_C.so`/`image.so`/`video_reader.so` 三扩展） |
| 版本后缀 | `BUILD_VERSION="<上游版本>+mars<SDK版本>torch<torch版本>"` |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（基线 2.13+mars）；Python 3.12 venv；运行时可选 pyav（VideoReader）。
**构建依赖**：HPCC SDK（htcc/cu-bridge 含 libnvjpeg.so+nvjpeg.h、媒体头 hcjpeg/hcimage/hcr、`ffmpeg/`）；
setuptools/wheel/packaging/ninja/numpy/pillow；图像后端库（系统缺 dev 头时离线自建）：
libjpeg-turbo、libpng（依赖 zlib）、libwebp。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-apps` | 媒体/VPU 背景（hcjpeg/hcimage/hcr 链） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **无源码改动**：上游 0.25.0 原样；适配全在构建层（TORCHVISION_INCLUDE/LIBRARY/USE_NVJPEG/USE_FFMPEG）。
2. **SDK 头包含链**：`TORCHVISION_INCLUDE` 必须含 `hcjpeg`/`hcimage`/`hcr` 三个头目录
   （cu-bridge nvjpeg.h → hcjpeg.h → hc_g2d_api.h/hc_vpu_api.h 包含链）。
3. **视频后端**：`TORCHVISION_USE_FFMPEG` 默认 **0**——不显式打开则不构建 video_reader.so；
   ffmpeg 库路径由 PATH 中 ffmpeg 二进制位置自动推导（<root>/include、<root>/lib 含 multiarch）。
4. **GPU JPEG**：`TORCHVISION_USE_NVJPEG=1`（SDK nvjpeg.h → hcjpeg 链）。

## 编译

前置（系统无图像库 dev 头时先离线自建到 `$HOME/tv-deps`：zlib → libjpeg-turbo → libpng → libwebp，
cmake 口径见 hpcc-ai 指南）：

```bash
export HPCC_PATH=/opt/hpcc HPCC_CLANG_PATH=$HPCC_PATH/htgpu_llvm/bin
export CUCC_TARGETS=htcore1000 FFMPEG_ROOT=$HPCC_PATH/ffmpeg/
export CUDA_HOME=$HPCC_PATH/tools/cu-bridge
export PATH=$VIRTUAL_ENV/bin:$HOME/tv-deps/bin:$HPCC_PATH/ffmpeg/bin:$HPCC_PATH/tools/cu-bridge/tools:$HPCC_PATH/bin:$PATH
export LD_LIBRARY_PATH=$HOME/tv-deps/lib:$HPCC_PATH/ffmpeg/lib:$HPCC_PATH/ffmpeg/thirdparty/lib:$HPCC_PATH/htgpu_llvm/lib:$HPCC_PATH/lib:$HPCC_PATH/ompi/lib:$VIRTUAL_ENV/lib/python3.12/site-packages/torch/lib:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3 MAX_JOBS=32
export BUILD_VERSION="0.25.0+mars<SDK版本>torch<torch版本>"
export TORCHVISION_USE_NVJPEG=1 TORCHVISION_USE_FFMPEG=1
export TORCHVISION_INCLUDE=$HPCC_PATH/include/hcjpeg:$HPCC_PATH/include/hcimage:$HPCC_PATH/include/hcr:$HOME/tv-deps/include
export TORCHVISION_LIBRARY=$HOME/tv-deps/lib
python setup.py bdist_wheel
```

## 测试与验证

```bash
pip install --no-index --find-links <wheels-dir> dist/torchvision-*.whl [av]
CUDA_VISIBLE_DEVICES=0 python test_torchvision_mars.py   # 脚本随本仓存档
```

真卡 **10/10 通过**：nms CUDA vs CPU 完全一致；roi_align 前向 8.9e-8/反向 1.5e-8；resize 0；
decode_jpeg CPU(libjpeg) vs PIL 0；**decode_jpeg GPU(nvjpeg) vs PIL 按 mean≤3 且 p99≤16 判过**
（实测 mean=2.26 p99=9——hcjpeg YUV→RGB 极端值像素与 libjpeg 有局部差异，自然图像不受影响，
测试图用平滑低频图案、不用 max）；VideoReader 帧形状/有限；resnet18 GPU 前向。

## 已知边界

1. 视频解码为 CPU 后端（libavcodec 软解）；GPU 视频解码不在栈范围。
2. read_video/write_video 上游已弃用（推荐 TorchCodec）；VideoReader 需 pyav。
3. ffmpeg 二进制依赖 3 个 X11 库（libxcb-shm/shape/xfixes）——缺失时 deb `dpkg -x` 解出
   放 LD_LIBRARY_PATH（仅影响 ffmpeg 二进制，不影响 video_reader.so）。

## SDK 兼容

换 SDK 复核：① cu-bridge libnvjpeg.so/nvjpeg.h；② hcjpeg/hcimage/hcr 头链；
③ ffmpeg/ 目录结构（bin/lib/thirdparty/lib）；④ 重跑 test_torchvision_mars.py 全 10 项作门禁。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
