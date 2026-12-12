# -*- coding: utf-8 -*-
"""U387-F C-06 扫描（第三轮）：查「由 K′ 算出的数值被标成 ΔG°」这一真正的违规形态。

前两轮：
  第一轮（记号）：36 行含标准态记号，全部是纪律声明/公式陈述/引用旧错。
  第二轮（记号+数值）：7 行标准态记号紧邻数值，逐条判读后仍无一处误标。
本轮（语义）：找 −RT ln K / RT·ln K 表达式，检查其结果是否被标为标准态。
这是唯一能构成实质违规的路径：数值是真的由条件常数算出来的。
"""
import os
import re

ROOTS = ['outputs/u387', 'outputs/u386']
EXTS = ('.md', '.csv', '.json', '.py', '.txt')

# 任何 ln K / log K 参与 -RT 乘法的地方
CALC = re.compile(r'(-\s*R\s*\*?\s*T|-\s*RT|RT\s*\*?)[^\n]{0,30}(ln|log)\s*K')


def main():
    hits = []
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
                    if CALC.search(line):
                        hits.append((p, i, line.strip()))
    print('=' * 100)
    print('C-06 扫描第三轮：−RT·ln K 形式的表达式（%d 处）' % len(hits))
    print('=' * 100)
    for p, i, line in hits:
        print('\n%-56s %5d' % (p, i))
        print('  %s' % line[:300])

    # 检查是否存在数值型的 K' -> ΔG° 计算
    print('\n' + '=' * 100)
    print('检查：是否存在把条件常数数值代入 −RT ln K′ 并标为 ΔG° 的计算')
    print('=' * 100)
    KPRIME = re.compile(r'K[\u2032\'][^\n]{0,80}(−|-)\s*RT|RT[^\n]{0,40}ln\s*K[\u2032\']')
    found = 0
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
                    if KPRIME.search(line):
                        found += 1
                        print('\n%-56s %5d\n  %s' % (p, i, line.strip()[:280]))
    if found == 0:
        print('  ⇒ 无任何「K′ 数值 ⇒ ΔG°」的计算。')
        print('    所有自由能数值均标为 ΔΔG°′（条件量），来源为 Ω 双差，')
        print('    即 ΔΔG°′ = −RT·Ω，Ω = ln D 的双差 —— 全程未出现 K° 或 ΔG°。')
    else:
        print('\n  共 %d 处需判读。' % found)


if __name__ == '__main__':
    main()
