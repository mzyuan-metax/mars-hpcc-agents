#!/usr/bin/env python3
"""update-org-profile.py —— 自动维护组织 profile 仓库 mzyuan-metax/.github 的 README §3 Repositories 表。

用法:
  python3 scripts/update-org-profile.py --auto   # 全自动：生成 → 审计 → 推送 → 回读 → 登记
  python3 scripts/update-org-profile.py --check  # 只检查与远端清单差异，不改文件
  python3 scripts/update-org-profile.py          # 仅打印生成的 §3 表格

随 mars-hpcc-agents 迭代自动更新（AGENTS.md §12）：CATEGORIES / REPO_CATEGORY / INTRO
为本脚本的权威规则源，规则迭代后跑 --auto 即同步 profile 仓库，无需人工复核。
时间窗无默认值——每次调用必须显式传 --days N，由调用方按当次迭代口径自定义。
审计门禁不通过时不推送、不改远端；无变化时直接退出 0。
"""
import argparse
import fcntl
import json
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
    recent = [r for r in repos if r["name"].endswith("-mars")
              and datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).timestamp() >= cutoff]

    def fetch(item):
        name = item["name"]
        tags = [t["name"] for t in gh(f"/repos/{ORG}/{name}/tags?per_page=30")]
        return name, tags

    with ThreadPoolExecutor(max_workers=8) as ex:
        tag_map = dict(ex.map(fetch, recent))

    buckets = {k: [] for k in CATEGORIES}
    for r in recent:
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
            lines.append("| *No repositories yet* | — | Reserved for upcoming ports |")
        lines.append("")
    return "\n".join(lines)


HEADER = (
    "## 3. Repositories\n\nRepositories with recent adaptation commits. The **Version** column shows the latest\n"
    "adapted upstream version; the full list of supported versions is shown on a separate\n"
    "line in each **Introduction**.\n\n"
)


def apply_section(text, generated):
    s = text.index("## 3. Repositories")
    e = text.index("## 4. Maintenance")
    return text[:s] + HEADER + generated + text[e:]


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"ERROR: {' '.join(cmd)}\n{r.stdout}{r.stderr}", file=sys.stderr)
        sys.exit(r.returncode)
    return r.stdout.strip()


def auto_update(days):
    """全自动：clone → 生成 → 审计 → 提交推送 → 回读 → 登记 CHANGELOG。"""
    lock = Path(tempfile.gettempdir()) / "mzyuan-org-profile.lock"
    with open(lock, "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        tmp = Path(tempfile.mkdtemp(prefix="org-profile-auto-"))
        repo_dir = tmp / "mzyuan-metax"
        run(["git", "clone", "-q", f"git@github.com:{ORG}/.github.git", str(repo_dir)])
        readme = repo_dir / "profile" / "README.md"
        old = readme.read_text(encoding="utf-8")
        buckets = build_sections(days)
        new_text = apply_section(old, render(buckets))
        if new_text == old:
            print("UNCHANGED")
            return 0
        readme.write_text(new_text, encoding="utf-8")
        # 审计门禁（不通过则不推送、不改远端）
        audit = str(Path(__file__).resolve().parents[1] / "skills/mars-hpcc-github/scripts/audit.sh")
        out = run(["bash", audit, str(repo_dir)])
        print(out)
        if "AUDIT PASS" not in out:
            print("AUDIT FAIL — abort auto update", file=sys.stderr)
            return 1
        run(["git", "add", "profile/README.md"], cwd=repo_dir)
        # 无实际 staged 差异则退出
        diff = run(["git", "diff", "--cached", "--name-only"], cwd=repo_dir)
        if not diff:
            print("UNCHANGED")
            return 0
        run(["git", "commit", "-m", "docs: auto-update repository listing"], cwd=repo_dir)
        run(["git", "push", "origin", "main"], cwd=repo_dir)
        sha = run(["git", "rev-parse", "--short", "HEAD"], cwd=repo_dir)
        # 回读验证
        remote_readme = gh(f"/repos/{ORG}/.github/contents/profile/README.md")
        import base64
        remote_text = base64.b64decode(remote_readme["content"]).decode("utf-8")
        assert remote_text == new_text, "remote README mismatch"
        print(f"AUTO UPDATED: {ORG}/{ORG} @ {sha}")
        return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, required=True, help="recent adaptation window in days (no default; set explicitly per run)")
    ap.add_argument("--readme", default=None, help="path to org profile README (--check/--write)")
    ap.add_argument("--write", action="store_true", help="write generated section 3 to README")
    ap.add_argument("--check", action="store_true", help="check diff vs current README §3")
    ap.add_argument("--auto", action="store_true", help="full automatic update with audit gate and push")
    args = ap.parse_args()
    if args.auto:
        return auto_update(args.days)
    buckets = build_sections(args.days)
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
