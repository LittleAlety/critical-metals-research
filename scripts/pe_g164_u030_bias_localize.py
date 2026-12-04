#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g164_u030_bias_localize.py — 定位 +0.15 log 偏置来自哪个 panel（用 Pr 作第三把尺）
=====================================================================================
CALIBER_CARD
  C  Context      : **DEC-1218 发现：无循环分配下，实测 ΔlogD(Dy−Nd) 比 Table 2 的 logSF 系统性偏大 0.150 log。**
                    **★ 关键洞察：这是【三个 panel 的相对标定问题】，而我有第三个 panel（Pr）可以做仲裁。**
                    **若偏置来自 Nd 被读低** ⇒ `Dy−Nd` 偏大 **且** `Pr−Nd` 也偏大（同向）；
                    **若偏置来自 Dy 被读高** ⇒ `Dy−Nd` 偏大 **但** `Dy−Pr` 也应偏大；
                    **若 Pr 也被读低** ⇒ `Dy−Pr` 正常。
                    **⇒ 用两个 SF（Dy/Nd 与 Dy/Pr）可以【三角定位】出偏置在哪个 panel。**
                    **★ 本脚本**：分别算 `ΔlogD(Dy−Nd) − logSF_Dy/Nd` 与
                    `ΔlogD(Dy−Pr) − logSF_Dy/Pr`，比较两者，定位偏置源。
  A  Assumption   : ①Pr 的标签沿用 Nd 的效率顺序（Pr 与 Nd 化学相似性最高）；
                    ②Table 2 的 SF_Dy_Pr 是独立印刷值；
                    ③**三角定位逻辑**：
                      · 若偏置在 Nd ⇒ 两个 SF 的偏差【同号且量级相近】（因为 Nd 同时出现在两个差值里）；
                      · 若偏置在 Dy ⇒ 两个 SF 的偏差【同号且量级相近】（Dy 也在两个里）；
                      · 若偏置在 Pr ⇒ 只有 `Dy−Pr` 的偏差受影响，`Dy−Nd` 不受；
                      · **⇒ 真正能区分 Nd 与 Dy 的是【量级比】**：若 Nd 偏低 δ_N、
                        Dy 偏高 δ_D ⇒ `Dy−Nd` 偏差 = δ_D + δ_N，而 `Dy−Pr` 偏差 = δ_D（若 Pr 正常）
                        ⇒ **两者之差 = δ_N** ⇒ **可分离！**
  L  Limitation   : ①Pr 只有 23 点（0.20/0.40 M 各缺 1）⇒ 只有 3 个浓度能做完整三角定位；
                    ②假设 Pr 的标签正确（未独立验证）。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv + Table 2 的两个 SF
  B  Bounds       : 只读；输出
  E  Expectation  : 两个 SF 的偏差 + 三角定位结果
  R  Reproduce    : python scripts/pe_g164_u030_bias_localize.py
"""
import csv
import math
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs_auditor'
EFF = ['Hexane', 'Cyclohexanone', 'Solvent 70', 'Toluene', '1-Octanol']
SF = {
    'Solvent 70': {0.01: (39.0, 51.7), 0.05: (6.2, 9.0), 0.10: (4.8, 5.0),
                   0.20: (4.4, 5.0), 0.40: (2.5, 2.7)},
    'Hexane': {0.01: (30.8, 37.7), 0.05: (9.2, 10.4), 0.10: (3.6, 4.2),
               0.20: (1.4, 1.5), 0.40: (1.5, 1.6)},
    'Cyclohexanone': {0.01: (14.4, 14.2), 0.05: (11.8, 7.3), 0.10: (12.1, 4.9),
                      0.20: (3.8, 1.8), 0.40: (1.8, 1.4)},
    '1-Octanol': {0.01: (30.0, 26.3), 0.05: (11.7, 12.9), 0.10: (4.2, 3.9),
                  0.20: (2.5, 2.6), 0.40: (2.5, 2.3)},
    'Toluene': {0.01: (14.0, 13.2), 0.05: (18.4, 20.0), 0.10: (14.2, 15.8),
                0.20: (7.4, 7.7), 0.40: (2.2, 2.3)},
}
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    idx = defaultdict(lambda: defaultdict(list))
    for r in rows:
        c = float(r['ligand_M'])
        near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(c)))
        if abs(math.log10(near) - math.log10(c)) <= 0.12:
            idx[r['metal']][near].append(math.log10(float(r['D_value'])))

    print("=" * 100)
    print("★ 三角定位：+0.15 log 偏置来自 Nd、Dy 还是 Pr？")
    print("=" * 100)
    print("""
  **★ 三角定位逻辑**（设各 panel 的相对偏置为 δ_Nd、δ_Dy、δ_Pr）：
  · `偏差(Dy/Nd) = 实测Δ(Dy−Nd) − logSF_Dy/Nd = δ_Dy − δ_Nd`
  · `偏差(Dy/Pr) = 实测Δ(Dy−Pr) − logSF_Dy/Pr = δ_Dy − δ_Pr`

  **⇒ 两者相减 = δ_Pr − δ_Nd** ⇒ **可以直接分离出 Nd 与 Pr 的相对偏置**，
  而 δ_Dy 可以由任一式的绝对值得到（若假设 δ_Pr 或 δ_Nd 之一为 0）。
""")

    print("=" * 100)
    print("★ 逐浓度计算两个 SF 的偏差")
    print("=" * 100)
    rec = []
    for c in CONC:
        nd = sorted(idx['Nd'].get(c, []), reverse=True)
        dy = sorted(idx['Dy'].get(c, []), reverse=True)
        pr = sorted(idx['Pr'].get(c, []), reverse=True)
        npr = len(pr)
        if len(nd) != 5 or len(dy) != 5:
            continue
        print("\n  [TODGA] = %.2f M   （Nd 5 / Dy 5 / Pr %d）" % (c, npr))
        if npr < 5:
            print("     **Pr 只有 %d 点 ⇒ 无法做完整三点定位，只能算 Dy/Nd**" % npr)
            print("     %-15s %9s %11s %11s %11s"
                  % ("稀释剂", "Δ(Dy−Nd)", "logSF_Dy/Nd", "偏差", "—"))
            for i, d in enumerate(EFF):
                delta = dy[i] - nd[i]
                tgt = math.log10(SF[d][c][0])
                print("     %-15s %9.3f %11.3f %+11.3f"
                      % (d, delta, tgt, delta - tgt))
                rec.append((c, d, None, None, None, delta, tgt, delta - tgt))
            continue

        print("     %-15s %9s %11s %9s | %9s %11s %9s"
              % ("稀释剂", "Δ(Dy−Nd)", "logSF_DyNd", "偏差1",
                 "Δ(Dy−Pr)", "logSF_DyPr", "偏差2"))
        for i, d in enumerate(EFF):
            d_dn = dy[i] - nd[i]
            t1 = math.log10(SF[d][c][0])
            d_dp = dy[i] - pr[i]
            t2 = math.log10(SF[d][c][1])
            print("     %-15s %9.3f %11.3f %+9.3f | %9.3f %11.3f %+9.3f"
                  % (d, d_dn, t1, d_dn - t1, d_dp, t2, d_dp - t2))
            rec.append((c, d, d_dn, t1, d_dn - t1, d_dp, t2, d_dp - t2))
        # 该浓度的均值
        m1 = sum(r[4] for r in rec if r[0] == c and r[4] is not None) / 5
        m2 = sum(r[7] for r in rec if r[0] == c and r[7] is not None) / 5
        print("     ⇒ 平均偏差1(Dy/Nd) = **%+.3f** ；平均偏差2(Dy/Pr) = **%+.3f**"
              " ；差 = **%+.3f**" % (m1, m2, m2 - m1))

    # ---------- 汇总裁决 ----------
    print("\n" + "=" * 100)
    print("★ 裁决")
    print("=" * 100)
    r1 = [r[4] for r in rec if r[4] is not None]
    r2 = [r[7] for r in rec if r[7] is not None]
    if r1:
        m1 = sum(r1) / len(r1)
        s1 = (sum((x - m1) ** 2 for x in r1) / len(r1)) ** 0.5
        print("\n  **偏差1（Dy/Nd）**：n=%d，均值 **%+.3f**，SD **%.3f**"
              % (len(r1), m1, s1))
    if r2:
        m2 = sum(r2) / len(r2)
        s2 = (sum((x - m2) ** 2 for x in r2) / len(r2)) ** 0.5
        print("  **偏差2（Dy/Pr）**：n=%d，均值 **%+.3f**，SD **%.3f**"
              % (len(r2), m2, s2))
    if r1 and r2:
        diff = m2 - m1
        print("""
  **★ 关键量：偏差2 − 偏差1 = δ_Pr − δ_Nd = %+.3f log**

  **⇒ 解读**：
  · **若该差 ≈ 0** ⇒ **Nd 与 Pr 的相对偏置相同** ⇒ 偏置更可能来自 **Dy**（因为 Dy 在两个差值里都被加了）；
  · **若该差显著 ≠ 0** ⇒ Nd 与 Pr 之间有问题（如 Pr 的标签错、或某 panel 标定偏）。
""" % diff)
        if abs(diff) < 0.1:
            print("  **⇒ 本轮结果：差 = %+.3f < 0.1 ⇒ Nd 与 Pr 相对偏置一致 "
                  "⇒ 偏置主要来自 Dy panel（或三者共同的绝对偏移不影响差值）**"
                  % diff)
        else:
            print("  **⇒ 本轮结果：差 = %+.3f 显著 ≠ 0 ⇒ Nd 与 Pr 之间存在系统性差异，"
                  "需进一步查（Pr 标签或 Pr panel 标定）**" % diff)

    print("""
  **★★ 一个必须说明的限制**：
  **上述逻辑假设「实测Δ 的偏差 = δ_metal 之差」。但如果偏置来自【y 轴标定的零点】
  而非【分辨率】，则同一 panel 的所有点偏置相同 ⇒ 可以用一个常数平移修正。**
  **⇒ 下一步应检查：偏差是否随 logD 大小变化（若是，则是尺度错；若不变，则是零点错）。**
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())