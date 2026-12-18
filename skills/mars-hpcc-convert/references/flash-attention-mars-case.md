# 迁移案例：flash-attention-mars

> 本案例记录 FlashAttention（flash-attention-mars）从沐曦 MACA 栈迁移到 Mars HTHPCC 栈的全过程，
> 供迁移同类 CUDA 兼容框架包参考。机器可读规则以 `rules.json`（本技能）与 `mars-hpcc-vllm` 技能
> 的权威表为准；本文聚焦**来源、规则增量、过程、踩坑与真卡验证**。
>
> 安全：本文件在本地技能内，可含厂商/来源细节；**切勿**把此类内容写进任何会推送到 git 的
> 项目文件（README/AGENTS 等）。对外仓库只呈现 hpcc 口径。

## 1. 包信息

| 项 | 值 |
|---|---|
| 源 | `MetaX-MACA/flashattn` 分支 `2.25.2`（沐曦对 Tri Dao FlashAttention-2 v2.6.3 的 MACA 适配版），commit `8f27984` |
| 目标 | flash-attention-mars（Mars HTHPCC），内部版本 `2.6.3` |
| 发布 | `github.com/mzyuan-metax/flash-attention-mars`，`main` + `2.25.2` 双分支，孤儿单提交 |
| 规模 | ~1638 文件；`csrc/`（含 CUTLASS 移植 `hctlass` 540+ 文件）、`tools/generator/full_kernels/`（442 个 GPU kernel） |
| 产物 | `flash_attn_2_cuda` 扩展 .so ≈1.8GB；wheel ≈840MB |

## 2. 迁移规则（flash-attn 相关增量，已并入 rules.json）

通用 maca→hpcc 规则之外，flash-attn 迁移新增/确认以下条目（均 SDK 实证；多为 `blind` 边界——独特缩写词无英文词包含，可覆盖嵌入场景）：

| 源（MACA 侧） | 目标（HPCC 侧） | 说明 |
|---|---|---|
| `mxmaca` / `MXMACA` | `hthpcc` / `HTHPCC` | WMMA 命名空间 |
| `macahalf` | `hpcchalf` | `to_macahalf()`→`to_hpcchalf()` |
| `MACACC` | `HTCC` | 编译器宏 `__MACACC_RTC__`→`__HTCC_RTC__` |
| `xcore1000/1500`、`XCORE`、`Xcore` | `htcore1000/1500`、`HTCORE`、`Htcore` | GPU 架构（`--offload-arch`） |
| `mcflashattn` / `MCFLASHATTN` | `hcflashattn` / `HCFLASHATTN` | flash C-API 类型/宏 |
| `mcFlashAttn` | `hcFlashAttn` | C-API / kernel 库名 |
| `mcr/`（runtime 头目录） | `hcr/` | `#include <hcr/hc_runtime_api.h>` |
| `mcruntime` / `mcrand` | `hcruntime` / `hcrand` | 运行时库 |
| `mctlass`（及 `Mctlass`/`MCTlass`/`MCTLASS`） | `hctlass`（及对应大小写） | CUTLASS 移植库名 |
| `make_mc{,Float,Double}Complex` | `make_hc{,Float,Double}Complex` | CUDA 复数构造（嵌入式 mc） |
| `mcft` | `hcft` | |

**convert.py 修复**：prefix 规则 `mc(?=[A-Z])` → `mc(?=[A-Z_])`，使前缀替换同时覆盖 camelCase（`mcXxx`）与 snake_case（`mc_xxx`）。

## 3. 迁移过程

1. **取源**：clone `MetaX-MACA/flashattn@2.25.2`（shallow）。
2. **边界感知转换**：`convert.py` + `rules.json`，流程 `scan`（盘点）→ `apply --dry-run`（预演）→ `apply`（落盘 + 重命名 `.maca`/`.mcfb` 文件）→ `verify`（残留核查）。
3. **残留核查**：`verify` 全绿——`metax`/`MACA`/`MXSMLEX`/`MXGPU`/`MCCL`/`MCOPLIB`/`MCTLASS`/`mcXxx`/`mxXxx` 残留均为 0。
4. **发布**：排除约定文件（`.git` 等），孤儿单提交推送到 `mzyuan-metax/flash-attention-mars`（`main` + `2.25.2`）。

## 4. 构建踩坑（真卡实证，详见 mars-hpcc-offline-build 技能）

- **cu-bridge 包装器**：SDK `cu-bridge/bin/gnu` 缺 `gnu_wrapper`、`bin/nvcc` 不存在（真实命令 `cucc`）→ 自建 `nvcc`/`gnu`→`cucc` 包装目录（`fa-cudir/`），`include` 软链到 cu-bridge 头（含 `__macro_htcc.h`、`cuda_fp16.h`）。编译链 `nvcc/gnu → cucc → htcc`。
- **lib_dir / libhcblas**：`setup.py` 的 `lib_dir = Path(CUDA_HOME).parent.parent/"lib"` 随 `CUDA_PATH` 目录层级解析（`$HOME/lib` 或 `/home/lib`）→ 让解析到的目录软链到 `/opt/hpcc/lib`。
- **htcc 无 GPU 挂起**：`HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3`（防架构探测挂起）。
- **内存**：442 个重型 CUTLASS kernel，单编译单元峰值数 GB → 并行度须匹配物理内存（大内存真卡机可高并行 `MHA_NUM_JOBS=64+`；小内存降到 `1` 或编子集）。
- **GPU 架构名**：`xcore1000/1500` → `htcore1000/1500`（`--offload-arch`、架构宏、`full_kernels/` 目录、CMake target 名一致转换）。
- **离线依赖**：离线真卡机无 PyPI → 本地下齐轮子（torch 不依赖 triton；`packaging`+`wheel` 是 setup.py 构建期 import，极易漏；einops/PyYAML/numpy 按 install_requires）。

## 5. 真卡验证（Mars GPU）

| 项 | 结果 |
|---|---|
| 全量 442 kernel 编译 | ✅ `KERNEL_EXIT=0`（`htcore1000` + `htcore1500`） |
| `setup.py bdist_wheel` | ✅ `WHEEL_EXIT=0`（`flash_attn_2_cuda` .so ≈1.8GB，wheel ≈840MB） |
| 前向 non-causal（fp16） | ✅ `max|diff| vs 参考 ≈ 4.9e-4` |
| 前向 causal（fp16） | ✅ `≈ 9.8e-4` |
| 反向梯度 | ✅ 非 NaN、量级正常 |
| 前向 bf16 | ✅ `≈ 3.9e-3` |

参考实现：`softmax(QKᵀ/√d)V`（注意 q/k/v 为 `[B,S,H,D]`，比对前须 permute 到 `[B,H,S,D]`）。
构建/测试完整流程见 `mars-hpcc-offline-build` 技能（离线真卡机 conda+venv 无 docker 方案）。

## 6. 可复用经验（同类包迁移）

- **torchvision / torchaudio / apex** 等与 flash-attention 同构（CUDA 兼容框架 + CUTLASS/kernel 生成），可直接复用本案例 + `rules.json` + `mars-hpcc-offline-build` 流程。
- **triton** 最难（编译期 + 运行期都重度依赖 SDK），放最后单独处理。
- 迁移三件套：`convert.py`（边界感知替换）+ `rules.json`（规则）+ `verify`（残留核查）；构建走 `mars-hpcc-offline-build`（cu-bridge 包装 + make kernel + setup.py + 真卡测试）。