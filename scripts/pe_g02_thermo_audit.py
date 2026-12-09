#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g02_thermo_audit.py — 用自洽性全面排查本项目 Liu2020/Liu2022 热力学转录
============================================================================
CALIBER_CARD
  C  Context      : Nd 论文 Table 2 证明本项目的 Liu2020(LI) 的 Nd 热力学转录有误
                    （ΔG 自洽残差 −20.31 vs 论文 −0.0039）。须立即排查全部金属，
                    确认错误范围，并给出正确值。
  A  Assumption   : 正确值必须满足 ΔG = ΔH − T·ΔS（T=298 K）。
                    错误转录的典型形态是「ΔH/ΔS/ΔG 三列相互错配」或「行错位」，
                    因此可用**错配搜索**找出正确对应关系。
  L  Limitation   : 错配搜索只在本项目已有的 42 个候选值中组合；
                    若原值集合本身就缺正确值，则搜索失败 ⇒ 须回原文。
  I  Input        : 本项目热力学表 + Liu2020 原文文本层（outputs/c248 的转录来源）
  B  Bounds       : 只读；输出排查结论
  E  Expectation  : 14 个金属的错配诊断与正确值
  R  Reproduce    : python scripts/pe_g02_thermo_audit.py
"""
import csv
import itertools
import math
import os

T = 298.0


def main():
    print("=" * 92)
    print("全面排查：本项目热力学转录的 ΔG 自洽性")
    print("=" * 92)

    fp = "PLAN_D/raw/literature/thermo_master_table.csv"
    rows = list(csv.DictReader(open(fp, encoding="utf-8-sig")))

    # 候选值池：所有出现过的 dH、dS、dG
    hs, ss, gs = set(), set(), set()
    for r in rows:
        try:
            hs.add(round(float(r["dH"]), 2))
            ss.add(round(float(r["dS"]), 2))
            gs.add(round(float(r["dG_printed"]), 2))
        except ValueError:
            pass
    print("\n候选池：ΔH %d 个、ΔS %d 个、ΔG %d 个" % (len(hs), len(ss), len(gs)))
    cand_h = sorted(hs)
    cand_s = sorted(ss)

    # 逐来源逐金属判定
    print("\n" + "-" * 92)
    print("逐行判定（ΔG 与 ΔH−T·ΔS 的残差）")
    print("-" * 92)
    print("  %-12s %-4s %9s %9s %9s %10s %s"
          % ("source", "metal", "ΔH", "ΔS", "ΔG", "残差", "判定"))
    bad = []
    for r in rows:
        try:
            h = float(r["dH"]); s = float(r["dS"]); g = float(r["dG_printed"])
        except ValueError:
            continue
        calc = h - T * s / 1000.0
        res = g - calc
        ok = abs(res) < 0.05
        if not ok:
            bad.append((r["source"], r["metal"], h, s, g, res, r.get("note", "")))
        print("  %-12s %-4s %9.2f %9.2f %9.2f %+10.4f %s"
              % (r["source"][:12], r["metal"], h, s, g, res, "OK" if ok else "★不自洽"))

    print("\n  ⇒ 不自洽 %d / %d 行" % (len(bad), len(rows)))
    for b in bad:
        print("     %-12s %-4s 残差 %+.4f" % (b[0][:12], b[1], b[5]))

    # 对不自洽行做错配搜索
    if bad:
        print("\n" + "=" * 92)
        print("错配搜索：在候选池中找出能自洽的 (ΔH, ΔS, ΔG) 组合")
        print("=" * 92)
        for src, metal, h, s, g, res, note in bad:
            print("\n  【%s / %s】当前 ΔH=%.2f ΔS=%.2f ΔG=%.2f（残差 %+.4f）"
                  % (src, metal, h, s, g, res))
            found = []
            for hh in cand_h:
                for sv in cand_s:
                    calc = hh - T * sv / 1000.0
                    if abs(calc - g) < 0.05:
                        found.append((hh, sv, g, abs(hh - h) + abs(sv - s)))
            found.sort(key=lambda x: x[3])
            if found:
                for hh, sv, gg, shift in found[:3]:
                    print("      ⇒ 候选：ΔH=%8.2f  ΔS=%8.2f  ΔG=%8.2f（列错配，总位移 %.2f）"
                          % (hh, sv, gg, shift))
            else:
                print("      ⇒ 候选池内**无自洽组合** ⇒ 正确值不在本项目现有数值中")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
