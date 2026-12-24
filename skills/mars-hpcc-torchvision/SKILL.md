---
name: mars-hpcc-torchvision
description: 维护 torchvision-mars 仓库（pytorch/vision 0.25.0 → Mars HTHPCC，零源码改动、纯构建环境变量适配）：SDK hcjpeg/hcimage/hcr 头文件链、TORCHVISION_USE_NVJPEG/FFMPEG 开关、三扩展产物（_C/image/video_reader）、离线第三方图像库自建、nvjpeg 判过口径、hcjpeg 最小尺寸边界、mars/tests 功能测试闭环。触发词：torchvision-mars 维护、torchvision Mars 编译、nvjpeg hcjpeg、video_reader 构建、hcjpeg 尺寸边界。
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
| 分支 | main + 0.25.0（同提交等价）；main README 中英双版，0.25.0 单版英文裁剪 |

## 依赖关系

**上游/运行依赖**：Mars 版 torch（基线 2.13 线）；Python 3.12 venv；运行时可选 pyav（VideoReader）。
**构建依赖**：HPCC SDK（htcc/cu-bridge 含 libnvjpeg.so+nvjpeg.h、媒体头 hcjpeg/hcimage/hcr、`ffmpeg/`）；
setuptools/wheel/packaging/ninja/numpy/pillow；图像后端库（系统缺 dev 头时离线自建）：
libjpeg-turbo、libpng（依赖 zlib）、libwebp。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线真卡编译底座 |
| `mars-hpcc-dev-libraries` | hcJPEG 等媒体库背景（hcjpeg/hcimage/hcr 链） |
| `mars-hpcc-dev-apps` | 媒体/VPU 背景 |
| `mars-hpcc-github` | 发布规范 |

## 移植经验

1. **无源码改动**：上游 0.25.0 原样；适配全在构建层（TORCHVISION_INCLUDE/LIBRARY/USE_NVJPEG/USE_FFMPEG）。
2. **SDK 头包含链**：`TORCHVISION_INCLUDE` 必须含 `hcjpeg`/`hcimage`/`hcr` 三个头目录
   （cu-bridge nvjpeg.h → hcjpeg.h → hc_g2d_api.h/hc_vpu_api.h 包含链）。
3. **视频后端**：`TORCHVISION_USE_FFMPEG` 默认 **0**——不显式打开则不构建 video_reader.so；
   ffmpeg 库路径由 PATH 中 ffmpeg 二进制位置自动推导（<root>/include、<root>/lib 含 multiarch）。
4. **GPU JPEG**：`TORCHVISION_USE_NVJPEG=1`（SDK nvjpeg.h → hcjpeg 链）。
5. **三扩展产物完整性门禁**：装后必核 `_C.so`/`image.so`/`video_reader.so` 三 .so 齐备
   （历史批次 wheel 曾因 FFMPEG=0 缺 video_reader——`mars/tests/test_env_probe.py`
   首三项即此门禁）。扩展经 `torch.ops.load_library`（dlopen）加载，**不是** Python
   import 面——`from torchvision import _C` 会报 PyInit 缺失，属正常，勿误判为产物损坏。
6. **源码目录遮蔽坑**：仓库根含 `torchvision/` 源码目录——在仓库根跑测试会遮蔽已安装
   wheel（报 `operator torchvision::nms does not exist` 类错误）。测试 runner 用
   `PYTHONSAFEPATH=1` + 测试目录入 sys.path 规避；手动调试勿在仓库根 import。
7. **HPCC_PATH 时序**：`HPCC_PATH` 必须先于 `import torch`（runner/测试脚本自动 export）。

## 编译

前置（系统无图像库 dev 头时先离线自建到 `$HOME/tv-deps`：zlib → libjpeg-turbo → libpng → libwebp，
cmake 口径见 hpcc-ai 指南）：

```bash
export HPCC_PATH=/opt/hpcc HPCC_CLANG_PATH=$HPCC_PATH/htgpu_llvm/bin
export CUCC_TARGETS=htcore1000 FFMPEG_ROOT=$HPCC_PATH/ffmpeg/
export CUDA_HOME=$HPCC_PATH/tools/cu-bridge
export PATH=$VIRTUAL_ENV/bin:$HOME/tv-deps/bin:$HPCC_PATH/ffmpeg/bin:$HPCC_PATH/tools/cu-bridge/tools:$HPCC_PATH/bin:$PATH
export LD_LIBRARY_PATH=$HOME/tv-deps/lib:$HPCC_PATH/ffmpeg/lib:$HPCC_PATH/ffmpeg/thirdparty/lib:$HPCC_PATH/htgpu_llvm/lib:$HPCC_PATH/lib:$HPCC_PATH/ompi/lib:$VIRTUAL_ENV/lib/python3.12/site-packages/torch/lib:$LD_LIBRARY_PATH
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3 MAX_JOBS=32   # 共享机限核：taskset -c 0-7 nice -n 10 + 低 MAX_JOBS
export BUILD_VERSION="0.25.0+mars<SDK版本>torch<torch版本>"
export TORCHVISION_USE_NVJPEG=1 TORCHVISION_USE_FFMPEG=1
export TORCHVISION_INCLUDE=$HPCC_PATH/include/hcjpeg:$HPCC_PATH/include/hcimage:$HPCC_PATH/include/hcr:$HOME/tv-deps/include
export TORCHVISION_LIBRARY=$HOME/tv-deps/lib
python setup.py bdist_wheel
```

## 测试与验证（功能测试闭环）

一键 runner：`bash mars/tests/run_all.sh`（8 套件 73 项：env_probe/ops/image/video/
transforms/models/datasets_utils/api_surface；HPCC_PATH 自动 export、GPU 锁排队、
PYTHONSAFEPATH 防遮蔽、相对路径自检）。2026-12-24 真机 73/73 PASS。

判过口径（真卡实测）：

- 算子（_C）：nms/batched_nms CUDA vs CPU 完全一致；roi_align 前向 <1e-4（实测
  8.9e-8）/反向 <1e-3（1.5e-8）；roi_pool/ps_roi_* 前向 CPU 对拍 <1e-4（实测 0）；
  deform_conv2d 前向相对差 <1e-3（实测 1.7e-7）+ 梯度有限；
- 图像：decode_jpeg CPU(libjpeg) vs PIL max≤8（实测 0）；**GPU(nvjpeg/hcjpeg) vs
  PIL 按 mean≤3 且 p99≤16 判过**（实测 mean=2.26 p99=9 max=11——hcjpeg YUV→RGB
  极端值像素与 libjpeg 有局部差异，自然图像不受影响，测试图用平滑低频图案、不用
  max）；decode_png 无损逐位；encode_png 回环逐位；encode_jpeg 回环 mean≤3；
- **hcjpeg 最小尺寸边界（KI-TV-01）**：GPU 解码要求两维 ≥48px（安全阈值）；任一维
  ≤40px 区间 hcjpeg 报错 `ret=4096` 并返回垃圾输出（与参考 mean 差 ~85-104），
  CPU libjpeg 路径全尺寸精确不受影响。48x48 起全尺寸段通过（含 50x50/47x64 等
  非 16 对齐——纯尺寸下限，无对齐约束）。测试以 32x32 表征该边界（GPU 降级 +
  CPU 精确 = 行为锁定）。SDK 换代须复测；
- 视频：VideoReader 帧形状/有限/帧数（150 帧 720p）；帧一致性参考 = **ffmpeg CLI
  解 rawvideo rgb24**（与 video_reader.so 同链接 SDK libav*、swscale 同路径——判过
  mean≤1，实测 mean=0.40；注意 rawvideo 为 HWC 交错，reshape 后须 permute 为 CHW）；
  pyav 自带 libav* 版本不同**不作像素参考**（仅作运行依赖检查）；
- 弃用路径（上游已弃用、推荐 TorchCodec）：read_video/read_video_timestamps/
  write_video 实测可用（判过=可用即过，异常记 SKIP——弃用≠不支持）；
- 模型：代表模型 GPU 前向形状/有限；resnet18 GPU vs CPU 容差 rtol/atol=1e-2
  （fp32 卷积归约顺序差，实测 maxdiff=2.5e-3，非缺陷）；训练步反向梯度有限；
- API 面：7 模块族公开接口枚举（ops 39/transforms v1 41/v2 72/io 21/models 186/
  datasets 72/utils 12 = 443）+ 纯 torch 确定性对拍（box_convert round-trip 逐位、
  box_iou vs 手工、损失函数有限）。

已知 API 面边界（如实记录，非移植缺口）：decode_avif/decode_heic 需上游外部包
`torchvision-extra-decoders`（wheel 不内置）；GPU 视频解码不在栈范围（CPU 软解）。

## 运行环境坑（真机）

1. **libhtomp.so 运行解析**：mars 扩展 wheel RUNPATH 指向构建机路径，`libhtomp.so`
   实在 `${HPCC_PATH}/htgpu_llvm/lib`——非交互 ssh shell 需加入 `LD_LIBRARY_PATH`
   （env.sh 固化；HPCC_PATH 先于 import torch）。
2. **ffmpeg X11 xcb 库**：真机 ffmpeg 二进制依赖 libxcb-shm/shape/xfixes（仅 miniconda
   目录有）——`bin/ffmpeg` wrapper 局部注入库路径（不污染全局；仅影响 ffmpeg 二进制，
   不影响 video_reader.so——后者直接链接 libav*）。
3. **VideoReader 元数据不全**：pyav 对 mpeg4-in-mp4 容器返回
   width/height/fps/num_frames=None——判过口径以帧数据为准，元数据为信息项。

## 已知边界

1. 视频解码为 CPU 后端（libavcodec 软解）；GPU 视频解码不在栈范围。
2. read_video/write_video 上游已弃用（推荐 TorchCodec）；VideoReader 需 pyav。
3. ffmpeg 二进制依赖 3 个 X11 库——wrapper 注入（见上）。
4. hcjpeg GPU 解码最小尺寸边界（见上，KI-TV-01）。

## 性能基线（2026-12-24 实测，钉卡 + reps 中位）

- JPEG 解码：GPU(hcjpeg) 在 ≥1024² 段反超 CPU(libjpeg)（1.6–2.3×：1024² 387 vs
  245 Mpx/s、1920×1080 570 vs 250 Mpx/s）；小图（≤512²）GPU 固定开销支配
  （224² 26 vs 232 Mpx/s）——使用建议：大批量高分辨率走 GPU，小图走 CPU。
  GPU 路径即 SDK hcjpeg 本身（同口径基线=其本身，无独立对照库）。
- 视频解码：720p mpeg4 150 帧 0.13s（~1153 fps，SDK libav* 软解）。
- 详见仓内 `mars/PERF.md` + `mars/benchmarks/`（原始数据入库）。

## SDK 兼容

换 SDK 复核：① cu-bridge libnvjpeg.so/nvjpeg.h；② hcjpeg/hcimage/hcr 头链；
③ ffmpeg/ 目录结构（bin/lib/thirdparty/lib）；④ 重跑 `mars/tests/run_all.sh`
全量作门禁；⑤ 复测 hcjpeg 最小尺寸边界（KI-TV-01 是否变化）。

## 待验证 / 已知缺口

- [x] hcjpeg GPU 解码最小尺寸边界：2026-12-24 真机定界——两维 ≥48 安全、≤40 失败
      （ret=4096 垃圾输出），无 16 对齐约束；CPU 路径不受影响（KI-TV-01）。
- [x] 三扩展 wheel 完整性：USE_FFMPEG=1 构建 + 装后三 .so 核验门禁落地
      （test_env_probe 首三项）；历史缺 video_reader 批次已定界（KI-TV-04）。
- [x] nvjpeg 判过口径：mean≤3/p99≤16 实证复现（mean=2.26 p99=9）。
- [x] VideoReader 像素参考口径：ffmpeg rawvideo 同库参考 mean≤1 实证（mean=0.40）。
- [ ] hcjpeg 尺寸边界的确切内核约束（tile/缓冲尺寸）待 SDK 侧确认——当前为黑盒
      定界（≥48 安全阈值），应用侧规避已固化。
- [ ] 算子面（_C 扩展）吞吐专项基准未开展（SDK 无同口径独立算子库对照项，
      功能对拍已覆盖；吞吐基准留待后续）。
- [ ] h264/hevc 等重编码视频解码吞吐未测（当前仅 mpeg4 轻量编码）。