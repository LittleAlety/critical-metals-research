#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_liu2020_thermo_check.py — Liu2020 Table 2 的 ΔG 列热力学自洽性检验
=========================================================================
CALIBER_CARD
  C  Context      : DEC-882 指出 Liu2020 Table 2 的 ΔG 用错符号（ΔH+TΔS，12/14 金属）。
                    literature-scout 进一步发现 Sm/Eu 与两个公式都不符（DEC-938）。
                    本脚本把该检验固化为可复现脚本，并补充三项归因诊断
                    （反解温度 / 反解 ΔS / 反解 ΔH）。
  A  Assumption   : 热力学基本关系 ΔG = ΔH − T·ΔS，T = 298 K；
                    原文全部 ΔH<0（放热）、ΔS<0（熵减）。
                    若印出 ΔG 更负于 ΔH，则「放热 + 熵减却更自发」⇒ 物理不自洽。
  L  Limitation   : 只检验 ΔH/ΔS/ΔG 三列的内部一致性，不检验绝对值正确性；
                    Sm/Eu 的成因只能定位到「非整齐值」，无法确定是转抄还是中间量差异。
  I  Input        : outputs/c248/LEAD_REF16_DEEP_CHECK.md（Liu2020 Table 2 转录）
  B  Bounds       : 只读；输出到 PLAN_D/raw/literature/
  E  Expectation  : 14 行的公式归属 + 三项归因诊断
  R  Reproduce    : python scripts/pd_liu2020_thermo_check.py
"""
import os
import re
import csv

SRC = "outputs/c248/LEAD_REF16_DEEP_CHECK.md"
OUT = "PLAN_D/raw/literature/liu2020_thermo_check.csv"
T = 298.0

# Liu2020 Table 2 转录：(metal, dH kJ/mol, dS J/mol/K, dG_printed kJ/mol)
RAW = [
    ("La", -13.53, -10.91, -16.78),
    ("Ce", -15.68, -17.10, -20.78),
    ("Pr", -18.39, -18.42, -23.88),
    ("Nd", -27.47, -34.08, -37.62),
    ("Sm", -41.97, -45.38, -56.09),
    ("Eu", -43.93, -46.43, -59.25),
    ("Gd", -43.15, -47.03, -57.16),
    ("Tb", -47.10, -46.61, -60.99),
    ("Dy", -48.37, -48.23, -62.74),
    ("Ho", -49.55, -47.66, -63.75),
    ("Er", -56.13, -66.67, -76.00),
    ("Tm", -55.52, -62.03, -74.01),
    ("Yb", -56.42, -66.43, -76.21),
    ("Lu", -57.64, -68.68, -78.11),
]


def parse_source():
    """从原始转录文件重新解析，验证与常量一致（防止常量手抄出错）

    ★ 源表有 6 列：金属 | ΔH | ΔS | 修正ΔG | 原文ΔG | 判定
      ⇒ 印出 ΔG 取第 5 列（索引 4），不是第 4 列。
    """
    if not os.path.exists(SRC):
        return None
    txt = open(SRC, encoding="utf-8").read()
    got = []
    for line in txt.split("\n"):
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        m = cells[0].strip("*")
        if m not in [r[0] for r in RAW]:
            continue
        try:
            def f(c):
                return float(c.replace("−", "-").replace("*", ""))
            h = f(cells[1])
            s = f(cells[2])
            # 印出 ΔG：源表末两列中取「原文ΔG」那一列
            cands = []
            for c in cells[3:]:
                try:
                    cands.append(f(c))
                except ValueError:
                    pass
            # 原文 ΔG 恒 ≤ -16，故取所有候选中最负且 ≤ -16 的
            g_printed = min([c for c in cands if c <= -16.0], default=None)
            if g_printed is None:
                continue
            got.append((m, h, s, g_printed))
        except ValueError:
            continue
    return got


def main():
    print("=" * 84)
    print("Liu2020 Table 2：ΔG 列热力学自洽性检验（DEC-938）")
    print("=" * 84)

    parsed = parse_source()
    if parsed:
        print("\n[自检] 从 %s 重新解析到 %d 行" % (SRC, len(parsed)))
        diffs = []
        for m, h, s, g in parsed:
            ref = [r for r in RAW if r[0] == m]
            if not ref:
                continue
            r = ref[0]
            # 容差 0.02：源表对 Nd/Yb 同时列出了两个相差 0.01 的 ΔG（舍入差异）
            if (abs(r[1] - h) > 0.02 or abs(r[2] - s) > 0.02
                    or abs(r[3] - g) > 0.02):
                diffs.append((m, r, (h, s, g)))
        if diffs:
            print("  ★ 常量与源文件不一致（>0.02 容差）：%s" % diffs)
        else:
            print("  ⇒ 常量与源文件一致（容差 0.02）✓")

    print("\n【1】逐行公式归属")
    print("-" * 84)
    print("  %-4s %8s %8s %9s %10s %10s %8s %s"
          % ("金属", "ΔH", "ΔS", "印出ΔG", "ΔH-TΔS", "ΔH+TΔS", "最接近", "归属"))
    rows = []
    n_wrong = n_none = 0
    for m, h, s, g in RAW:
        g_minus = h - T * s / 1000.0
        g_plus = h + T * s / 1000.0
        d1, d2 = abs(g - g_minus), abs(g - g_plus)
        if d1 < 0.05:
            kind, dev = "ΔH−TΔS", d1
        elif d2 < 0.05:
            kind, dev = "ΔH+TΔS", d2
            n_wrong += 1
        else:
            kind, dev = "都不符", min(d1, d2)
            n_none += 1
        print("  %-4s %8.2f %8.2f %9.2f %10.2f %10.2f %8s %.3f"
              % (m, h, s, g, g_minus, g_plus, kind, dev))
        rows.append(dict(metal=m, dH="%.2f" % h, dS="%.2f" % s,
                         dG_printed="%.2f" % g,
                         dG_correct="%.2f" % g_minus,
                         dG_wrong_formula="%.2f" % g_plus,
                         matches=kind, deviation="%.3f" % dev))

    print("\n  ⇒ 错符号公式 ΔH+TΔS 吻合：%d/14" % n_wrong)
    print("  ⇒ 两个公式都不符：%d/14（%s）"
          % (n_none, ", ".join(r["metal"] for r in rows if r["matches"] == "都不符")))

    print("\n【2】物理论证")
    all_h_neg = all(r[1] < 0 for r in RAW)
    all_s_neg = all(r[2] < 0 for r in RAW)
    print("  全部 ΔH < 0（放热）：%s；全部 ΔS < 0（熵减）：%s" % (all_h_neg, all_s_neg))
    print("  若 ΔG = ΔH + TΔS，则 ΔG 比 ΔH 更负 ⇒「放热 + 熵减却更自发」⇒ 热力学不自洽")
    la = RAW[0]
    print("  正确公式下 ΔG 比 ΔH 略不负：La  ΔH %.2f → ΔG %.2f"
          % (la[1], la[1] - T * la[2] / 1000.0))

    print("\n【3】Sm/Eu 的三项归因诊断")
    print("  %-4s %14s %16s %16s" % ("金属", "反解温度(K)", "反解ΔS(J/mol/K)", "反解ΔH(kJ/mol)"))
    for m, h, s, g in RAW:
        if m not in ("Sm", "Eu"):
            continue
        t_inv = (g - h) / (s / 1000.0)
        s_inv = (g - h) * 1000.0 / T
        h_inv = g - T * s / 1000.0
        print("  %-4s %14.1f %16.2f %16.2f" % (m, t_inv, s_inv, h_inv))
    print("  ⇒ 反解温度互不相同（311.2 / 330.0 K）⇒ 非统一温度差异")
    print("  ⇒ 反解 ΔS/ΔH 的偏差均非整齐值 ⇒ 疑原文用了不同中间量，而非单点转抄")

    print("\n【4】与 Liu2022 的 LI 列交叉核对")
    for m, v2022 in (("La", -10.28), ("Nd", -17.31), ("Lu", -37.18)):
        r = [x for x in RAW if x[0] == m][0]
        mine = r[1] - T * r[2] / 1000.0
        print("  %-4s Liu2022 %8.2f  本项目重算 %8.2f  偏差 %+.2f"
              % (m, v2022, mine, v2022 - mine))
    print("  ⇒ Liu2022 静默修正了符号错误但未说明")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("\n-> %s（%d 行）" % (OUT, len(rows)))

    print("\n" + "=" * 84)
    print("使用建议")
    print("=" * 84)
    print("  **不要使用 Liu2020 原文印出的 ΔG 列**（12 处符号错 + 2 处数值不符）")
    print("  一律用 ΔG = ΔH − T·ΔS（298 K）重算，或直接引用 Liu2022 的 LI 列")


if __name__ == "__main__":
    main()
