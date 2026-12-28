---
name: mars-hpcc-llamacpp
description: 将上游 llama.cpp 移植为 llama.cpp-mars(Mars HTHPCC 栈,Mars X201 GPU)并发布到 mzyuan-metax/llama.cpp-mars。GGML_USE_HIP+GGML_USE_HPCC 双宏 vendor shim 方案(9 文件/309 行),手工 htcc 与 cu-bridge CMake 双构建路径,HF→GGUF 转换与 Q4_K_M 量化管线,test-backend-ops/端到端对拍/llama-bench 验证门禁,孤儿单提交+tag+Release 发布约定。含已知坑(wcuda*/libruntime_cu 链接、GGML_ALL_WARNINGS 探测、HPCC_PATH 门控 torch inductor、CRLF 规范化)。触发词：llama.cpp-mars、llama mars 移植、ggml hpcc、llama.cpp X201、llama hpcc、Qwen4 GGUF mars、llama-quantize mars、llamacpp 移植。
---

# mars-hpcc-llamacpp —— llama.cpp → llama.cpp-mars 移植

把上游 llama.cpp 移植到 Mars HTHPCC 软件栈(沐曦 Mars X201,`/opt/hpcc` + `htcc`),
以 `mzyuan-metax/llama.cpp-mars` 仓库 + tag/Release 发布。版本线:
**v1.2.0**（Qwen4-35B-A3B 端到端验证通过；引擎基线 b13494/commit 22089e2，单卡解码 +23%）。
旧 **v1.2.0.1** 版本线已按裁定归一进 v1.2.0（2026-12-28）：现 = **v1.2.0 线**，
tag `v1.2.0-hpcc3.10.2.6`（- 式），Release 附 tarball + .run（- 式命名）；旧 + 式 tag
（v1.2.0.1+hpcc… 等）与其 Release 已删除，`v1.2.0.1` 分支保留。

与其他技能的分工:

| 技能 | 角色 |
|---|---|
| `mars-hpcc-convert` | 通用 maca→hpcc 符号替换(本任务**用不到**:上游 llama.cpp 无 maca 符号,移植靠 shim 补丁而非命名替换) |
| `mars-hpcc-vllm` | vLLM-mars 管线;其 `references/compile-test-recipe.md` 的 TKIT/nvcc-shim 配方被本技能 CMake 路径复用 |
| `mars-hpcc-torch` | 框架级移植方法论(验证门禁思想一致) |
| 本技能 | llama.cpp 专属:shim 补丁、双构建路径、转换/量化环境、验证门禁、发布约定 |

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | https://github.com/mzyuan-metax/llama.cpp-mars(公开) |
| 分支 | `main` = 当前主线(v1.2.0 线，引擎 b13494),引擎基线升级开版本分支,tag `<ver>-hpcc<SDK>`(- 式，`mars-hpcc-github` §3 分隔符约定) |
| 提交形态 | 孤儿分支 + 单提交,信息 `llama.cpp X.Y.Z`,作者 `pytorch-mars <dev@pytorch-mars.org>` |
| Tag/Release | `v1.X.Y-hpcc<SDK>`(携带栈标识时一律 - 式;`v1.X.Y` 与上游 tag 同名形式亦可;旧 `+` 式只存量保留不回填);Release 附基线 commit、补丁说明、构建方法、测试数据、已知限制。**tag 随内容更新随迁**(`git tag -f` + push,Release 按 tag 自动跟随;graphs 启用实例:tag 移 a856ad6→52289e5,tarball 附件同 tag 替换) |
| 版本后缀 | 打包产物(.run/tar.gz)用 `-hpcc<SDK>`(- 式,§3 分隔符约定;实例 `llamacpp-mars-v1.2.0-hpcc3.10.2.6-x86_64.run`);wheel 本地段按 PEP 440 保留 `+`;旧 `+` 式只存量保留不回填 |
| CI 清理 | 按 mars fork 约定移除 `.github/`、`.devops/`、`ci/`、`CODEOWNERS`、`.pre-commit-config.yaml`、`scripts/ci-status.sh`、空 `.gitmodules` |

## 版本选型

- Qwen4-35B-A3B 支持由 **v1.1.1** 引入(`qwen4exp` 架构,PR #33626;`src/models/qwen4exp.cpp`、
  `models/templates/Qwen4-35B-A3B.jinja`);选 **latest stable** 为基线(现 v1.2.0,commit `7b923e60`)。
- 不跟 master/nightly(CUDA 侧改动未受控);回归时回退 v1.1.1。
- 选型时核对:`ggml/src/ggml-cuda/` 是否含 Qwen4 所需算子 kernel
  (`gated_delta_net*`、`ssm-*`、`top-k*`、`moe-weighted-reduction` 等)。

## 移植方案:GGML_USE_HIP + GGML_USE_HPCC 双宏 shim

不新写后端、不改 kernel,让 llama.cpp 误以为运行在 ROCm/CDNA3(gfx942):

1. `GGML_USE_HIP` 激活 ROCm 路径(wave64、cdna mmq、MMF、moe cache 全复用);
2. `GGML_USE_HPCC` 差异隔离:HIP 专有 DPP/swizzle 归约、`v_dot2_f32_f16` asm、`prefetch` asm、
   读全局函数指针的 `constexpr`、32×32 i8 MMA 绕过,走通用 `__shfl_xor_sync`(64 宽)与软件回退;
3. 编译期伪装 CDNA3(`vendors/hpcc.h`:`__CUDA_ARCH__` 重定义 1300),运行期
   `ggml_cuda_init` 置 `cc = GGML_CUDA_CC_CDNA3`、`smpbo = sharedMemPerBlockOptin`。

补丁代际:v1.2.0 基线 = 9 文件 / 309 行;v1.2.0.1 代(b13494 基线,版本线归一后 = 现 v1.2.0 线 main 补丁)= 9 文件 / 334 行(只动 `ggml/`),原件在仓库 `mars/llama.cpp-hpcc-shim.patch`:
`vendors/hpcc.h`(新增,内建映射:mfma→`__builtin_htc_mma_*`、sdot4→软件 `__dp4a` 等)、
`vendors/hpcc_include/hip/hip_cooperative_groups.h`(转发 cu-bridge)、`ggml-cuda.h`、
`common.cuh`、`common-reduce.cuh`、`common-math.cuh`、`internal-ops.cu`、`mma.cuh`、`ggml-cuda.cu`。
llama 库 227 源文件 0 修改。补丁可用 `git apply` 应用到 pristine 上游树;
用 `git apply -R --check` 双向校验树与补丁一致。

## 构建路径(两条,均在真机验证)

### 手工 htcc(无需 cmake,`mars/build.sh` + `mars/build_llama.sh`)

```bash
source /etc/profile.d/hpcc.sh
htcc -x hpcc -offload-arch native -O2 -std=c++17 --hpcc-path=/opt/hpcc \
  -I/opt/hpcc/tools/cu-bridge/include -I/opt/hpcc/include -I/opt/hpcc/include/hcblas \
  -I ggml/src/ggml-cuda/vendors/hpcc_include -I ggml/include -I ggml/src -I ggml/src/ggml-cuda \
  -DGGML_USE_HIP -DGGML_USE_HPCC -DGGML_HIP_NO_VMM -DGGML_CUDA_FA_QUANTS=\"f16,f16\" \
  -c <file>.cu -o <file>.o
# 链接: htcc -o <exe> obj/*.o --hpcc-path=/opt/hpcc -L/opt/hpcc/lib -lruntime_cu -lhcblas -lhcblasLt -ldl -lpthread
```

- 必带 `-I/opt/hpcc/include/hcblas`(cu-bridge `cublasLt.h` 内部 include `hcblasLt.h`)。
- 脚本需物化 CMake 生成头 `ggml-version.h`/`llama-version.h`(git 树中不存在,从 `.in` 模板写)。
- FA 只实例化 f16×f16(64 个 `GGML_CUDA_FA_<K>_<V>` 宏,仅 f16_f16=1);其它组合需追加并重编 fattn 实例。

### CMake 全量(`mars/build_cmake.sh`,cu-bridge 虚拟 CUDA 工具包)

TKIT 搭建 + nvcc shim 复用 `mars-hpcc-vllm/references/compile-test-recipe.md`;
cmake/ninja 可用 pip venv 提供(如 `/home/test/fa-venv/bin/{cmake,ninja}`)。
configure 关键项:

```
-DCMAKE_CUDA_COMPILER=$TKIT/bin/nvcc -DCMAKE_CUDA_ARCHITECTURES=80 -DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++
-DGGML_CUDA=ON -DGGML_NATIVE=OFF -DGGML_CUDA_GRAPHS=OFF -DGGML_CUDA_NO_VMM=ON
-DGGML_CUDA_FA=ON -DGGML_CUDA_FA_QUANTS=f16-f16 -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_ALL_WARNINGS=OFF
-DCMAKE_CUDA_FLAGS="-DGGML_USE_HIP -DGGML_USE_HPCC -DGGML_HIP_NO_VMM -I<repo>/ggml/src/ggml-cuda/vendors/hpcc_include -I/opt/hpcc/include -I/opt/hpcc/include/hcblas"
```

## 已知坑(全部实测踩过,按遇到顺序)

1. **`wcuda*` 未定义符号**(链接期):cucc 编译产物把 CUDA API 重命名为 `wcuda*`
   (`wcudaMalloc` 等),由 **`libruntime_cu.so`** 提供(331 个符号 + `__nv_arch_type_internal__`/
   `__wcuda_version_internal__`)。TKIT 的 `lib64/libcudart.so*` 必须指向 `libruntime_cu.so`,
   **不是** `libhcruntime.so`;`libcudart_static.a` 同理。libggml-cuda.so 能带未定义符号链接成功
   (共享库默认允许),但可执行文件链接必炸 —— 别被"库编出来了"迷惑。
2. **ninja 不跟踪软链目标变化**:改 `libcudart.so` 软链后必须 `rm libggml-cuda.so*` 强制重链,
   否则 NEEDED 仍是旧库(用 `readelf -d` 核对)。
3. **`GGML_ALL_WARNINGS`(默认 ON)触发主机编译器探测**:`ggml_get_flags` 调
   `nvcc .c -Xcompiler --version`/`-dumpversion`,cucc 无输出 → 空参数 → "Function invoked with
   incorrect arguments"。解法:`-DLLAMA_ALL_WARNINGS=OFF`(注意顶层 `set(GGML_ALL_WARNINGS
   ${LLAMA_ALL_WARNINGS})` 会覆盖同名 cache 项,要关 LLAMA_ALL_WARNINGS),或 nvcc shim 拦截
   `-Xcompiler` 探测直接委托 `/usr/bin/g++`。
4. **`CMAKE_CUDA_HOST_COMPILER` 不设时 CUDA_CCVER 为空**,同样炸 `ggml_get_flags`;显式设 `/usr/bin/g++`。
5. **HF→GGUF 转换报 `ImportError: cannot import name 'hpcc' from 'torch._inductor.config'`**:
   mars torch 的 `USE_HPCC = bool(os.getenv("HPCC_PATH"))` 门控 `config_hpcc` 注入;
   **必须 `export HPCC_PATH=/opt/hpcc`**(任何触发 `torch._dynamo` 导入的路径都会踩,
   如 qwen.py 的张量 `data_torch + 1`)。转换还需 `PYTHONPATH=<repo>/gguf-py`(覆盖 site-packages
   旧 gguf)、`LD_LIBRARY_PATH=/opt/hpcc/lib:/opt/hpcc/ompi/lib:/opt/hpcc/htgpu_llvm/lib`
   (否则 `libmpi.so.40` 缺失)、带 torch 的 venv(如 omni035-venv,torch 2.13+mars)。
6. **Windows 侧签出的树是 CRLF**:与 LF 补丁做 `git apply` 校验前必须全树 CRLF→LF 规范化
   (跳过含 `\x00` 的二进制),否则上下文全部匹配失败。
7. **禁止 `CUCC_CMAKE_ENTRY=2`**(mock 模式 .cu 不真编,ninja 显示 Building 但无产物)。
8. **nohup 后台任务仍占 ssh 通道**:远端 `nohup ... & disown` 后本地 ssh 可能不退出,
   拆成独立 ssh 轮询,或接受本地命令转后台。
9. **本机 ssh 系统配置损坏**(`/etc/ssh/ssh_config.d/*` 权限):所有 ssh/scp 加 `-F /dev/null`;
   GitHub 推送用 HTTPS(credential store),SSH key 对 github 时好时坏。
10. **GitHub API 删仓库 403**("Must have admin rights" 但 perms.admin=true,OAuth app 限制):
    删仓库只能网页端手动;建组织仓库/Release 用 token 正常。
11. **b13494 `-no-cnv` 仅限 completion 示例**:llama-cli 脚本化单轮生成改用 `-st`/`--single-turn`
    (上游把 `-no-cnv/--no-conversation` 的 set_examples 收窄到 LLAMA_EXAMPLE_COMPLETION);
    v1.2.0 时代的 `-no-cnv` 门禁命令在 b13494 上报 "invalid argument"。
12. **多卡 AllReduce 传输由 `GGML_CUDA_ALLREDUCE` 环境变量控制**(nccl/internal/none;Linux
    默认先试 nccl,失败打 GGML_LOG_WARN "falling back to internal")。确认传输路径:tensor
    split 带 `-v` 跑,grep nccl/hccl/falling back;无 fallback 警告 = NCCL 路径生效。
13. **shim 补丁再生成必须含新文件**:`git diff` 不含补丁新建的 untracked 文件(hpcc.h、
    hpcc_include/ 转发头)——先 `git add -A -- ggml/` 再 `git diff --cached`;不变量验证 =
    pristine 归档 + 补丁前向 == 树(逐字节),不能只 `git apply -R --check`(只验可逆不验完整)。
14. **e2e 对拍要过滤 stdout 装饰行**:llama-cli stdout 含进度 spinner 帧与计时行,逐字节对拍
    前先剔除只比生成内容;多卡 tensor split 贪心可在尾部近平错 token 分歧(浮点形状效应,
    良性,长前缀一致即非缺陷)。
15. **共享真机调度**:GPU 任务先排队等空闲(`ht-smi` Process 段 no process),严禁抢卡(可致
    队列创建无限挂起甚至主机 watchdog/RCU 事件);CPU 密集任务限核降优先级
    (`taskset -c 0-7 nice -n 10`、编译调低 `-j`)。详见工作区 AGENTS.md。

## 模型量化管线(以 Qwen4-35B-A3B 为例,真机实测)

```bash
# HF(106G,33 分片) -> f16 GGUF(113G,912 张量,~4 min)
export HPCC_PATH=/opt/hpcc
PYTHONPATH=$REPO/gguf-py <mars-torch-venv>/bin/python $REPO/convert_hf_to_gguf.py \
  <hf-dir> --outtype f16 --outfile <out>-f16.gguf
# f16 -> Q4_K_M(33.6G,~2 min;个别张量 fallback 量化属正常告警)
llama-quantize <out>-f16.gguf <out>-Q4_K_M.gguf Q4_K_M
```

- 磁盘预算:HF + f16 + Q4_K_M ≈ 106+113+34 G;f16 中间文件验证后可删。
- 转换脚本认 `Qwen4MoeForConditionalGeneration`(config 的 transformers 版本可能不识别,
  converter 会回退直接读 config.json,WARNING 可忽略)。

## 功能测试闭环 runner(2026-12-25 入库)

`bash mars/tests/run_all.sh`(GPU1 + flock + env/device_log/e2e parity;tbo 可选腿
LLAMA_TBO)。真机终验 ALL PASS:device_log(`using device HPCC0` + 层 offload)+
e2e_parity(Qwen3.5-2B IQ4_XS 贪心 32 tok GPU vs CPU 逐字节一致)。bring-up 四坑:
VMM 构建 tbo SIGABRT(勿以 build-cmake-vmm 门禁)/单卡 pin 枚举为 HPCC0(HPCC1 腿需
双卡可见)/e2e 过滤须去 `t/s` 计时行与 Loading spinner/b13494 `-no-cnv` 仅 completion
(用 `-st`)。monorepo ggml/ 子树无 tests/ → tbo 树内不可构建,算子门禁证据=同源树
引擎证明(12-22: HPCC0 24537/0 + HPCC1 24537/0 + CPU 28732/0)+ ggml-mars 同源 shim
门禁。四态三清单(ops/cli/service-api)+ README 中英双版在 mars/。

## 验证门禁(发布前必跑)

1. `test-backend-ops` 逐后端跑:`-b HPCC0`、`-b HPCC1`、`-b CPU` 各一次,各自 0 失败。
   **注意:`-b` 为单值参数(后传覆盖先传),且名字不匹配的设备被 Skipping 并计入通过数——
   `-b HPCC0 -b HPCC1 -b CPU` 连用实际只测 CPU,是假门禁**(2026-12-20 ggml-mars 移植时
   源码实证;不带 `-b` 跑则测全部 GPU 设备、自动跳过 CPU)。历史基线 28015/28015
   (2026-12-19) 经复核为 CPU 单后端口径;GPU 后端全算子门禁自 ggml-mars 起补齐
   (HPCC0/HPCC1 各 23742/0)。
2. 小模型(Qwen3-0.6B Q4_K_M)GPU vs CPU 贪心输出**逐字节一致**(对拍时 stderr 分离,
   避免日志混入 stdout 造成假 DIFF)。
3. 目标模型端到端:`llama-cli -ngl 99` 输出合理 + `llama-bench` 记录
   (2026-12-19 基线:Qwen4-35B-A3B Q4_K_M pp512 1472.84 t/s、tg128 30.54 t/s)。
4. 设备日志核对:`Mars X201, HPCC (CDNA3-compat 0x942), Wave Size: 64`、层全部 offload。

## 模型部署与 OpenAI 服务(真机实测,2026-12-19)

- 模型目录约定:`/home/test/models/<模型名>-GGUF/`(GGUF 仓库式目录,内含各量化 gguf)。
  **`llama-server -m` 必须指向目录内具体 `.gguf` 文件**——目录本身不被扫描
  (仅分片 `model-XXXXX-of-YYYYY.gguf` 例外),传目录报 "failed to load model"。
- Qwen4-35B-A3B 量化产物已目录化:`/home/test/models/Qwen4-35B-A3B-GGUF/Qwen4-35B-A3B-Q4_K_M.gguf`
  (mv 即可,不占额外磁盘;磁盘紧张时勿 cp)。
- 部署:`llama-server -m <dir>/<Model>-Q4_K_M.gguf -ngl 99 --host 0.0.0.0 --port <p> -c <ctx>`;
  健康检查 `/health`,OpenAI 接口 `/v1/chat/completions`。llama-server 目标需单独
  `cmake --build build-cmake --target llama-server`。
- **thinking 模型(Qwen3.5/Qwen4)**:默认输出落在 `reasoning_content`,`content` 为空;
  请求带 `"chat_template_kwargs": {"enable_thinking": false}` 得直接答案。
- 实测:Qwen3.5-2B(8080)与 Qwen4-35B-A3B(8081)OpenAI API 均正常;
  后者 pp 59 / tg 29.4 t/s。
- 杀远端服务勿用 `pkill -f "llama-server.*<port>"`(会匹配 ssh 自身命令行把会话杀掉,exit 255);
  用 `ss -ltnp` 找 pid 再 kill。

## 文档与提交规则(遵循 mars-hpcc-github 技能)

- README 保持清洁(门面):定位/上游/构建/验证一句话/Release;部署、量化、测试命令可保留
  (用户要求),细节一律入 AGENTS.md。
- AGENTS.md 是重要事项标准载体:移植方案、构建口径、环境要求、部署/量化方法、验证数据、
  已知限制(本仓已附 "Mars HTHPCC port notes" 节)。
- commit message 极简:`Port <Project> to Mars HTHPCC`,无版本号、无厂商标识、无 body;
  Release notes 正文 ≤3 句、无版本号(版本由 tag 承载:`v<框架>-hpcc<SDK>`,`-` 式)。

## 已知限制

- FA 仅 f16×f16 KV 组合;`token_embd`(q6_K)回退 CPU(HPCC_Host 缓冲限制);
  VMM 未启用(故 `--split-mode row` 不可用);**NCCL 已启用(2026-12-21)**:经 cu-bridge 的
  NCCL→HCCL shim,多卡 AllReduce 跑在 HCCL 上(tensor-split pp512 +48%、tg128 ≈ 单卡、
  双卡输出与单卡逐字节一致,详见仓库 mars/MULTI_GPU.md);CMake 路径经 cu-bridge 间接编译
- **外部消费方动态发现需 `GGML_BACKEND_DL=ON`**:默认构建的 `libggml-cuda.so` 缺
  `ggml_backend_init` 入口;凡经 `ggml_backend_load()` 动态加载后端的消费方(如
  **ollama-mars** 的 GPU 发现)会因此枚举到零设备。该 flag 仅添入口宏
  (`GGML_BACKEND_DL_IMPL`),无行为差异;ollama-mars 的 payload 构建即带此 flag。
- CUDA graphs:**2026-12-20 起构建默认 ON**(`GGML_CUDA_GRAPHS=ON`,commit a856ad6,tarball 已重建)。
  实测:Qwen3.5-2B tg128 87.69→90.81 t/s(+3.6%)、Qwen4-35B-A3B 31.16→33.38(+7.1%)、pp512 持平、
  48/256 token 贪心输出与 OFF 逐字节一致;tbo 门禁 graphs ON 全过(HPCC0/1 各 23742/0、CPU 28017/0)。
  已知降级:`cudaGraphExecUpdate` 在 Mars 运行时返回 failure → ggml 回退 destroy+re-instantiate
  (功能无损;后续优化点)。调试:`GGML_CUDA_GRAPH_DEBUG=1` + llama 侧 `-v`(ggml DEBUG 日志需
  verbosity ≥ DEBUG 才透出,默认被 ERROR 级过滤——曾因此误判"无 graph 事件");`GGML_CUDA_DISABLE_GRAPHS=1` 可关。
  (后续可加 `GGML_HPCC` 选项以 htcc 为自定义编译器语言)

## MTP(Multi-Token Prediction)支持(2026-12-20 真卡验证)

- v1.2.0 完整支持:qwen4exp `graph_mtp` + `--spec-type draft-mtp`(隐含 load_mtp);
  GGUF 含 `blk.<block_count-1>.nextn.eh_proj.weight` 时自动检测。
- **自投机**:无需独立 draft 模型文件——对目标模型建 MTP 上下文
  (`LLAMA_CONTEXT_TYPE_MTP`,`ctx_other=target`);draft 长度默认 n_max=3(`--draft`)。
- Qwen4-35B-A3B GGUF 带 MTP 张量(blk.40.nextn.* x7);Qwen3.5-2B 无。
  本树有 MTP 的模型族:deepseek2/32/4/41、qwen35/qwen35moe、qwen4exp、glm4/glm4-moe、glm5-next、
  glm-dsa、mimo2、hy-v3/hy-v4-flash、bailingmoe2/3、cohere2moe、exaone-moe/4、gemma4、dspark 等。
- 实测(Qwen4-35B-A3B Q4_K_M,贪心 64 token):生成 32.5→40.3 t/s(**+24%**);两跑均 exit 0;
  贪心输出长前缀一致后在近平错 token 处分歧(batch-verify 浮点形状效应,投机解码固有,非缺陷)。
  llama-server 同样接受 `--spec-type`。

## 交付检查清单

- [ ] 树与补丁双向校验一致(`git apply` / `git apply -R --check`)
- [ ] CRLF→LF 规范化(git 托管前)
- [ ] CI/治理文件已清理(见仓库约定表)
- [ ] 两条构建路径都跑通(至少手工路径 + CMake 工具链)
- [ ] 验证门禁 1-4 全过,数据写入 PORTING-MARS.md / README
- [ ] 孤儿单提交 + tag + Release(基线 commit、补丁、构建、测试、限制五要素齐全)
- [ ] 厂商 token 审计(metax/maca 大小写不敏感全树 grep,自然词误报除外)
- [ ] **X 系 GPU 型号全树零出现**(2026-12-21 新规:X201/X203/X204 等含 AGENTS.md/源码/构建脚本/
      仓库描述全禁,泛称 Mars GPU;audit.sh 第 5 节专项。已知误报:vendor/cpp-httplib 的 `X509`
      (OpenSSL 类型)、docs/build-riscv64-spacemit.md 的 X60/X100/X200(Spacemit RISC-V 核名)——
      上游内容不动,人工定性放行;htcore 架构编号在 AGENTS.md/源码可保留)
- [ ] 内网 IP/运维信息零出现( mars/docs 历史曾含真机 IP,2026-12-21 已整改为占位符)

## 性能优化波次（2026-12-26 轮 #12 闭环 CPU 面）

- **mars/PERF.md 在位**：CPU 面 llama-bench 基线（Qwen3.5-2B IQ4_NL）：pp512
  **1030.51 t/s** / tg128 **81.68 t/s**（带宽自洽 ~91 GB/s）；CUDA_VISIBLE_DEVICES
  置空口径 + backend 列标签 quirk 入档（无设备时仍标 HPCC，以日志头设备实证为准）；
  GPU 面待驱动态恢复 `-ngl 99` 补录。
- 长任务 detach 口径入档：llama-bench 前台 ssh 断连即死——nohup setsid + 日志落盘。

## VMM top_k SIGABRT 定界（2026-12-26 复现 + 根因层定位）

- **复现**：VMM 构建 test-backend-ops -o TOP_K = core dump；非 VMM 构建同 op
  **2/2 passed**；ARGSORT op VMM 构建 **2/2 passed** → VMM 路径特异。
- **根因层**：abort 于 `top_k_argsort_cuda` top-k.cu:315 的
  `CUDA_CHECK(cudaMemcpy2DAsync(...))`（ggml-cuda.cu:128 HPCC error 断言）=
  **strided D2D cudaMemcpy2DAsync 在 VMM 池缓冲上失败**（栈能力缺口）；bitonic
  argsort 内核本身无恙（ARGSORT 过）。
- **workaround 候选**：VMM 下改逐行 1D 拷贝或 contiguous staging（top-k.cu 手术，
  待迭代）；当前口径 = 非 VMM 构建门禁（VMM-off 默认配置不受影响）。
- **多模态 ⏳ 关闭（2026-12-26 实证）**：llama-server + Qwen3.5-2B-BF16.gguf +
  mmproj-BF16.gguf（-ngl 99）→ /v1/chat/completions 图像 data-URI 请求 →
  reasoning 引用图像 + 终答 **"Red"**（8×8 红 PNG 正确）= 多模态面真机实证闭环；
  测毕按 PID kill + ht-smi 复核 no process found。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
