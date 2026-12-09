# -*- coding: utf-8 -*-
"""U387-F C-06 扫描：找出把条件量（ΔG°′ / K′）写成标准态（ΔG° / K°）的地方。"""
import os
import re
import sys

ROOTS = ['outputs/u387', 'outputs/u386']
EXTS = ('.md', '.csv', '.json', '.py', '.txt')

# 标准态记号（不含撇号）——出现即需人工判读是否误标
STD = re.compile(r'(ΔΔ?G\s*°(?![\u2032\'])|\bK\s*°(?![\u2032\']))')
# 条件记号
COND = re.compile(r'(ΔΔ?G\s*°[\u2032\']|\bK\s*[\u2032\'])')


def main():
    rows = []
    for root in ROOTS:
        for dp, _dn, fn in os.walk(root):
            for f in sorted(fn):
                if not f.lower().endswith(EXTS):
                    continue
                p = os.path.join(dp, f).replace('\\', '/')
                try:
                    lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
                except OSError:
                    continue
                for i, line in enumerate(lines, 1):
                    if STD.search(line):
                        rows.append((p, i, line.strip(), bool(COND.search(line))))

    print('files scanned: %s' % ', '.join(ROOTS))
    print('lines containing a STANDARD-STATE marker (ΔG° / K°, no prime): %d\n' % len(rows))
    for p, i, line, also_cond in rows:
        flag = 'MIXED' if also_cond else ''
        print('%-58s %5d %-6s %s' % (p, i, flag, line[:230]))


if __name__ == '__main__':
    main()
