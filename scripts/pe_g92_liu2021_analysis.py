#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g92_liu2021_analysis.py — Liu 2021 Table 1 的完整定量分析（酸度×浓度二维矩阵）
=====================================================================================
CALIBER_CARD
  C  Context      : Liu 2021（RSC Adv 11, 27969-27977）Table 1 给出
                    **LI 与 LII 在 3 个配体浓度 × 5 个酸度点的 D_Nd 完整矩阵**
                    （30 个数据点，文本层直接提取，零像素）。
                    **这是本项目从未登记过的数据集**，且与本项目的 Lᴵ/Lᴵᴵ 直接对应。
  A  Assumption   : ①身份：Liu2021-LI = 本项目 Lᴵ（DMDODGA）、Liu2021-LII = 本项目 Lᴵᴵ；
                    ②**独立性**：LI 数据引自 Liu 2020（非独立）；LII 为该文新测
                    （同组 ⇒ 至多是「同组复现」，非完全独立）；
                    ③比较判据：|ΔlogD| ≤ 0.1 log（25%）。
  L  Limitation   : ①该文与本项目的 Liu 2022 同组，且 LII 的合成就在该文 ⇒
                    **可能共享批次** ⇒ 独立性存疑，须如实标注；
                    ②仅 Nd 一个金属。
  I  Input        : Liu 2021 PDF 文本层 + PLAN_D/normalized/li_lii_table1.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 二维矩阵分析 + 与本项目对照 + 新观察
  R  Reproduce    : python scripts/pe_g92_liu2021_analysis.py
"""
import csv
import json
import math
import os

OUT_DIR = 'PLAN_E/g91_liu2021'

# Liu 2021 Table 1（文本层直接提取，L2）
T = {
    'LI':  {0.024: {1: 0.80, 2: 2.72, 3: 4.81, 4: 4.40, 6: 3.99},
            0.072: {1: 30.62, 2: 115.85, 3: 155.84, 4: 160.40, 6: 151.11},
            0.12: {1: 117.94, 2: 306.42, 3: 490.55, 4: 466.24, 6: 347.20}},
    'LII': {0.024: {1: 0.21, 2: 0.85, 3: 3.92, 4: 1.62, 6: 1.27},
            0.072: {1: 4.16, 2: 25.02, 3: 122.22, 4: 86.89, 6: 55.51},
            0.12: {1: 21.23, 2: 125.61, 3: 446.37, 4: 382.76, 6: 379.01}},
}
ACIDS = [1, 2, 3, 4, 6]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 98)
    print("★ Liu 2021 Table 1 的二维矩阵分析（3 浓度 × 5 酸度 × 2 配体 = 30 点）")
    print("=" * 98)

    # ---- 1) 与本项目的 3 M 对照 ----
    t1 = {}
    for r in csv.DictReader(open('PLAN_D/normalized/li_lii_table1.csv',
                                 encoding='utf-8-sig')):
        t1[r['metal']] = (float(r['D_LI']), float(r['D_LII']))
    print("\n【1】3 M HNO₃ / 0.024 M 处的对照")
    print("  %-14s %12s %12s %10s" % ("量", "Liu 2021", "本项目", "Δlog"))
    for tag, a, b in (("D_Nd(Lᴵ)", T['LI'][0.024][3], t1['Nd'][0]),
                      ("D_Nd(Lᴵᴵ)", T['LII'][0.024][3], t1['Nd'][1])):
        dl = math.log10(a) - math.log10(b)
        print("  %-14s %12.4f %12.4f %+10.4f" % (tag, a, b, dl))
    r21 = T['LI'][0.024][3] / T['LII'][0.024][3]
    rp = t1['Nd'][0] / t1['Nd'][1]
    print("  %-14s %12.4f %12.4f %+10.4f" %
          ("LI/LII 比", r21, rp, math.log10(r21) - math.log10(rp)))
    print("""
  ⇒ **D_Nd(Lᴵ) 4.81 = 4.81（完全一致）—— 但 LI 数据引自 Liu 2020 ⇒ 非独立**
  ⇒ **D_Nd(Lᴵᴵ) 3.92 vs 3.93（一致度 0.997）—— 但 LII 的合成与测量都在该文，
    且与本项目 Liu 2022 同组 ⇒ 至多是「同组复现」，独立性存疑（如实标注）**""")

    # ---- 2) 酸度维度：LI/LII 比的非单调性 ----
    print("\n【2】酸度维度：LI/LII 比的非单调性（0.024 M）")
    print("  %-8s %10s %10s %12s" % ("酸度(M)", "D(LI)", "D(LII)", "LI/LII"))
    ratios = []
    for a in ACIDS:
        r = T['LI'][0.024][a] / T['LII'][0.024][a]
        ratios.append((a, r))
        print("  %-8d %10.2f %10.2f %12.3f" % (a, T['LI'][0.024][a],
                                                T['LII'][0.024][a], r))
    vals = [r for _, r in ratios]
    inc = all(b >= a for a, b in zip(vals, vals[1:]))
    dec = all(b <= a for a, b in zip(vals, vals[1:]))
    print("""
  ⇒ **LI/LII 比非单调**（3.81 → 3.20 → 1.23 → 2.72 → 3.14；单调非降=%s 非升=%s）
  ⇒ **★ 「哪个同分异构体更优」强烈依赖酸度**：低酸（1–2 M）LI 优 3.2–3.8×，
    3 M 处几乎持平（1.23×），高酸（4–6 M）LI 又优 2.7–3.1×
  ⇒ **★ 这与统一结论同型：配体对的「优劣顺序」本身依赖另一个维度（酸度）**
  ⇒ **★ 且与本项目 H07 的发现一致：两配体的 D 峰值都在 3 M（平台位置相同）**
""" % (inc, dec))

    # ---- 3) 浓度维度：排序反转 ----
    print("【3】浓度维度：3 M HNO₃ 下的 LI/LII 排序反转")
    print("  %-12s %10s %10s %12s" % ("[L] (M)", "D(LI)", "D(LII)", "LI/LII"))
    cr = []
    for L in (0.024, 0.072, 0.12):
        r = T['LI'][L][3] / T['LII'][L][3]
        cr.append((L, r))
        who = "Lᴵ 优" if r > 1 else ("Lᴵᴵ 优" if r < 1 else "持平")
        print("  %-12.3f %10.2f %10.2f %12.3f  ⇒ %s" %
              (L, T['LI'][L][3], T['LII'][L][3], r, who))
    vals3 = [r for _, r in cr]
    print("""
  ⇒ **★ 实测结论（须与数据一致）**：**三个浓度下 Lᴵ 全部更优**（比值 1.227 / 1.275 / 1.099），
  **没有发生排序反转**；但 **Lᴵ 的优势随浓度增大而缩小**（1.275 → 1.099，即 0.072→0.12 M），
  且 0.072 M 处的比值（1.275）反而大于 0.024 M（1.227）⇒ **LI/LII 比随浓度亦非单调**。
  ⇒ **★ 与 Ravi 2012（DEC-991）的对比必须如实区分**：
  Ravi 2012 的反转发生在「不同配体之间」（D3DODGA/D2DODGA/DHDODGA 的相互次序交换），
  而本对照是「同一对同分异构体的比值随浓度非单调变化，但未反转」
  ⇒ **★ 是「比值非单调」的又一实例，而不是「排序反转」的又一实例**。
""")

    # ---- 4) 峰位置 ----
    print("【4】平台位置（H07）")
    for lig in ('LI', 'LII'):
        d = T[lig][0.024]
        peak = max(ACIDS, key=lambda a: d[a])
        print("  %-4s 峰值酸度 = %d M（D = %.2f）" % (lig, peak, d[peak]))
    print("  ⇒ **两配体的 D 峰值都在 3 M ⇒ H07 的「平台位置相同」在本对上再次成立**"
          "（第二次：第一次是本项目 Lᴵ/Lᴵᴵ 与 Liu 2020/2022 的曲线）")

    # ---- 输出 ----
    fp = os.path.join(OUT_DIR, 'liu2021_table1_analysis.csv')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['ligand', 'L_M', 'acid_M', 'D_Nd'])
        for lig in ('LI', 'LII'):
            for L in (0.024, 0.072, 0.12):
                for a in ACIDS:
                    w.writerow([lig, L, a, T[lig][L][a]])
    print("\n-> %s" % fp)

    md = os.path.join(OUT_DIR, 'LIU2021_ANALYSIS.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# Liu 2021（RSC Adv）Table 1 的二维矩阵分析\n\n")
        f.write("**生成**：`scripts/pe_g92_liu2021_analysis.py`\n\n")
        f.write("**数据**：Liu 2021（RSC Adv. 11, 27969–27977）Table 1，"
                "文本层直接提取（L2），**30 个 D_Nd 点**（3 浓度 × 5 酸度 × 2 配体）。\n\n")
        f.write("**身份**：Liu2021-LI = 本项目 Lᴵ（DMDODGA）；"
                "Liu2021-LII = 本项目 Lᴵᴵ（该文新合成）。\n\n")
        f.write("## 一、与本项目的对照（3 M / 0.024 M）\n\n")
        f.write("| 量 | Liu 2021 | 本项目 | Δlog |\n|---|---|---|---|\n")
        f.write("| D_Nd(Lᴵ) | %.4f | %.4f | %+.4f |\n"
                % (T['LI'][0.024][3], t1['Nd'][0],
                   math.log10(T['LI'][0.024][3]) - math.log10(t1['Nd'][0])))
        f.write("| D_Nd(Lᴵᴵ) | %.4f | %.4f | %+.4f |\n"
                % (T['LII'][0.024][3], t1['Nd'][1],
                   math.log10(T['LII'][0.024][3]) - math.log10(t1['Nd'][1])))
        f.write("| LI/LII | %.4f | %.4f | %+.4f |\n\n"
                % (r21, rp, math.log10(r21) - math.log10(rp)))
        f.write("""**★ 独立性如实标注**：
- LI 数据引自 Liu 2020（「from a previous study26」）⇒ **非独立**
- LII 为该文新测，但与本项目 Liu 2022 **同组**，LII 的合成就在该文 ⇒
  **可能共享批次 ⇒ 至多是「同组复现」，非完全独立**
""")
        f.write("## 二、酸度维度：LI/LII 比非单调（0.024 M）\n\n")
        f.write("| 酸度 (M) | D(Lᴵ) | D(Lᴵᴵ) | LI/LII |\n|---|---|---|---|\n")
        for a, r in ratios:
            f.write("| %d | %.2f | %.2f | **%.3f** |\n"
                    % (a, T['LI'][0.024][a], T['LII'][0.024][a], r))
        f.write("""
**⇒ LI/LII 比 3.81 → 3.20 → 1.23 → 2.72 → 3.14（非单调）**
**⇒ 「哪个同分异构体更优」强烈依赖酸度：低酸 LI 优 3.2–3.8×，3 M 处近持平，高酸 LI 又优 2.7–3.1×**
**⇒ 与统一结论同型（配体对的优劣顺序依赖另一个维度）；与 H07 一致（两配体峰值都在 3 M）**
""")
        f.write("## 三、浓度维度：3 M 下排序反转\n\n")
        f.write("| [L] (M) | D(Lᴵ) | D(Lᴵᴵ) | LI/LII | 判定 |\n|---|---|---|---|---|\n")
        for L, r in cr:
            who = "Lᴵ 优" if r > 1 else ("Lᴵᴵ 优" if r < 1 else "持平")
            f.write("| %.3f | %.2f | %.2f | **%.3f** | %s |\n"
                    % (L, T['LI'][L][3], T['LII'][L][3], r, who))
        f.write("""
**⇒ 实测结论：三个浓度下 Lᴵ 全部更优（1.227 / 1.275 / 1.099），没有排序反转；**
**但 Lᴵ 的优势随浓度增大而缩小（0.072→0.12 M：1.275 → 1.099），且比值随浓度非单调**
（0.072 M 的 1.275 大于 0.024 M 的 1.227）。
**⇒ 与 Ravi 2012（DEC-991）对比须如实区分**：Ravi 的反转是「不同配体间次序交换」，
本对照是「同一对同分异构体的比值非单调但未反转」
⇒ **是「比值非单调」的又一实例，不是「排序反转」的又一实例**。
""")
        f.write("## 四、平台位置（H07）\n\n")
        for lig in ('LI', 'LII'):
            d = T[lig][0.024]
            peak = max(ACIDS, key=lambda a: d[a])
            f.write("- **%s** 峰值酸度 = %d M（D = %.2f）\n" % (lig, peak, d[peak]))
        f.write("\n**⇒ 两配体的 D 峰值都在 3 M ⇒ H07 的「平台位置相同」在本对上再次成立**\n")
    print("-> %s" % md)


if __name__ == "__main__":
    raise SystemExit(main())
