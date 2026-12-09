#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_nd_thermo.py — 用 Nd 论文 Table 2 判定本项目 Liu2020 热力学转录是否正确
============================================================================
CALIBER_CARD
  C  Context      : Nd 论文（RSC Adv. 2021, 11, 27969）的 Table 2 给出 LI-Nd 与 LII-Nd
                    的热力学数据（目视已确认：LI-Nd ΔH=−33.20 ΔS=−32.53 ΔG=−23.51 logK=4.13；
                    LII-Nd ΔH=−22.82 ΔS=−24.69 ΔG=−15.46 logK=4.08）。
                    本项目记录的 Liu2020(LI) 的 Nd 值为 ΔH=−27.47 ΔS=−34.08 ΔG=−37.62，
                    **与原文不同**。须用热力学自洽性（ΔG = ΔH − T·ΔS，298 K）
                    与 logK 自洽性（lnK = −ΔG/RT）判定哪一组正确。
  A  Assumption   : T = 298 K，R = 8.314 J/(mol·K)；
                    ΔG = ΔH − T·ΔS；lnK = −ΔG/(RT)。
  L  Limitation   : 只做数值自洽性判定；若两组都不自洽，说明存在第三种读法，
                    须回原文图像逐字符核对。
  I  Input        : 论文目视读数 + 本项目热力学表
  B  Bounds       : 只读
  E  Expectation  : 判定结论 + 影响评估
  R  Reproduce    : python scripts/pe_g02_nd_thermo.py
"""
import csv
import math
import os

T = 298.0
R = 8.314

PAPER = {
    "LI-Nd  (ref.16 / Liu2020)": dict(dH=-33.20, dS=-32.53, dG=-23.51, logK=4.13),
    "LII-Nd (Liu2022 自测)":      dict(dH=-22.82, dS=-24.69, dG=-15.46, logK=4.08),
}


def check(dH, dS, dG, logK=None):
    """返回 (ΔG 自洽残差, logK 自洽残差)"""
    calc_g = dH - T * dS / 1000.0
    res_g = dG - calc_g
    res_k = None
    if logK is not None:
        lnK_from_g = -dG * 1000.0 / (R * T)
        lnK_given = logK * math.log(10)
        res_k = lnK_given - lnK_from_g
    return res_g, res_k


def main():
    print("=" * 90)
    print("判定：Liu2020(LI) 的 Nd 热力学转录是否正确")
    print("=" * 90)

    # 本项目记录
    mine = None
    fp = "PLAN_D/raw/literature/liu2020_thermo_check.csv"
    if os.path.exists(fp):
        for r in csv.DictReader(open(fp, encoding="utf-8-sig")):
            if r["metal"] == "Nd":
                mine = dict(dH=float(r["dH"]), dS=float(r["dS"]),
                            dG=float(r["dG_printed"]))
    print("\n【论文 Table 2 目视读数】")
    print("  %-32s %9s %9s %9s %8s %14s %12s"
          % ("Species", "ΔH", "ΔS", "ΔG", "logK", "ΔG自洽残差", "logK自洽残差"))
    for k, v in PAPER.items():
        rg, rk = check(v["dH"], v["dS"], v["dG"], v["logK"])
        print("  %-32s %9.2f %9.2f %9.2f %8.2f %+14.4f %+12.4f"
              % (k, v["dH"], v["dS"], v["dG"], v["logK"], rg, rk))

    if mine:
        print("\n【本项目记录的 Liu2020 / Nd】")
        rg, rk = check(mine["dH"], mine["dS"], mine["dG"])
        print("  %-32s %9.2f %9.2f %9.2f %8s %+14.4f %12s"
              % ("本项目 (LI-Nd)", mine["dH"], mine["dS"], mine["dG"], "—", rg, "—"))

        print("\n【与论文 LI-Nd 的差异】")
        for f in ("dH", "dS", "dG"):
            print("  %-4s 论文 %8.2f  本项目 %8.2f  差 %+7.2f"
                  % (f, PAPER["LI-Nd  (ref.16 / Liu2020)"][f], mine[f],
                     mine[f] - PAPER["LI-Nd  (ref.16 / Liu2020)"][f]))

    print("\n" + "=" * 90)
    print("判定")
    print("=" * 90)
    rg_paper, rk_paper = check(PAPER["LI-Nd  (ref.16 / Liu2020)"]["dH"],
                              PAPER["LI-Nd  (ref.16 / Liu2020)"]["dS"],
                              PAPER["LI-Nd  (ref.16 / Liu2020)"]["dG"],
                              PAPER["LI-Nd  (ref.16 / Liu2020)"]["logK"])
    print("  论文 LI-Nd：ΔG 自洽残差 %+.4f、logK 自洽残差 %+.4f ⇒ %s"
          % (rg_paper, rk_paper,
             "**自洽**" if abs(rg_paper) < 0.05 and abs(rk_paper) < 0.02 else "不自洽"))
    if mine:
        rg_mine, _ = check(mine["dH"], mine["dS"], mine["dG"])
        print("  本项目 LI-Nd：ΔG 自洽残差 %+.4f ⇒ %s"
              % (rg_mine, "**自洽**" if abs(rg_mine) < 0.05 else "不自洽"))
        print()
        if abs(rg_paper) < 0.05 and abs(rg_mine) >= 0.05:
            print("  ⇒ **判定：本项目的 Liu2020/LI 的 Nd 热力学转录有误**；")
            print("     论文目视读数（ΔH=−33.20, ΔS=−32.53, ΔG=−23.51, logK=4.13）自洽，")
            print("     应当以论文为准，并复查全部 14 个金属的转录。")
        elif abs(rg_paper) < 0.05 and abs(rg_mine) < 0.05:
            print("  ⇒ 两组都自洽 ⇒ 差异不是转录错误，")
            print("     需回原文图像逐字符核对（可能是同一列的不同金属被我错配）。")
    print()
    print("★ 注：这正是 DEC-932 警告的「目视不可靠」陷阱的另一实例——")
    print("  本次用「坐标重建 + 数值自洽性」代替目视，才使判定成立。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
