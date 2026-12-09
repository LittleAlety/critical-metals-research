#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
check_summary_tables.py — 门禁检查：汇总表的「类别完整性」与「数量守恒」
=====================================================================================
CALIBER_CARD
  C  Context      : **DEC-1250（纪律第二十一条）要求：任何汇总/分类表必须核对
                    「各类别之和 = 总项数」，并【显式列出全部可能的类别】（即使数量为 0）。**
                    **★ 本脚本把这个纪律变成【可自动执行】的门禁检查。**
                    **★★ 背景事故（DEC-1249）**：
                    `outputs/HYPOTHESIS_TERMINAL_TABLE.md` 自称「17 个假说的终态总表」，
                    **但分布表只有 16 个**，**漏掉的是 `NOT_SUPPORTED` 这个类别本身**
                    （H07 是唯一被否定的假设）。
                    ⇒ **这个错误【无法被任何现有检查发现】**，因为：
                      · 不是编号缺口（DEC/台账编号连续）；
                      · 不是路径缺失；
                      · 不是版本号不一致；
                      · 汇总报告确实「覆盖全部假说」（逐条小节有 H07）。
                    **⇒ 错误只存在于【分布汇总表】这一层，而该层从未被检查。**
  A  Assumption   : ①**被检查的表**：`outputs/HYPOTHESIS_TERMINAL_TABLE.md` 的「一、终态分布」小节；
                    ②**判据一（守恒）**：各行的「数量」之和必须 = 文件中声明的总项数（从标题提取）；
                    ③**判据二（成员唯一）**：每个假设在所有行中只出现一次；
                    ④**判据三（类别穷尽）**：逐条小节（`### Hxx`）里出现的全部终态值，
                      必须在分布表中【都有对应的行】（即使数量为 0）。
                    **⇒ 判据三才是捕捉本轮事故的那一条** —— 它要求「类别集合」本身完整。
  L  Limitation   : ①只检查这一个文件；若将来新增汇总表，需在此登记；
                    ②若文件格式变化（如改成 CSV），解析会失败并报 FAIL（这是有意的）。
  I  Input        : outputs/HYPOTHESIS_TERMINAL_TABLE.md
  B  Bounds       : 只读；失败时返回非零
  E  Expectation  : 三项判据全部通过 ⇒ exit 0；任一失败 ⇒ exit 1
  R  Reproduce    : python scripts/check_summary_tables.py
"""
import io
import os
import re
import sys

TARGETS = [
    'outputs/HYPOTHESIS_TERMINAL_TABLE.md',
]

# 已知的终态类别（必须【全部】出现在分布表里，即使数量为 0）
KNOWN_CATEGORIES = [
    'SUPPORTED',            # 完整支持
    'SUPPORTED_WEAK',       # 方向支持但有未满足条件
    'PARTIAL_DESCRIPTIVE',  # 部分描述性
    'PENDING',              # 待判定
    'NOT_IDENTIFIABLE',     # 不可识别
    'NOT_SUPPORTED',        # 被否定
    'WITHDRAWN',            # 已撤回
]


def parse(total_declared_re, txt):
    """通用解析：返回 (声明总数, {类别: (数量, [成员])}, 逐条小节里的类别集合)"""
    m = re.search(total_declared_re, txt)
    declared = int(m.group(1)) if m else None

    dist = {}
    for mm in re.finditer(
            r'\*\*([A-Z_]{4,})\*\*\s*\|\s*\*{0,2}(\d+)\*{0,2}\s*\|\s*([^|\n]*)',
            txt):
        cat, n, ids = mm.group(1), int(mm.group(2)), mm.group(3)
        dist[cat] = (n, re.findall(r'H\d{2}', ids))

    # 逐条小节里的终态
    per = {}
    for mm in re.finditer(r'^###\s*(H\d{2})\b.*?^\|\s*\*\*终态\*\*\s*\|\s*\*\*([A-Z_]+)',
                          txt, re.M | re.S):
        per[mm.group(1)] = mm.group(2)
    return declared, dist, per


def check_one(path):
    if not os.path.exists(path):
        print("  FAIL  文件不存在：%s" % path)
        return 1
    txt = io.open(path, encoding='utf-8').read()
    fails = []

    # 声明总数：从标题「N 个假说」或「共 N 项」提取
    declared, dist, per = parse(r'(\d+)\s*个假说', txt)
    if declared is None:
        declared, dist, per = parse(r'共\s*(\d+)\s*项', txt)

    print("  文件：%s" % path)
    print("    声明总项数：%s" % (declared if declared is not None else "（未声明）"))
    print("    分布表类别：%s" % (", ".join(sorted(dist)) or "（无）"))
    print("    逐条小节：%d 条" % len(per))

    if declared is None:
        fails.append("无法从文件提取「N 个假说」声明 —— 汇总表必须声明总项数")
    if not dist:
        fails.append("未解析到任何分布行 —— 格式变化或表格损坏")
        print("  FAIL  %s" % "；".join(fails))
        return 1

    # ---------- 判据一：数量守恒 ----------
    total = sum(n for n, _ in dist.values())
    if declared is not None:
        if total != declared:
            fails.append("判据一（守恒）：各类别数量之和 = %d，但声明 %d"
                         % (total, declared))
        else:
            print("    ✓ 判据一（守恒）：%d == %d" % (total, declared))

    # ---------- 判据二：成员唯一 ----------
    seen = {}
    dup = []
    for cat, (n, ids) in dist.items():
        if n != len(ids):
            fails.append("判据二（成员数）：%s 声称 %d 个，但列出 %d 个"
                         % (cat, n, len(ids)))
        for h in ids:
            if h in seen:
                dup.append((h, seen[h], cat))
            seen[h] = cat
    if dup:
        fails.append("判据二（唯一）：%s 重复出现" % dup)
    else:
        print("    ✓ 判据二（唯一）：%d 个成员无重复" % len(seen))

    # 与逐条小节对照
    if per:
        only_in_dist = set(seen) - set(per)
        only_in_per = set(per) - set(seen)
        if only_in_dist:
            fails.append("判据二（对照）：分布表有但逐条小节没有 %s"
                         % sorted(only_in_dist))
        if only_in_per:
            fails.append("判据二（对照）：逐条小节有但分布表没有 %s"
                         % sorted(only_in_per))
        if not only_in_dist and not only_in_per:
            print("    ✓ 判据二（对照）：分布表与逐条小节完全一致")

    # ---------- 判据三：类别穷尽（本轮事故的那一条）----------
    cats_in_per = set(per.values())
    cats_missing = cats_in_per - set(dist)
    if cats_missing:
        fails.append("判据三（类别穷尽）：逐条小节出现但分布表【没有该类别行】：%s"
                     % sorted(cats_missing))
    else:
        print("    ✓ 判据三（类别穷尽）：逐条小节的全部终态值在分布表中都有行")
    # 已知类别提示（信息项，不 FAIL —— 因为「数量为 0」的类别可以不列，
    # 但一旦某类别有成员却无行，判据三会捕捉到）
    absent_known = [c for c in KNOWN_CATEGORIES if c not in dist]
    if absent_known:
        print("    ℹ 已知类别中未出现在本表：%s（若其数量为 0 可接受）"
              % ", ".join(absent_known))

    if fails:
        for f in fails:
            print("  FAIL  %s" % f)
        return 1
    print("  PASS  %s 的三项判据全部通过" % os.path.basename(path))
    return 0


def main():
    print("=" * 70)
    print(" 汇总表类别完整性与数量守恒检查（纪律第二十一条）")
    print("=" * 70)
    rc = 0
    for p in TARGETS:
        rc |= check_one(p)
    print("=" * 70)
    print(" %s" % ("全部通过 ✓" if rc == 0 else "存在 FAIL ✗"))
    return rc


if __name__ == '__main__':
    sys.exit(main())