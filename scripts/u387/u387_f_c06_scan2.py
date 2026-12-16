# -*- coding: utf-8 -*-
"""U387-F C-06 扫描（第二轮）：查找**数值型** ΔG° 声明。

第一轮按记号扫描，36 处命中全部是「纪律声明/公式陈述/不可计算」，无一处误标。
本轮专查真正会构成违规的形态：ΔG°（无撇号）后面紧跟一个**数值**（可选 kJ/mol）。
若数值来自 K′，即违反 C-06。
"""
import os
import re

ROOTS = ['outputs/u387', 'outputs/u386']
EXTS = ('.md', '.csv', '.json', '.py', '.txt')

# ΔG°（可含 ΔΔ）后面 40 字符内出现数字
NUMERIC_STD = re.compile(
    r'ΔΔ?G\s*°(?![\u2032\'])[^\n]{0,40}?[-+−]?\d+(?:\.\d+)?')
# 明确的条件量数值声明（合规）
NUMERIC_COND = re.compile(
    r'ΔΔ?G\s*°[\u2032\'][^\n]{0,40}?[-+−]?\d+(?:\.\d+)?')


def main():
    std_hits, cond_hits = [], []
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
                    if NUMERIC_STD.search(line):
                        std_hits.append((p, i, line.strip()))
                    if NUMERIC_COND.search(line):
                        cond_hits.append((p, i, line.strip()))

    print('=' * 100)
    print('C-06 扫描第二轮：数值型 ΔG°（标准态记号 + 数字）')
    print('=' * 100)
    print('\n【A】标准态记号 ΔG° 紧邻数值 —— 需逐条判定是否误标：%d 处\n'
          % len(std_hits))
    for p, i, line in std_hits:
        print('%-56s %5d | %s' % (p, i, line[:220]))

    print('\n【B】条件记号 ΔG°′ 紧邻数值 —— 合规（对照）：%d 处\n'
          % len(cond_hits))
    for p, i, line in cond_hits[:20]:
        print('%-56s %5d | %s' % (p, i, line[:220]))


if __name__ == '__main__':
    main()
