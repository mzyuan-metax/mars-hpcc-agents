# 跨项目关键经验（key-lessons）

> 从 vllm-mars、pytorch-mars、离线真卡构建、镜像迁移等实战中提炼的通用经验。
> 平台 API 细节查 `skills/mars-hpcc-dev-*`；框架专属细节查 `hpcc-ai/`。

## 1. 编译链与构建

- **cu-bridge 三层链**：`nvcc` 接口 → cu-bridge `cucc` 包装器 → `htcc` 设备编译器；
  `CUCC_PATH=$HPCC_PATH/tools/cu-bridge`。
- **htcc 位置陷阱**：在 `$HPCC_PATH/htgpu_llvm/bin/`，不在 `bin/`（后者是运行时工具）；
  `which htcc` 失败 ≠ SDK 缺件。
- **include 子目录**：宿主 g++ 编译的 TU 需要 SDK include 全子目录（运行时头在 `include/hcr/`）；
  htcc 有内置路径兜底、g++ 没有。报「缺头」先查子目录。
- **语言标准拆分**：设备侧 C++17（cu-bridge 呈现的 CUDA 方言上限）、宿主侧 C++20（`-Xcompiler` 透传）。
- **CMake 目标架构**：`CUCC_TARGETS=htcore1000`（可按机型覆盖）；构建入口统一触发 `USE_HPCC` 门控。

- **htcc asm 约束全谱**（flash-kda 续攻实证）：仅 32 位整型寄存器可用——`=r`/`r` 过，
  `=f`/`=d`/`=h`/`=l` 全部 invalid；含浮点内联 asm 的 kernel 在编译层即死，移植前先评估。
  用户侧修复（triton-mars 兼容重写 → 数学库调用，bit-exact）与 SDK 实现落点见
  [sdk-iteration-items.md](sdk-iteration-items.md) 第 1 项。
- **hcblasLt 版本编码 ≠ cuBLAS**：hcBLAS 版本编码 = MAJOR*10+MINOR（=10），与 `CUBLAS_VERSION>=11600`
  守卫不可比——原守卫会把整个 cublasLt 融合路径预处理掉；应改 `defined(CUBLAS_VERSION)`
  （fa-subs fused_dense_lib 实证，改后 RELU/GELU epilogue 经 hcblasLt 可用）。
- **hcTriton bf16 tl.sum 缺口**：bf16 tile 的 tl.sum → MLIR unrealized_conversion_cast 失败
  （fp16 正常）；算子内绕开（fp32 累加）、后端缺口仍在（flash-prefill 实证）。
- **远程构建机 PATH 无 ninja**：torch 构建回退串行 distutils（57 单元 >40min）；
  解 ninja 二进制进 PATH → 并行 ~6min（fa-subs 实证）。

## 2. 防假 PASS（产物可信）

真实发生过的坑：make 失败仍 exit 0 并打包空壳 wheel。三步核验缺一不可：

1. 构建 RC=0；
2. 关键 `.so` mtime 新鲜（确系本轮重编）；
3. nm 对照新符号/修复符号在位。

另：硬门槛 = wheel 存在 + 体积下限 + verify 脚本非零退出即失败；
大文件传输后接收端必须重算 sha256（0 字节损坏件真实发生过）。

## 3. 命名替换（maca→hpcc）

- **必须边界感知**：盲替换会伤自然词（`Obamacare→Obahpccre` 真实事故）、tokenizer 词表、
  `mxn` 矩阵术语。规则分 exact/camel/prefix 三类，长串优先。
- **DNR 清单常驻**：`cuda/cucc/sm_80/threadIdx/__device__` 等 CUDA 兼容语义两栈共用，永不替换；
  `MX_SCALE`/`dsml` 等非厂商 token 不替换；**行业标准格式名也不替换**——`MX`（OCP microscaling，
  如 MXFP4/quack `mx_utils`）是格式标准术语非厂商 token（pytorch-mars 2.13 教训：误改 `ht_utils`，P2 回退）。
- **verify + 人工审查**：替换后跑残留扫描，已知误报逐条确认；全大写 `MC_*/MX_*` 宏需人工过。

## 4. 验证门禁范式（框架移植）

- **CA-1**：产物命名/METADATA/版本字段与参照包精确一致；预期差异（git 戳/路径/哈希）走白名单。
- **CA-2**：torch.ops schema 与参照全等（案例 4362=4362）；nm 符号面全分类零未归因。
- **G2 算子精度**：矩阵 × dtype × shape，GPU vs CPU 参考（不是参照 wheel），TF32 关闭保公平。
- **G3 框架测试**：P0/P1 分级 + 场景覆盖；**禁止以上游 docstring 期望为断言**（会双伪失败）。
- **R22 归因法**：docstring 不符项 = 参照环境独立复现 → 源码级归因 → 定性 → 抽查留痕。
- **launcher 分派语义**：opaque/nocast vs dynamic-cast 差异会产生值转换损坏（where P0 案例），
  静态审查易漏，必须入评审清单 + 算子矩阵兜底。

## 5. 离线真卡工程

- 依赖本地预下载 → rsync 带入；`pip install --no-index --find-links`；构建/运行依赖分别凑齐。
- 构建 venv 与测试 venv 分离（构建污染禁用测试）；`HPCC_PATH` 是部署契约。
- ssh 损坏配置用 `-F /dev/null` 绕开；凭据一律环境变量（RH/RU/RP），脚本不留默认值。
- 无 GPU/小内存机器编不动全量 kernel：本地只做替换正确性验证，编译+e2e 上真机。

## 6. 功能缺口处置规范

- 三分类定性：**硬件限制**（文档化）/ **架构限制**（文档化，待栈成熟）/ **SDK 能力缺口**
  （fallback 保可用 + 向 SDK 方提需求）。
- stub/fallback 必须干净降级：明确报错消息、注明过渡态与根因，勿写失准口径误导维护者。
- schema/注册保持（CA-2.1 不受影响）；逐缺口文档化（根因/决策/影响）入交付报告。
- 缺口可能反超：参照 wheel 自身缺口（如 int4mm）可用 hctlass 实做 + CPU 参考实现验证，
  做成净新增益。

## 7. 工程习惯

- 版本升级移植用三方合并复用适配层（base=旧上游 / ours=新上游 / theirs=旧适配成品）。
- 与上一版分支的 diff 必须「全部可解释」——解释不了的就是回归。
- 规则/坑写进技能要带实证来源（deb 包、SDK 头文件、真机输出），不写「据说」。
- 仓库/分支/提交形态遵守组织约定（孤儿单提交、信息格式、作者、tag 前缀），发布前复验 sha256。
