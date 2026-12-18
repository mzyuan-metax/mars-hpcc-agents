---
name: mars-hpcc-dev-apps
description: Mars HTHPCC 应用开发与部署：AI 推理 HpccRT（ONNX Runtime + HpccEP、C++/Python Session、IOBinding、动态 Batch、OrtHPCCProviderOptions、自定义算子 custom.op）、工具链 HpccConverter/HpccPrecision/HpccQuantizer、HpccRT-LLM/HpccPMX、HpccRT-vLLM 0.8.2、HpccRT-ModelZoo；AI 训练与分布式并行；科学计算容器/HPC 应用；VPU 视频编解码 API 与 FFmpeg 集成/命令行。触发词：HpccRT、HpccEP、HpccQuantizer、HpccConverter、HpccPrecision、HpccPMX、OpenPPL-LLM、HpccRT-vLLM、ModelZoo、VPU、hcVpue、hcVpud、FFmpeg、h264_htenc、scale_mars、科学计算、Megatron、DeepSpeed。
---

# mars-hpcc-dev-apps —— 应用开发与部署

> 源手册：AI 推理 CN_V11、AI 训练 CN_V05、科学计算 CN_V03、视频编解码 VPU 编程指南 CN_V05、FFmpeg 命令行 CN_V02（`D:\WorkSpace\mars-user-books\`）。
> 摘要：`references/ai-inference.md`、`references/ai-training.md`、`references/scientific-computing.md`、`references/vpu.md`、`references/ffmpeg.md`。

按场景选读：

| 场景 | 首选工具/接口 | 关键参考 |
|---|---|---|
| ONNX 模型部署到 X 系列 GPU | HpccRT（C++/Python） | 本文 §1 |
| 模型转 ONNX、简化、FP16 | HpccConverter | 本文 §1.4 |
| 量化（ONNX opset 11~13） | HpccQuantizer | 本文 §1.4 |
| 逐层精度定位（CPU vs GPU） | HpccPrecision | 本文 §1.4 |
| 大模型（LLaMA/Qwen 等）部署 | HpccRT-LLM / HpccRT-vLLM | 本文 §1.5 / §1.6 |
| 多框架模型快速验证/评 FPS | HpccRT-ModelZoo | 本文 §1.7 |
| 训练与并行 | PyTorch/PaddlePaddle + hcDNN/hcBLAS + HCCL | 本文 §2 |
| 科学计算/超算 | HPC SDK、hcThrust、Docker/Singularity/Slurm | 本文 §3 |
| 视频编解码 | VPU API、FFmpeg | 本文 §4 / §5 |

## 真机校准状态（3.10.2.6）

- 真机 `/opt/hpcc` 为纯 SDK 安装：**未包含 HpccRT / HpccConverter / HpccPrecision / HpccQuantizer / HpccRT-LLM / HpccRT-vLLM / ModelZoo**（无 `/opt/hpcc-ai` 目录，`/opt/hpcc/wheel` 仅 `ht_exporter`）。本 skill §1 的推理工具链、路径与版本仍以手册 CN_V11 为准，尚未在真机核实。
- **VPU**：真机有 `/opt/hpcc/lib/libhtvpu.so` 及头文件 `/opt/hpcc/include/hcr/hc_vpu_api.h`、`hc_type.h`、`hc_runtime_api.h`；本轮只确认安装存在，未跑视频编解码链路。
- **FFmpeg**：`/opt/hpcc/ffmpeg/bin/ffmpeg`、`ffprobe` 已安装，但真机直接运行报 `error while loading shared libraries: libxcb-shm.so.0: cannot open shared object file`（系统缺运行依赖；离线环境需补离线包）。FFmpeg 参数/filter 仍按 `references/ffmpeg.md`。
- **科学计算**：`htfortran`（flang-new）在 `/opt/hpcc/htgpu_llvm/bin` 存在；Fortran+C 混编尚未实测。
- **训练**：真机无 torch（系统 Python 与 `/opt/conda` 均无），需先安装 hcPyTorch 等，见 `mars-hpcc-dev-frameworks` 的真机校准状态。

## 一、AI 推理（HpccRT）

### 1.1 定位与安装
- **HpccRT = ONNX Runtime + HpccEP**（HPCC Execution Provider），使用方法与 ONNX Runtime 完全兼容；支持 C++ 与 Python；数据类型 float32/float16/int8/uint8；支持动态 Batch、多线程/多进程、图优化与量化。
- 依赖：驱动 + HTHPCC 运行时已装。
- 安装：`dpkg -i onnxruntime-hpcc_*.deb` → 安装到 `/opt/hpcc-ai/onnxruntime-hpcc`。
- Python wheel：`/opt/hpcc-ai/onnxruntime-hpcc/python/` 下 `onnxruntime_gpu-1.12.0+hc200*.whl`；要求 Python 3.8 或 3.10 与 wheel 匹配。
- 验证：用 `test_add` 模型分别跑 CPU EP 与 HpccEP，对比输出一致。
- 也可使用随包发布的 onnxruntime 容器镜像（含工具链）。

### 1.2 C++ API 流程
1. `Ort::Env` 配日志；`SessionOptions` 追加 `OrtHPCCProviderOptions`（EP 配置）；构造 `Ort::Session(env, model_path, sessionOptions)`。
2. 查询输入/输出名称与形状；构造输入 `Ort::Value`，用 `MemoryInfo` 标明所在设备（CPU 可分页/固页或 HPCC 显存）。
3. 推理：**默认输出在可分页内存**；若无模型间拷贝，默认路径即可；有多模型串联时用 **`IOBinding`** 把输入/输出绑定到可分页内存、固页（pinned）内存或显存，避免重复拷贝。
4. 动态 Batch：模型 Batch 维为 `-1`；输入按 batch 组织，可用 `IOBinding` 取输出或一次同步执行取全部输出。

### 1.3 Python API 流程
- 创建 Session（`InferenceSession`，挂 HpccEP）；查输入输出信息；构造输入 dict；`output_data = session.run([], input_dict)`。
- 绑定设备/内存用 `IOBinding`（可分页、固页、显存三种）。
- 动态 Batch：每个输入 batch 维为 N，输入列表组织，配合 IOBinding 取输出。

### 1.4 性能与 EP 配置
`OrtHPCCProviderOptions` 常用项（Python 中通过 `provider_options=[{'device_id': id, ...}]`）：
| 选项 | 说明 |
|---|---|
| `device_id` | 使用的 GPU 号，默认 0；多卡必须显式指定 |
| `gpu_mem_limit` | 最大可用显存 |
| `arena_extend_strategy` | 显存增长策略 |
| `default_memory_arena_cfg` | 内存池配置，可配合 `OrtArenaCfg` 用 BFC arena 减少重复申请与碎片 |

**提效要点**：输入输出用固页内存或直接显存 + IOBinding；选择正确的 `device_id`；用 BFC arena 管显存；减少多模型间拷贝。

### 1.5 自定义算子
- 用 C++ API 构建自定义算子库，通过 C++/Python 注册到 `SessionOptions` 的 HpccEP，再加载含自定义算子的模型。
- **Domain 必须为 `custom.op`**。
- 数据排布：默认所有自定义 kernel 输入输出为 **NCHW**；模型输入必须 NCHW，HpccEP 按 kernel 需求自动转换，模型输出会自动转回 NCHW；支持三种排布。
- 完整样例：`/opt/hpcc-ai/onnxruntime-hpcc/custom_op_test`。

### 1.6 工具链（HpccConverter / HpccPrecision / HpccQuantizer）
三者均在 `/opt/hpcc-ai/onnxruntime-hpcc/python/tools` 提供 wheel，建议 Conda + Python 3.10。

**HpccConverter**（统一命令行转换 + 优化）
- 输入→ONNX：Caffe、TensorFlow（H5 / SavedModel / Checkpoint / pb）、PyTorch（含定义+权重 / 仅权重 / Torchvision 定义）、Darknet（仅 yolov3/yolov4）、PaddlePaddle（含定义+权重 / 仅权重 / paddle.vision 定义）。
- 扩展：动态 Batch 转换、ONNX 简化（常量折叠、Conv+BN 融合等）、FP32→FP16、子图提取、Pad+Pool 融合、op_set 版本转换、Float32→Uint8（**仅模型 input，不是所有算子**）。
- PyTorch 转换参数要点：`model_path`、`model_type=pytorch`、`output`、`model_def_file`（须与执行命令同目录）、`model_class_name`、`input_shape`；仅权重时另给 `model_weights_file`。

**HpccPrecision**（CPU 为基准逐层对比 GPU）
- 流程：加载 ONNX → 由 input 生成随机输入 → CPU 跑存输出 → GPU 跑存输出 → 逐层比较，阈值超限即认为该层有精度问题。
- 常规模型 `-t common`；量化模型 `-t quantize`（指定节点的名字只能是量化节点）。参数：`-i` 模型、`-c snr|mse|cosine`（默认 snr）、`-b` 每次比较的中间节点数（默认 5；`-1` 一次性全量，显存风险）、`-m` 指定比较的节点名（逗号分隔）。
- **全量模式**：先比最后一层，结果一致就直接判定无异常，不再逐层；**指定模式**：无论最终输出是否一致都比指定节点。

**HpccQuantizer**（量化，ONNX 输入）
- 仅支持 ONNX **opset 11~13**，覆盖 80+ 常用算子；其他框架先用 HpccConverter 转 ONNX。
- 运行：`python -m hpcc_quantizer -c quantize.yaml`。
- 默认用 GPU 加速量化；`export HPCC_QUANTIZER_USING_HTGPU=0` 切 CPU 版，`=1` 用 GPU（没有 GPU 环境时可 CPU 量化）。
- YAML 关键项：`import_model`、`export_model`、`export_type`（`onnx` 导出 QDQ ONNX；`native` 还额外导出二进制模型）、`quant_algorithm`（`percentile`/`minmax`/`mse`/`kl`，默认 percentile）、`output_threshold`（量化后 SNR 最大允许误差）、`export_batch`、`batch_size`、`calib_dir`、`calib_num`(50~500)、`enable`（是否在线预处理）、`mean`/`std`/`isreverse`/resize/`centercrop` 等。
- 预处理不匹配时：先离线生成 npy 或二进制数据，并关闭在线预处理。`calib_dir` 为 `dataset.txt` 时：**单输入模型**每行第一列是路径（空格分割）；**多输入模型**每行一个样本、空格分隔；多输入只支持 `dataset.txt` 且数据为 npy/二进制。

### 1.7 大模型推理路线
**HpccRT-LLM**（适配 OpenPPL-LLM，用法兼容）
- `HpccPMX` 做模型转换/表达：支持 Llama 全系、ChatGLM2/3-6B、InternLM-7B、BaiChuan2-7B、Mixtral-8x7B、QWen 系列（各自 `hpccPMX.model_zoo.<model>.huggingface.write_pmx_model`）。
- 流程：安装 `ppl.llm.serving_*.deb` → `ConvertWeightToPmx.py` 转 PMX（参数 `input_dir`、`output_dir`、Llama 可选 `use_safetensors`）→ 多卡时模型切分/可选合并 → PMX 模型测试 → 导出 ONNX → 本地精度/性能验证 → 服务化部署（C++/Python 客户端）。
- 环境建议 Conda Python 3.8；`HpccPMX` 在发布包 `wheel/` 下。

**HpccRT-vLLM**（适配 vLLM 0.8.2，PyTorch 2.4）
- 功能：兼容 vLLM 0.8.2 的 BF16 推理与部分 FP16 模型、多模态模型；兼容原生 LLM/Engine/Kernel 与 server/OpenAI server 接口；支持 LoRA、**GPTQ、AWQ**；`ray`/`mp` 单机多卡（`--distributed-executor-backend`，默认 ray）；prefix cache；`enforce_eager=False` 可加速（默认 True），**须同时 `export HPCC_GRAPH_LAUNCH_MODE=1`**。
- **局限**：不支持 FP8 类型 KV Cache 及 FP8 模型；系统支持 Ubuntu 20/22、kylin2309a。
- 安装：vLLM 镜像或 wheel 包：预装 Mars 的 torch、flash attn、可选 xformers，再装 `vllm-0.8.2+xxx.whl`、适配的 `flash_attn*.whl`、`ray-2.43.0-*.whl` 等。
- 离线推理：`LLM(model=..., tensor_parallel_size=1, dtype="float16", max_model_len=2048)` + `SamplingParams` + `llm.generate`；吞吐用官方 `benchmark_throughput.py`；服务用 OpenAI server。

**HpccRT-ModelZoo**
- 提供 Docker 镜像 `modelzoo.cnn.inference`，覆盖分类/检测/分割/超分/语音/推荐/多模态/NLP/图生成等；需要 ONNX 模型 + 带标注数据集；镜像运行时挂载模型与数据集目录。
- 源码在容器 `/workspace/modelzoo/X201`；模型/数据集/源码镜像需联系 Mars 技术支持获取（公开数据集/自建数据集可能要改目录与标注格式）。
- 评测参数：`modelpath`（如 `models/ox_resnet18_224x224`）、`batchsize`、`precision`（fp32/fp16/int8）、`task`（`normal` 精度+FPS / `fpsonly` / `fpsclosed` 仅精度）、`modelfile`、`ep`（默认 `hpcc`，可选 CPU）、`num_thr`（建议 1 或 8 的倍数）。

## 二、AI 训练

- 依赖驱动；推荐直接使用 HTHPCC Docker 镜像（Docker ≥ 18.09）。框架以 Wrapper 方式适配 GPU 代码：PyTorch、PaddlePaddle、TensorFlow（以适配后的 pip 包/源码提供）。
- 高性能库：hcDNN（卷积/池化/归一化/激活，FP32/FP16/BF16/TF32/INT8，NCHW/NHWC，支持算子融合）、hcBLAS（152 个标准 BLAS、半精度/整数 GEMM、Tensor Core 优化、流并发）、hcSolverIT（AMG、Gauss-Seidel/Jacobi、Chebyshev、CG/GMRES、Cholesky/LU/SVD/QR、PCG/PGMRES）、hcRAND、hcFFT、hcThrust、hcCUB。
- 编程接口：`htcc` 编译器、hc_runtime、HCCL 集合通信、VPU 图像处理/视频编解码。
- 并行策略：数据并行、模型并行（张量并行/流水线并行）、混合并行；多机/多卡通信走 HCCL（见 `mars-hpcc-dev-hccl`）。
- 大模型框架：Megatron-LM、DeepSpeed、Colossal-AI、InternLM 均有适配版本；Megatron、Colossal-AI、InternLM 源码在镜像 `/workspace` 下，DeepSpeed 以 pip 包/源码提供，用法与原生一致。

## 三、科学计算（HPC）

- 编程方式：C/C++ + driver/runtime API 写 kernel；**Fortran 可与 C/C++ GPU kernel 混编**；提供 hcBLAS、hcSPARSE、hcSOLVER、hcFFT、hcRAND、hcCUB、hcThrust。
- 容器化：Docker（`--device=/dev/htcd --device=/dev/dri --group-add video`，`ht-smi -L` 验证；注意运行容器必须能看到设备节点）；Singularity（由 Docker 镜像转 `.sif`，`singularity pull/build docker://...`、`docker-daemon://...`，`singularity run`）；Slurm 提交 Singularity 作业（申请资源用 `--gres` 指定 X 系列 GPU，如 X201；MPI 作业可用 pmi2/pmix）。
- hcThrust：`thrust::transform/reduce/copy`、constant/counting/permutation/transform/zip iterator 与 `thrust::tuple`；统一寻址内存模型；文档示例中 API 名仍为 `thrust::`，由 HTHPCC 工具链包装适配。
- 并行模型：OpenMP / OpenACC（计算构件、数据管理，C/C++/Fortran 示例）；MPI（编译、运行、性能分析）；Kokkos/RAJA 安装、编译与适配（含 shuffle 相关接口/汇编指令）；PETSc/HYPRE 求解器适配。
- 基准与行业应用（DockerHub HPC APP）：HPL、hpccHPCG、SHOC；VASP、CP2K、GROMACS、LAMMPS、OpenMM、NAMD、Amber；AutoDock、BlastP、RELION、BART；PyFR、MARSFOAM（OpenFOAM）、SPECFEM3D；可视化 Cycles。
- 注意：OpenMP/OpenACC/Kokkos 等章节的编译选项与原子性细节需以目标机 `htcc` 版本实测；本机 Windows 无 HPCC 环境，不能验证运行。

## 四、VPU 视频编解码 API

> 头文件：`hcr/hc_type.h`、`hcr/hc_vpu_api.h`、`hcr/hc_runtime_api.h`；先 `hcInit()` → `hcSetDevice()`。

### 4.1 支持标准
- 编码：HEVC（Main/Main10/Main Still，Level 5.1 High Tier 等）、AVC/H.264（Baseline/Main/High/High10，Level 6.2）、JPEG。
- 解码：HEVC、AVC/H.264、**AV1**、**AVS2**、JPEG（解码输出 NV12，支持 8/10-bit）。

### 4.2 编码流程
1. `hcInit` → `hcSetDevice` → `hcVpueOpen(&inst)` 建编码器资源。
2. `hcVpueCtrl(inst, hcSetEncAll, &cfg)` 配 `hcVPUEncParamterType`。
3. 循环：`hcVpuePutFrame(inst, &in, ...)` 送原始帧 → `hcVpueGetFrame(inst, &out, ...)` 取码流；输出帧内存由编码器分配，用完后必须 `hcVpueCtrl(inst, hcFreeOutputFrame, ...)` 释放。
4. 结束：送一帧 **`len=0`** 的输入；继续 `hcVpueGetFrame`，当返回 `hcSuccess` 且输出 `len=0` 表示编码结束 → `hcVpueClose` 关闭。

**高级配置**（`hcVPUEncParamterType`）：
- `rc_mode`：CBR / VBR / CRF（2-pass，配 `lookaheadDepth`）/ CQP（固定 QP = `rc_val`）；CBR/VBR 配 `Bps`；
- `qpmin`/`qpmax`（通常 0，限制 QP 范围）、`preset`（`hcEncVeryFaster`…`hcEncSlower` 6 档）；
- `GoPSize`、`frame_order_type`（0 自适应；1 首帧 I 后续 P；2~8 首帧 I、次帧 P、后续 B 循环）、`lookaheadDepth`（2-pass/CRF）、`svc_layers`、`ten_bit_depth_output`、`disable_sps_pps`、`disable_sei`；
- **ROI**：每帧最多 8 个区域；设 `hcVpuFrameInfo.roi_changed=hcTrue`，填 ROI 坐标与 QP；`IsIDR=1` 强制当前帧为关键帧。

### 4.3 解码流程
1. `hcInit` → `hcSetDevice`。
2. `hcVpudOpen(&inst)` → `hcVpudCtrl(inst, hcSetDecAll, &config)`（`code_type` 取 `hcVpuH264`/`hcVpuHevc`/`hcVpuAv1`/`hcVpuAvs2`/`hcVpuJpeg`；`pp_planar_flag=hcDecPpPlanarYuv420`；`pic_num`；`output_dma_copy`）。
3. 循环 `hcVpudPutFrame` 送包（`frame.type=hcPacketType`）→ `hcVpudGetFrame` 取帧；每帧用完 `hcVpudCtrl(inst, hcFreeOutputFrame, &frame)`。
4. 结束后 `hcVpudCtrl(inst, hcStopCodecWhenFinish, NULL)`，收到零长度/`hcVpuTaskEnd` 退出；`hcVpudClose` → `hcDeviceDestroy()`。
5. 可用 `hcVpudCtrl(inst, hcGetHbmSizeKbyte, &hbm_size)` 查询 HBM 占用。

### 4.4 内存与多进程
- `hcVpuFrameInfo.mem_type`：`hcMemHost` / `hcMemDevice` / `hcMemMappedHost` 时用 `addr` + `len`；`hcHost3Plane` / `hcDevice3Plane` 时用 `data[3]` + `line_size[3]` 表示 Y/U/V 三平面（**仅编码；解码暂不支持三平面**）。
- 多进程编解码：最多支持 **128 进程**同时工作；需设置对应环境变量（见手册多进程章节，按实际版本确认变量名）。

## 五、FFmpeg 命令行与集成

- 集成基线 FFmpeg 4.3：VPU + G2D；HTHPCC 硬件设备名为 **`ht`**（`av_hwdevice_ctx_create(..., "ht", ...)`）。
- 编码器名：`h264_htenc`、`hevc_htenc`、`mjpeg_htenc`；解码器名：`h264_htvid`、`hevc_htvid`、`av1_htvid`、`avs2_htvid`、`mjpeg_htvid`。
- 查看参数：`ffmpeg -h` / `ffmpeg -h filter=<name>`（如 `ffmpeg -h filter=scale_mars`）。
- 解码输出**仅 NV12**，支持 8/10-bit；编码参数支持 `-rc`（auto=-1 / cbr=1 / vbr=2 / crf=3）、`-b:v`、`-level`、`-tune` 等。
- **host 模式 vs device 模式**：host 模式解码后把 YUV 拷回系统内存供其他模块用，性能较低；device 模式图像一直留在 device 内存供编码器/filters 使用，性能更高。
- 文档转码示例（host 模式）：`ffmpeg -c:v hevc_htvid -i input.ts -c:v hevc_htenc -c:a copy -y output.mp4`。
- 选卡：通过 `-init_hw_device` 指定卡（具体设备参数写法以手册/`ffmpeg -h` 为准）。

**Mars filter**：
| Filter | 用途 / 关键参数 |
|---|---|
| `scale_mars` | 格式与分辨率缩放；`w,h,format,in/out_left/top/right/bottom,flags`（sync/blur/bicubic/bilinear）、`window_size`(3 或 5) |
| `scale_mars_bsh` | 更快的格式/分辨率缩放，参数同上（不含 flags/window_size） |
| `overlay_mars` | 图像叠加/融合；`x,y,b`（b=1 融合） |
| `drawbox_mars` | 画框；`x,y,w/h,c/color,t/thickness` |
| `crop_mars` | 裁剪；`w/out_w,h/out_h,x,y` |
| `hwupload_mars` | 系统内存→设备内存；`device`（默认 0） |

- 支持 host/device 两种模式的 filter（如 scale_mars、overlay_mars 等）；复合流水线：多路视频合成一路、一路转码多路、PNG 水印、多路解码/编码/转码。

## 六、常见坑

1. **HpccRT 模型 Batch 维不是 `-1` 却按动态 Batch 用**：先转换模型为动态 Batch；动态 Batch 多输入时 `dataset.txt` 与 npy/二进制格式别混用。
2. **自定义算子 Domain 写错**（不是 `custom.op`）或假设 kernel IO 为 NHWC：默认 NCHW，由 EP 自动转换模型输入输出。
3. **HpccPrecision 全量模式误以为逐层都比对**：最后一层一致会提前判定无异常，要查中间层必须用 `-m` 指定模式。
4. **量化模型用 `-t common` 或指定非量化节点**：应 `-t quantize` 且节点名必须是量化节点。
5. **HpccQuantizer 输入模型 opset 不在 11~13**：先用 HpccConverter 转换；预处理与训练不一致会导致量化精度差，必要时离线预处理并设 `enable: False`。
6. **HpccRT-vLLM 开 `enforce_eager=False` 没设 `HPCC_GRAPH_LAUNCH_MODE=1`** → 拿不到预期加速；不要给 vLLM 传 FP8 KV Cache 或 FP8 模型（文档明确不支持）。
7. **VPU 忘记释放 `hcVpueGetFrame`/`hcVpudGetFrame` 返回帧内存** → 泄漏/HBM 耗尽；编码结束必须送 0 长度帧并读到 0 长度输出；解码注意 `hcStopCodecWhenFinish` 与任务结束状态；三平面仅编码可用。
8. **FFmpeg 以为解码能出 RGB/任意像素格式**：解码仅 NV12；host 模式多一次设备→主机拷贝，性能低于 device 模式；不要用 NVIDIA 的 `cuda`/`h264_nvenc` 名字，Mars 用 `_htenc`/`_htvid` 与设备名 `ht`。

## 七、相关 skills

| 需求 | skill |
|---|---|
| 驱动、htcc、容器、平台工具 | `mars-hpcc-dev-overview` |
| 运行时/流/内存 API | `mars-hpcc-dev-runtime` |
| C++ kernel / 线程模型 | `mars-hpcc-dev-cpp` |
| hcBLAS/hcDNN/hcSOLVER 等 | `mars-hpcc-dev-libraries` |
| HCCL 多卡通信 | `mars-hpcc-dev-hccl` |
| hcPyTorch/hcApex/hcTriton | `mars-hpcc-dev-frameworks` |
| 剖析与时间线 | `mars-hpcc-dev-profiling` |
