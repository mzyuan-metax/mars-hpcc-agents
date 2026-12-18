#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
maca2hpcc —— 沐曦 MXMACA(maca) 源码 → Mars HTHPCC(hpcc) 源码迁移 CLI

依据 maca-mars-port skill 的「同源同构」结论：两套软件栈唯一实质差异是命名空间前缀
（mc/mx/maca → hc/ht/hpcc），迁移 = 系统化的前缀/命名替换 + 按包调整构建脚本。

子命令：
  scan   <路径>            盘点 maca 相关符号，输出改动清单（只读，不改文件）
  apply  <路径> [--dry-run] 执行替换（先长后短、按边界匹配），并重命名 .maca/.mcfb 文件
  verify <路径>            回查残留的 maca 符号（grep 等价物，纯 Python 实现）

设计要点：
  - 替换顺序严格「先长后短」，避免子串误伤（如 mxgpu_llvm 要先于 mx 替换）。
  - 前缀替换（mc→hc、mx→ht）用正则边界匹配：只替换「词首前缀 + 大写字母」，
    绝不触碰 memory cache / compute / maximum 等普通单词里的 mc/mx。
  - 明确不替换 CUDA 兼容语义符号（cuda/cucc/sm_80/threadIdx/...）。
  - 纯标准库实现（无第三方依赖），可在任何有 Python 3 的机器上运行。
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

# 规则文件路径（相对本脚本）
RULES_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "references", "rules.json",
)

# 待处理文本文件的扩展名（二进制/大文件跳过）
TEXT_EXTS = {
    ".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".hxx", ".cu", ".cuh",
    ".maca", ".hpcc", ".py", ".pyx", ".pxd", ".sh", ".bash", ".cmake",
    ".txt", ".md", ".rst", ".mk", ".make", ".in", ".cmake.in", ".conf",
    ".cfg", ".json", ".yaml", ".yml", ".toml", ".ini", ".xml", ".html",
    ".pl", ".pm", ".rb", ".go", ".rs", ".java", ".js", ".ts", ".proto",
}

# 参与替换的目录（跳过这些，避免误伤 .git / 二进制产物）
SKIP_DIRS = {
    ".git", ".svn", ".hg", "build", "dist", "__pycache__", ".eggs",
    "*.egg-info", "node_modules", ".venv", "venv", ".idea", ".vscode",
}

# 文件重命名后缀映射
RENAME_SUFFIX = {
    ".maca": ".hpcc",
    ".mcfb": ".hcfb",
}


def log(msg, level="INFO"):
    tag = {"INFO": "[*]", "OK": "[+]", "WARN": "[!]", "ERR": "[-]"}.get(level, "[*]")
    print(f"{tag} {msg}", flush=True)


def load_rules():
    if not os.path.exists(RULES_FILE):
        log(f"规则文件不存在: {RULES_FILE}", "ERR")
        sys.exit(1)
    with open(RULES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def should_skip_dir(part):
    for pat in SKIP_DIRS:
        if pat.startswith("*."):
            if part.endswith(pat[1:]):
                return True
        elif part == pat:
            return True
    return False


def iter_files(root):
    """遍历 root 下的所有文件，跳过 SKIP_DIRS。"""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not should_skip_dir(d)]
        for fn in filenames:
            yield os.path.join(dirpath, fn)


def is_text_file(path):
    ext = os.path.splitext(path)[1].lower()
    return ext in TEXT_EXTS


def build_prefix_patterns(prefix_rules):
    r"""前缀替换编译为正则：(?<![\w])mc(?=[A-Z]) 之类。

    匹配条件：前缀前不是单词字符（避免命中 xyzmcFoo），前缀后紧跟大写字母
    （mcFoo / mxDevice，而 mcd / mcc 等全小写或后接非大写的不命中）。
    """
    patterns = []
    for rule in prefix_rules:
        src = re.escape(rule["from"])
        dst = rule["to"]
        pat = re.compile(rf"(?<![A-Za-z0-9_]){src}(?=[A-Z])")
        patterns.append((pat, dst))
    return patterns


def _exact_pattern(rule):
    """exact 规则带 not_followed_by 时编译为负向先行断言正则；否则返回 None（纯字符串替换）。

    not_followed_by 示例：maca 规则配 "[a-z]" → macaw/macaque 等英文单词不替换，
    而 maca_kernellib、/opt/maca、maca2hpcc 等真实标识照常替换。
    """
    nfb = rule.get("not_followed_by")
    if nfb:
        return re.compile(rf"{re.escape(rule['from'])}(?!{nfb})")
    return None


def apply_rules_to_text(text, exact_rules, prefix_patterns):
    """先执行 exact（按数组顺序），再执行 prefix（正则边界）。"""
    for rule in exact_rules:
        pat = _exact_pattern(rule)
        if pat is not None:
            text = pat.sub(rule["to"], text)
        else:
            text = text.replace(rule["from"], rule["to"])
    for pat, dst in prefix_patterns:
        text = pat.sub(dst, text)
    return text


def count_matches(text, exact_rules, prefix_patterns):
    """统计一段文本里命中的替换次数（不含 exact 里 'maca' 这种会重复计的简化）。"""
    n = 0
    for rule in exact_rules:
        pat = _exact_pattern(rule)
        if pat is not None:
            n += len(pat.findall(text))
        else:
            n += text.count(rule["from"])
    for pat, _ in prefix_patterns:
        n += len(pat.findall(text))
    return n


def scan(root, rules):
    """只读盘点：打印每个文件里命中的 maca 符号。"""
    exact = rules["exact"]
    prefix = build_prefix_patterns(rules["prefix"])
    total_hits = 0
    files_hit = 0

    for fp in iter_files(root):
        if not is_text_file(fp):
            continue
        try:
            with open(fp, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue

        # 逐条 exact 命中定位
        hits = []
        for rule in exact:
            c = text.count(rule["from"])
            if c:
                hits.append(f"{rule['from']}->{rule['to']} x{c}")
        for pat, dst in prefix:
            c = len(pat.findall(text))
            if c:
                hits.append(f"prefix x{c}")

        if hits:
            files_hit += 1
            total_hits += sum(1 for _ in hits)
            rel = os.path.relpath(fp, root)
            log(f"{rel}: {', '.join(hits)}")

    # 文件重命名盘点
    renames = [fp for fp in iter_files(root)
               if os.path.splitext(fp)[1].lower() in RENAME_SUFFIX]
    for fp in renames:
        log(f"[rename] {os.path.relpath(fp, root)}", "WARN")

    log(f"=== 扫描完成：命中文件 {files_hit} 个，需重命名文件 {len(renames)} 个 ===", "OK")


def apply(root, rules, dry_run=False):
    """执行替换 + 文件重命名。返回 (改动文件数, 改动处数)。"""
    exact = rules["exact"]
    prefix = build_prefix_patterns(rules["prefix"])
    changed_files = 0
    total_changes = 0
    renamed_files = 0

    # 1) 文本内容替换
    for fp in iter_files(root):
        if not is_text_file(fp):
            continue
        try:
            with open(fp, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue

        new_text = apply_rules_to_text(text, exact, prefix)
        if new_text != text:
            changed_files += 1
            total_changes += 1
            rel = os.path.relpath(fp, root)
            if dry_run:
                log(f"[dry-run] 将替换: {rel}", "WARN")
            else:
                with open(fp, "w", encoding="utf-8") as f:
                    f.write(new_text)
                log(f"已替换: {rel}", "OK")

    # 2) 文件重命名（先收集后处理，避免遍历中改名干扰）
    #    两类改名：后缀（.maca→.hpcc / .mcfb→.hcfb）和文件名里的 maca/metax 字样。
    #    文件名替换复用 exact 规则（含 use_existing_maca→use_existing_mars 等长 token 优先）。
    #    注意：只处理「文件名里的 maca/metax」，且先深后浅，避免目录级改名打乱遍历顺序。
    suffix_renames = []
    name_renames = []

    for fp in iter_files(root):
        base = os.path.basename(fp)
        ext = os.path.splitext(fp)[1].lower()
        # 后缀改名
        if ext in RENAME_SUFFIX:
            suffix_renames.append(fp)
        # 文件名含 maca/metax 字样（不含后缀已处理的 maca，避免重复）
        stem = os.path.splitext(base)[0]
        if ("maca" in stem or "metax" in stem):
            name_renames.append(fp)

    # 先做后缀改名
    for fp in suffix_renames:
        src_ext = os.path.splitext(fp)[1].lower()
        dst = fp[:-len(src_ext)] + RENAME_SUFFIX[src_ext]
        renamed_files += 1
        if dry_run:
            log(f"[dry-run] 将重命名: {os.path.relpath(fp, root)} -> {os.path.relpath(dst, root)}", "WARN")
        else:
            os.rename(fp, dst)
            log(f"已重命名: {os.path.relpath(fp, root)} -> {os.path.relpath(dst, root)}", "OK")

    # 再做文件名里的 maca/metax 替换（按 exact 规则，先长后短）
    for fp in name_renames:
        d = os.path.dirname(fp)
        base = os.path.basename(fp)
        new_base = base
        for rule in exact:
            if rule["from"] in new_base:
                new_base = new_base.replace(rule["from"], rule["to"])
        if new_base != base:
            dst = os.path.join(d, new_base)
            renamed_files += 1
            if dry_run:
                log(f"[dry-run] 将重命名: {os.path.relpath(fp, root)} -> {os.path.relpath(dst, root)}", "WARN")
            else:
                os.rename(fp, dst)
                log(f"已重命名: {os.path.relpath(fp, root)} -> {os.path.relpath(dst, root)}", "OK")

    mode = "DRY-RUN" if dry_run else "完成"
    log(f"=== 替换{mode}：文本改动 {changed_files} 个文件，重命名 {renamed_files} 个文件 ===", "OK")
    return changed_files, renamed_files


def verify(root, rules):
    """回查残留的 maca 符号。"""
    exact = rules["exact"]
    prefix = build_prefix_patterns(rules["prefix"])
    residual = 0

    # 残留检测：exact 里所有 from 值 + 前缀模式
    for fp in iter_files(root):
        if not is_text_file(fp):
            continue
        try:
            with open(fp, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue

        found = []
        for rule in exact:
            pat = _exact_pattern(rule)
            c = len(pat.findall(text)) if pat is not None else text.count(rule["from"])
            if c:
                found.append(f"{rule['from']} x{c}")
        for pat, _ in prefix:
            c = len(pat.findall(text))
            if c:
                found.append("prefix(残留) x%d" % c)

        if found:
            residual += 1
            log(f"{os.path.relpath(fp, root)}: 残留 {'; '.join(found)}", "ERR")

    if residual == 0:
        log("=== 回查通过：无残留 maca 符号 ===", "OK")
        return 0
    log(f"=== 回查发现 {residual} 个文件仍有残留，请人工核查 ===", "WARN")
    return residual


def main():
    p = argparse.ArgumentParser(
        prog="maca2hpcc",
        description="maca(MXMACA) 源码 → hpcc(HTHPCC) 源码迁移工具",
    )
    p.add_argument("--rules", help="替换规则 JSON 路径（默认 skill 内 rules.json）")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("scan", help="盘点 maca 符号（只读）")
    sp.add_argument("path", help="源码目录或文件")
    sp.set_defaults(func=lambda a, r: scan(a.path, r))

    ap = sub.add_parser("apply", help="执行替换")
    ap.add_argument("path", help="源码目录或文件")
    ap.add_argument("--dry-run", action="store_true", help="只打印将做的改动，不落盘")
    ap.set_defaults(func=lambda a, r: apply(a.path, r, a.dry_run))

    vp = sub.add_parser("verify", help="回查残留 maca 符号")
    vp.add_argument("path", help="源码目录或文件")
    vp.set_defaults(func=lambda a, r: verify(a.path, r))

    args = p.parse_args()
    rules = load_rules() if not args.rules else json.load(open(args.rules, "r", encoding="utf-8"))

    target = args.path
    if not os.path.exists(target):
        log(f"路径不存在: {target}", "ERR")
        sys.exit(1)

    # 若目标是单文件，包一层列表处理
    if os.path.isfile(target):
        log(f"单文件模式: {target}")
        # 简化：对单文件直接走 apply/scan 逻辑（iter_files 需要目录，这里特判）
        if args.cmd == "scan":
            with open(target, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
            exact = rules["exact"]
            prefix = build_prefix_patterns(rules["prefix"])
            for rule in exact:
                c = text.count(rule["from"])
                if c:
                    log(f"{rule['from']}->{rule['to']} x{c}")
            for pat, dst in prefix:
                c = len(pat.findall(text))
                if c:
                    log(f"prefix x{c}")
            return
        elif args.cmd == "apply":
            with open(target, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
            exact = rules["exact"]
            prefix = build_prefix_patterns(rules["prefix"])
            new_text = apply_rules_to_text(text, exact, prefix)
            if new_text != text:
                if args.dry_run:
                    log(f"[dry-run] 将替换: {target}", "WARN")
                else:
                    with open(target, "w", encoding="utf-8") as f:
                        f.write(new_text)
                    log(f"已替换: {target}", "OK")
            else:
                log("无改动", "INFO")
            return
        else:  # verify 单文件
            with open(target, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
            exact = rules["exact"]
            prefix = build_prefix_patterns(rules["prefix"])
            found = []
            for rule in exact:
                c = text.count(rule["from"])
                if c:
                    found.append(f"{rule['from']} x{c}")
            for pat, _ in prefix:
                c = len(pat.findall(text))
                if c:
                    found.append("prefix(残留) x%d" % c)
            if found:
                log(f"残留: {'; '.join(found)}", "ERR")
                sys.exit(1)
            log("无残留", "OK")
            return

    args.func(args, rules)


if __name__ == "__main__":
    main()
