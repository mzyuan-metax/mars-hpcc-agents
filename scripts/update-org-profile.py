#!/usr/bin/env python3
"""update-org-profile.py —— 维护组织 profile 仓库 mzyuan-metax/mzyuan-metax 的 README §3 Repositories 表。

用法:
  python3 scripts/update-org-profile.py --check   # 只检查与远端清单差异，不改文件
  python3 scripts/update-org-profile.py           # 生成 §3 表格并写回指定 README（默认仓库内 README.md）

规则（见 AGENTS.md §12）:
  - 仅列出最近有适配提交的 *-mars 仓库（默认近 7 天，可通过 --days 调整）
  - Version 列 = 最新适配上游版本（去掉 +hpcc / -mars / -hcflash 等 SDK / 栈后缀）
  - 其他适配版本以 "Supported versions:" 单独换行写入 Introduction
  - 分类顺序与名称由 CATEGORIES 维护；新增空分类用 --empty 或手动在 README 保留
  - 输出须过 mars-hpcc-audit 审计门禁（禁串/型号/SDK 版本号）
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.request
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path

ORG = "mzyuan-metax"
API = "https://api.github.com"

# 分类顺序：名称 -> 说明
CATEGORIES = OrderedDict([
    ("Inference Serving", "Online serving for LLM, VLM, and Omni workloads."),
    ("Model Toolchains & Runtimes", "Model runtimes and toolchains for inference, translation, diffusion, and speech."),
    ("Training", "Training frameworks and distributed training stacks."),
    ("Frameworks", "General-purpose deep learning frameworks."),
    ("Attention & Sequence Models", "Attention kernels, linear and sparse attention, and sequence models."),
    ("Quantization, Kernels & Operator Libraries", "Quantization, fast transforms, and GPU operator libraries."),
    ("Compilers, Runtimes & Memory", "Compiler backends, kernel DSLs, memory management, and KV cache."),
    ("Benchmarks", "Sample suites and benchmark cases for validation."),
    ("Scientific Computing", "GPU-accelerated scientific computing and data analytics."),
    ("AI4S", "AI for Science, graph learning, and genomics."),
])

# 仓库 -> 分类（按字面名；未列出的按关键词兜底）
REPO_CATEGORY = {
    "vLLM-mars": "Inference Serving",
    "sglang-mars": "Inference Serving",
    "vllm-omni-mars": "Inference Serving",
    "sglang-omni-mars": "Inference Serving",
    "llama.cpp-mars": "Model Toolchains & Runtimes",
    "ctranslate2-mars": "Model Toolchains & Runtimes",
    "transformer-engine-mars": "Model Toolchains & Runtimes",
    "DiffSynth-Studio-mars": "Model Toolchains & Runtimes",
    "whisperx-mars": "Model Toolchains & Runtimes",
    "pytorch-mars": "Frameworks",
    "bitsandbytes-mars": "Quantization, Kernels & Operator Libraries",
    "fast-hadamard-transform-mars": "Quantization, Kernels & Operator Libraries",
    "tilelang-mars": "Compilers, Runtimes & Memory",
    "tileops-mars": "Compilers, Runtimes & Memory",
    "tvm-ffi-mars": "Compilers, Runtimes & Memory",
    "pynvml-mars": "Compilers, Runtimes & Memory",
    "lmcache-mars": "Compilers, Runtimes & Memory",
    "cuda-samples-mars": "Benchmarks",
    "cugraph-mars": "Scientific Computing",
    "cuml-mars": "Scientific Computing",
    "raft-mars": "Scientific Computing",
    "pyg-mars": "AI4S",
    "gasal2-mars": "AI4S",
    "ngia-mars": "AI4S",
}

# 人工维护的简介（不得含厂商标识 / GPU 型号 / SDK 版本号）
INTRO = {
    "vLLM-mars": "High-throughput LLM serving engine",
    "sglang-mars": "Fast structured-generation LLM serving framework",
    "vllm-omni-mars": "Multimodal / omni serving extension for vLLM",
    "sglang-omni-mars": "Multistage omni / speech / TTS serving runtime for SGLang",
    "llama.cpp-mars": "Lightweight GGUF LLM inference engine, CLI, and OpenAI-compatible server",
    "ctranslate2-mars": "Optimized inference engine for Transformer models",
    "transformer-engine-mars": "Transformer Engine Python API compatibility layer",
    "DiffSynth-Studio-mars": "Diffusion model inference and training framework",
    "whisperx-mars": "Speech recognition with word-level timestamps and alignment",
    "pytorch-mars": "Core PyTorch framework port",
    "flash-attention-mars": "Fast exact attention with 4 independently packaged sub-libraries",
    "flash-attn-3-mars": "FlashAttention-3 public API compatibility layer",
    "flash-attn-4-mars": "Standalone FlashAttention-4 kernel implementation with built-in codegen",
    "flash-linear-attention-mars": "Linear attention (FLA) Python + Triton kernels",
    "flash-prefill-mars": "Block-sparse prefill attention via hcTriton",
    "flash-kda-mars": "KDA fused recurrent attention operator",
    "hstu-attn-mars": "Hierarchical sequential transduction attention for generative recommendation",
    "qwen-sparse-attn-mars": "Sparse paged GQA attention with split-K selection",
    "causal-conv1d-mars": "Causal depthwise 1D convolution (CUDA extension via cu-bridge)",
    "mamba-ssm-mars": "Selective scan state-space model kernels",
    "bitsandbytes-mars": "k-bit quantization, LLM.int8, NF4 / FP4 data types",
    "fast-hadamard-transform-mars": "Fast Hadamard transform CUDA extension",
    "tilelang-mars": "TileLang DSL with hpcc codegen backend (TIR → htcc)",
    "tileops-mars": "Spec-driven LLM operator library on tilelang.hpcc",
    "tvm-ffi-mars": "TVM FFI with first-class hpcc device type",
    "pynvml-mars": "Clean-room Python binding for GPU management",
    "lmcache-mars": "LLM inference KV cache management layer",
    "cuda-samples-mars": "Official CUDA samples ported with per-case validation",
    "cugraph-mars": "GPU-accelerated graph analytics",
    "cuml-mars": "GPU-accelerated machine learning",
    "raft-mars": "RAPIDS core primitives and utilities",
    "pyg-mars": "PyTorch Geometric graph machine learning library",
    "gasal2-mars": "GPU-accelerated biological sequence alignment",
    "ngia-mars": "GPU-accelerated genomic indexing and alignment",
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
    return "Model Toolchains & Runtimes"


def build_sections(days):
    repos = gh(f"/orgs/{ORG}/repos?per_page=100&type=public&sort=pushed&direction=desc")
    cutoff = datetime.now(timezone.utc).timestamp() - days * 86400
    buckets = {k: [] for k in CATEGORIES}
    for r in repos:
        name = r["name"]
        if not name.endswith("-mars"):
            continue
        pushed = datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).timestamp()
        if pushed < cutoff:
            continue
        tags = [t["name"] for t in gh(f"/repos/{ORG}/{name}/tags?per_page=30")]
        versions = [clean_version(t) for t in tags]
        # 去重保序
        versions = list(dict.fromkeys(versions))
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
            lines.append("| *No repositories yet* | — | Reserved for upcoming ports |")
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7, help="recent adaptation window in days")
    ap.add_argument("--readme", default=None, help="path to org profile README")
    ap.add_argument("--write", action="store_true", help="write generated section 3 to README")
    ap.add_argument("--check", action="store_true", help="print diff vs current README §3 without writing")
    args = ap.parse_args()
    buckets = build_sections(args.days)
    generated = render(buckets)
    if not args.write and not args.check:
        print(generated)
        return 0
    readme = Path(args.readme or "/tmp/org-verify/README.md")
    text = readme.read_text(encoding="utf-8")
    s = text.index("## 3. Repositories")
    e = text.index("## 4. Maintenance")
    header = "## 3. Repositories\n\nRepositories with recent adaptation commits. The **Version** column shows the latest\nadapted upstream version; the full list of supported versions is shown on a separate\nline in each **Introduction**.\n\n"
    new_text = text[:s] + header + generated + text[e:]
    if args.check:
        print("CHANGED" if new_text != text else "UNCHANGED")
        return 0
    readme.write_text(new_text, encoding="utf-8")
    print(f"written: {readme}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
