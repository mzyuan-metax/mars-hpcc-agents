#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提取/校验 vLLM 官方树与 vLLM-metax 树之间的 MACA delta。

用法:
  classify_delta.py --upstream <官方vllm树目录> --metax <vllm-metax树目录>
                    [--pkg-up vllm] [--pkg-mx vllm_metax] [--out report.json] [--top N]

输出（stdout 摘要 + JSON 报告）:
  - pkg_modified:        双方共有但内容不同的文件（MACA delta 候选，升级时逐个重新施加差异）
  - pkg_only_metax:      metax 独有文件（MetaX 新增：覆盖模块/patch/模型/配置等）
  - pkg_only_upstream:   官方独有文件（MetaX 移除/未覆盖：NVIDIA 后端、调优配置等）
  - root_*:              仓库根级差异（构建、CI、文档、csrc 等，排除两个包目录）

用途:
  1) 升级前从「旧官方 + 旧 metax」提取 MACA delta；
  2) 校验「官方 X + metax master」的对齐画像是否与历史基线一致（见 SKILL.md 快速路径）。
"""
import argparse
import json
import re
import subprocess
import sys
from collections import Counter


def diff_dirs(a: str, b: str, exclude=()):
    cmd = ['diff', '-rq']
    for e in exclude:
        cmd += ['--exclude', e]
    cmd += [a, b]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.stdout.splitlines()


def classify(lines, a: str, b: str):
    modified, only_a, only_b = [], [], []
    for line in lines:
        m = re.match(r'^Files (.*) and (.*) differ$', line)
        if m:
            modified.append((m.group(1).replace(a + '/', ''), m.group(2).replace(b + '/', '')))
            continue
        m = re.match(r'^Only in (.*)?: (.*)$', line)
        if m:
            d, f = m.group(1), m.group(2)
            if d == a or d.startswith(a):
                rel = d.replace(a, '').lstrip('/')
                only_a.append((rel + '/' + f) if rel else f)
            elif d == b or d.startswith(b):
                rel = d.replace(b, '').lstrip('/')
                only_b.append((rel + '/' + f) if rel else f)
    return modified, only_a, only_b


def top(counter, n):
    return dict(Counter(counter).most_common(n))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--upstream', required=True, help='官方 vllm 树目录（含 vllm/ 包）')
    ap.add_argument('--metax', required=True, help='vLLM-metax 树目录（含 vllm_metax/ 包）')
    ap.add_argument('--pkg-up', default='vllm')
    ap.add_argument('--pkg-mx', default='vllm_metax')
    ap.add_argument('--out', help='JSON 报告输出路径')
    ap.add_argument('--top', type=int, default=15)
    args = ap.parse_args()

    up_pkg = f"{args.upstream.rstrip('/')}/{args.pkg_up}"
    mx_pkg = f"{args.metax.rstrip('/')}/{args.pkg_mx}"

    modified, only_up, only_mx = classify(diff_dirs(up_pkg, mx_pkg), up_pkg, mx_pkg)
    root_mod, root_up, root_mx = classify(
        diff_dirs(args.upstream, args.metax, exclude=('.git', args.pkg_up, args.pkg_mx)),
        args.upstream, args.metax)

    report = {
        'pkg_modified': len(modified),
        'pkg_only_upstream': len(only_up),
        'pkg_only_metax': len(only_mx),
        'modified_files': [a for a, _ in modified],
        'only_upstream_files': only_up,
        'only_metax_files': only_mx,
        'modified_by_top': top(a.split('/')[0] if '/' in a else '<root>' for a, _ in modified),
        'only_metax_by_top': top(p.split('/')[0] if '/' in p else '<root>' for p in only_mx),
        'root_modified': root_mod,
        'root_only_upstream': root_up,
        'root_only_metax': root_mx,
    }

    print(f"pkg({args.pkg_up} vs {args.pkg_mx}): modified={report['pkg_modified']} "
          f"only_upstream={report['pkg_only_upstream']} only_metax={report['pkg_only_metax']}")
    print("modified_by_top:", json.dumps(report['modified_by_top'], ensure_ascii=False))
    print("only_metax_by_top:", json.dumps(report['only_metax_by_top'], ensure_ascii=False))
    print(f"root_modified({len(root_mod)}):", root_mod[:20])
    print(f"root_only_metax({len(root_mx)}):", root_mx[:30])
    print(f"root_only_upstream({len(root_up)}):", root_up[:30])

    if args.out:
        with open(args.out, 'w', encoding='utf-8') as fh:
            json.dump(report, fh, ensure_ascii=False, indent=1)
        print(f"saved {args.out}")


if __name__ == '__main__':
    sys.exit(main())