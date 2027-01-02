#!/usr/bin/env python3
"""bootstrap-tracking-issues.py —— [DEPRECATED 2027-01-02] 跟踪内容已迁至各仓 GitHub Project draft items。

原用途（已废止）：为每个已发布 mars 仓库初始化跟踪 issue（幂等）。

每仓库 3 个 issue（标签 version-status / known-issue / plan）：
  1. 版本状态   —— 当前版本线、SDK、维护技能、最近核实时间
  2. 已知问题   —— 来自维护技能的已知限制/缺口
  3. 待执行计划 —— 来自维护技能的待办

token 经 git credential fill 读取（不落命令行/脚本）。用法：python3 本脚本
"""
import json, subprocess, sys, urllib.request, urllib.error

ORG = "mzyuan-metax"
TODAY = "2026-12-20"

def get_token():
    out = subprocess.run(["git", "credential", "fill"],
                         input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line[9:].strip()
    sys.exit("ERROR: github token not found in credential store")

TOKEN = get_token()
HDRS = {"Authorization": f"token {TOKEN}", "Content-Type": "application/json",
        "User-Agent": "mars-hpcc-tracking-bootstrap"}

def api(method, path, data=None):
    url = f"https://api.github.com/{path.lstrip('/')}"
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=HDRS, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except Exception:
            return e.code, {"message": str(e)}
    except Exception as e:
        return 0, {"message": str(e)}

# repo -> (维护技能名, 版本线描述, 已知问题[], 待执行计划[])
REPOS = {
 "pytorch-mars": ("mars-hpcc-torch",
   "2.0.0 / 2.4.0 / 2.6.0 / 2.8.0 / 2.10.0 / 2.13.0 / 2.15.0（最新 2.15.0，tag 2.15.0-mars3.10.2.6）",
   ["功能缺口已文档化（已裁决接收）：AsyncMM（sm90 TMA/hccl 原语缺失）、GroupMM bf16 fast path、RowwiseScaledMM/ScaledGroupMM fp8×fp8、2.0 MHA-BLAS 符号缺口",
    "P2×5 迁移遗留清理提交（790de7d4）尚未推送 origin/2.13"],
   ["版本升级移植（2.16+/新 SDK）：按 S1~S7 三方合并法执行",
    "P2 清理提交推送决策",
    "远端默认分支 HEAD（当前 2.10）是否调整决策"]),
 "vLLM-mars": ("mars-hpcc-vllm",
   "0.30.0 / 0.32.0 / 0.35.0（Release v0.35.0；分支 v0.30.0-dev / v0.32.0-dev / v0.35.0-dev）",
   ["Docker 镜像 rc1839 推送未完成（registry 无 manifest，本地无镜像可重推）"],
   ["镜像重建与重推",
    "0.34/0.35 线对齐（v0.34.0-dev 分支已建）"]),
 "vllm-omni-mars": ("mars-hpcc-vllm-omni",
   "0.30.0 / 0.32.0 / 0.34.0 / 0.35.0（tag 已打）",
   ["host 时代匹配硬约束：omni 必须配时代一致 host 独立 venv（0.32 骑 0.35 host 失败，vllm-core API 漂移）"],
   ["0.34/0.35 线真机验证与生成循环 e2e",
    "0.32 线 host 配套或放弃决策"]),
 "sglang-mars": ("mars-hpcc-sglang",
   "0.5.14 / 0.5.21 / 0.5.23 / 1.0.0",
   ["v0.5.14 当时仅 tag 无 Release 对象（wheel 未挂附件）"],
   ["按 mars-hpcc-github 规范为历史版本补 Release 对象 + wheel 附件"]),
 "sglang-omni-mars": ("mars-hpcc-sglang-omni",
   "0.3.0（官方源码直移，纯 Python）",
   ["relay 传输后端 nixl/mooncake 处于休眠（可选）"],
   ["mooncake 后端集成 e2e（配合 mooncake-mars）"]),
 "llama.cpp-mars": ("mars-hpcc-llamacpp",
   "1.2.0（tag v1.2.0+hpcc3.10.2.6；Qwen4-35B-A3B 端到端验证通过）",
   ["FA 仅实例化 f16×f16 KV 组合",
    "token_embd（q6_K）回退 CPU（HPCC_Host 缓冲限制）",
    "未启用 VMM/CUDA graphs/NCCL"],
   ["加 GGML_HPCC 选项（htcc 为自定义编译器语言）",
    "性能调优（pp/tg 基线已记录：pp512 1472.84 t/s、tg128 30.54 t/s）"]),
 "deep-ep-mars": ("mars-hpcc-deep-ep",
   "1.0.0（MoE 专家并行通信库 dispatch/combine）",
   ["设备侧 IPC 队列通信在本硬件实证死锁（运行时语义约束）→ 交付 torch.distributed/HCCL 编排式等价实现（相对设备侧队列有性能差）"],
   ["hccl 传输层性能优化",
    "上游 1.1.0+ 谱系（Ampere/EPv2）对齐评估"]),
 "lmcache-mars": ("mars-hpcc-lmcache",
   "0.5.4（KV cache 管理层）",
   ["torch 基线钉在 2.13.1（H2D 修复版）",
    "2 处守护性适配（死代码/不可移植 PTX）"],
   ["torch 升级前确认 H2D 修复是否上游化"]),
 "mooncake-mars": ("mars-hpcc-mooncake",
   "0.3.12（Transfer Engine KVCache 传输引擎）",
   ["EP/PG 组件排除（独立组件）",
    "厂商专用传输/分配器后端移除（走 cu-bridge CUDA 兼容路径）"],
   ["sglang-omni relay mooncake 后端集成激活 e2e"]),
 "torchvision-mars": ("mars-hpcc-torchvision",
   "0.25.0（零源码改动，纯构建环境变量适配）",
   ["视频解码扩展为 CPU 后端（libavcodec 软解；GPU 视频解码不在本栈范围）",
    "nvjpeg（hcjpeg）YUV→RGB 极端值像素有局部数值差异（判过口径 mean≤3 且 p99≤16，不用 max）"],
   ["GPU 视频解码（超出本栈范围，跟踪厂商能力）"]),
 "torchaudio-mars": ("mars-hpcc-torchaudio",
   "2.4.1",
   ["sox effects/io 后端依赖环境真实 libsox.so（仓库内为链接 stub，运行调用会段错误）",
    "视频解码扩展（pyav/torchcodec 后端）未构建"],
   ["libsox 分发策略决策"]),
 "apex-mars": ("mars-hpcc-apex",
   "0.1（12 扩展 --cpp_ext --cuda_ext）",
   ["group_norm_cuda、fast_layer_norm 未纳入（htcc 不支持 'l' 寄存器约束）",
    "grouped_gemm_cuda、fused_swiglu_cuda 不在源码范围（上游较新快照才引入）",
    "syncbn 已编译但多卡分布式验证未覆盖"],
   ["工具链支持后纳入 group_norm/fast_layer_norm"]),
 "pynvml-mars": ("mars-hpcc-pynvml",
   "13.620.70（清洁室适配 nvidia-ml-py，对接 libhtsml）",
   [],
   ["SDK 升级时同步 vendor pyhtsml 版本并复跑验证门禁"]),
 "ggml-mars": ("mars-hpcc-ggml",
   "1.3.0（tag v1.3.0+hpcc3.10.2.6；真卡门禁 tbo CPU 28017/0、HPCC0/1 各 23742/0）",
   ["shim 补丁与 llama.cpp-mars 同源（单一事实源在 llama.cpp-mars 仓，本仓为去前缀副本）"],
   ["shim 变更时两处同步（以 llama.cpp-mars 为准）"]),
 "flash-attention-mars": ("mars-hpcc-flash-attention",
   "2.6.3（主包 + 4 fa-subs 子包：fused_dense_lib/xentropy_cuda_lib/dropout_layer_norm/rotary_emb）",
   ["hcblasLt DGELU_BGRAD/DRELU_BGRAD epilogue 不可用（ATen 回退，失去单 kernel 融合收益）",
    "dropout_layer_norm 仅预编译 14 个 hidden 宽度（256…8192）"],
   ["SDK 升级后复核 hcblasLt epilogue 可用性"]),
 "flash-attn-3-mars": ("mars-hpcc-flash-attn-3",
   "3.0.0（Python API 适配层，建于 flash_attn 2.6.3 hpcc 之上）",
   ["forward-only（backward/combine/get_scheduler_metadata 抛 NotImplementedError）",
    "fp8 需 htcore1600 系（htcore1000 运行时报错）",
    "CUDA 内核轨不移植（ISA 级不兼容）；本包为 API 适配层"],
   ["跟踪厂商私有 flash_attn_3 组件（最短路径）"]),
 "flash-prefill-mars": ("mars-hpcc-flash-prefill",
   "1.0.0（纯 Python+hcTriton）",
   ["仅前向（上游 no_grad）",
    "torch.compile 不可用（栈限制，主机端打分走 eager）",
    "hcTriton bf16 tile tl.sum 缺口（算子内 fp32 累加绕开，后端缺口仍在）",
    "varlen autotune Q=K=128 且 num_stages≥4 的 8 配置被裁（private memory 溢出）"],
   ["后端修复 private memory 溢出后恢复完整 autotune 配置"]),
 "flash-mla-mars": ("mars-hpcc-flash-mla",
   "1.0.1（基于 FlashAttention-2 2.6.3 + hctlass）",
   ["构建依赖 hctlass 源码（SDK 分发渠道获取）"],
   ["补齐 AGENTS.md（验证数据载体）"]),
 "flash-moba-mars": ("mars-hpcc-flash-moba",
   "2.0.0（MoBA 块混合注意力，深度移植 64-lane/16x16x16）",
   ["SDK cute 缺 make_gather_tensor/IndexedGather（CUTLASS 3.5+ 特性）→ gather_copy helper 替代（性能面）"],
   ["跟踪上游 cute 能力补齐"]),
 "flash-kda-mars": ("mars-hpcc-flash-kda",
   "0.0.1（纯 Python 实现轨，vendored fla fused_recurrent_kda）",
   ["CUDA 内核轨死路定论（SM90 TMA+WGMMA vs htcore1000）；本包为纯 Python 实现轨，性能差 vs 厂商原生 wheel"],
   ["若立项 htcore 原生重写：wmma 16x16x16 atom 与 KDA 结构对齐（探针已存档）"]),
 "flash-linear-attention-mars": ("mars-hpcc-flash-linear-attention",
   "0.5.0（372 个 .py 与厂商 wheel 逐文件对齐）",
   ["厂商 native 扩展 fla_hpcc 仅 4 函数且无源码 → 全 Triton 路径，GDN chunk 管线性能面降级"],
   ["SDK 提供 fla_hpcc 源码后补齐 native 加速面"]),
 "qwen-sparse-attn-mars": ("mars-hpcc-qwen-sparse-attn",
   "1.0.1（QSA 稀疏分页 GQA，纯 Python+hcTriton）",
   ["仅 BF16（厂商契约，FP8-e4m3 缓存不支持）"],
   ["与 vLLM-mars qsa_indexer 工作对齐（Qwen4 模型线演进）"]),
 "mamba-ssm-mars": ("mars-hpcc-mamba-ssm",
   "2.2.4（selective_scan 纯 CUDA extension 经 cu-bridge）",
   [],
   []),
 "block-sparse-attn-mars": ("mars-hpcc-block-sparse-attn",
   "0.0.2（深度移植：htcore 64-lane/16x16x16 执行模型重写）",
   ["深度绑定 SDK cute atom 与 hctlass（换 SDK 需复核 atom/LDSM 仿真/cp.async/smem 约束）"],
   ["SDK 变更后复核并跑 fwd 套件 432 用例冒烟"]),
 "causal-conv1d-mars": ("mars-hpcc-causal-conv1d",
   "1.7.0（注意：厂商参照包内是 1.5.4，本树为源码 1.7.0）",
   ["varlen 反向 dweight 精度 ~2e-3（超测试 atol=1e-3 小幅值元素，81 failures；fwd/dx/dbias <1e-6 不受影响）"],
   ["排查 varlen 反向 dweight 累加（--use_fast_math 或 htcore reduction 顺序）"]),
 "fast-hadamard-transform-mars": ("mars-hpcc-fast-hadamard",
   "1.1.0（scipy 参考全 dtype/维度验证，无已知限制）",
   [],
   []),
 "spconv-mars": ("mars-hpcc-spconv",
   "2.1.0（纯 PyTorch 原语后端，backend.py 重写）",
   ["纯 PyTorch 后端（相对 native 编译扩展有性能差）"],
   ["性能优化（implicit-GEMM 融合面）"]),
 "torchcodec-mars": ("mars-hpcc-torchcodec",
   "0.6.0（native 纯 C++ FFmpeg 绑定，g++ 直编）",
   ["NVDEC/NPP 路径编译保留但断言关闭、无 VPU 集成（与厂商参照范围对齐）"],
   ["跟踪 VPU 集成"]),
 "xformers-mars": ("mars-hpcc-xformers",
   "0.0.22（native 纯 CPU C++；GPU attention 委派 flash_attn）",
   ["cutlass/CUDA 内核面诚实缺口（fmha 委派 flash_attn；sputnik 核不移植）"],
   ["跟踪厂商蓝图范围扩展"]),
 "flashinfer-mars": ("mars-hpcc-flashinfer",
   "0.2.6（CUTLASS→hcTlass、FFI→tvm-ffi、htcore 多架构 AOT fatbin）",
   ["attention 主路径仅 fa2 后端（无 sm90/fa3 路径）"],
   ["fa3 路径跟踪（待硬件世代支持）"]),
 "hstu-attn-mars": ("mars-hpcc-hstu-attn",
   "1.0（HSTU 注意力，hcTriton 重写 varlen 前向/后向）",
   ["厂商参考包为预编译 native wheel、内核源不可得 → 内核以 hcTriton 重写，性能面 vs 厂商原生待深度基准"],
   []),
 "deep-gemm-mars": ("mars-hpcc-deep-gemm",
   "0.5.0（FP8/BF16 GEMM + MQA 打分；版本线为厂商参考包自有线）",
   ["版本线 0.5.0 = 厂商参考包自有版本线（上游谱系 1.0.0→2.x 无 0.5.0）"],
   ["上游谱系（1.0.0→2.x）对齐评估"]),
 "hcoplib": ("mars-hpcc-hcoplib",
   "0.4.17（推理算子库，vLLM/SGLang/LMDeploy 底座，6 扩展模块）",
   ["tag 与分支同名时 force-push 会断 release tag 关联（0.4.17 教训）"],
   ["重写式发布后逐个核对 release tag_name（变 untagged 用 PATCH 恢复）"]),
 "flagtree-mars": ("mars-hpcc-flagtree",
   "0.5.0（FlagTree triton 3.6.0 血统 + mars codegen 后端）",
   ["两厂商 wheel 的 compiler.py md5 异（需逐项弄清差异，不盲抄）"],
   ["compiler.py 差异逐项确认与对齐"]),
 "tilelang-mars": ("mars-hpcc-tilelang",
   "0.1.13（tilelang.hpcc 后端：DSL→TVM TIR→htcc）",
   ["禁止从预编译 wheel 回填 backend.py（新 backend 注册重构，本树用 codegen.py 注册机制）"],
   ["上游 backend 注册重构公开后评估升级"]),
 "tileops-mars": ("mars-hpcc-tileops",
   "0.1.0（spec 驱动算子库，pin tilelang==0.1.13+mars）",
   ["测试面仅 binary_arith + argreduce 两面"],
   ["扩展测试面（attention 等 workload）"]),
 "tvm-mars": ("mars-hpcc-tvm",
   "0.18 / 0.27 双线（hpcc 目标后端）",
   ["0.27 线 fp16 MMA tensorize half 未声明（8 failures）"],
   ["补 fp16 MMA tensorize 声明"]),
 "triton-mars": ("mars-hpcc-triton",
   "3.6 / 3.9 双线（mars codegen 后端全源码构建）",
   ["3.9 线残留缺口 5 项（均非默认路径）"],
   ["残留缺口跟踪（非默认路径）"]),
}

LABELS = [
    ("version-status", "1d76db", "版本状态跟踪"),
    ("known-issue",    "d73a4a", "已知问题/限制"),
    ("plan",           "0e8a16", "待执行计划"),
]

def main():
    created, skipped, failed = [], [], []
    for repo, (skill, versions, known, plans) in REPOS.items():
        # 现有 issue（幂等判断）
        st, existing = api("GET", f"repos/{ORG}/{repo}/issues?state=all&per_page=200")
        if st != 200:
            failed.append((repo, f"GET issues {st}: {existing.get('message','')}"))
            continue
        titles = {i["title"] for i in existing if "pull_request" not in i}
        # 标签（422=已存在，忽略）
        for name, color, desc in LABELS:
            api("POST", f"repos/{ORG}/{repo}/labels",
                {"name": name, "color": color, "description": desc})
        # 1) 版本状态
        t = "版本状态"
        if t in titles:
            skipped.append(f"{repo}/{t}")
        else:
            body = (f"## 当前版本状态（跟踪基线）\n\n"
                    f"- **已支持版本**：{versions}\n"
                    f"- **HPCC SDK**：3.10.2.6（版本戳 `+mars3.10.2.6` 系）\n"
                    f"- **维护技能**：`{skill}`（mars-hpcc-agents 仓库 skills/）\n"
                    f"- **最近核实**：{TODAY}（远端 tag / Release 核实）\n\n"
                    f"> 新版本发布后更新本 issue；bug 见「已知问题」、计划见「待执行计划」（同仓库标签过滤）。\n")
            st, r = api("POST", f"repos/{ORG}/{repo}/issues",
                        {"title": t, "body": body, "labels": ["version-status"]})
            (created if st == 201 else failed).append(f"{repo}/{t}" + ("" if st == 201 else f" {st}:{r.get('message','')}"))
        # 2) 已知问题
        t = "已知问题"
        if t in titles:
            skipped.append(f"{repo}/{t}")
        else:
            body = ("## 已知问题 / 限制\n\n" +
                    ("\n".join(f"- {k}" for k in known) if known
                     else f"- 暂无已知问题（截至 {TODAY} 盘点）。") +
                    "\n\n> 来源：维护技能与真机验证记录；新发现 bug 请追加评论或新建 issue 并打 `known-issue` 标签。\n")
            st, r = api("POST", f"repos/{ORG}/{repo}/issues",
                        {"title": t, "body": body, "labels": ["known-issue"]})
            (created if st == 201 else failed).append(f"{repo}/{t}" + ("" if st == 201 else f" {st}:{r.get('message','')}"))
        # 3) 待执行计划
        t = "待执行计划"
        if t in titles:
            skipped.append(f"{repo}/{t}")
        else:
            body = ("## 待执行计划\n\n" +
                    ("\n".join(f"- [ ] {p}" for p in plans) if plans
                     else f"- 暂无（{TODAY} 盘点；下轮迭代时补充）。") +
                    "\n\n> 完成项勾选并附证据（commit/tag/wheel）。\n")
            st, r = api("POST", f"repos/{ORG}/{repo}/issues",
                        {"title": t, "body": body, "labels": ["plan"]})
            (created if st == 201 else failed).append(f"{repo}/{t}" + ("" if st == 201 else f" {st}:{r.get('message','')}"))
        print(f"[{repo}] ok", flush=True)

    print(f"\n==== 汇总：新建 {len(created)} | 跳过(已存在) {len(skipped)} | 失败 {len(failed)} ====")
    for f in failed:
        print("FAIL:", f)

if __name__ == "__main__":
    sys.exit("DEPRECATED (2027-01-02): tracking issues are replaced by per-repo GitHub Project draft items (版本状态/已知问题/待执行计划); issues are for bugs/features only. Do not create tracking issues.")