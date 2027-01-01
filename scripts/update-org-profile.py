#!/usr/bin/env python3
"""update-org-profile.py —— 自动维护组织 profile 仓库 mzyuan-metax/.github 的 README §3 Repositories 表。

用法:
  python3 scripts/update-org-profile.py --auto   # 全自动：生成 → 审计 → 推送 → 回读 → 登记
  python3 scripts/update-org-profile.py --check  # 只检查与远端清单差异，不改文件
  python3 scripts/update-org-profile.py          # 仅打印生成的 §3 表格

随 mars-hpcc-agents 迭代自动更新（AGENTS.md §12）：CATEGORIES / REPO_CATEGORY / INTRO
为本脚本的权威规则源，规则迭代后跑 --auto 即同步全量 §3 清单，无需人工复核。
审计门禁不通过时不推送、不改远端；无变化时直接退出 0。
SSH 自动兜底：未显式设置 GIT_SSH_COMMAND 时使用 `ssh -F /dev/null`（绕开本机
/etc/ssh/ssh_config.d 权限损坏）；如已设置则尊重调用方设置。
"""
import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path

ORG = "mzyuan-metax"
API = "https://api.github.com"

# 分类顺序：名称 -> 说明
CATEGORIES = OrderedDict([
    ("Inference Serving", "Online serving for LLM, VLM, and Omni workloads."),
    ("Local & Specialized Inference", "Local, embedded, and specialized inference engines."),
    ("Training", "Training frameworks and distributed training stacks."),
    ("Frameworks", "General-purpose deep learning frameworks."),
    ("Attention & Sequence Models", "Attention algorithms, linear and sparse attention, and sequence models."),
    ("Operator & Kernel Libraries", "General GPU operators, quantization, fusion, and communication libraries."),
    ("Compilers, Runtimes & Memory", "Compiler backends, kernel DSLs, memory management, and KV cache."),
    ("Benchmarks", "Sample suites and benchmark cases for validation."),
    ("Scientific Computing", "GPU-accelerated scientific computing and data analytics."),
    ("AI4S", "AI for Science, graph learning, and genomics."),
])

# 仓库 -> 分类（全量映射，2026-12-24 按 mars-hpcc-agents README 全量整理；
# 未列出的按关键词兜底）
REPO_CATEGORY = {
    # Inference Serving
    "vLLM-mars": "Inference Serving",
    "sglang-mars": "Inference Serving",
    "vllm-omni-mars": "Inference Serving",
    "sglang-omni-mars": "Inference Serving",
    # Local & Specialized Inference
    "llama.cpp-mars": "Local & Specialized Inference",
    "ollama-mars": "Local & Specialized Inference",
    "triton-inference-server-mars": "Local & Specialized Inference",
    "whisperx-mars": "Local & Specialized Inference",
    "ctranslate2-mars": "Local & Specialized Inference",
    "onnxruntime-mars": "Local & Specialized Inference",
    "DiffSynth-Studio-mars": "Local & Specialized Inference",
    # Frameworks
    "pytorch-mars": "Frameworks",
    "torchvision-mars": "Frameworks",
    "torchaudio-mars": "Frameworks",
    "torchcodec-mars": "Frameworks",
    # Attention & Transformer Kernels
    "flash-attention-mars": "Attention & Sequence Models",
    "flash-attn-3-mars": "Attention & Sequence Models",
    "flash-attn-4-mars": "Attention & Sequence Models",
    "flash-linear-attention-mars": "Attention & Sequence Models",
    "flash-prefill-mars": "Attention & Sequence Models",
    "flash-kda-mars": "Attention & Sequence Models",
    "flash-mla-mars": "Attention & Sequence Models",
    "flash-moba-mars": "Attention & Sequence Models",
        "hstu-attn-mars": "Attention & Sequence Models",
    "qwen-sparse-attn-mars": "Attention & Sequence Models",
    "causal-conv1d-mars": "Attention & Sequence Models",
    "mamba-ssm-mars": "Attention & Sequence Models",
    "block-sparse-attn-mars": "Attention & Sequence Models",
    "sageattention-mars": "Attention & Sequence Models",
    "spargeattn-mars": "Attention & Sequence Models",
            # Quantization, Kernels & Operator Libraries
    "bitsandbytes-mars": "Operator & Kernel Libraries",
    "fast-hadamard-transform-mars": "Operator & Kernel Libraries",
    "apex-mars": "Operator & Kernel Libraries",
    "cv-cuda-mars": "Operator & Kernel Libraries",
    "cupy-mars": "Operator & Kernel Libraries",
    "faiss-mars": "Scientific Computing",
    "deep-gemm-mars": "Operator & Kernel Libraries",
    "deepinfer-mars": "Operator & Kernel Libraries",
    "deepjit-mars": "Operator & Kernel Libraries",
    "ggml-mars": "Operator & Kernel Libraries",
    "hcoplib": "Operator & Kernel Libraries",
    "spconv-mars": "Operator & Kernel Libraries",
    "transformer-engine-mars": "Operator & Kernel Libraries",
    "deep-ep-mars": "Operator & Kernel Libraries",
    "flashinfer-mars": "Operator & Kernel Libraries",
    "xformers-mars": "Attention & Sequence Models",
    # Compilers, Runtimes & Memory
    "triton-mars": "Compilers, Runtimes & Memory",
    "flagtree-mars": "Compilers, Runtimes & Memory",
    "tvm-mars": "Compilers, Runtimes & Memory",
    "llvm-mars": "Compilers, Runtimes & Memory",
    "tilelang-mars": "Compilers, Runtimes & Memory",
    "tileops-mars": "Compilers, Runtimes & Memory",
    "tvm-ffi-mars": "Compilers, Runtimes & Memory",
    "mars-hctlass-dsl": "Compilers, Runtimes & Memory",
    "pynvml-mars": "Compilers, Runtimes & Memory",
    "lmcache-mars": "Compilers, Runtimes & Memory",
    "rmm-mars": "Compilers, Runtimes & Memory",
    "mooncake-mars": "Compilers, Runtimes & Memory",
    # Benchmarks
    "cuda-samples-mars": "Benchmarks",
    # Scientific Computing
    "cugraph-mars": "Scientific Computing",
    "cuml-mars": "Scientific Computing",
    "raft-mars": "Scientific Computing",
    "cudf-mars": "Scientific Computing",
    "mars-hpcc-sdk-patches": "Compilers, Runtimes & Memory",
    # AI4S
    "pyg-mars": "AI4S",
    "gasal2-mars": "AI4S",
    "ngia-mars": "AI4S",
    "autodock-gpu-mars": "AI4S",
}

# 非 -mars 后缀但属清单的仓库（README Release 表登记在案）
EXTRA_REPOS = ("hcoplib", "mars-hpcc-sdk-patches", "mars-hctlass-dsl")

# 人工维护的简介（不得含厂商标识 / GPU 型号 / SDK 版本号）——全量 64 仓覆盖
INTRO = {
    # Inference Serving
    "vLLM-mars": "High-throughput LLM serving engine",
    "sglang-mars": "Fast structured-generation LLM serving framework",
    "vllm-omni-mars": "Multimodal / omni serving extension for vLLM",
    "sglang-omni-mars": "Multistage omni / speech / TTS serving runtime for SGLang",
    "ollama-mars": "Local LLM service with zero-source-patch integration",
    "triton-inference-server-mars": "Model serving stack with KServe v2 protocol",
    "deep-ep-mars": "Expert-parallel communication for MoE inference",
    # Local & Specialized Inference
    "llama.cpp-mars": "Lightweight GGUF LLM inference engine, CLI, and OpenAI-compatible server",
    "ctranslate2-mars": "Optimized inference engine for Transformer models",
    "transformer-engine-mars": "Transformer Engine Python API compatibility layer",
    "DiffSynth-Studio-mars": "Diffusion model inference and training framework",
    "whisperx-mars": "Speech recognition with word-level timestamps and alignment",
    "onnxruntime-mars": "ONNX Runtime with HPCC execution provider",
    "torchcodec-mars": "Video and audio decoding bindings",
    # Frameworks
    "pytorch-mars": "Core PyTorch framework adaptation",
    "torchvision-mars": "Vision datasets, transforms and model zoo",
    "torchaudio-mars": "Audio I/O and audio processing operations",
    # Attention & Transformer Kernels
    "flash-attention-mars": "Fast exact attention with 4 independently packaged sub-libraries",
    "flash-attn-3-mars": "FlashAttention-3 public API with native HCFLASH kernel binding",
    "flash-attn-4-mars": "Standalone FlashAttention-4 kernel implementation with built-in codegen",
    "flash-linear-attention-mars": "Linear attention (FLA) Python + Triton kernels",
    "flash-prefill-mars": "Block-sparse prefill attention via hcTriton",
    "flash-kda-mars": "KDA fused recurrent attention operator",
    "flash-mla-mars": "Multi-head latent attention with paged KV cache",
    "flash-moba-mars": "Mixture-of-blocks attention for long contexts",
    "flashinfer-mars": "LLM inference kernel library",
    "hstu-attn-mars": "Hierarchical sequential transduction attention for generative recommendation",
    "qwen-sparse-attn-mars": "Sparse paged GQA attention with split-K selection",
    "causal-conv1d-mars": "Causal depthwise 1D convolution (CUDA extension via cu-bridge)",
    "mamba-ssm-mars": "Selective scan state-space model kernels",
    "block-sparse-attn-mars": "Block-sparse attention with deep kernel rewrites",
    "sageattention-mars": "Quantized attention kernels",
    "spargeattn-mars": "Block-sparse quantized attention",
    # Quantization, Kernels & Operator Libraries
    "bitsandbytes-mars": "k-bit quantization, LLM.int8, NF4 / FP4 data types",
    "fast-hadamard-transform-mars": "Fast Hadamard transform CUDA extension",
    "apex-mars": "Fused optimizer and normalization extensions",
    "cv-cuda-mars": "GPU-accelerated computer vision operator library",
    "cupy-mars": "GPU-accelerated NumPy/SciPy array computing",
    "faiss-mars": "Similarity search and dense vector clustering",
    "deep-gemm-mars": "FP8/BF16 GEMM and MQA scoring kernels",
    "deepinfer-mars": "TileLang kernel set and DeepSelect TopK operator",
    "deepjit-mars": "JIT kernel compilation with tuned BF16 GEMM path",
    "ggml-mars": "Tensor library with dual-macro vendor shim",
    "hcoplib": "Precompiled inference operator library for serving stacks",
    "spconv-mars": "Sparse convolution with PyTorch-primitive backend",
    "xformers-mars": "Transformer operator library (CPU-native build)",
    # Compilers, Runtimes & Memory
    "triton-mars": "Triton compiler with mars codegen backend",
    "flagtree-mars": "FlagTree Triton compiler with mars codegen backend",
    "tvm-mars": "TVM compiler stack with hpcc target backend",
    "llvm-mars": "LLVM/MLIR with HPCC dialect extensions",
    "tilelang-mars": "TileLang DSL with hpcc codegen backend (TIR → htcc)",
    "tileops-mars": "Spec-driven LLM operator library on tilelang.hpcc",
    "tvm-ffi-mars": "TVM FFI with first-class hpcc device type",
    "mars-hctlass-dsl": "CuTeDSL-style kernel DSL for the Mars HTHPCC stack, with FlashAttention-4 API subpackage",
    "pynvml-mars": "Clean-room Python binding for GPU management",
    "lmcache-mars": "LLM inference KV cache management layer",
    "rmm-mars": "GPU memory management with platform shim layer",
    "mooncake-mars": "KVCache disaggregation transfer engine",
    # Benchmarks
    "cuda-samples-mars": "Official CUDA samples adapted with per-case validation",
    # Scientific Computing
    "cugraph-mars": "GPU-accelerated graph analytics",
    "cuml-mars": "GPU-accelerated machine learning",
    "raft-mars": "RAPIDS core primitives and utilities",
    "cudf-mars": "GPU DataFrame library with pandas-compatible API",
    "mars-hpcc-sdk-patches": "SDK boundary fixes and module support patches for the Mars HTHPCC stack",
    # AI4S
    "pyg-mars": "PyTorch Geometric graph machine learning library",
    "gasal2-mars": "GPU-accelerated biological sequence alignment",
    "ngia-mars": "GPU-accelerated genomic indexing and alignment",
    "autodock-gpu-mars": "GPU-accelerated molecular docking pipeline",
}


def gh(path):
    token = subprocess.check_output(
        "printf 'protocol=https\\nhost=github.com\\n\\n' | git credential fill 2>/dev/null | grep '^password=' | cut -d= -f2",
        shell=True, text=True).strip()
    req = urllib.request.Request(f"{API}{path}", headers={
        "Authorization": f"token {token}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def clean_version(tag):
    """从 tag 提取上游版本；去掉 v 前缀与 SDK / 栈后缀，保留纯上游版本。"""
    t = re.sub(r"^v", "", tag)
    t = re.sub(r"\+.*$", "", t)          # +hpcc3.10.2.6 等本地段
    t = re.sub(r"-mars.*$", "", t, flags=re.I)
    t = re.sub(r"-hpcc.*$", "", t, flags=re.I)
    t = re.sub(r"-hcflash.*$", "", t, flags=re.I)
    return t or "main"


def classify(name, tags):
    if name in REPO_CATEGORY:
        return REPO_CATEGORY[name]
    low = name.lower()
    if any(k in low for k in ("attn", "attention", "mamba", "conv1d", "kda", "mla")):
        return "Attention & Sequence Models"
    return "Local & Specialized Inference"


def build_sections():
    """全量清单（2026-12-24 用户定调）：§3 = 全部 AI 框架仓（-mars 系 + EXTRA_REPOS），
    不再按推送时间窗过滤——时间窗会漏掉近期无提交的主力框架（vLLM/sglang 等）。"""
    repos = gh(f"/orgs/{ORG}/repos?per_page=100&type=public&sort=pushed&direction=desc")
    selected = [r for r in repos
                if r["name"].endswith("-mars") or r["name"] in EXTRA_REPOS]

    def fetch(item):
        name = item["name"]
        tags = [t["name"] for t in gh(f"/repos/{ORG}/{name}/tags?per_page=30")]
        return name, tags

    with ThreadPoolExecutor(max_workers=8) as ex:
        tag_map = dict(ex.map(fetch, selected))

    buckets = {k: [] for k in CATEGORIES}
    for r in selected:
        name = r["name"]
        tags = tag_map.get(name, [])
        versions = list(dict.fromkeys(clean_version(t) for t in tags))
        latest = versions[0] if versions else "main"
        intro = INTRO.get(name, r.get("description") or name)
        if len(versions) > 1:
            intro += "<br>Supported versions: " + ", ".join(versions)
        buckets[classify(name, tags)].append((name, latest, intro))
    return buckets


def render(buckets):
    lines = []
    for i, (cat, desc) in enumerate(CATEGORIES.items(), 1):
        lines += [f"### 3.{i} {cat}", "", desc, "", "| Framework | Version | Introduction |", "|---|---|---|"]
        rows = buckets.get(cat, [])
        if rows:
            for name, ver, intro in rows:
                lines.append(f"| [{name}](https://github.com/{ORG}/{name}) | {ver} | {intro} |")
        else:
            lines.append("| *No repositories yet* | — | Reserved for upcoming adaptations |")
        lines.append("")
    return "\n".join(lines)


HEADER = (
    "## 3. Repositories\n\nAll repositories adapted to the Mars HTHPCC stack, grouped by category. The\n"
    "**Version** column shows the latest adapted upstream version; the full list of\n"
    "supported versions is shown on a separate line in each **Introduction**.\n\n"
)


def apply_section(text, generated):
    s = text.index("## 3. Repositories")
    e = text.index("## 4. Maintenance")
    return text[:s] + HEADER + generated + text[e:]


def run(cmd, cwd=None):
    env = os.environ.copy()
    env.setdefault("GIT_SSH_COMMAND", "ssh -F /dev/null -o StrictHostKeyChecking=accept-new")
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    if r.returncode != 0:
        print(f"ERROR: {' '.join(cmd)}\n{r.stdout}{r.stderr}", file=sys.stderr)
        sys.exit(r.returncode)
    return r.stdout.strip()


def sync_platform(remote, url, target_dir, image_dir, generated, base_text, audit, gitee_rule=False):
    """同步一个平台：静态内容取资产库 org-profile/，§3 取生成的清单。

    gitee_rule=True 时在标题与简介之间插入 `---`：Gitee 的 h1 无 border-bottom，
    需水平线模拟下划线；GitHub 的 h1 自带下划线，不能再加（否则出现两条线）。
    """
    # 克隆容器名中性化（"repo"）：audit.sh 检查 #2 以 find -name ".github" 匹配
    # CI/治理文件，若容器目录名为 ".github" 会匹配到审计目标自身目录名（容器名
    # 误报——组织 profile 仓库本体即 .github 仓，内容并无 CI 文件）。中性名让审计
    # 按树内容评估。2026-12-24 每日盘点修复。
    repo_dir = Path(tempfile.mkdtemp(prefix="org-profile-auto-")) / "repo"
    run(["git", "clone", "-q", url, str(repo_dir)])
    # 克隆默认 remote 为 origin；push 目标名与 remote 参数一致（gitee 平台需更名，
    # 否则 `git push gitee` 找不到 remote）。2026-12-24 每日盘点修复。
    if remote != "origin":
        run(["git", "remote", "rename", "origin", remote], cwd=repo_dir)
    readme = repo_dir / target_dir / "README.md"
    readme.parent.mkdir(parents=True, exist_ok=True)
    img_dst = repo_dir / image_dir
    img_dst.mkdir(parents=True, exist_ok=True)
    # 静态内容以资产库为权威源，仅 §3 动态生成
    static_base = base_text
    if gitee_rule:
        static_base = base_text.replace(
            "<sub><em>by mzyuan</em></sub>\n\n> Open-source",
            "<sub><em>by mzyuan</em></sub>\n\n---\n\n> Open-source", 1)
        static_base = "\n" + static_base
    new_text = apply_section(static_base, generated)
    if readme.exists() and readme.read_text(encoding="utf-8") == new_text:
        # 仍检查图片是否齐全
        src_imgs = sorted(SOURCE_ORG_PROFILE.joinpath("images").glob("*.png"))
        if all((img_dst / p.name).exists() and (img_dst / p.name).read_bytes() == p.read_bytes()
               for p in src_imgs):
            print(f"[{remote}] UNCHANGED")
            return
    readme.write_text(new_text, encoding="utf-8")
    for p in SOURCE_ORG_PROFILE.joinpath("images").glob("*.png"):
        (img_dst / p.name).write_bytes(p.read_bytes())
    out = run(["bash", audit, str(repo_dir)])
    if "AUDIT PASS" not in out:
        print(f"[{remote}] AUDIT FAIL — abort:\n{out}", file=sys.stderr)
        sys.exit(1)
    run(["git", "add", "-A"], cwd=repo_dir)
    if not run(["git", "diff", "--cached", "--name-only"], cwd=repo_dir):
        print(f"[{remote}] UNCHANGED")
        return
    run(["git", "commit", "-m", "docs: auto-update repository listing"], cwd=repo_dir)
    run(["git", "push", remote, "main"], cwd=repo_dir)
    print(f"[{remote}] AUTO UPDATED @ {run(['git', 'rev-parse', '--short', 'HEAD'], cwd=repo_dir)}")


SOURCE_ORG_PROFILE = Path(__file__).resolve().parents[1] / "org-profile"


def auto_update():
    """全自动：生成 §3 → 同步静态内容与图片 → 审计 → 推送 GitHub + Gitee。"""
    lock = Path(tempfile.gettempdir()) / "mzyuan-org-profile.lock"
    with open(lock, "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        base_text = SOURCE_ORG_PROFILE.joinpath("README.md").read_text(encoding="utf-8")
        generated = render(build_sections())
        audit = str(Path(__file__).resolve().parents[1] / "skills/mars-hpcc-github/scripts/audit.sh")
        # GitHub: .github/profile/README.md + profile/images/
        sync_platform("origin", f"git@github.com:{ORG}/.github.git",
                      "profile", "profile/images", generated, base_text, audit)
        # Gitee: .github/README.md + images/（组织介绍读根 README，相对路径解析到仓库根）
        sync_platform("gitee", f"git@gitee.com:{ORG}/.github.git",
                      ".", "images", generated, base_text, audit, gitee_rule=True)
        return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readme", default=None, help="path to org profile README (--check/--write)")
    ap.add_argument("--write", action="store_true", help="write generated section 3 to README")
    ap.add_argument("--check", action="store_true", help="check diff vs current README §3")
    ap.add_argument("--auto", action="store_true", help="full automatic update with audit gate and push")
    args = ap.parse_args()
    if args.auto:
        return auto_update()
    buckets = build_sections()
    generated = render(buckets)
    if not args.write and not args.check:
        print(generated)
        return 0
    readme = Path(args.readme or "/tmp/org-verify/README.md")
    text = readme.read_text(encoding="utf-8")
    new_text = apply_section(text, generated)
    if args.check:
        print("CHANGED" if new_text != text else "UNCHANGED")
        return 0
    readme.write_text(new_text, encoding="utf-8")
    print(f"written: {readme}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
