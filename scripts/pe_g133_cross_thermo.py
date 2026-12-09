#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g133_cross_thermo.py — 交叉位置的两条路线互校（D 路线 vs ΔG 路线）+ 焓熵补偿检查
=====================================================================================
CALIBER_CARD
  C  Context      : d1ra07020g 的 Table 1（D 值）与 Table 2（ΔH/ΔS/ΔG）**都给出 Ce–Pr 交叉**：
                    **D 路线**：Ce Lᴵ/Lᴵᴵ = 0.651、Pr = 1.458 ⇒ 比值跨 1；
                    **ΔG 路线**：Ce ΔG(Lᴵ)−ΔG(Lᴵᴵ) = **+2.33 kJ/mol**（Lᴵᴵ 更强）、
                    Pr = **−2.86 kJ/mol**（Lᴵ 更强）⇒ 差值跨 0。
                    **★ 两条路线可各自插值出交叉位置**（以 Z 为单位），
                    若两者一致 ⇒ **交叉位置被两种不同的数据处理方式共同确定**。
                    **★ 且必须按 DEC-1119 的新纪律检查焓熵补偿**：
                    Table 2 的 ΔH 从 −22.8 到 −60.1、ΔS 从 −30 到 −121 ⇒
                    **须先算 r(ΔH,ΔS)**，若 |r|>0.9 则只能用 ΔG。
  A  Assumption   : ①**D 路线插值**：log(D_LI/D_LII) 对 Z 线性插值求零点；
                    ②**ΔG 路线插值**：ΔG(Lᴵ)−ΔG(Lᴵᴵ) 对 Z 线性插值求零点；
                    ③**两条路线不是全独立**（ΔG 由 D 的温度序列换算）⇒
                    **一致性只证明内部自洽，不证明交叉是真的**；
                    ④**焓熵补偿 r 的判据**：v|r|>0.9 ⇒ ΔH/ΔS 不可单独解读。
  L  Limitation   : ①两路线共享同一批 D 测量 ⇒ **非完全独立**；
                    ②线性插值假设了局部线性（只有相邻两点）。
  I  Input        : PLAN_E/g129_d1ra07020g/table1_D_full.csv + table2_thermo.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 两路线的 Z_cross + 一致性 + 焓熵补偿 r
  R          : python scripts/pe_g133_cross_thermo.py
"""
import csv
import math
import os

OUT_DIR = 'PLAN_E/g129_d1ra07020g'
Z = {"La": 57, "Ce": 58, "Pr": 59, "Nd": 60, "Sm": 62, "Eu": 63, "Gd": 64,
     "Tb": 65, "Dy": 66, "Ho": 67, "Er": 68, "Tm": 69, "Yb": 70, "Lu": 71}


def interp_cross(pairs):
    """pairs: [(Z, v)]；返回 (Z_prev, Z_next, Z_cross) 列表"""
    out = []
    for i in range(len(pairs) - 1):
        z1, v1 = pairs[i]
        z2, v2 = pairs[i + 1]
        if (v1) * (v2) < 0:
            zc = z1 + (z2 - z1) * (0 - v1) / (v2 - v1)
            out.append((z1, z2, zc))
    return out


def main():
    # ---------- D 路线 ----------
    d1 = {}
    for r in csv.DictReader(open(os.path.join(OUT_DIR, 'table1_D_full.csv'),
                                 encoding='utf-8-sig')):
        d1[r['element']] = (float(r['D_LI']), float(r['D_LII']),
                            float(r['err_LI']), float(r['err_LII']))

    print("=" * 100)
    print("★ 路线一（D 值）：log(D_Lᴵ/D_Lᴵᴵ) 的零点")
    print("=" * 100)
    pairs = []
    for el in ("La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
               "Tm", "Yb", "Lu"):
        if el not in d1:
            continue
        a, b, ea, eb = d1[el]
        v = math.log10(a / b)
        pairs.append((Z[el], v))
        print("  %-4s Z=%d  log(Lᴵ/Lᴵᴵ) = %+0.4f" % (el, Z[el], v))
    c1 = interp_cross(pairs)
    print("\n  ⇒ 零点：%s" % [("Z=%.3f（%d—%d）" % (zc, z1, z2)) for z1, z2, zc in c1])

    # ---------- ΔG 路线 ----------
    t2 = {}
    for r in csv.DictReader(open(os.path.join(OUT_DIR, 'table2_thermo.csv'),
                                 encoding='utf-8-sig')):
        t2[r['element']] = (float(r['dH_LII']), float(r['dS_LII']),
                            float(r['dG_LII']), float(r['dG_LI']))

    print("\n" + "=" * 100)
    print("★ 路线二（ΔG）：ΔG(Lᴵ) − ΔG(Lᴵᴵ) 的零点（负 = Lᴵ 更强）")
    print("=" * 100)
    pairs2 = []
    for el in ("La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
               "Tm", "Yb", "Lu"):
        if el not in t2:
            continue
        gLII = t2[el][2]
        gLI = t2[el][3]
        v = gLI - gLII
        pairs2.append((Z[el], v))
        print("  %-4s Z=%d  ΔG(Lᴵ) = %7.2f  ΔG(Lᴵᴵ) = %7.2f  ΔG(Lᴵ)−ΔG(Lᴵᴵ) = %+6.2f"
              % (el, Z[el], gLI, gLII, v))
    c2 = interp_cross(pairs2)
    print("\n  ⇒ 零点：%s" % [("Z=%.3f（%d—%d）" % (zc, z1, z2)) for z1, z2, zc in c2])

    # ---------- 一致性 ----------
    print("\n" + "=" * 100)
    print("★ 两条路线的一致性")
    print("=" * 100)
    if c1 and c2:
        zc1, zc2 = c1[0][2], c2[0][2]
        print("\n  D 路线的 Z_cross = **%.3f**；ΔG 路线的 Z_cross = **%.3f**" % (zc1, zc2))
        print("  ⇒ 差值 **%.3f 个 Z 单位**" % abs(zc1 - zc2))
        print("  ⇒ %s" % ("**两条路线一致（差 < 0.2 Z 单位）** ⇒ 交叉位置被两种数据处理方式共同确定"
                          if abs(zc1 - zc2) < 0.2 else "两路线不一致，需核查"))
        print("""
  **★ 但必须写清**：**两条路线不是完全独立** ——
  ΔG 由 D 的**温度序列**换算（van't Hoff），与单温度 D 值**共享同一批测量** ⇒
  **一致性只证明该文数据内部自洽，不证明交叉是真的。**
  **★ 若要真正独立，需要另一实验室在同一介质下重测该对配体。**""")

    # ---------- 焓熵补偿 ----------
    print("\n" + "=" * 100)
    print("★ 焓熵补偿检查（DEC-1119 的新纪律）")
    print("=" * 100)
    hs = [(t2[el][0], t2[el][1]) for el in t2]
    if len(hs) >= 3:
        n = len(hs)
        mh = sum(h for h, _ in hs) / n
        ms = sum(s for _, s in hs) / n
        num = sum((h - mh) * (s - ms) for h, s in hs)
        den = (sum((h - mh) ** 2 for h, s in hs) ** 0.5 *
               sum((s - ms) ** 2 for _, s in hs) ** 0.5)
        r = num / den if den else 0
        print("\n  ΔH 范围 %.2f … %.2f kJ/mol（跨度 %.2f）"
              % (min(h for h, _ in hs), max(h for h, _ in hs),
                 max(h for h, _ in hs) - min(h for h, _ in hs)))
        print("  ΔS 范围 %.2f … %.2f J/mol/K（跨度 %.2f）"
              % (min(s for _, s in hs), max(s for _, s in hs),
                 max(s for _, s in hs) - min(s for _, s in hs)))
        print("  ⇒ **Pearson r = %+.3f（n=%d）**" % (r, n))
        print("  ⇒ %s" % ("**强补偿（|r|>0.9）⇒ ΔH/ΔS 不可单独解读，只能用 ΔG**"
                          if abs(r) > 0.9 else
                          ("中等相关" if abs(r) > 0.6 else "无明显补偿，ΔH/ΔS 可分别解读")))

    # ---------- 输出 ----------
    md = os.path.join(OUT_DIR, 'CROSS_TWO_ROUTES.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 交叉位置的两条路线互校 + 焓熵补偿\n\n")
        f.write("**生成**：`scripts/pe_g133_cross_thermo.py`\n\n")
        f.write("## 一、D 路线\n\n")
        f.write("| 元素 | Z | log(Lᴵ/Lᴵᴵ) |\n|---|---|---|\n")
        for z, v in pairs:
            f.write("| — | %d | %+0.4f |\n" % (z, v))
        f.write("\n零点：%s\n\n" % [("Z=%.3f" % zc) for _, _, zc in c1])
        f.write("## 二、ΔG 路线\n\n| 元素 | Z | ΔG(Lᴵ)−ΔG(Lᴵᴵ) |\n|---|---|---|\n")
        for z, v in pairs2:
            f.write("| — | %d | %+.2f |\n" % (z, v))
        f.write("\n零点：%s\n\n" % [("Z=%.3f" % zc) for _, _, zc in c2])
        if c1 and c2:
            f.write("## 三、一致性\n\n**D 路线 Z=%.3f；ΔG 路线 Z=%.3f；差 %.3f**\n\n"
                    % (c1[0][2], c2[0][2], abs(c1[0][2] - c2[0][2])))
            f.write("**★ 但两路线共享同一批 D 测量 ⇒ 一致性只证明内部自洽。**\n")
        if len(hs) >= 3:
            f.write("\n## 四、焓熵补偿\n\n**Pearson r = %+.3f（n=%d）** ⇒ %s\n"
                    % (r, len(hs),
                       "强补偿，ΔH/ΔS 不可单独解读" if abs(r) > 0.9 else "见控制台"))
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())