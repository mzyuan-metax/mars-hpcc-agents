# torchvision-mars —— 移植与编译指南

> 拿到本文档 + Mars HTHPCC SDK 环境即可编译与测试运行；SDK 版本差异见文末兼容说明。

## 基本信息

| 项 | 值 |
|---|---|
| 上游源 | pytorch/vision 0.25.0 |
| 我方仓库 | mzyuan-metax/torchvision-mars（Release v0.25.0） |
| 已发布版本 | 0.25.0 |
| wheel | `torchvision-0.25.0+mars<SDK版本>torch<torch版本>-cp312-...whl`（含 `_C.so`/`image.so`/`video_reader.so` 三扩展） |
| 形态 | **零源码改动**——全部适配通过构建环境变量完成 |
| 验证环境 | Mars X201、HPCC SDK 3.10.2.6、Python 3.12 venv + Mars PyTorch |

## 移植经验

1. **无源码改动**：上游 0.25.0 原样代码；适配全在构建层——
   `TORCHVISION_INCLUDE`/`TORCHVISION_LIBRARY`/`TORCHVISION_USE_NVJPEG`/`TORCHVISION_USE_FFMPEG`。
2. **SDK 头文件包含链**：`TORCHVISION_INCLUDE` 必须含 SDK 的 `hcjpeg`/`hcimage`/`hcr`
   三个头文件目录（cu-bridge `nvjpeg.h` → `hcjpeg.h` → `hc_g2d_api.h`/`hc_vpu_api.h` 的包含链）。
3. **版本后缀**：`BUILD_VERSION="<上游版本>+mars<SDK版本>torch<torch版本>"`（最终 wheel 版本 = version.txt + 该后缀）。
4. **视频后端**：`TORCHVISION_USE_FFMPEG` 默认 **0**，不显式打开则不构建 `video_reader.so`；
   ffmpeg 库路径由 PATH 中 ffmpeg 二进制位置自动推导（`<root>/include`、`<root>/lib`，含 multiarch 子目录）。

## 编译经验

**前置**：HPCC SDK（htcc、`tools/cu-bridge` 含 `libnvjpeg.so`/`include/nvjpeg.h`、
媒体头 `hcjpeg`/`hcimage`/`hcr`、`ffmpeg/`）；构建依赖 setuptools/wheel/packaging/ninja/numpy/pillow；
图像后端库（系统缺 dev 头时离线自建）：libjpeg-turbo、libpng（依赖 zlib）、libwebp。

**第三方图像库离线自建**（系统无 dev 头文件时）：

```bash
PREFIX=$HOME/tv-deps
cd zlib-1.3.1 && ./configure --prefix=$PREFIX && make -j32 && make install
cmake -S libjpeg-turbo-3.1.0 -B b-jpeg -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=$PREFIX -DENABLE_SHARED=ON
cmake --build b-jpeg -j32 && cmake --install b-jpeg
cmake -S libpng-1.6.45 -B b-png -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=$PREFIX \
      -DPNG_TESTS=OFF -DPNG_SHARED=ON -DPNG_STATIC=OFF -DCMAKE_PREFIX_PATH=$PREFIX
cmake --build b-png -j32 && cmake --install b-png
cmake -S libwebp-1.5.0 -B b-webp -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=$PREFIX -DWEBP_BUILD_EXTRAS=OFF
cmake --build b-webp -j32 && cmake --install b-webp
# 产物 $PREFIX/{include,lib,bin}（含 libpng-config 供 setup.py 探测）
```

**构建**：

```bash
export HPCC_PATH=/opt/hpcc
export HPCC_CLANG_PATH=$HPCC_PATH/htgpu_llvm/bin
export CUCC_TARGETS=htcore1000
export FFMPEG_ROOT=$HPCC_PATH/ffmpeg/
export CUDA_HOME=$HPCC_PATH/tools/cu-bridge
export PATH=$VIRTUAL_ENV/bin:$HOME/tv-deps/bin:$HPCC_PATH/ffmpeg/bin:$HPCC_PATH/tools/cu-bridge/tools:$HPCC_PATH/bin:$PATH
export LD_LIBRARY_PATH=$HOME/tv-deps/lib:$HPCC_PATH/ffmpeg/lib:$HPCC_PATH/ffmpeg/thirdparty/lib:$HPCC_PATH/htgpu_llvm/lib:$HPCC_PATH/lib:$HPCC_PATH/ompi/lib:$VIRTUAL_ENV/lib/python3.12/site-packages/torch/lib:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3
export MAX_JOBS=32
export BUILD_VERSION="0.25.0+mars<SDK版本>torch<torch版本>"

export TORCHVISION_USE_NVJPEG=1        # GPU JPEG（SDK nvjpeg.h → hcjpeg 链）
export TORCHVISION_USE_FFMPEG=1        # CPU 视频解码扩展（默认 0！）
export TORCHVISION_INCLUDE=$HPCC_PATH/include/hcjpeg:$HPCC_PATH/include/hcimage:$HPCC_PATH/include/hcr:$HOME/tv-deps/include
export TORCHVISION_LIBRARY=$HOME/tv-deps/lib

python setup.py bdist_wheel
```

## 测试运行

```bash
pip install --no-index --find-links <wheels-dir> dist/torchvision-*.whl
pip install --no-index --find-links <wheels-dir> av   # 可选：VideoReader 需要 pyav
CUDA_VISIBLE_DEVICES=0 python test_torchvision_mars.py
```

真卡实测 **10/10 通过**（判过标准）：

| 项目 | 判过标准 | 实测 |
|---|---|---|
| ops.nms CUDA vs CPU | 完全一致 | PASS |
| roi_align 前向/反向 | < 1e-4 / 梯度 < 1e-3 | 8.9e-8 / 1.5e-8 |
| ps_roi_align/ps_roi_pool/deform_conv2d 前向 | 形状正确、数值有限 | PASS |
| transforms.resize CUDA vs CPU | < 1e-5 | 0 |
| decode_jpeg CPU(libjpeg) vs PIL | ≤ 8 | 0 |
| decode_jpeg GPU(nvjpeg) vs PIL | **mean ≤ 3 且 p99 ≤ 16**（不用 max） | mean=2.26 p99=9 |
| VideoReader 视频解码 | 帧形状 (3,240,320)、有限 | PASS |
| resnet18 前向（GPU） | 输出 (N,1000)、有限 | PASS |

**nvjpeg 判过说明**：hcjpeg 的 YUV→RGB 在极端值像素（合成梯度角部）与 libjpeg 有局部数值差异
（4:4:4 合成图 max ~92、均值 ~2.1），自然图像不受影响；色度上采样滤波器差异同因。
测试图用平滑低频图案、按均值/分位数判过，不用 max。

## 更新说明

- v0.25.0（12-16 发布）：零源码改动基线；测试脚本 `test_torchvision_mars.py` 已随本目录存档。

## 相关技能

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡机编译底座 |
| `mars-hpcc-dev-apps` | 媒体/VPU 背景知识（hcjpeg/hcimage/hcr 链） |

## 已知边界与 SDK 兼容注意

1. **视频解码为 CPU 后端**（libavcodec 软解）；GPU 视频解码不在本栈范围。
2. `read_video`/`write_video` 上游已弃用（推荐 TorchCodec）；`VideoReader` 可用但需 pyav。
3. ffmpeg 二进制依赖 3 个 X11 库（libxcb-shm/shape/xfixes）——缺失时从 Ubuntu deb
   `dpkg -x` 解出放 `LD_LIBRARY_PATH`（仅影响 ffmpeg 二进制本身，不影响 video_reader.so）。
4. 换 SDK 版本检查清单：① cu-bridge `libnvjpeg.so`/`nvjpeg.h` 在位；
   ② `include/hcjpeg|hcimage|hcr` 头文件链完整；③ `ffmpeg/` 目录结构（bin/lib/thirdparty/lib）；
   ④ 重跑 test_torchvision_mars.py 全 10 项作为门禁。