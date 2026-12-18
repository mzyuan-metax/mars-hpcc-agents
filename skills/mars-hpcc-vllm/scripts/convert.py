#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""vLLM-mars 迁移转换器（边界感知版）。

在 maca2hpcc 盲替换基础上修复两类问题：
  1) 自然词误伤：Obamacare/semacam/Macabre 等含 maca/maca 子串的词不再被替换
     （exact 规则要求 token 两侧非字母数字，允许 _ - . 相邻）；
  2) CamelCase 厂商类名：MacaPlatform/MxsmlMacaPlatform 等用 camel 边界规则一致转换。

用法:
  convert.py <rules.json> <target_dir> [--dry-run] [--verify] [--report FILE]

动作:
  1) 内容替换：按规则顺序对每个可解码为 UTF-8 的文本文件应用 exact/camel/prefix 替换
  2) 目录/文件改名：对名字应用 exact 规则（目录最深优先；保留扩展名）
  3) --verify：扫描残留厂商 token，按模式分组报告（供人工审查）
  4) --dry-run：只报告将发生的改动，不落盘

规则格式（见 ../references/rules.json）:
  exact:  [{"from": "MXMACA", "to": "HTHPCC"},
           {"from": "Maca", "to": "Hpcc", "boundary": "camel"}]
          boundary 默认 "alnum": (?<![A-Za-z0-9])FROM(?![A-Za-z0-9])
          boundary "camel":      (?<![A-Z])FROM(?![a-z])
  prefix: [{"from": "mc", "to": "hc"}]  → (?<![A-Za-z0-9_])mc(?=[A-Z_])  # 含 snake_case mc_
规则按数组顺序执行（长 token / specific 规则在前）。跳过 .git、符号链接、>5MB、非 UTF-8 文件。
"""
import argparse
import json
import os
import re
import sys
from collections import Counter

MAX_SIZE = 64_000_000


def build_patterns(rules):
    """把规则编译为 (regex, replacement, kind) 列表，保持数组顺序。"""
    pats = []
    for r in rules.get('exact', []):
        src, dst = r['from'], r['to']
        kind = r.get('boundary', 'alnum')
        if kind == 'blind':
            # 独特缩写词（MCCL/MXSMLEX/mctlass 等）：无英文词包含这些子串，直接替换
            pat = re.compile(re.escape(src))
        elif kind == 'camel':
            pat = re.compile(rf'(?<![A-Z]){re.escape(src)}(?![a-z])')
        else:  # alnum（默认）：两侧非字母数字
            pat = re.compile(rf'(?<![A-Za-z0-9]){re.escape(src)}(?![A-Za-z0-9])')
        pats.append((pat, dst, f"exact:{src}"))
    for r in rules.get('prefix', []):
        src, dst = r['from'], r['to']
        pat = re.compile(rf'(?<![A-Za-z0-9_]){re.escape(src)}(?=[A-Z_])')
        pats.append((pat, dst, f"prefix:{src}"))
    return pats


def _expand_to_word(text, start, end):
    """把匹配区间扩展为所在完整 token（字母数字下划线串）。"""
    s = start
    while s > 0 and (text[s - 1].isalnum() or text[s - 1] == '_'):
        s -= 1
    e = end
    while e < len(text) and (text[e].isalnum() or text[e] == '_'):
        e += 1
    return text[s:e]


def apply_text(text, pats, counter, dnr=frozenset()):
    for pat, dst, name in pats:
        if dnr:
            def _repl(m, _dst=dst, _text=text):
                # _do_not_replace 白名单：匹配所在完整 token 在名单中则保留原文
                # （保护上游 OCP Microscaling 标识符如 mx_alignment/mxfp8 等，2026-12-17）
                token = _expand_to_word(_text, *m.span())
                return _dst if token not in dnr else m.group(0)
            text, n = pat.subn(_repl, text)
        else:
            text, n = pat.subn(dst, text)
        if n:
            counter[name] += n
    return text


def is_probably_text(path):
    try:
        if os.stat(path).st_size > MAX_SIZE:
            return False
        with open(path, 'rb') as fh:
            data = fh.read()
    except OSError:
        return False
    if b'\x00' in data:
        return False
    try:
        data.decode('utf-8')
        return True
    except UnicodeDecodeError:
        return False


def apply_name_rules(name, exact_rules):
    """对文件/目录名应用 exact 规则（名字两端视为边界）。"""
    for r in exact_rules:
        if r.get('boundary') == 'camel':
            continue  # 名字中不做 camel 替换
        if r['from'] in name:
            name = name.replace(r['from'], r['to'])
    return name


def walk_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        if '.git' in dirnames:
            dirnames.remove('.git')
        for fn in sorted(filenames):
            p = os.path.join(dirpath, fn)
            if not os.path.islink(p):
                yield p


def do_rename(root, exact_rules, dry):
    """目录改名（最深优先）+ 文件改名。"""
    renamed = 0
    dirs = [d for d, _, _ in os.walk(root) if '.git' not in d.split(os.sep)]
    dirs.sort(key=lambda p: len(p.split(os.sep)), reverse=True)
    for d in dirs:
        new = apply_name_rules(os.path.basename(d), exact_rules)
        if new != os.path.basename(d) and not os.path.exists(os.path.join(os.path.dirname(d), new)):
            if not dry:
                os.rename(d, os.path.join(os.path.dirname(d), new))
            renamed += 1
    files = 0
    for dirpath, dirnames, filenames in os.walk(root):
        if '.git' in dirnames:
            dirnames.remove('.git')
        for fn in sorted(filenames):
            stem, ext = os.path.splitext(fn)
            new_stem = apply_name_rules(stem, exact_rules)
            new_name = new_stem + ext
            if new_name != fn and not os.path.exists(os.path.join(dirpath, new_name)):
                if not dry:
                    os.rename(os.path.join(dirpath, fn), os.path.join(dirpath, new_name))
                files += 1
    return renamed, files


VERIFY_PATTERNS = [
    # metax 检查排除全大写环境变量风格 METAX_[A-Z]（VLLM_METAX_*/METAX_AGENT_HOME 等，
    # 与现有 mars 分支一致有意保留，见 known-issues.md 第 9 条）
    ('metax/MetaX 残留(不含METAX_环境变量)', re.compile(r'(?i)metax(?!_[A-Z])')),
    ('maca/MACA 残留(边界)', re.compile(r'(?i)maca(?![a-z])')),
    ('maca+数字 版本残留', re.compile(r'[Mm]aca[0-9]')),
    ('MXSMLEX/MXSML 残留', re.compile(r'(?i)mxsml')),
    ('MXGPU 残留', re.compile(r'(?i)mxgpu')),
    ('MCCL 残留(区分 McCl 人名)', re.compile(r'mccl|MCCL')),
    ('MCOPLIB 残留', re.compile(r'(?i)mcoplib')),
    ('MCTLASS 残留', re.compile(r'(?i)mctlass')),
    ('mx_envs 残留', re.compile(r'mx_envs')),
    ('mcXxx API 残留', re.compile(r'(?<![A-Za-z0-9_])mc(?=[A-Z_])')),
    ('mxXxx API 残留', re.compile(r'(?<![A-Za-z0-9_])mx(?=[A-Z])')),
    ('全大写 MC_/MX_ 宏', re.compile(r'\bMC_[A-Z]|\bMX_[A-Z]')),
]


def do_verify(root):
    hits = {name: Counter() for name, _ in VERIFY_PATTERNS}
    skipped = 0
    for p in walk_files(root):
        if not is_probably_text(p):
            skipped += 1
            continue
        try:
            text = open(p, encoding='utf-8').read()
        except OSError:
            skipped += 1
            continue
        rel = os.path.relpath(p, root)
        for name, pat in VERIFY_PATTERNS:
            n = len(pat.findall(text))
            if n:
                hits[name][rel] += n
    print(f"=== verify: 扫描完成（跳过二进制/大文件 {skipped} 个）===")
    for name, _ in VERIFY_PATTERNS:
        c = hits[name]
        if not c:
            print(f"[OK]   {name}: 0")
            continue
        total = sum(c.values())
        print(f"[HIT]  {name}: {total} 处 / {len(c)} 个文件")
        for rel, n in c.most_common(8):
            print(f"         {n:5d}  {rel}")
        if len(c) > 8:
            print(f"         ... 其余 {len(c) - 8} 个文件省略")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('rules', help='规则 JSON 路径')
    ap.add_argument('target', help='目标目录（就地转换）')
    ap.add_argument('--dry-run', action='store_true', help='只报告，不落盘')
    ap.add_argument('--verify', action='store_true', help='只扫描残留并报告')
    ap.add_argument('--report', help='把统计写入 JSON 文件')
    args = ap.parse_args()

    rules = json.load(open(args.rules, encoding='utf-8'))
    root = args.target

    if args.verify:
        do_verify(root)
        return 0

    pats = build_patterns(rules)
    counter = Counter()
    changed = 0
    scanned = skipped = 0
    for p in walk_files(root):
        if not is_probably_text(p):
            skipped += 1
            continue
        # 数据文件铁律（2026-12-17）：tools/models/ 下除 .py/.sh/.md（工具脚本与文档）外
        # 一律逐字节保留——tokenizer 词表/manifest/config 等资产不得被符号替换
        # （曾致 ĠmxArray→ĠhtArray、hamcrest→hahcrest 类词表损坏，vocab/merges 不一致）
        rel = os.path.relpath(p, root).replace(os.sep, '/')
        if rel.startswith('tools/models/') and not rel.endswith(('.py', '.sh', '.md')):
            skipped += 1
            continue
        scanned += 1
        try:
            # newline='' 保留原有行尾（CRLF 文件不被转成 LF）
            with open(p, encoding='utf-8', newline='') as fh:
                old = fh.read()
        except OSError:
            skipped += 1
            continue
        new = apply_text(old, pats, counter, frozenset(rules.get('_do_not_replace', [])))
        if new != old:
            changed += 1
            if not args.dry_run:
                with open(p, 'w', encoding='utf-8', newline='') as fh:
                    fh.write(new)

    dirs_renamed, files_renamed = do_rename(root, rules.get('exact', []), args.dry_run)

    print(f"=== convert{'(dry-run)' if args.dry_run else ''}: 完成 ===")
    print(f"内容替换: {changed} 个文件被修改（扫描 {scanned}，跳过二进制/大文件 {skipped}）")
    print(f"改名: 目录 {dirs_renamed} 个，文件 {files_renamed} 个")
    print("替换 Top 20（按规则）:")
    for name, n in counter.most_common(20):
        print(f"  {n:7d}  {name}")
    if args.report:
        with open(args.report, 'w', encoding='utf-8') as fh:
            json.dump({'changed_files': changed, 'scanned': scanned, 'skipped': skipped,
                       'dirs_renamed': dirs_renamed, 'files_renamed': files_renamed,
                       'rule_hits': dict(counter)}, fh, ensure_ascii=False, indent=1)
        print(f"saved {args.report}")
    return 0


if __name__ == '__main__':
    sys.exit(main())