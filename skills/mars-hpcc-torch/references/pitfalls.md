# 坑点详表（框架移植 Mars HTHPCC 实战）

> 五分类：构建链 / 算子 / 命名替换 / 一致性 / 工具链。每条 = 现象 / 根因 / 处置 / 实证来源（来源以「案例」通用化表述；数字为真机实证锚）。配套 `SKILL.md` top-10 摘要。

## 一、构建链类

| # | 现象 | 根因 | 处置 | 实证来源 |
|---|---|---|---|---|
| B1 | make 失败仍打包「骨架 wheel」（十 MB 级空壳），流水线看似成功 | 构建脚本无硬失败逻辑（make 失败 exit 0 继续打包），verify FAIL 被掩盖 | 硬门槛三件：wheel 存在 + 体积下限（如 >100MB）+ verify 脚本非零退出即整体失败；封死骨架 wheel 流出 | G1 构建实践（首轮即抓到 11.8MB 骨架 wheel） |
| B2 | 增量构建产物疑似未重编 / 旧 .so 残留（假 PASS） | 增量构建缓存、时间戳未刷新 | **防假 PASS 三步**：① 构建 RC=0；② 关键 .so mtime 新鲜度（确系本轮重编）；③ nm 对照新符号/修复符号在位（含「旧 stub 字符串消失」防假验证） | int4mm 案例（三步全过才认产物） |
| B3 | 报「缺头 hc_runtime_types.h、全系统不存在」 | 头实在 `include/hcr/` 子目录；`find` 不跟随符号链接（/opt/hpcc 是 symlink）误报；宿主 g++ 无内置 include 路径（htcc 有兜底）——三者叠加误诊为「SDK 缺件」 | 先查 include 子目录与 symlink（`find -L`/解析后路径）；宿主编译 TU 需 `CPLUS_INCLUDE_PATH`/`C_INCLUDE_PATH` 覆盖 SDK include 全子目录 | G1 调查案例（初判「SDK 缺头」被推翻，实为路径误诊） |
| B4 | 编译开关使 htcc **静默退出 0 且不产 .o**，到链接期才暴露 | `-htgpu-hoist-else-arrive=true` 类开关在特定 TU 静默失败 | 受影响 TU 单独关闭该开关；可疑开关逐 TU 隔离验证（单 TU 编译 + .o 产出检查） | 2.10→2.13 工具链适配实践 |
| B5 | 门控 commit 单 TU 编译通过、全量构建却失败 | `#if/#endif` 配平失衡（门控加了 #if 漏闭合 #endif），且单 TU 测试集未覆盖门控结构体的消费 TU | **门控类改动复核必附预处理器配平计数**（逐文件 #if*/#endif 相等）；消费 TU 一并入单 TU 测试集 | 构建修复实践（一次复核遗漏后入规） |
| B6 | kernel 符号缺席 → `dlopen` 失败 → `import torch` 必败（构建本身「成功」） | yaml dispatch 注册经 `TORCH_FN=CompileTimeFunctionPointer`（NTTP）在库加载期**物化函数地址**（GOT 急切重定位）——地址引用不惰性；纯调用引用（惰性 PLT）则仅调用期崩 | 过渡期以 stub 保注册（签名逐字、干净报错）；**符号扫描必须含三面：yaml dispatch + 显式注册 + 全树 C++ 引用**；import 冒烟作为构建后第一硬门槛 | int4mm/ScaledGroupMM 案例（P0 打回后修复模式） |
| B7 | 构建 venv 被构建过程污染、测试不可用 | 构建与测试共用 venv | 构建 venv 与测试 venv 分离（构建污染即禁用）；`HPCC_PATH` 是部署契约（未设则运行时崩溃类问题，纳入冒烟 canary） | G1 实践 |
| B8 | vendor 子模块（kineto 类）报枚举成员缺失/虚方法缺失 | 树内 vendor 为旧世代（上一版适配内联）vs 参照 wheel 为新世代——MetaX 新版 vendor 源不随 wheel 分发 | 按参照对齐具体成员（枚举值/虚方法），**不整版换上游**（内部栈特有改动会丢）；成员级扫描定差异面 | 构建修复实践（kineto 两枚修复） |
| B9 | cudnn_frontend 集群 TU 解析失败 | frontend 1.x 需 cudnn 9 符号，cu-bridge 提供 cudnn 8.4 | **能力门控排除 frontend、保留 v7 回退路径**（整排除会切断 v7 破坏 conv、偏离参照）；nm 验证 frontend 符号×0 + v7 包装在位 | 构建实践（门控精化裁决） |
| B10 | CMake Generate 拒绝 CUDA 方言（上游要求 C++20，编译器呈现 CUDA 11.x 上限 C++17） | cu-bridge 呈现 CUDA 11.6 → CMake 对 11.x 编译器方言上限 C++17；上游新版把标准升到 20 | 设备侧强制 C++17（方言适配）+ 宿主侧经 `-Xcompiler -std=c++20` 透传（加性、可回退）；先单 TU 实验实证再全量；伪装高版本被 cuda.cmake 版本一致性检查封死（勿试） | 构建实践 |

## 二、算子类

| # | 现象 | 根因 | 处置 | 实证来源 |
|---|---|---|---|---|
| A1 | SDK 自家 hctlass MoE w4a16 kernel `static_cast<float>` 编译失败（多 errors） | cu-bridge `cuda_bf16.h:5` **无条件** `#define __HPCC_NO_BFLOAT16_CONVERSIONS__` → `__hpcc_bfloat16::operator float()` 被宏门控移除（SDK 级 bug：SDK 头与 cu-bridge shim 宏冲突） | **hctlass 头必须先于 ATen/cuda_bf16 链包含**（include 顺序规避）；排查此类「SDK 代码编不过」先查宏冲突 | int4mm 案例（曾误判为 SDK DEQUANT 缺陷，机制后查明） |
| A2 | 输出写空指针 → Memory Violation trap | hctlass kernel 将 `params.ptr_C` 交 epilogue 存储结果（`ptr_D` 在 operator() 中是死代码） | **输出经 ptr_C 传递**（参照同栈既有调用方模式） | int4mm 案例 |
| A3 | K=160/192/288/320 等结果损坏，128/256/512/1024/2048 全对 | 部分 128-K stage 假设 `K%128==0`（硬件约束实证） | host 侧 K 零填充至 %128（对齐输入零开销） | int4mm 案例 |
| A4 | N=65 等尾 tile 触发 Memory Violation | N 尾 tile 不满 `%64` 时 trap | host 侧 N 零填充至 %64；M 任意（行谓词完好） | int4mm 案例 |
| A5 | `qGroupSize=256` 报错不可用 | hctlass w4a16 groupwise selector 上限 ≤128 | TORCH_CHECK 干净报错 + 文档化限制 | int4mm 案例 |
| A6 | int4 packing 语义不匹配（数值错乱） | PyTorch 规范 packing=uint8 [n,k/2]、无符号偏置 nibble（u=value+8∈[0,15]）、低 nibble=偶数 k；hctlass=uint8 [N,K/2] 行主序、低 nibble 先行、nibble 按 two's-complement int4 [-8,7] 解释 | 桥接=逐 nibble 偏置翻转（u^8==u-8 mod 16）→ **逐字节 XOR 0x88**（nibble 序不变；一次性、作用于缓存权重）；CPU LUT 与 NVIDIA magic-num 双证 | int4mm 案例 |
| A7 | 零点语义差异（hctlass dequant=val*scale 无零点；PyTorch=val*scale+zero） | hctlass w4a16 无零点参数 | 零点经 **fp32 修正项** S@zero^T 精确加入（S=A per-group fp32 行和、零物化）——较 NVIDIA 路径（hfma2 bf16 舍入 dequant）精度更优 | int4mm 案例 |
| A8 | `torch.where` 系统性损坏：正整数透传、正小数向零截断（3.14→3.0）、负值归零（→0.0），模式=`max(0,trunc(x))`；n=1M 100%、确定性；CPU 正确 | **迁移回归**：where 的 `gpu_kernel_opaque`（nocast、位级选择）被误换 dynamic-cast launcher → opaque 分派下 functor scalar_t=uint32 ≠ 输入 fp32 → dynamic-cast 路径做 fp32→uint32 **值转换**（float→unsigned=向零截断+负饱和）；where 是全树唯一 opaque 分派 CUDA kernel（余替换均 actual-type no-op 无害） | 还原基线 launcher（精确回归基线提交）；**四层验证**（静态复核/构建勘察/nm 符号对照/运行时位一致）；教训=launcher 分派语义核对入评审清单、算子精度矩阵全量兜底 | where P0 案例 |
| A9 | `F.scaled_dot_product_attention` 输出 100% 全零（手动 matmul+softmax+matmul 却正确） | SDPA 内部掩码路径依赖 `where`——同根因**下游受害者** | where 修复连带治愈（sdpa_math/sdpa_causal 全 PASS、zero-frac 1.0→0.0）；意义=单 fundamental 算子回归波及 transformer 核心，靠算子矩阵逐算子 GPU-vs-CPU 比对暴露 | where P0 案例 |
| A10 | 算子矩阵首跑大量 FAIL（假阳性混杂） | 测试 harness bug（shape 解包）/ cudnn TF32 默认 True（~1e-3 级）/ 容差标定不当 / 真缺陷混在一起 | **TF32 显式关闭**保 fp32 公平比对；容差分级标定（特殊算子放宽须书面依据）；FAIL 逐条定性甄别（脚本缺陷/容差/真缺陷）后再下结论 | G2 实践（25 FAIL 甄别后仅 1 类真缺陷） |
| A11 | cumsum fp16 精度「超标」 | fp16/bf16 前缀累加**固有不定**（误差随位置线性增长）——非缺陷 | 降为 WARN 报告项（fp32 cumsum 仍门禁）；书面依据留档 | G2 实践 |

## 三、命名替换类

| # | 现象 | 根因 | 处置 | 实证来源 |
|---|---|---|---|---|
| N1 | `transpose_mxn→transpose_htn` 被「替换」，破坏 inductor 测试 | `mxn` 是 FBGEMM 矩阵术语、**非沐曦命名**——盲子串替换误伤 | revert + `mxn` token 保护（本地分支限定例外）；以方向断言入预期差异白名单（NW=mxn 树状态/RW=htn 参照状态，反向即回退） | 迁移评审 P1 案例 |
| N2 | `MX_SCALE`/`mxfp4` 等被替换风险 | OCP MX 浮点格式术语、与沐曦无关；前缀规则若大小写不敏感会命中 | 显式保护（或确认小写词首规则天然不命中全大写）；**大小写不敏感扫描/verify 会误报**——人工审查勿当残留 | 跨项目 known-issues + 本树 grep 实证（200+ 处） |
| N3 | tokenizer/vocab 词表损坏（跨项目先例） | 子串替换伤词表条目 | tokenizer/vocab 类文件专项抽查（替换前后 diff 审查）；vendor 第三方代码占比高的树谨慎评估盲替换 | vLLM 迁移先例 |
| N4 | 厂商标识替换大小写口径混乱 | 不同仓库成品口径不同（`MetaX→Mars` vs `metax→mars`） | 以目标仓库既有成品/上游惯例为准；**两口径不可互搬**（见 mapping-rules.md §4） | 跨项目对照 |
| N5 | 全大写宏漏替换（MC_*/MX_*/MCCL_*） | 通用 CLI 防误伤（MATCH/MAX/MIX）不自动替换全大写前缀 | 人工逐个确认后替换（MC_→HC_、MX_→HT_、MCCL→HCCL）；verify 报告单列此类 | mapping-rules.md §5 |

## 四、一致性与验证类

| # | 现象 | 根因 | 处置 | 实证来源 |
|---|---|---|---|---|
| C1 | 远程参照包 **0 字节**（损坏），使用才暴露 | 传输失败/中断后残留空文件 | 大文件传输后**接收端必须重算 sha256** 与发送端基线比对（大小校验只是第一道）；失败残留先删再传；未经校验文件不得作依据 | G0 事件（重传闭环） |
| C2 | `nm -D libnccl.so \| grep ncclCommWindowRegister`=0 被误读为「符号缺席→调用期崩风险」 | cu-bridge 以 **static inline wrapper** 提供 nccl*→hccl* 映射——nccl* 名从不是动态符号；真实调用目标 hcclCommWindowRegister 实有 | 对 cu-bridge 映射 API：①读 nccl.h 确认 wrapper/别名形态；②nm 探 **hccl\* 目标符号**再下结论；本项零风险结案（window-register 路径实际可用） | 构建实践（预判被深查推翻后更正） |
| C3 | 自编译 vs 参照 wheel 体积/符号大量「差异」告警 | release vs debug(-g) 构建（数百 MB 级差）；ELF 符号行级差含**地址伪影**；真实文件集差另有归因 | 体积/条目差按名称级分类 + 真实文件集差归因（测试产物/工具库/构建期生成物）；核心运行时库在位 + import PASS 即非关键 | G1/G4 实践（275 条目差全归因范例） |
| C4 | 元数据天然差异被误报为不一致 | git_version（源码 commit 必然不同）、构建路径/时间戳、RECORD 内容哈希（构建不可复现） | **预期差异白名单**（expected）先行登记：git_version=expected、RECORD 仅比路径集合不比哈希、每条差异强制定性（expected/reasonable/defect） | G4 一致性实践 |
| C5 | `dir(torch._C)` 内部属性差异若干 | 基线树差异（内部下划线属性的 pybind 绑定形式不同）；公共面（非下划线）差异=0 | 定性 expected（基线树差异类）；**Python 包装器调用将 AttributeError 的记档为功能缺口**（绑定形式差异≠功能缺席，需逐条功能面核验） | G4 实践（5 条账目吻合范例） |
| C6 | 算子行为与上游 docstring 不符（多例） | 上游原生行为/参照固有/迁移引入三种可能混杂 | **R22 归因法四步**：参照环境独立复现 → 源码级归因（native C++/Python wrapper/迁移 diff 触碰面）→ 定性 → 运行时抽查留痕；G3 用例**禁止**以上游 docstring 期望断言（会双伪失败） | R22 案例（三 loss 函数双闭环） |
| C7 | 一致性 verdict 有 FAIL 但全是「未分类」噪声 | 差异未逐条定性 | 差异全分类进台账（expected/reasonable-remove/reasonable-add），**unclassified=0 才过**；台账条目数与消费重跑账目自核验（N=M+N 吻合） | G4 实践（1396 条全消费范例） |

## 五、工具链与环境类

| # | 现象 | 根因 | 处置 | 实证来源 |
|---|---|---|---|---|
| T1 | `which htcc` 失败 → 误判「SDK 缺 htcc」 | htcc 实在 `$HPCC_PATH/htgpu_llvm/bin/`（不在 `bin/`，后者是 hpccinfo/hcclras/ht-report 等运行时工具）；系统无 PATH 配置（profile.d 缺失） | 建 `/etc/profile.d/hpcc.sh`（HPCC_PATH/PATH/LD_LIBRARY_PATH）；「缺件」结论前先核对实际布局与 PATH | G0 误诊澄清案例 |
| T2 | `find /opt/hpcc` 报 0 文件 | /opt/hpcc 是符号链接（→/opt/hpcc-3.10.2），find 默认不跟随 | `find -L` 或解析后路径；勿被误导重装 SDK | G0 实践 |
| T3 | NCCL 新特性（comm-offload/maxP2pPeers）编译失败或成员缺失 | cu-bridge 把 NCCL_VERSION_CODE 映射 HCCL_VERSION_CODE（满足版本阈值）但表面缺口处置**不一致**：有的真缺（hcclConfig 无成员/无 ncclCommSuspend/Resume）、有的是 inline wrapper 转调实有符号 | 逐符号 nm 探 hccl* 目标定论（C2 方法）；真缺才门控：宏定义处 `&& !defined(USE_HPCC)` + 消费侧 #else 干净降级（TORCH_CHECK 明确消息）；表面处置不一致可询问 SDK 方统一 | 构建实践（两真缺一 wrapper 范例） |
| T4 | 离线机 cu-bridge `gnu` wrapper 坏 / `bin/nvcc` 不存在 | SDK 打包差异（跨项目通识） | 自建 nvcc/gnu→cucc 包装器；**不要软链 cucc/nvcc 进中转目录**（cu-bridge 依自身目录定位 conf.json，CUDA_HOME 直指 `$HPCC_PATH/tools/cu-bridge` 本尊）——详见 `mars-hpcc-offline-build` 技能 | 跨技能引用（offline-build 实战） |
| T5 | 长命令/nohup 经 SSH exec 超时被杀 | paramiko exec_command 对长任务不适用 | nohup+setsid detach + 轮询日志，或本地后台 watcher；大文件传输带进度与大小校验、完成后 sha256 | 远程构建/传输实践 |
| T6 | 本地 /tmp（tmpfs）瞬时打满触发 ENOSPC、上传作业被杀 | tmpfs 容量小 | 打包/暂存用大盘路径；传输失败重传后**必须重新校验**（与 C1 联动） | G0/G1 传输实践 |

## 使用建议

- 排障顺序建议：先查本表分类（构建链→算子→一致性→工具链），再沉到具体案例细节；
- 每类「处置」列的模式可直接复用（硬门槛/防假 PASS/stub 保注册/门控配平/预期差异白名单/R22 归因法）；
- 新坑发现后按同格式追加（现象/根因/处置/来源四要素），保持可检索性。
