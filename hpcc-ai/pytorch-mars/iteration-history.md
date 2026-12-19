# pytorch-mars 迭代历史与经验

> 方法论技能：`mars-hpcc-torch`（本仓库 skills/ 有存档）
> 核心结论：**框架移植 = 系统化命名适配 + 构建链对齐 + 版本命名对齐 + 算子缺口处置 + 门禁验证，而非重写。**

## 版本线（2026-12-18 更新：六版本全部发布完毕）

| 版本 | 状态 | 说明 |
|---|---|---|
| torch 2.0.0 + hpcc 3.10.2.6 | ✅ 已发布（12-17） | cp310（上游 ABI 边界） |
| torch 2.4.0 + hpcc 3.10.2.6 | ✅ 已发布（12-17） | cp312 |
| torch 2.6.0 + hpcc 3.10.2.6 | ✅ 已发布（12-18） | cp312，mcPytorch 2.4 三方合并 |
| torch 2.8.0 + hpcc 3.10.2.6 | ✅ 已发布（12-18） | cp312，补完发布（工具链适配+构建+测试） |
| torch 2.10.0 + hpcc 3.10.2.6 | ✅ 已发布（12-17） | cp312，与官方参照包命名精确一致（CA-1） |
| torch 2.13.0 + hpcc 3.10.2.6 | ✅ 已发布（12-17） | 首发版本，G0–G5 全门禁；参照包 hpcc-pytorch2.13-py312-3.10.2.6-x86_64.tar.xz |
| torch 2.15.0 + hpcc 3.10.2.6 | ✅ 已发布（12-18） | 七版本齐；MetaX 2.13 适配层三方合并；同日补完分布式（ProcessGroupNCCL + hccl 5/5、功能 27/27） |

发布仓库 `mzyuan-metax/pytorch-mars`：tag `<版本>-mars3.10.2.6` ×6（不带 v）+ GitHub Release ×6。
工作区全貌（目录/产物/测试/待办）见 [iteration-status.md](iteration-status.md)。

## 两条不变式

1. **`torch.cuda` 命名空间保留**——Mars 栈是 CUDA 兼容生态的换皮版，cu-bridge 呈现 CUDA 接口；
   改名破坏生态兼容且违背参照包一致性。只改框架自身命名空间（maca/MetaX/mc/mx→hpcc/Mars/hc/ht）
   与 SDK 符号层。
2. **官方参照 wheel = 一致性基线**——版本命名（CA-1）、torch.ops schema（CA-2）、
   符号面（nm 对照）、行为差异归因均以参照包为基准。

## 六段 SOP（S1~S7）

- **S1 基线与参照**：上游 tag 独立成提交；参照 wheel 解包分析；版本升级用三方合并
  （base=上一版上游 / ours=新版上游 / theirs=上一版适配成品）。
- **S2 命名适配**：映射规则见技能 `references/mapping-rules.md`；保护项/DNR；
  `USE_HPCC` 设备守卫 + 预处理器配平计数；设备侧 C++17 / 宿主侧 C++20；launcher 分派语义核对。
- **S3 离线构建**：cu-bridge（nvcc→cucc→htcc）；`htcc` 在 `$HPCC_PATH/htgpu_llvm/bin/`；
  离线 venv 依赖；硬门槛防骨架 wheel；防假 PASS 三步（RC/mtime/nm）。
- **S4 版本命名**：`PYTORCH_HPCC_VERSION` 注入 PEP 440 本地段 `+mars<SDK版本>`；
  元数据预期差异白名单（git_version/构建路径/RECORD）。
- **S5 算子适配与缺口处置**：hctlass 实做（如 int4mm 净新增益，ground truth 用 CPU 参考实现）；
  缺口三分类（硬件限制/架构限制/SDK 能力缺口）；stub/fallback 干净降级 + schema 保持。
- **S6 验证门禁**：CA-1 版本命名 / CA-2 符号覆盖（案例 4362=4362）/ 算子精度矩阵（G2）/
  框架测试（G3）/ nm 一致性对照（探 hccl* 目标符号）/ R22 docstring 归因法 / 审批不 bypass。
- **S7 发布**（注记）：push 审批锁定分支/tag → release + 产物附件 + SHA256SUMS 校验链。

## 已知坑 Top-10（详表见技能 references/pitfalls.md）

1. hctlass 头须先于 ATen/cuda_bf16 包含（cu-bridge shim 宏冲突）。
2. TORCH_FN/yaml 注册 = 加载期地址物化；符号缺席 → import torch 必败。
3. make 假 PASS：失败仍打包骨架 wheel——硬门槛（体积下限+verify）。
4. 静默失败编译开关（htcc 退出 0 不产 .o）——可疑开关逐 TU 隔离验证。
5. include 子目录缺头误诊（运行时头在 `include/hcr/`）；find 不跟随 symlink。
6. 盲替换误伤（mxn 矩阵术语、tokenizer 词表）——保护清单+长串优先+专项抽查。
7. launcher 分派语义：opaque/nocast vs dynamic-cast 产生值转换损坏（where P0 案例）。
8. vendor 世代漂移（kineto 类子模块旧于参照）——以参照 wheel 对齐版为准。
9. venv 污染：构建 venv 与测试 venv 分离；HPCC_PATH 是部署契约。
10. NCCL 表面缺口门控：nm 探 hccl* 目标符号定论，真缺才降级。

## 功能缺口处置案例（2.13 进行中沉淀）

- **fp8×fp8**（RowwiseScaledMM/ScaledGroupMM）：硬件限制（sm90 专用）→ 文档化缺口。
- **AsyncMM**：深绑 sm90 TMA warp-specialized → sm80 不可 port；缺 NCCL 风格 chunk-signal 原语。
- **GroupMM bf16 fast path**：hctlassContiguousGroupedGemm 不支持 bf16×bf16 → fallback 保可用 + 提 SDK 需求。
- **int4mm**：参照 wheel 本身是缺口（运行报错），hctlass 实做 + 真卡验证 24/24 = 超参照净新增益。