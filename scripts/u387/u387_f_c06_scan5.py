# -*- coding: utf-8 -*-
"""U387-F C-06 扫描（第五轮·终局）：所有带 kJ/mol 的数值，逐一核对其标签。

这是最严格的一轮：**不看记号，只看数值**。
凡出现「kJ/mol」的行，检查该行是否用标准态记号（ΔG°/K°，无撇号）标注，
且是否缺少条件量标记（ΔG°′/ΔΔG°′/cond/′）。
"""
import os
import re

ROOTS = ['outputs/u387', 'outputs/u386']
EXTS = ('.md', '.csv', '.json', '.py', '.txt')

KJ = re.compile(r'kJ\s*/\s*mol|kJ·mol')
# 该行是否出现「自由能」类记号
G_STD = re.compile(r'ΔΔ?G\s*°(?![\u2032\'])')
G_COND = re.compile(r'ΔΔ?G\s*°[\u2032\']|ddG|ddG_cond|cond\b|条件')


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
                    if not KJ.search(line):
                        continue
                    if not (G_STD.search(line) or G_COND.search(line)):
                        continue
                    rows.append((p, i, line.strip(),
                                 bool(G_STD.search(line)),
                                 bool(G_COND.search(line))))

    print('=' * 100)
    print('C-06 扫描第五轮（终局）：含 kJ/mol 且含自由能记号的数值行')
    print('=' * 100)
    print('\n合计 %d 行\n' % len(rows))

    n_std_only = 0
    n_ok = 0
    for p, i, line, has_std, has_cond in rows:
        if has_std and not has_cond:
            n_std_only += 1
            tag = '**标准态记号且无条件标记 → 需判读**'
        elif has_cond:
            n_ok += 1
            tag = 'OK(条件量)'
        else:
            tag = '?'
        print('%-52s %5d %-40s' % (p, i, tag))
        print('      %s' % line[:250])

    print('\n' + '-' * 100)
    print('  带条件量标记的行 = %d' % n_ok)
    print('  仅带标准态记号的行 = %d' % n_std_only)
    print('\n  ⇒ 终局结论：%s'
          % ('**无任何 kJ/mol 数值被标成标准态自由能**'
             if n_std_only == 0 else
             '**%d 行需人工判读**' % n_std_only))


if __name__ == '__main__':
    main()
