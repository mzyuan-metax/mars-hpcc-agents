---
name: mars-hpcc-whisperx
description: 维护 whisperx-mars 仓库（whisperX 时间精确语音识别 3.8.6 → Mars HTHPCC，零源码功能改动特例）：纯 Python 依赖栈对齐（torch 2.13.1/torchaudio/ctranslate2-mars 4.9.4）+ pyproject pin 放宽 + 离线依赖化 + 运行环境三件修复（torch inductor hpcc 导出补丁/libhtomp 路径/ffmpeg xcb wrapper）；transcribe GPU ≈3.9×、alignment ≈70× 实测。触发词：whisperx-mars 维护、whisperX Mars、语音识别 Mars、词级对齐 Mars、pyannote VAD Mars。
---

# mars-hpcc-whisperx —— whisperx-mars 仓库维护

> 维护 `mzyuan-metax/whisperx-mars`（tag/Release v3.8.6）——whisperX（时间精确语音识别：
> faster-whisper/CTranslate2 批量推理 + pyannote VAD + wav2vec2 词级强制对齐 + 可选说话人
> 日志）→ Mars HTHPCC。上游为设备中立纯 Python 包——**零 whisperX 源码功能改动**；
> 移植面 = 依赖栈对齐 + pin 放宽 + 离线依赖化 + 运行环境三件修复（均固化 mars/scripts/）。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/whisperx-mars |
| 上游 | m-bain/whisperX 3.8.6（pyproject.toml version 字段） |
| Mars 版本标识 | `whisperx3.8.6-hpcc3.10.2.6` |
| 分支 | main（基线）+ 3.8.6（版本分支） |
| 唯一上游文件改动 | pyproject.toml torch 家族 pin 放宽（torch~=2.8.0→>=2.8.0 等，带注释） |
| mars/ 目录 | QUICK_START/ENV/PERF/requirements/reports（api+cli 覆盖）/docs（KNOWN-ISSUES 四态 + PORT-HISTORY）/samples/tests（run_all.sh）/scripts（install_deps 六步/env_mars/inductor 补丁/ffmpeg wrapper）/PROMPT |
| 工作树 | dsh-space `whisperx-mars-work/whisperx-mars/`（+ wheel-rebuild-src/） |

## 依赖关系

**依赖栈（平台 Mars 构建）**：torch 2.13.1 / torchaudio 2.4.1 / torchvision 0.25 /
torchcodec 0.6 / triton 3.6 / **ctranslate2-mars 4.9.4**（引擎核心，见
`mars-hpcc-ctranslate2` 技能）；离线 wheelhouse 107 wheels（上游 uv.lock 闭包）+ 资产
（tiny.en / jfk.wav / wav2vec2-base-960h / nltk_data punkt_tab）。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-ctranslate2` | 推理引擎底座（transcribe/alignment 核心） |
| `mars-hpcc-offline-build` | 离线真卡方法论、gpu-run.sh 排队 |
| `mars-hpcc-torchaudio` / `mars-hpcc-torchcodec` / `mars-hpcc-torch` | 依赖组件背景 |
| `mars-hpcc-github` | README/AGENTS/审计/发布规范 |

## 移植经验（核心资产——运行环境三件修复）

1. **torch inductor hpcc 导出补丁**：`ImportError: cannot import name 'hpcc' from
   'torch._inductor.config'`（任何触及 torch._inductor 的导入链必炸；平台 build 缺模块级
   导出）→ `patch_torch_inductor_hpcc.sh` 向 venv 内 torch `_inductor/config.py` 追加
   `from torch._inductor.config_hpcc import hpcc`（config_hpcc 无导入无循环；幂等；
   **venv 局部——重建 venv 须重打**）。
2. **libhtomp.so 运行解析**：torchaudio 等 mars 扩展 wheel 的 RUNPATH 指向构建机路径 →
   env_mars.sh 将 `${HPCC_PATH}/htgpu_llvm/lib` 加入 LD_LIBRARY_PATH（缺此全部测试
   OSError）。
3. **ffmpeg xcb wrapper**：whisperX 音频加载经 ffmpeg 子进程，报 libxcb-shm.so.0 缺失 →
   `bin/ffmpeg` wrapper 为 /usr/bin/ffmpeg 注入 miniconda xcb 库路径。
4. **离线依赖坑集**：pyannote-audio 4.0.4 声明 torchaudio>=2.8/torchcodec>=0.7（平台为
   2.4.1/0.6）→ `--no-deps` 安装（VAD 用仓内自带权重，链路实测正常；pip check 偏差属已知）；
   omegaconf 2.3.0 依赖 antlr4 4.9.3（PyPI 仅 sdist）→ 换 2.4.0（内置 vendor antlr4）；
   julius 0.2.7 仅 sdist → 0.2.8（py3-none-any wheel）；nltk punkt_tab gh-pages zip 无
   .pickle → nltk 3.9 惰性构建路径（NLTK_DATA 指向数据目录即可，免改源码）；faster-whisper
   模型名 "tiny.en" 触发在线下载 → 传本地目录绝对路径 + local_files_only=True；str2bool
   大小写敏感（"True"/"False"）；uv.lock 闭包漏 soundfile/cffi（音频链运行时用）→ 补
   soundfile 0.14.0 + cffi 2.1.1 + pycparser 3.12。
5. **GPU 纪律**：测试经 `gpu-run.sh -g 1 -t <sec>` 排队；测前 ht-smi 确认空闲、测后
   no process found；CPU 任务 taskset -c 0-7 nice -n 10。

## 编译

纯 Python 包无原生编译；"构建" = 离线 venv 安装（`mars/scripts/install_deps.sh` 六步：
venv 创建 → torch 家族 --no-deps → torch 小依赖 → triton --no-deps → wheelhouse 闭包
（pyannote-audio 除外）→ pyannote-audio --no-deps → whisperx 源码 --no-deps → 覆盖安装
ctranslate2-mars（--force-reinstall）→ inductor 补丁）。运行环境 `mars/scripts/env_mars.sh`
source 后生效。

## 测试与验证

- **test_imports 16/16** 模块组 + 顶层 7 API；上游 pytest 12/12；
- **test_transcribe（tiny.en）**：CPU float32 转写 3.85s / GPU float16 **0.98s（≈3.9×）**，
  文本 CPU/GPU 一致（JFK 关键词精确）；
- **test_alignment（wav2vec2-base-960h + punkt_tab）**：CPU 34.8s / GPU **0.5s（≈70×）**，
  词级时间戳单调、score∈[0,1]；
- **test_cli**：--help 51 参数全在、e2e 带 align（GPU 47.8s）五格式输出（json/srt/vtt/tsv/txt）
  + words、--no_align 双模式 CPU/GPU 均过；
- **test_vad**：pyannote VAD（仓内权重）CPU/GPU 均过；test_pure_logic 全过；
- **覆盖**：函数 API 60/64（94%）、命令行参数 45/51（88%）（mars/reports/）；
  `run_all.sh` 一键复现。

## 已知限制 / 边界

- **silero VAD 离线不可用**（torch.hub 在线加载无缓存）——默认 pyannote VAD 离线可用；
- **说话人日志离线不可用**（--diarize 依赖 gated HF 模型 + token；函数本身联网环境可用）；
- **en 对齐默认路径需联网**（torchaudio pipeline 下载权重）——离线须 --align_model 传本地
  wav2vec2 目录（HF 路径，已验证）；
- --task translate 未验证（需多语模型，离线验证集仅英文）；
- inductor 补丁为 venv 局部（平台 build 缺陷，非本仓源码）；pip check 偏差已知。

## 更新说明

- 2026-12-24：v3.8.6 发布（main + 3.8.6 双分支）；维护技能建立。12-24 复核：env_mars.sh
  补 htgpu_llvm/lib（libhtomp）+ run_all.sh upstream_pytest 路径修正后全量重跑通过。

## SDK 兼容

以 hpcc SDK 3.10.2.6 + torch 2.13.1+hpcc 栈校准；SDK/torch 栈升级须重打 inductor 补丁并
复验 run_all.sh（env_probe/imports/audio/vad/transcribe/alignment/cli）。