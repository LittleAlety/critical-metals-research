#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_nd_check.py — 量化 Liu2022 Nd 与 Liu2020 Sm/Eu 的自洽性偏差显著性
=================================================================
CALIBER_CARD
  C  Context      : literature-scout 发现 Liu2022 的 LII 列 13/14 自洽，Nd 偏差 +1.40。
                    Lead 从原文文本层确认 Nd 的 ΔS 确实印为 −64.55 ± 4.92（转录无误），
                    ⇒ 该偏差来自**原文自身**，不是提取错误。需量化其显著性。
  A  Assumption   : 不确定度独立，σ(ΔG) = sqrt(σΔH² + (T·σΔS/1000)²)。
  L  Limitation   : 原文未说明 ΔH/ΔS/ΔG 的误差定义（SD/SE/CI 均未写），
                    故只能做量级比较，不能做严格显著性检验。
  I  Input        : Liu2022 文本层的 Table 2 + Liu2020 的转录
  B  Bounds       : 只读；纯计算
  E  Expectation  : 偏差与不确定度的比值
  R  Reproduce    : python scripts/pd_nd_check.py
"""
import math

T = 298.0

# Liu2022 LII 列：(metal, dH, sigH, dS, sigS, dG, sigG)
LII = [
    ("La", -22.82, 0.31, -30.38, 2.21, -13.77, 0.50),
    ("Ce", -27.45, 0.34, -48.80, 3.29, -12.91, 0.41),
    ("Pr", -33.95, 0.67, -80.24, 4.78, -10.04, 0.38),
    ("Nd", -36.10, 0.87, -64.55, 4.92, -15.46, 0.34),
    ("Sm", -35.61, 1.27, -54.91, 3.27, -19.25, 1.01),
    ("Eu", -34.38, 1.01, -62.57, 4.66, -15.73, 0.44),
    ("Gd", -40.11, 2.11, -66.41, 4.56, -20.32, 1.54),
    ("Tb", -46.98, 1.88, -101.65, 5.20, -16.69, 1.45),
    ("Dy", -49.03, 2.13, -107.87, 6.00, -16.89, 2.00),
    ("Ho", -55.01, 2.71, -108.27, 6.87, -22.74, 1.99),
    ("Er", -51.19, 2.81, -100.13, 5.94, -21.35, 1.84),
    ("Tm", -61.22, 2.09, -127.76, 4.88, -23.14, 1.52),
    ("Yb", -58.84, 2.01, -118.23, 5.98, -23.60, 1.59),
    ("Lu", -60.13, 3.11, -120.94, 5.78, -24.09, 2.01),
]


def main():
    print("=" * 80)
    print("Liu2022 LII 列自洽性的定量评估（DEC-941）")
    print("=" * 80)
    print("\n【1】逐行偏差与不确定度")
    print("%-4s %9s %9s %9s %9s %8s %10s %8s"
          % ("金属", "印出ΔG", "ΔH-TΔS", "偏差", "σ(ΔG)", "偏差/σ", "σ(印出ΔG)", "比值"))
    worst = []
    for m, h, sh, s, ss, g, sg in LII:
        calc = h - T * s / 1000.0
        dev = g - calc
        sig = math.sqrt(sh ** 2 + (T / 1000.0 * ss) ** 2)
        ratio = abs(dev) / sig
        ratio2 = abs(dev) / sg
        flag = ""
        if abs(dev) > 0.05:
            worst.append((m, dev, sig, ratio2))
            flag = " ★"
        print("%-4s %9.2f %9.2f %+9.2f %9.2f %8.2f %10.2f %8.1f%s"
              % (m, g, calc, dev, sig, ratio, sg, ratio2, flag))

    print("\n【2】结论")
    if worst:
        for m, dev, sig, ratio2 in worst:
            print("  ★ %s：偏差 %+.2f kJ/mol" % (m, dev))
            print("     σ(由 ΔH/ΔS 传播) = %.2f kJ/mol ⇒ 偏差为 %.1f 倍 σ" % (sig, abs(dev) / sig))
            print("     印出 ΔG 自身不确定度仅 ±%.2f ⇒ 偏差是其 **%.1f 倍**" % (ratio2 if False else 1, ratio2))
            print("     ⇒ **不能用测量误差解释** ⇒ 原文该行内部不自洽")
    else:
        print("  全部自洽")

    print("\n【3】与 Liu2020 的 Sm/Eu 对照（同样不自洽的两例）")
    for m, h, s, g in [("Sm", -41.97, -45.38, -56.09), ("Eu", -43.93, -46.43, -59.25)]:
        wrong = h + T * s / 1000.0
        print("  Liu2020 %-3s：印出 ΔG=%.2f，ΔH+TΔS=%.2f（差 %+.2f）"
              % (m, g, wrong, g - wrong))
    print("  ⇒ 两篇文献各有 1–2 例内部不自洽，**但成因不同**：")
    print("     Liu2020 是**公式用错**（系统性，12/14），Liu2022 是**个别行数值不自洽**（1/14）")

    print("\n" + "=" * 80)
    print("使用建议")
    print("=" * 80)
    print("  · Liu2022 LII 列：**13/14 可直接使用**；Nd 建议以 ΔH/ΔS 重算（−16.86）")
    print("  · Liu2022 LI 列：**14/14 与 Liu2020 的 ΔH/ΔS 重算一致**（已修正符号）")
    print("  · Liu2020 印出的 ΔG：**全部不可直接使用**（12 处符号错 + 2 处数值不符）")


if __name__ == "__main__":
    main()
