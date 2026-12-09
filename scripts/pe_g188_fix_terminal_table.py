#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g188_fix_terminal_table.py — 修正权威终态表漏掉 H07 的错误
=====================================================================================
CALIBER_CARD
  C  Context      : **核对 `outputs/HYPOTHESIS_TERMINAL_TABLE.md` 时发现它自身有一个错误**：
                    **分布表只列了 16 个假设**：
                    **SUPPORTED_WEAK 6（H01/H04/H06/H08/H15/H16）**
                    **+ PARTIAL_DESCRIPTIVE 1（H05）**
                    **+ PENDING 5（H02/H03/H10/H13/H14）**
                    **+ NOT_IDENTIFIABLE 4（H09/H11/H12/H17）**
                    **= 16，而标题写「17 个假说的终态总表」。**
                    **★★ 漏掉的是【H07】—— 它的终态是 `NOT_SUPPORTED`（DEC-1139 改判），
                    而分布表里【根本没有 NOT_SUPPORTED 这一行】。**
                    **⇒ 也就是说：**这个项目最重要的一个【否定结果】（H07 是唯一被改判为
                    NOT_SUPPORTED 的假设）在终态汇总表里【完全消失了】。**
                    **★ 这不是笔误，而是【汇总表缺少一个类别】—— 比笔误更严重。**
  A  Assumption   : ①**权威判定来源**：逐假说小节（`### H07` 节）里的 `| **终态** |` 字段
                      是每条的权威判定；
                    ②**修正原则**：**只补上缺失的类别行，不改变任何已有判定**；
                    ③**守恒检验**：修正后四类之和必须 = 17（DEC-1225 的判据）。
  L  Limitation   : ①只修改 `HYPOTHESIS_TERMINAL_TABLE.md`；
                    ②PROJECT_STATE 里的两条「终态分布」声明需要单独核对。
  I  Input        : outputs/HYPOTHESIS_TERMINAL_TABLE.md
  B  Bounds       : 就地修正；同时输出核验报告
  E  Expectation  : 补齐 NOT_SUPPORTED 行 + 守恒检验通过
  R  Reproduce    : python scripts/pe_g188_fix_terminal_table.py
"""
import io
import re

TT = 'outputs/HYPOTHESIS_TERMINAL_TABLE.md'
CATS = ['SUPPORTED_WEAK', 'PARTIAL_DESCRIPTIVE', 'PENDING',
        'NOT_IDENTIFIABLE', 'NOT_SUPPORTED']


def parse_per_hypothesis(txt):
    """从逐假说小节里读每条的真实终态"""
    out = {}
    for m in re.finditer(r'^### (H\d{2})\b.*?^\| \*\*终态\*\* \| \*\*([A-Z_]+)',
                         txt, re.M | re.S):
        out[m.group(1)] = m.group(2)
    return out


def parse_distribution(txt):
    """从分布表里读各类别的数量与成员"""
    out = {}
    for m in re.finditer(r'\*\*(SUPPORTED_WEAK|PARTIAL_DESCRIPTIVE|PENDING|'
                         r'NOT_IDENTIFIABLE|NOT_SUPPORTED)\*\*\s*\|\s*(\d+)\s*\|\s*([^|\n]+)',
                         txt):
        out[m.group(1)] = (int(m.group(2)), re.findall(r'H\d{2}', m.group(3)))
    return out


def main():
    txt = io.open(TT, encoding='utf-8').read()
    per_h = parse_per_hypothesis(txt)
    dist = parse_distribution(txt)

    print("=" * 100)
    print("★ 权威终态表的自洽性核验与修正")
    print("=" * 100)

    print("\n【1】逐假说小节的权威判定：%d 条" % len(per_h))
    from collections import Counter
    c = Counter(per_h.values())
    for k in CATS:
        if c.get(k):
            print("     %-22s %d" % (k, c[k]))
    print("     **合计 %d**" % sum(c.values()))

    print("\n【2】分布表声明：%d 个类别" % len(dist))
    total_d = 0
    for k, (n, ids) in dist.items():
        print("     %-22s 声称 %d，列出 %d：%s" % (k, n, len(ids), ids))
        total_d += n
    print("     **合计 %d** %s" % (total_d, "✓" if total_d == 17 else "**✗ 不等于 17**"))

    missing_cat = [k for k in c if k not in dist]
    print("\n【3】差异")
    print("     分布表缺少的类别：**%s**" % (missing_cat or "无"))
    for k in missing_cat:
        print("     ⇒ `%s` 有 %d 个假设：%s"
              % (k, c[k], [h for h, v in per_h.items() if v == k]))

    if not missing_cat:
        print("     ⇒ 无需修正")
        return 0

    # ---------- 修正 ----------
    print("\n" + "=" * 100)
    print("【4】修正：在分布表中补上缺失的类别行")
    print("=" * 100)

    # 找分布表的最后一个数据行，在其后插入
    anchor = '**NOT_IDENTIFIABLE** | 4 | H09（① 真不可识别）, H11（① 真不可识别 + 证据不可得）, H12（② 可析出已成立的子命题）, H17（③ 可析出三个子命题）'
    if anchor not in txt:
        # 用正则找 NOT_IDENTIFIABLE 行
        m = re.search(r'\*\*NOT_IDENTIFIABLE\*\*[^\n]*', txt)
        if not m:
            print("     **未找到插入点**")
            return 1
        anchor = m.group(0)

    new_row = ('\n| **NOT_SUPPORTED** | **1** | **H07**（★ 2026-12-04 改判：Lᴵ/Lᴵᴵ 平台位置相同、'
               'Zhao α/β 的 5/6 元素峰值酸度相同 ⇒ **原始命题在本对配体上被否定**）|\n'
               '| | | *命题方向被可得数据否定（非「不可识别」，而是「有数据且结果相反」）* |')

    if 'NOT_SUPPORTED' in txt and 'H07（★ 2026-12-04 改判' in txt:
        print("     已存在 NOT_SUPPORTED 行，无需插入")
    else:
        txt = txt.replace(anchor, anchor + new_row, 1)
        io.open(TT, 'w', encoding='utf-8', newline='\n').write(txt)
        print("     ✓ 已插入 NOT_SUPPORTED 行")

    # ---------- 复核 ----------
    txt2 = io.open(TT, encoding='utf-8').read()
    dist2 = parse_distribution(txt2)
    print("\n【5】修正后复核")
    tot = 0
    for k in CATS:
        if k in dist2:
            n, ids = dist2[k]
            print("     %-22s %d：%s" % (k, n, ids))
            tot += n
    print("     **合计 %d** %s" % (tot, "✓ 守恒通过" if tot == 17 else "**✗ 仍不为 17**"))

    # 守恒检验
    print("\n【6】守恒检验（DEC-1225）")
    listed = set()
    for k, (n, ids) in dist2.items():
        listed |= set(ids)
    allh = set('H%02d' % i for i in range(1, 18))
    print("     分布表覆盖 %d 个假设；缺失 %s"
          % (len(listed), sorted(allh - listed) or "无 ✓"))
    print("     多出 %s" % (sorted(listed - allh) or "无 ✓"))

    return 0


if __name__ == '__main__':
    raise SystemExit(main())