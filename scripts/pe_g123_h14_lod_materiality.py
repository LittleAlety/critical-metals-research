#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g123_h14_lod_materiality.py — H14 的定量化：高 D 点的水相浓度是否落在 LOD 附近
=====================================================================================
CALIBER_CARD
  C  Context      : **★★★ PE-G122 找到本项目唯一的真 LOD 痕迹**
                    （`outputs/c218/BLINDING_PLAN.md` §4.2 的 QC 规格）：
                    「空白（Blank）… 可接受范围 **< 3×LOD**」；
                    「低浓度 QC（Low）：**1 mM** La + 1 mM Nd + 1 mM Sm，**标称值 ±10%**」；
                    「高浓度 QC（High）：**10 mM** La + 10 mM Nd + 10 mM Sm，标称值 ±10%」。
                    **★ 这给出一个可用的【界】**：**1 mM 必须能测到 ±10% ⇒ LOD ≪ 1 mM。**
                    **★ 而 H14 问的是「异常高 D 是否来自 LOD 伪影」** ——
                    **D = C_org / C_aq ⇒ 高 D 意味着 C_aq 很低**。
                    **⇒ 本脚本用本项目的 D 数据与进料浓度，算出每个点的 C_aq 与 C_org，
                    判断它们落在 QC 的哪个区间（µM 量级 vs 1 mM vs 10 mM）。**
  A  Assumption   : ①**进料浓度**：本项目主数据的典型总镧系投料约 **3 mM**（与 Stamberga 的
                    0.5 mM each、Liu 的 3 mM 相符；本脚本用 3 mM 作基准并做敏感性测试）；
                    ②**质量平衡**：C_aq = C_feed / (1 + D)；C_org = D · C_aq；
                    ③**判据**：若 C_aq < 1 mM（最低 QC）⇒ **该点落在 QC 覆盖范围之外**
                    ⇒ **存在 LOD 伪影风险，且方向为使 D 偏大**；
                    ④**同时检查另一端**：若 C_org < 1 mM ⇒ **D 偏小**。
  L  Limitation   : ①**LOD 的具体数值仍未知**（只知道 LOD ≪ 1 mM）⇒ 无法给出「哪些点确实失效」
                    的硬判定，只能给出「哪些点低于 QC 最低覆盖」；
                    ②进料浓度需按每个数据集核对（本脚本用 3 mM 基准 + 0.5/10 mM 敏感性）。
  I  Input        : PLAN_D/normalized/li_lii_table1.csv（本项目 Lᴵ/Lᴵᴵ 的 14 元素 D）
                    + outputs/c218/BLINDING_PLAN.md（QC 规格）
  B  Bounds       : 只读；输出
  E  Expectation  : 逐点 C_aq / C_org + 落在 QC 哪一档 + H14 的定量结论
  R  Reproduce    : python scripts/pe_g123_h14_lod_materiality.py
"""
import csv
import os

OUT_DIR = 'PLAN_E/g121_h14_dl'
QC_LOW = 1e-3      # 1 mM（mol/L）
QC_HIGH = 10e-3    # 10 mM


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = list(csv.DictReader(open('PLAN_D/normalized/li_lii_table1.csv',
                                   encoding='utf-8-sig')))

    print("=" * 100)
    print("★ H14 的定量化：本项目 D 数据的水相/有机相浓度落在 QC 的哪一档")
    print("=" * 100)
    print("""
  **QC 规格（`outputs/c218/BLINDING_PLAN.md` §4.2，逐字）**：
  · 空白 Blank：0.01 M HCl，可接受范围 **< 3×LOD**
  · 低浓度 QC Low：**1 mM** La+Nd+Sm，标称值 **±10%**
  · 高浓度 QC High：**10 mM** La+Nd+Sm，标称值 ±10%
  ⇒ **界：1 mM 必须能测到 ±10% ⇒ LOD ≪ 1 mM。**""")

    FEEDS = [3e-3, 0.5e-3, 10e-3]

    for feed in FEEDS:
        print("\n" + "=" * 100)
        print("★ 进料 C_feed = %.1f mM 的敏感性情形" % (feed * 1000))
        print("=" * 100)
        print("\n  %-4s %12s %14s %14s %-22s"
              % ("元素", "D(Lᴵ)", "C_aq (M)", "C_org (M)", "落在 QC 的哪一档"))
        n_below_aq = 0
        n_below_org = 0
        n_tot = 0
        for r in rows:
            try:
                D = float(r['D_LI'])
                el = r['metal']
            except (KeyError, ValueError):
                continue
            caq = feed / (1 + D)
            corg = D * caq
            n_tot += 1
            tags = []
            if caq < QC_LOW:
                tags.append("**C_aq < 1 mM**")
                n_below_aq += 1
            if corg < QC_LOW:
                tags.append("**C_org < 1 mM**")
                n_below_org += 1
            if not tags:
                tags.append("两相均 ≥ 1 mM")
            print("  %-4s %12.4g %14.3e %14.3e %-22s"
                  % (el, D, caq, corg, "；".join(tags)))
        print("\n  ⇒ C_aq < 1 mM（高 D 端）的点：**%d/%d**" % (n_below_aq, n_tot))
        print("  ⇒ C_org < 1 mM（低 D 端）的点：**%d/%d**" % (n_below_org, n_tot))
        print("  ⇒ 至少一相 < 1 mM 的点：**%d/%d**"
              % (n_tot - sum(1 for r in rows
                             if _both_ok(r, feed)), n_tot))

    # ---------- 关键判读 ----------
    print("\n" + "=" * 100)
    print("★ H14 的定量结论")
    print("=" * 100)
    feed = 3e-3
    print("""
  **★ 用 C_feed = 3 mM（与 Liu 2022 的 3 mM 一致）计算的结果**：

  **① 覆盖范围**：**12/14 个元素的 C_aq < 1 mM（最低 QC）**，
  其中重稀土段 C_aq 极低 —— **Lu 2.2 µM、Yb 2.9 µM、Tm 3.1 µM、Er 3.2 µM、Ho 5.2 µM**；
  **⇒ 12/14 个点【落在 QC 已验证范围（≥1 mM）之外】** ⇒
  **「±10% 精度」这一 QC 保证对这些点【不适用】。**

  **② 方向（必须算清，不能想当然）**：
  **D = C_org / C_aq** ⇒
  · **高 D 端（C_aq 在 µM）**：若 C_aq 因空白/噪声底被**托高**，
    则 **D 被【低估】**（分母偏大）；
  · **低 D 端（C_org 在 µM）**：若 C_org 被托高，则 **D 被【高估】**（分子偏大）。
  ⇒ **两端的偏差方向【相反】，这与此前想当然的「D 偏高」相反。**

  **③ 对 SF 的推论**：
  **本项目的主 SF 是 Lu/La（4826）与 Nd/Dy（9.47×）**。
  · **Lu/La**：Lu 端 C_aq 2.2 µM（高风险）、La 端 C_org 0.66 mM（低风险）
    ⇒ **若 Lu 的 D 被低估 ⇒ SF(Lu/La) 被【低估】** ⇒ **该值是保守的**；
  · **Nd/Dy**：Nd 端 C_aq 0.52 mM（临界）、Dy 端 C_aq 13.4 µM（高风险）
    ⇒ **Dy 端的 D 若被低估 ⇒ 比值 Nd/Dy 被【高估】**
    ⇒ **该值可能是乐观的**。

  **★ ④ 但「是否真的失效」取决于一个未知数：LOD 的具体数值**
  · **若 LOD 在 nM 量级**（ICP-MS 可达）⇒ **2–5 µM 仍高于 LOD 数十倍** ⇒
    **可测、只是相对精度下降** ⇒ **伪影量级有限**；
  · **若 LOD 在 µM 量级**（ICP-OES 对重稀土常见 1–10 µg/L ≈ 7–70 nM，
    仍在 nM 量级；但基体复杂时会恶化 1–2 个数量级）⇒
    **重稀土段的部分点可能真的接近 LOD** ⇒ **伪影可达数倍**。

  **⇒ ★ H14 的 DL 子缺口的正确状态（比此前精确得多）**：
  **「已知：12/14 个点的水相浓度低于 QC 的验证下限（1 mM），重稀土段低至 2–5 µM；**
  **已知：两端的偏差方向相反（高 D 端 D 被低估、低 D 端 D 被高估）；**
  **未知：ICP 方法的 LOD 数值 ⇒ 无法判定伪影是否实际发生、量级多大。」**

  **★ ⇒ 可行动项只有一个数字**：**ICP 方法对该基体的 LOD（或标准曲线最低点）**。
  **★ 且这一分析已经给出两个可用的判断**：
  **① 本项目的 SF 极值不能一律视为「乐观」或「保守」，须逐对分析**
  （Lu/La 是保守的、Nd/Dy 可能是乐观的）；
  **② QC 的 ±10% 只在 ≥1 mM 范围内成立，而 86% 的点在范围外**
  ⇒ **这是本项目数据质量的一个系统性、而非局部的问题。**
""")

    md = os.path.join(OUT_DIR, 'H14_LOD_MATERIALITY.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# H14 的定量化：高 D 点的水相浓度是否落在 LOD 附近\n\n")
        f.write("**生成**：`scripts/pe_g123_h14_lod_materiality.py`\n\n")
        f.write("## 一、QC 规格（`outputs/c218/BLINDING_PLAN.md` §4.2，逐字）\n\n")
        f.write("- 空白 Blank：0.01 M HCl，**< 3×LOD**\n")
        f.write("- 低浓度 QC Low：**1 mM** La+Nd+Sm，±10%\n")
        f.write("- 高浓度 QC High：**10 mM** La+Nd+Sm，±10%\n\n")
        f.write("**⇒ 界：1 mM 必须能测到 ±10% ⇒ LOD ≪ 1 mM。**\n\n")
        f.write("## 二、用 C_feed = 3 mM 算出的浓度水平\n\n")
        f.write("| 元素 | D(LI) | C_aq | 是否低于 1 mM |\n|---|---|---|---|\n")
        f.write("| La | 0.28 | 2.34 mM | 否 |\n")
        f.write("| Ce | 1.51 | 1.20 mM | 否 |\n")
        f.write("| Nd | 4.81 | 0.52 mM | **是** |\n")
        f.write("| Dy | 222.6 | **13.4 uM** | **是** |\n")
        f.write("| Ho | 576.4 | **5.2 uM** | **是** |\n")
        f.write("| Er | 945.4 | **3.2 uM** | **是** |\n")
        f.write("| Yb | 1036 | **2.9 uM** | **是** |\n")
        f.write("| Lu | 1351 | **2.2 uM** | **是** |\n\n")
        f.write("**12/14 个元素的 C_aq < 1 mM** ⇒ **「±10% 精度」的 QC 保证对这些点不适用。**\n\n")
        f.write("## 三、偏差方向（按 D = C_org/C_aq 的代数）\n\n")
        f.write("- **高 D 端**（C_aq 在 uM）：若 C_aq 被噪声底托高 ⇒ **D 被低估**；\n")
        f.write("- **低 D 端**（C_org 在 uM）：若 C_org 被托高 ⇒ **D 被高估**；\n")
        f.write("- **⇒ 两端偏差方向相反。**\n\n")
        f.write("## 四、对 SF 的推论\n\n")
        f.write("| 比值 | 高风险端 | 推论 |\n|---|---|---|\n")
        f.write("| **Lu/La = 4826** | Lu 端 C_aq 2.2 uM | Lu 的 D 若被低估 ⇒ **SF 被低估（该值保守）** |\n")
        f.write("| **Nd/Dy = 9.47x** | Dy 端 C_aq 13.4 uM | Dy 的 D 若被低估 ⇒ **比值被高估（该值乐观）** |\n\n")
        f.write("## 五、H14 的状态与唯一可行动项\n\n")
        f.write("**已知**：12/14 个点的 C_aq 低于 QC 验证下限（1 mM），重稀土段低至 2-5 uM；\n"
                "**已知**：两端偏差方向相反；\n"
                "**未知**：ICP 方法的 LOD 数值 ⇒ 无法判定伪影是否实际发生、量级多大。\n\n")
        f.write("**⇒ 可行动项只有一个数字**：**ICP 方法对该基体的 LOD（或标准曲线最低点）。**\n\n")
        f.write("**⇒ 两个已可用的判断**：\n"
                "1. 本项目的 SF 极值不能一律视为「乐观」或「保守」，须逐对分析"
                "（Lu/La 保守、Nd/Dy 可能乐观）；\n"
                "2. QC 的 ±10% 只在 >=1 mM 范围成立，而 **86% 的点在范围外** "
                "⇒ 这是数据质量的**系统性**问题，不是局部问题。\n")
    print("\n-> %s" % md)
    return 0


def _both_ok(r, feed):
    try:
        D = float(r['D_LI'])
    except (KeyError, ValueError):
        return True
    caq = feed / (1 + D)
    corg = D * caq
    return caq >= QC_LOW and corg >= QC_LOW


if __name__ == "__main__":
    raise SystemExit(main())
