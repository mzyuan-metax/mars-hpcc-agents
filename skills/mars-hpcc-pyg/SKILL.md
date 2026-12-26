---
name: mars-hpcc-pyg
description: 维护 pyg-mars 仓库（PyTorch Geometric 图神经网络库 2.8.1 → Mars HTHPCC，零源码语义改动集成验证型移植）：上游树原样（唯一改动=版本串对齐 2 文件 2 行）、纯 Python 无 CUDA 扩展面、HPCC_PATH 门控坑（未设置则 import torch_geometric 崩溃）、GNN 算子 12/12 + 上游 pytest 子集 179/1 + API 面支持率 84.9%。触发词：pyg-mars 维护、PyG Mars、图神经网络 Mars、torch_geometric Mars、GCN/GAT Mars。
---

# mars-hpcc-pyg —— pyg-mars 仓库维护

> 维护 `mzyuan-metax/pyg-mars`（tag/Release v2.8.1）——PyTorch Geometric（PyG，
> `import torch_geometric` 命名空间与 API 与上游完全一致）→ Mars HTHPCC。**零源码语义
> 改动的集成验证型移植**：上游树原样保留（test/docs/examples/benchmark/docker/graphgym
> 原始结构），唯一树内改动 = 版本串对齐（2 文件 2 行）。PyG 2.4+ 上游已将 scatter 等核心
> 算子纯 PyTorch 化——**无 CUDA 扩展面、无 cu-bridge 需求**。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/pyg-mars |
| 上游基线 | pyg-team/pytorch_geometric tag 2.8.1（commit 6bc9810；上游 tag 树内版本串 2.8.0.post1 vs PyPI release 2.8.1——diff 核实仅版本串一行之差，本树对齐 2.8.1 与官方 release 逐字节一致） |
| Mars 版本标识 | `pyg2.8.1-hpcc3.10.2.6`（框架名=PyG 通用简称） |
| 分支 | main + v2.8.1 双分支；tag v2.8.1 |
| wheel | 纯 Python `torch_geometric-2.8.1-py3-none-any.whl`（1.3MB，flit 离线构建） |
| 运行时 | mars torch 2.13.1（pytorch-mars H2D 修复版）+ HTHPCC SDK 3.10.2.6 |
| 工作树 | dsh-space `pyg-mars-work/`（push-tree/ + real/ + ref-pypi/ 物料） |

## 依赖关系

**依赖栈（离线 wheelhouse，--no-index）**：mars torch 2.13.1 + numpy 1.26.4 / scipy 1.13.1 /
networkx / aiohttp / fsspec / jinja2 / psutil / pyparsing / requests / tqdm / xxhash /
pytest / flit_core / setuptools≥77 / typing-extensions≥4.10 / sympy≥1.13.3 / scikit-learn 1.5.2。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-offline-build` | 离线 venv/wheelhouse/真卡验证方法论（本移植主依据） |
| `mars-hpcc-dev-frameworks` | hcPyTorch torch.cuda 映射与 HPCC_PATH 门控背景 |
| `mars-hpcc-torch` | pytorch-mars 框架构建（mars torch wheel 来源） |
| `mars-hpcc-github` | 发布规范 |

## 移植经验（核心资产）

1. **HPCC_PATH 门控坑（平台级铁律）**：未 `export HPCC_PATH=/opt/hpcc` → `import
   torch_geometric` 崩溃（`ImportError: cannot import name 'hpcc' from
   'torch._inductor.config'`，经 isinstance → torch._dynamo → _inductor.utils 链触发）。
   根因：mars torch `USE_HPCC = bool(os.getenv("HPCC_PATH"))`——未设置时 config.py 跳过
   config_hpcc 注入，而 utils.py 无条件 import hpcc。**任何使用 mars torch 的进程必须设
   HPCC_PATH**（平台级约定，非本移植引入）。
2. **libtorch_cuda 链接闭包缺 libruntime_cu**（mars torch 已知问题）：第三方 AOT/JIT .so
   dlopen 失败；PyG 纯 Python 不触发，测试环境预置 LD_PRELOAD 双件套兜底
   （libruntime_cu.so + libhpcc_mathlib_host.so）。
3. **良性 warning 两类**（非错误）：import torch 时 flash_attn UserWarning（mars torch
   导入期探测固有噪声）；首次 GPU backward 的 cuBLAS context warning（懒初始化瞬态，
   数值不受影响）。
4. **torch.compile/Inductor 不可用**（venv 未装 triton）：上游 test_compile_* 报
   TritonMissing；eager 路径全功能——需编译路径另装 hcTriton（triton-mars 产物）后复测。
5. **上游文档巧合串中和**（审计门禁先例）：docs 基准硬件转储行含 Intel 10GbE 网卡型号
   巧合串（X### 形态，非 Mars GPU 型号）——为过 X 系型号全树审计做最小中和（token →
   泛称 "10GbE SFP+ Ethernet Controller"，语义不变，全树唯一一处）。
6. **数据集离线替代**：Planetoid Cora/CiteSeer raw 文件预置 → Planetoid.process() 离线
   完成（已验证）；或合成 FakeDataset/StochasticBlockModelDataset。

## 编译

```bash
export HPCC_PATH=/opt/hpcc   # 必需（见坑 1）
/opt/conda/bin/python3.12 -m venv ~/venv-pyg          # 隔离 venv（严禁复用其他项目 venv）
pip install --no-index --find-links=<wheelhouse> <mars torch + 依赖清单>
pip wheel --no-deps --no-build-isolation -w dist .    # flit 纯 Python wheel
pip install --no-index --no-deps dist/torch_geometric-2.8.1-py3-none-any.whl
```

资源纪律：CPU 密集 taskset -c 0-7 nice -n 10；GPU 测试 gpu-run.sh 排队严禁抢卡；
一键脚本 mars/scripts/setup_venv_pyg.sh。

## 测试与验证

- **轨 A 核心 GNN 算子 12/12 PASS**（GPU + CPU 双轨，vs 独立纯 PyTorch 参考 + GPU-vs-CPU
  梯度对拍）：GCNConv fwd 2.4e-07/grad 2.9e-06；SAGEConv/GraphConv/GATConv(h=2) 同量级；
  scatter sum/mean/max/min/mul ≤4.8e-07；aggr 5 项 ≤2.4e-07；CPU 轨 scatter/aggr 位级一致；
  Planetoid Cora/CiteSeer 离线加载 + GCN GPU 前向 vs CPU 一致（≤2.7e-07）；stderr 零 HCR；
- **轨 B 上游 pytest 子集 16 文件：179 passed / 1 failed / 15 skipped**（94.6s）——唯一
  failed = test_compile_multi_aggr_sage_conv[cuda:0]（torch.compile 需 hcTriton，诚实定界）；
  15 skipped 全为上游 withPackage 可选依赖门控；
- **轨 C API 面 introspection：736 项 = tier1 独立验证 31 + tier2 可导入 594 + tier3 受限
  111；面支持率 84.9%**（机器可读 mars/reports/data/）。

## 性能优化波次（2026-12-26 轮 #23 闭环）

- **mars/PERF.md 在位**：GNN conv 前向 GPU/CPU 对照（N=20k/E=200k）——GCNConv
  **133.4×**（221.89→1.66 ms）/ SAGEConv **344.1×**（395.23→1.15 ms）——scatter/
  aggregate 聚合面加速兑现（纯 Python 移植面下 torch 原语 scatter 路径）。
- 运行依赖入档：xxhash（fa-venv 中转补装）；PYTHONPATH 源口径（pyg-src tar）。

## 已知限制 / 边界

- torch.compile/Inductor 不可用（需 hcTriton；eager 全功能）；
- 可选扩展未安装（111 项 API 面受限）：graphgym 78 项（需 pytorch-lightning/yacs）、
  explain 18 项（captum）、llm 15 项（transformers/vllm 生态）——按需 pip install extras
  （离线 wheelhouse 补包后）；
- 数据集自动下载需外网（离线替代 = 预置 raw / 合成数据集，已验证）；
- torch_scatter/torch_sparse/torch_spline_conv 不提供（PyG 2.4+ 核心不依赖；原生 scatter
  已验证位级~1e-7；未来加速属 cu-bridge 移植课题，当前无需求）；
- CuGraphSAGEConv/CuGraphGATConv 需 cuGraph 运行时（未安装，导入面存在运行不可用）；
- 分布式/多卡未验证（范围 = 单卡算子/层/数据栈）；性能未评测（功能正确性验证）；
- fp64/半精度专项未覆盖（核心验证 fp32；GATConv dropout/edge_weight/bipartite 分支
  上游测试子集部分覆盖）。

## 更新说明

- 2026-12-24：v2.8.1 发布（main + v2.8.1 双分支，纯 Python wheel）；维护技能建立。

## SDK 兼容

以 hpcc SDK 3.10.2.6 + mars torch 2.13.1 校准；HPCC_PATH 门控为平台级约定——mars torch
版本线升级须复验轨 A/B/C（verify_gnn_ops.py + run_pytest_subset.sh + api_coverage.py）。