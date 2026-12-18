# 离线依赖轮子清单

离线机无 PyPI，所有轮子必须**本地下载后 rsync 带入**。按"底座 → 构建工具 → 包运行依赖"三层凑齐。

## 0. 底座（来自官方 torch 轮子包，无需 pip download）

| 件 | 来源 | 说明 |
|---|---|---|
| `conda-py312-x86_64.tar` | 包 `.layerspec/` | python3.12 conda 环境；已含 pip/numpy + torch 运行依赖（filelock/fsspec/jinja2/markupsafe/mpmath/networkx/sympy/typing_extensions）+ **ninja**。**不含 torch、不含 cmake** |
| `torch-<ver>+mars<sdk>-cp312...whl` | 包 `wheel/` | 如 `torch-2.13.0+mars3.10.2.6`。约 800MB |

> torch 轮子的 `Requires-Dist`：filelock / typing-extensions≥4.10 / setuptools≥77 / sympy≥1.13.3 / networkx≥2.5.1 / jinja2 / fsspec≥0.8.5 —— **conda 环境基本都有**；`--find-links` 再兜底即可。
> **torch 不依赖 triton** → 编 flash-attention 这类包无需传 triton（省 ~420MB）。仅当目标包本身是 triton 或运行期要 triton 才传 `wheel/triton-*.whl`。

## 1. 构建工具（本地 pip download）

```bash
python3 -m pip download cmake ninja -d wheels/
```
| 件 | 为何需要 |
|---|---|
| `cmake` | `make kernel` 走 CMake（conda 环境无 cmake）。轮子自带 cmake 二进制 |
| `ninja` | `setup.py` 的 torch cpp_extension 用 ninja 编宿主 .cpp（conda 环境虽有 ninja，但 venv 不复用 conda site-packages → venv 内要重装） |

## 2. 构建期 import（极易漏！）

flash-attention `setup.py` 顶部直接：
```python
from packaging.version import parse, Version      # 需要 packaging
from wheel.bdist_wheel import bdist_wheel          # 需要 wheel（setuptools≥70 不再提供 wheel.bdist_wheel shim）
```
这俩**不是 torch 依赖**，`pip install torch` 不会带 → 必须显式装：
```bash
python3 -m pip download packaging wheel -d wheels/
```
> 踩坑实录：先报 `No module named 'packaging'`，装完又报 `No module named 'wheel'`（setuptools 84 无 `wheel.bdist_wheel`）。两个都要。

## 3. 包运行依赖（按各包 install_requires）

flash_attn 的 `install_requires = [torch, einops, packaging, ninja, PyYAML]`：
```bash
python3 -m pip download einops PyYAML numpy -d wheels/
```
| 件 | 说明 |
|---|---|
| `einops` | flash_attn 运行期 import |
| `PyYAML` | flash_attn install_requires（轮子名小写 `pyyaml-*.whl`，scp glob 别写错大小写） |
| `numpy` | 消 torch `Failed to initialize NumPy` 警告；部分算子/测试需要 |

**换包时**：读该包 `setup.py` 的 `install_requires` / `pyproject.toml`，把缺的补下（底座 cmake/ninja/packaging/wheel 通用）。

## 一键下载（flash-attention 全套示例）

```bash
mkdir -p wheels && cd wheels
python3 -m pip download cmake ninja packaging wheel einops PyYAML numpy \
  sympy networkx filelock jinja2 fsspec typing-extensions setuptools markupsafe mpmath -d .
# 再从官方包拷贝 torch 轮子 + conda 环境到同一暂存目录
```

## 传输与安装

```bash
# 传（本地→离线 ~/fa-offline/wheels）
rsync -a --partial $SSHOPT wheels/ $RU@$RH:~/fa-offline/wheels/
# 离线装（venv 内，全离线）
~/fa-venv/bin/pip install --no-index --find-links ~/fa-offline/wheels --find-links ~/fa-offline \
  ~/fa-offline/torch-*.whl cmake ninja packaging wheel einops PyYAML numpy
```

## 核对清单

- [ ] conda-py312 环境 + torch 轮子（官方包内）已传
- [ ] cmake、ninja（构建工具）
- [ ] packaging、wheel（setup.py 构建期 import）
- [ ] 该包 install_requires 全部（flash-attn：einops、PyYAML、numpy）
- [ ] 传后在远端 `ls ~/fa-offline/wheels/` 核对数量（防 glob 大小写静默漏传）