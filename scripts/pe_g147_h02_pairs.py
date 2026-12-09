#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g147_h02_pairs.py — H02 的 δ/ε 配对：**含碳数核验与内部一致性检查**（修正版）
=====================================================================================
CALIBER_CARD
  C  Context      : 我第一版脚本有两处**必须立即纠正的错误**：
                    **① 我笼统说「两组都相反」，但组 A 的两个 SF 对【内部矛盾】**
                      （SF_Sm/La 的 ε/δ = 0.650 说「ε 更低」，而 SF_Nd/Pr 的 ε/δ = 1.800 说「ε 更高」）
                      ⇒ **不能算作「一致地相反」**；
                    **② 我声称这两个配对是「等碳数」，但按取代基名字算碳数【并不相等】**：
                      **4-butyldecyl** = 癸基(C10) + 丁基(C4) = **C14**；
                      **5,9-dimethyldecyl** = 癸基(C10) + 2×甲基(C1) = **C12** ⇒ **差 2 个碳**。
                      ⇒ **「等碳数配对」的说法不成立，只能说「碳数差 2（远小于 4 vs 5/6 的近一半）」**。
                    **★ 本脚本：显式算碳数、显式检查每个 SF 对的方向、并区分「一致」与「矛盾」。**
  A  Assumption   : ①**碳数**由取代基名称推算：decyl=C10、butyl=C4、methyl=C1；
                    ②**配对**：同 `N_N` 锚下，`Nprime` 为 4-butyldecyl(δ) vs 5,9-dimethyldecyl(ε)；
                    ③**H02 预测**：支化越靠近 ⇒ 重稀土 SF **越低** ⇒ **ε/δ > 1**；
                    ④**一致性判据**：同一配对的**两个 SF 对**若方向不同 ⇒ 判「内部矛盾」，
                    **不得合并成一个方向结论**。
  L  Limitation   : ①碳数由名称推算，未与原文分子式逐字核对；
                    ②**每组只差 2 个碳** ⇒ 链长残余混淆**未完全排除**；
                    ③SF 只有两对、独立单位只有 2 个锚。
  I  Input        : PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 碳数 + 两个 SF 对的逐对方向 + 一致性判定
  R  Reproduce    : python scripts/pe_g147_h02_pairs.py
"""
import csv
import os

OUT = 'PLAN_E/g147_h02_pairs'

# 取代基碳数（按名称推算）
CARBON = {
    'methyl': 1,
    'ethyl': 2,
    'propyl': 3,
    'n-octyl': 8,
    'n-decyl': 10,
    '2-ethylhexyl': 8,          # 乙基(2)+己基(6)
    '4-butyldecyl': 14,         # 癸基10 + 丁基4
    '5,9-dimethyldecyl': 12,    # 癸基10 + 甲基1+1
    '3,5-trimethylhexyl': 9,    # 己基6 + 甲基1×3
}


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = {r['no']: r for r in
            csv.DictReader(open('PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv',
                                encoding='utf-8-sig'))}

    print("=" * 100)
    print("★ 纠正一：这两个配对【不是等碳数】")
    print("=" * 100)
    print("\n  按取代基名称推算碳数：")
    for name, c in (('4-butyldecyl', 14), ('5,9-dimethyldecyl', 12),
                    ('2-ethylhexyl', 8)):
        print("     %-20s = C%d" % (name, c))
    print("""
  **★ 4-butyldecyl（C14）vs 5,9-dimethyldecyl（C12）⇒ 差 2 个碳。**
  **⇒ 正确表述是「碳数差 2，远小于 4 vs 5/6 的近一半」，而不是「等碳数」。**
  **⇒ 链长残余混淆【未完全排除】。**
""")

    print("=" * 100)
    print("★ 两个配对（含碳数）")
    print("=" * 100)
    print("\n  %-22s %-5s %-24s %-5s %-4s %-9s %-9s"
          % ("配对", "编号", "Nprime 取代基", "支化位", "碳数", "SF_Sm/La", "SF_Nd/Pr"))
    PAIRS = [('组 A（锚 = methyl）', '5', '6', 1),
             ('组 B（锚 = n-octyl）', '14', '15', 8)]
    results = []
    for label, a, b, anchor_c in PAIRS:
        for no in (a, b):
            r = rows[no]
            sub = r['Nprime_Nprime_substituent'].strip()
            c = CARBON.get(sub, None)
            print("  %-22s %-5s %-24s %-5s %-4s %-9s %-9s"
                  % (label if no == a else '', no, sub,
                     r['branching_position'] or '-',
                     ('C%d' % c) if c else '?', r['SF_Sm_La'], r['SF_Nd_Pr']))
        ra, rb = rows[a], rows[b]
        s1a, s1b = float(ra['SF_Sm_La']), float(rb['SF_Sm_La'])
        s2a, s2b = float(ra['SF_Nd_Pr']), float(rb['SF_Nd_Pr'])
        d1, d2 = s1b / s1a, s2b / s2a
        ca = CARBON.get(ra['Nprime_Nprime_substituent'].strip())
        cb = CARBON.get(rb['Nprime_Nprime_substituent'].strip())
        dc = (cb - ca) if (ca and cb) else None
        # 方向判定
        dir1 = ('ε 更高' if d1 > 1 else ('ε 更低' if d1 < 1 else '相等'))
        dir2 = ('ε 更高' if d2 > 1 else ('ε 更低' if d2 < 1 else '相等'))
        consistent = (dir1 == dir2)
        results.append((label, a, b, ca, cb, dc, s1a, s1b, d1, s2a, s2b, d2,
                        dir1, dir2, consistent))

    print("\n  %-22s %-12s %-14s %-14s %-16s %s"
          % ("配对", "Δ碳数", "SF_Sm/La ε/δ", "SF_Nd/Pr ε/δ",
             "方向（Sm/La | Nd/Pr）", "内部一致性"))
    for (label, a, b, ca, cb, dc, s1a, s1b, d1, s2a, s2b, d2,
         dir1, dir2, cons) in results:
        print("  %-22s %-12s %14.3f %14.3f %-16s %s"
              % (label, ('%+d' % dc) if dc is not None else '?', d1, d2,
                 "%s | %s" % (dir1, dir2),
                 "**一致**" if cons else "**★内部矛盾**"))

    # ---------- 纠正二：内部一致性 ----------
    print("\n" + "=" * 100)
    print("★ 纠正二：组 A 的两个 SF 对【内部矛盾】")
    print("=" * 100)
    n_cons = sum(1 for r in results if r[14])
    for (label, a, b, ca, cb, dc, s1a, s1b, d1, s2a, s2b, d2,
         dir1, dir2, cons) in results:
        if not cons:
            print("""
  **%s**（L%s δ vs L%s ε）：
  · **SF_Sm/La：%.1f → %.1f，ε/δ = %.3f ⇒ %s**
  · **SF_Nd/Pr：%.1f → %.1f，ε/δ = %.3f ⇒ %s**
  **⇒ 两个 SF 对给出【相反】的方向 ⇒ 该配对【不能】作为单一方向的证据。**
""" % (label, a, b, s1a, s1b, d1, dir1, s2a, s2b, d2, dir2))
    print("  ⇒ **%d/%d 个配对的内部是两个 SF 对一致的**" % (n_cons, len(results)))

    # ---------- 与 H02 对照 ----------
    print("\n" + "=" * 100)
    print("★ 与 H02 的对照（只用【内部一致】的配对）")
    print("=" * 100)
    print("""
  **H02 预测**：支化越靠近 ⇒ 重稀土 SF **越低** ⇒ **ε/δ > 1**。
""")
    ok_tot = 0
    for (label, a, b, ca, cb, dc, s1a, s1b, d1, s2a, s2b, d2,
         dir1, dir2, cons) in results:
        if not cons:
            print("  %-22s **不可用（内部矛盾）**" % label)
            continue
        # 用一致的配对判方向
        ok = (d1 > 1)
        ok_tot += 1 if ok else 0
        print("  %-22s ε/δ(Sm/La) = %.3f ⇒ %s H02"
              % (label, d1, "符合" if ok else "**与 H02 相反**"))

    print("""
  **★★★ 诚实结论（比我第一版弱，但成立）**

  **① 只有 1 个配对（组 B，锚 = n-octyl）内部一致**：**SF_Sm/La 的 ε/δ = %.3f < 1**
     ⇒ **ε（更远）的 SF 更低，与 H02 的预测方向相反**；
  **② 组 A 的两个 SF 对互相矛盾 ⇒ 不能用作方向证据**；
  **③ 且两个配对都【不是等碳数】（差 2 个碳）⇒ 链长残余混淆未完全排除。**

  **⇒ 正确的 H02 状态表述**：
  **「在一个内部一致的等-近碳数 δ/ε 配对（n-octyl 锚，ΔC = 2）上，
  SF_Sm/La 随支化远离而【下降】，与 H02 预测方向相反；
  另一配对（methyl 锚）的两个 SF 对内部矛盾，不构成方向证据。」**

  **★ 这不是「H02 已被否证」，而是「有一个方向相反的单例，且它的对照组内部矛盾」**
  ⇒ **H02 仍是 PENDING，但缺口的性质更清楚了**：
  **需要的不是「更多的支化位置」，而是「同一取代基族内、碳数完全相同、且多金属对方向一致」的配对。**
""" % results[1][8])

    # ---------- 输出 ----------
    fp = os.path.join(OUT, 'h02_delta_epsilon_pairs.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('pair,ligand_delta,ligand_epsilon,carbon_delta,sf_sm_la_delta,'
                'sf_sm_la_epsilon,ratio_sm_la,sf_nd_pr_delta,sf_nd_pr_epsilon,'
                'ratio_nd_pr,direction_sm_la,direction_nd_pr,internally_consistent\n')
        for (label, a, b, ca, cb, dc, s1a, s1b, d1, s2a, s2b, d2,
             dir1, dir2, cons) in results:
            f.write('%s,%s,%s,%s,%.2f,%.2f,%.4f,%.2f,%.2f,%.4f,%s,%s,%s\n'
                    % (label, a, b, dc if dc is not None else '',
                       s1a, s1b, d1, s2a, s2b, d2, dir1, dir2,
                       'yes' if cons else 'no'))
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'H02_DELTA_EPSILON.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# H02：δ vs ε 配对（含碳数核验与内部一致性检查）\n\n")
        f.write("**生成**：`scripts/pe_g147_h02_pairs.py`\n\n")
        f.write("## 一、两处纠正（相对我第一版脚本）\n\n")
        f.write("**① 这两个配对不是「等碳数」**：4-butyldecyl = **C14**、"
                "5,9-dimethyldecyl = **C12** ⇒ **差 2 个碳**。"
                "正确表述是「碳数差 2，远小于 4 vs 5/6 的近一半」。\n\n")
        f.write("**② 组 A 的两个 SF 对内部矛盾**：SF_Sm/La 的 ε/δ = 0.650（ε 更低）"
                "但 SF_Nd/Pr 的 ε/δ = 1.800（ε 更高）⇒ **不能作为单一方向证据**。\n\n")
        f.write("## 二、配对明细\n\n")
        f.write("| 配对 | δ | ε | ΔC | SF_Sm/La (δ→ε) | ε/δ | SF_Nd/Pr (δ→ε) | ε/δ | 内部一致 |\n")
        f.write("|---|---|---|---|---|---|---|---|---|\n")
        for (label, a, b, ca, cb, dc, s1a, s1b, d1, s2a, s2b, d2,
             dir1, dir2, cons) in results:
            f.write("| %s | L%s | L%s | %s | %.1f → %.1f | %.3f | %.1f → %.1f | %.3f | %s |\n"
                    % (label, a, b, ('%+d' % dc) if dc is not None else '?',
                       s1a, s1b, d1, s2a, s2b, d2,
                       "**是**" if cons else "**否（矛盾）**"))
        f.write("\n## 三、诚实结论\n\n")
        f.write("1. **只有 1 个配对（组 B，n-octyl 锚）内部一致**：SF_Sm/La 的 ε/δ = %.3f < 1 "
                "⇒ **ε（更远）的 SF 更低，与 H02 方向相反**；\n" % results[1][8])
        f.write("2. **组 A 内部矛盾 ⇒ 不构成方向证据**；\n")
        f.write("3. **两个配对都不是等碳数（ΔC = 2）⇒ 链长残余混淆未完全排除**。\n\n")
        f.write("## 四、H02 的状态\n\n")
        f.write("**仍是 PENDING**。但缺口性质更清楚了：需要的不是「更多支化位置」，"
                "而是「**同一取代基族内、碳数完全相同、且多金属对方向一致**的配对」。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())