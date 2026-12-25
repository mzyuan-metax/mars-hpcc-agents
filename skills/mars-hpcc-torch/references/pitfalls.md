# 坑点详表（框架移植 Mars HTHPCC 实战）

> 五分类：构建链 / 算子 / 命名替换 / 一致性 / 工具链。每条 = 现象 / 根因 / 处置 / 实证来源（来源以「案例」通用化表述；数字为真机实证锚）。配套 `SKILL.md` top-16 摘要。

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
| B11 | wheel 缺 `torch/_C*.so` → `import torch` 必败（构建 RC=0、体积正常） | 上游新版（2.15+）迁移 PEP 517/scikit-build-core：`install(TARGETS _C)` 仅 `if(SKBUILD)` 生效；setuptools 路径（cu-bridge cmake_hpcc 集成）无 SKBUILD → `_C` 从 CMake 构建但永不安装 | `torch/CMakeLists.txt` 增非 SKBUILD `else()` install 规则（DESTINATION "." = 安装前缀根 = TORCH_DIR，setup.py `package_data` `_C{EXT_SUFFIX}` 恰好拾取）；**wheel 硬门槛增关键扩展模块存在性检查**（_C.so 在位） | 2.15 r19→r20（缺 _C.so 的 wheel 连发两版才暴露） |
| B12 | 构建门禁假 PASS：make 失败（Error 2）但 BUILD_RC=0，wheel 打包**旧库**（mtime 陈旧） | cu-bridge `cmake_hpcc` wrapper 吞 make 退出码 → setup.py 感知不到编译/链接失败 → bdist_wheel 用 build/lib 旧产物继续打包 | 门禁不能只信 RC：**日志级 `\] Error [0-9]+` 检测**（build_old_ver.sh 已内置）+ 关键 .so mtime 新鲜度 + wheel 内容抽检（_C.so/nm 符号）；发现假 PASS 先比对库 mtime 与构建时间 | 2.15 r22（分布式构建失败但 GATE 全过、wheel 274MB 旧库） |
| B13 | 切换 USE_DISTRIBUTED（等 cmake 开关）后新源不参与构建、无报错 | CMakeCache.txt 残留旧值；构建系统自认 up-to-date 不重新 configure（env 变化不触发 reconfigure） | 改开关后：sed CMakeCache 对应值 + `touch CMakeLists.txt`（强制下次 make 重新 configure）；或 clean 构建；验证 configure 阶段真实发生（日志 `Configuring done`） | 2.15 r21（USE_DISTRIBUTED=1 已导出但缓存=0、构建静默复用旧构建系统） |
| B14 | configure 即失败：上游 cmake 前置步骤报 FATAL_ERROR「子模块目录必须含 CMakeLists.txt/LICENSE 等」（遍历 .gitmodules 全部 path） | 上游新版本线新增子模块完整性检查；移植构建树常有意不物化无关子模块（Android 专用库、CPU 专属库等）→ 空目录命中检查 | 按 .gitmodules 对应 gitlink pin 物化命中目录：从上游下载该子模块 tarball（离线机经传输注入）放到对应目录后重跑；仅物化检查命中的目录、不必全量。回退：若该子模块自身构建仍缺嵌套子模块，按嵌套 pin 逐个物化或评估关闭对应特性开关 | pytorch-mars 某版本线（2026-12-24 实测：oneDNN、android/libs/fbjni 两个未物化子模块连续拦截，物化后通过） |
| B15 | 骨架 wheel 新变体：首次 configure 失败（如 B14）后残留半配置 build/ 目录（CMakeCache），重跑时构建入口检测到已有 build 目录跳过 configure，直接 make 报「No rule to make target install」，setup.py 链路仍 exit 0 并打出仅含 Python 文件的十几 MB 骨架 wheel | configure 失败残留——与 B12「make 失败被 wrapper 吞」触发路径不同：构建入口「build 目录存在→跳过 configure」逻辑不区分半配置状态 | 重跑前必须 `rm -rf build dist`；产物硬门槛（体积下限 + 关键 .so 存在性 + 文件名匹配）可拦截 | pytorch-mars 某版本线（2026-12-24 实测：被 B14 连续拦截两次，重跑产出骨架 wheel，清理后重建通过） |
| B16 | kineto 改回 gitlink 子模块后：MetadataFieldCatalog.h 找不到、hcpti 字段缺失（同步活动 cudaEventId、OCC_LIMIT_BARRIERS、occ 结果 blockLimitBarriers）、ActivityType 缺 GRAPH_TRACE | pin 版 kineto（pytorch/kineto）元数据字段目录与 CUPTI 世代较新（12.x），SDK hcpti 为 ~11.6 世代；kineto 嵌套依赖（fmt/googletest/json/dynolog）不随 tarball（gitlink 不物化）；旧版适配层曾引用 GRAPH_TRACE（新版 pin 已无） | USE_HPCC 传入 kineto 编译（libkineto CMakeLists 的 KINETO_DEFINITIONS 追加，否则树内全部 #ifdef 门控失效）+ 字段级降级（CuptiActivity.h/CuptiActivityProfiler.cpp：cudaEventId 宏占位、HCPTI 哨兵值、barrier 项门控）+ kineto_shim.cpp 移除 GRAPH_TRACE 引用；嵌套依赖按 pin 物化（离线机经传输注入） | pytorch-mars 2.14 线（2026-12-25 实测：字段级降级 + 嵌套物化后通过） |
| B17 | inductor static_launcher 编译报 CUtensorMap 未声明、镜像结构体缺 tensorMap 成员 | TMA 描述符路径（case 'M'）引用 CUtensorMap——CUDA 12+/sm90 TMA 驱动类型；cu-bridge 呈现 CUDA 11.6，兼容运行时无此类型 | `!defined(USE_HPCC)` 门控定义块（含 static_assert）+ case 'M' 调用点干净报错（TORCH_CHECK）；属已知架构限制（sm90/TMA 不匹配），门控保 schema | pytorch-mars 2.14 线（2026-12-25 实测：static_launcher/cuda.cpp） |
| B18 | 编译报 c10::array_of is not a member of c10 | 适配层（自较新版本线引入）使用 c10::array_of（较新 c10 工具），目标版本 c10 无此项——跨版本 API 缺口 | 以目标版本可用构造等价替换（std::array<at::ScalarType,2>{{…}} 可满足模板容器参数）；合并时扫描适配层带入的较新版本 API 引用 | pytorch-mars 2.14 线（2026-12-25 实测：sdp_utils.cpp hpcc flash attention dtype 表） |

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
| A12 | symm_mem 跨版本句柄流不匹配（2.13 IPC vs 2.15 driver API） | 2.13 适配用 `cudaIpcOpenMemHandle`（IPC 句柄→指针）；2.15 上游重构为驱动 API 流（`alloc_ref->handle` = CUmemGenericAllocationHandle 系）；hcpti 不提供 cuMemExport/ImportFromShareableHandle | 不硬对齐两流——hpcc 入口干净降级（TORCH_CHECK 明确消息）+ 文档化；**跨版本合并时句柄/内存流类型逐点对齐**（类型名相近≠语义相同） | 2.15 symm_mem 案例（CUDASymmetricMemory.cu make_peer_alloc_info） |

## 三、命名替换类

| # | 现象 | 根因 | 处置 | 实证来源 |
|---|---|---|---|---|
| N1 | `transpose_mxn→transpose_htn` 被「替换」，破坏 inductor 测试 | `mxn` 是 FBGEMM 矩阵术语、**非沐曦命名**——盲子串替换误伤 | revert + `mxn` token 保护（本地分支限定例外）；以方向断言入预期差异白名单（NW=mxn 树状态/RW=htn 参照状态，反向即回退） | 迁移评审 P1 案例 |
| N2 | `MX_SCALE`/`mxfp4` 等被替换风险 | OCP MX 浮点格式术语、与沐曦无关；前缀规则若大小写不敏感会命中 | 显式保护（或确认小写词首规则天然不命中全大写）；**大小写不敏感扫描/verify 会误报**——人工审查勿当残留 | 跨项目 known-issues + 本树 grep 实证（200+ 处） |
| N3 | tokenizer/vocab 词表损坏（跨项目先例） | 子串替换伤词表条目 | tokenizer/vocab 类文件专项抽查（替换前后 diff 审查）；vendor 第三方代码占比高的树谨慎评估盲替换 | vLLM 迁移先例 |
| N4 | 厂商标识替换大小写口径混乱 | 不同仓库成品口径不同（`MetaX→Mars` vs `metax→mars`） | 以目标仓库既有成品/上游惯例为准；**两口径不可互搬**（见 mapping-rules.md §4） | 跨项目对照 |
| N5 | 全大写宏漏替换（MC_*/MX_*/MCCL_*） | 通用 CLI 防误伤（MATCH/MAX/MIX）不自动替换全大写前缀 | 人工逐个确认后替换（MC_→HC_、MX_→HT_、MCCL→HCCL）；verify 报告单列此类 | mapping-rules.md §5 |
| N6 | 更名误伤自然词/域名/包名（2.15 实例群） | `mc→hc` 规则命中 **multicast** 术语（`mc_addr_`→`hc_addr_`，与声明处失配编译失败）；`mc-stan.org` URL→`hc-stan.org`；`dpcpp-cpp-rt` 包名→`dpupp-cpp-rt`（运行时字符串列表）；docstring「MX format」→「HT format」 | 保护清单扩充：multicast（mc_addr/mc_handle）、URL/域名、pip 包名、OCP MX 格式术语；**合并后异常标识符 grep**（Uomm/hc-stan/dpupp 类）+ 单行 diff 逐条审查（`git diff --stat \| grep "│ 2 +-"` 小 diff 文件是 typo 温床） | 2.15 合并收尾（fsdp/multicast/collect_env 三案例） |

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
| C8 | 合并丢失成员声明/类系断裂（编译期才暴露） | theirs（旧版适配层）的 .cpp 方法体进来了，但 .hpp 成员声明丢了（`avoidRecordStreams_`：2.13:1544 声明、合并后 .cpp 引用悬空）；且新版可能重构类系（2.15 ProcessGroup 与 Backend 为独立类系——SDMA 虚函数在 Backend、init.cpp 绑定 ProcessGroup，转发虚函数须补） | theirs 侧每个新方法核对声明/宏依赖是否随迁；**跨类系检查**（绑定目标类是否真有该方法/虚函数）；override 关键字是免费探测器（基类缺声明时 override 编译报错） | 2.15 分布式启用（avoidRecordStreams_ + allgather_into_tensor_coalesced_sdma 双案例） |
| C9 | 合并工具单字符损坏（latent）：`FSDPCommContext`→`FSDPUommContext`（C→U ×2） | 合并/冲突处理引入的 typo；**Python 文件无编译检查**——损坏潜伏至 import 才暴露（r20 功能测试未 import fsdp 故漏网） | 合并后跑 **import 级检查**（关键模块逐一 import：torch.distributed.fsdp/torch._dynamo/torch.onnx…）；小 diff 文件逐条审查（见 N6）；功能测试套件应含分布式/量化模块 import 冒烟 | 2.15 fsdp 案例（dist_test 首跑暴露） |
| C10 | CA-1 版本门禁失配：构建脚本按 wheel 本地段连字符名预期（如本地段 `torch<X>-hpcc<SDK>`），实际产物文件名/METADATA 为点号归一化形态（`torch<X>.hpcc<SDK>`） | PEP 427/440 归一化行为：本地版本段（`+` 后部分）中的 `-` 分隔符被 setuptools 在 **wheel 文件名与 METADATA Version 字段**中归一化为 `.`；而安装后 `torch.__version__`（来自构建期生成的 version.py）**保留原始 `-` 标识**——两形态天然不一致，非构建错误 | 以「文件名/METADATA 匹配」做门禁的构建脚本，预期名按归一化形态书写（或模式匹配）；以「安装后 __version__」为准的验证用原始标识；验证链两形态并存时先统一口径再比对。回退条件：无（规范行为） | pytorch-mars 某版本线重发布（2026-12-24 实测：门禁按连字符预期名失配、实际产物为点号归一化名、安装后版本标识为连字符式） |
| C11 | 三方合并重移植后版本标识脚本滞后：wheel 本地版本段仍为旧标识格式 | 以旧版本适配层为 theirs 做三方合并时，版本生成脚本（注入 wheel 本地版本段的逻辑）若在新基线侧无对应文件/结构，合并会保留 theirs 的旧标识格式 | 合并提交后核对版本脚本输出是否符合当前命名规范（新标识格式）；不符则单独 fix 提交。适用条件：版本升级/基线重移植的合并阶段 | pytorch-mars 版本线重移植（2026-12-24 实测：合并后本地段标识滞后，独立 fix 提交修正） |
| C12 | fetch_and_cast 报 case Byte/Char 未声明（建议 ScalarType::Byte）；DispatchKeyExtractor 报 expected ';' after struct definition | 上游把共享 case 宏由限定改为非限定，hpcc 路径复用该宏做 forall 列表 → case 标签失配；三方合并 hunk 边界丢失 DispatchKeyExtractor 一个闭合括号 | hpcc 路径专用限定宏（FETCH_AND_CAST_CASE_HPCC/CAST_AND_STORE_CASE_HPCC，含 without-assert 变体）；合并后对冲突文件做括号配平扫描（粗计 {}/()，基线对照过滤 #if 双分支双计数伪报） | pytorch-mars 2.14 线（2026-12-25 实测：DynamicCast.h + DispatchKeyExtractor.h） |

## 五、工具链与环境类

| # | 现象 | 根因 | 处置 | 实证来源 |
|---|---|---|---|---|
| T1 | `which htcc` 失败 → 误判「SDK 缺 htcc」 | htcc 实在 `$HPCC_PATH/htgpu_llvm/bin/`（不在 `bin/`，后者是 hpccinfo/hcclras/ht-report 等运行时工具）；系统无 PATH 配置（profile.d 缺失） | 建 `/etc/profile.d/hpcc.sh`（HPCC_PATH/PATH/LD_LIBRARY_PATH）；「缺件」结论前先核对实际布局与 PATH | G0 误诊澄清案例 |
| T2 | `find /opt/hpcc` 报 0 文件 | /opt/hpcc 是符号链接（→/opt/hpcc-3.10.2），find 默认不跟随 | `find -L` 或解析后路径；勿被误导重装 SDK | G0 实践 |
| T3 | NCCL 新特性（comm-offload/maxP2pPeers）编译失败或成员缺失 | cu-bridge 把 NCCL_VERSION_CODE 映射 HCCL_VERSION_CODE（满足版本阈值）但表面缺口处置**不一致**：有的真缺（hcclConfig 无成员/无 ncclCommSuspend/Resume）、有的是 inline wrapper 转调实有符号 | 逐符号 nm 探 hccl* 目标定论（C2 方法）；真缺才门控：宏定义处 `&& !defined(USE_HPCC)` + 消费侧 #else 干净降级（TORCH_CHECK 明确消息）；表面处置不一致可询问 SDK 方统一 | 构建实践（两真缺一 wrapper 范例） |
| T4 | 离线机 cu-bridge `gnu` wrapper 坏 / `bin/nvcc` 不存在 | SDK 打包差异（跨项目通识） | 自建 nvcc/gnu→cucc 包装器；**不要软链 cucc/nvcc 进中转目录**（cu-bridge 依自身目录定位 conf.json，CUDA_HOME 直指 `$HPCC_PATH/tools/cu-bridge` 本尊）——详见 `mars-hpcc-offline-build` 技能 | 跨技能引用（offline-build 实战） |
| T5 | 长命令/nohup 经 SSH exec 超时被杀 | paramiko exec_command 对长任务不适用 | nohup+setsid detach + 轮询日志，或本地后台 watcher；大文件传输带进度与大小校验、完成后 sha256 | 远程构建/传输实践 |
| T6 | 本地 /tmp（tmpfs）瞬时打满触发 ENOSPC、上传作业被杀 | tmpfs 容量小 | 打包/暂存用大盘路径；传输失败重传后**必须重新校验**（与 C1 联动） | G0/G1 传输实践 |
| T7 | hccl 版本头与 config 结构不一致：`HCCL_VERSION_CODE=23004`（`nccl.version()` 报 (2,30,4)）但 `hcclConfig` 结构仍为 **v21400**（缺 2.27+ 字段）→ 版本门控的 config 字段访问全数编译失败 | SDK 版本头宣称高版本，但 config 结构未跟上（函数面却部分到位：DevCommCreate/WindowRegister/TeamLsa/MemAlloc 实有） | **config 字段访问独立门控**（勿信版本头）；API 面判断用 nm 探 libhccl.so 实符号（646 符号级）；C2 方法升级版——「hccl≈2.14」类判断必须由实符号面得出（前缀 grep 误检会得出完全相反的结论） | 2.15 分布式勘察（旧判断被 nm 实证推翻） |
| T8 | 误判新版默认后端（「2.15 默认 NCCL 后端=nccl2/torchcomms 引擎」→ 误判架构性不兼容） | 上游新版引入多后端/新引擎，但**默认路径可能仍是旧的**（2.15 `use_torchcomms` 默认 False，传统 ProcessGroupNCCL 完好；torchcomms 仅外部 opt-in 库、树内只有 CI pin） | 判「默认路径」先看 config 默认值（`torch/distributed/config.py` 类）+ Python 侧 fallback 逻辑（`_TORCHCOMM_AVAILABLE and use_torchcomms` 双条件）；再下兼容性结论——**默认路径可通则新引擎缺口只是子集限制** | 2.15 分布式（判断修正后 5/5 达成） |
| T9 | nccl2 新后端编译全数失败：ncclCommRevoke/GetUniqueId/Grow/Suspend/Resume/MemStats/WindowRegister/PutSignal/Signal/AlltoAll 未声明、commName/nChannelsPerNetPeer/nvlinkCentricSched config 字段缺失、NCCL_CONFIG_UNDEF_INT/ncclMaxRedOp 未声明 | 上游分布式重构出 nccl2 新后端（c10d/nccl2/），引用 NCCL 2.27+/2.28+/2.29+ API 与 config 字段；hccl 版本码虚高（满足阈值门控）但实际缺这些 API/字段（hcclConfig 结构仅少数几字段） | 逐新 API/config 字段 `!defined(USE_HPCC)` 门控或映射 hccl 对应物（HCCL_CONFIG_UNDEF_INT/hcclMaxRedOp）；nm 探 libhccl.so 实符号定 API 面（C2/T7 法，勿信版本头）；传统 ProcessGroupNCCL 后端仍可用 | pytorch-mars 2.14 线（2026-12-25 实测：c10d/nccl2/ 全量门控 + 分布式 5/5） |

## 使用建议

- 排障顺序建议：先查本表分类（构建链→算子→一致性→工具链），再沉到具体案例细节；
- 每类「处置」列的模式可直接复用（硬门槛/防假 PASS/stub 保注册/门控配平/预期差异白名单/R22 归因法）；
- 新坑发现后按同格式追加（现象/根因/处置/来源四要素），保持可检索性。
