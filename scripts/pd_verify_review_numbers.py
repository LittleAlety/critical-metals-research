#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_verify_review_numbers.py — 核实整理报告中引用的每个关键数字
=====================================================================
CALIBER_CARD
  C  Context      : H01–H17 整理报告引用了大量数字。必须逐个复算，
                    确保整理本身没有引入错误（否则等于在错误结论上再叠一层）。
  A  Assumption   : 数字一律从项目的规范化 CSV 现算，不从报告正文抄。
  L  Limitation   : 只核实数值，不核实叙述。
  I  Input        : printed_equations.csv / li_lii_table1.csv / 各分析产物
  B  Bounds       : 只读；打印核对结果
  E  Expectation  : 每项「声称值 vs 现算值」对照
  R  Reproduce    : python scripts/pd_verify_review_numbers.py
"""
import csv
import math
import os

OUT = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"
T1 = "PLAN_D/normalized/li_lii_table1.csv"
EQ = "PLAN_D/normalized/printed_equations.csv"
PAIR = "PLAN_D/analysis/D03_coordination/adjacent_pair_separability.csv"
MASTER = "PLAN_D/raw/literature/thermo_master_table.csv"

ORDER = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"]
rows_ok = 0
rows_bad = 0


def check(label, claimed, computed, tol=0.02, unit=""):
    global rows_ok, rows_bad
    ok = abs(claimed - computed) <= tol
    print("  %-52s 声称 %-12s 现算 %-12s %s %s"
          % (label, ("%.4f" % claimed), ("%.4f" % computed),
             "OK" if ok else "★不符", unit))
    if ok:
        rows_ok += 1
    else:
        rows_bad += 1


def main():
    t1 = {}
    with open(T1, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            t1[r["metal"]] = dict(D_LI=float(r["D_LI"]), D_LII=float(r["D_LII"]))
    eq = {}
    with open(EQ, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            eq.setdefault(r["source"], {})[r["metal"]] = (
                float(r["slope_n"]), float(r["intercept_b"]))

    print("=" * 88)
    print("核实 H01–H17 整理报告引用的关键数字")
    print("=" * 88)

    print("\n【A】选择性（LI/LII，Lu/La 端点）")
    sf_li = t1["Lu"]["D_LI"] / t1["La"]["D_LI"]
    sf_lii = t1["Lu"]["D_LII"] / t1["La"]["D_LII"]
    check("LI 的 Lu/La", 4825.57, sf_li, 0.5)
    check("LII 的 Lu/La", 509.37, sf_lii, 0.5)
    check("LI/LII 选择性比（声称 9.47）", 9.47, sf_li / sf_lii, 0.01)
    check("选择性比 log 单位（声称 0.9765）", 0.9765,
          math.log10(sf_li / sf_lii), 0.001)

    print("\n【B】交叉点（声称 Ce/Pr 之间）")
    check("Ce 的 LI/LII（声称 0.651）", 0.651, t1["Ce"]["D_LI"] / t1["Ce"]["D_LII"], 0.002)
    check("Pr 的 LI/LII（声称 1.458）", 1.458, t1["Pr"]["D_LI"] / t1["Pr"]["D_LII"], 0.002)
    check("Lu 的 LI/LII（声称 6.98）", 6.98, t1["Lu"]["D_LI"] / t1["Lu"]["D_LII"], 0.01)

    print("\n【C】配位数（声称 La/Ce/Pr=2，其余=3）")
    bad = 0
    for src in ("Liu2020", "Liu2022"):
        for m in ORDER:
            n = eq[src][m][0]
            claim = 2 if m in ("La", "Ce", "Pr") else 3
            if abs(n - claim) > 0.20:
                bad += 1
                print("    ★ %s %s: n=%.4f 期望 %d" % (src, m, n, claim))
    check("偏离最近整数 >0.20 的个数（声称 0）", 0, bad, 0)

    print("\n【D】物种解释力（声称 31%）")
    span_li = eq["Liu2020"]["Lu"][0] - eq["Liu2020"]["La"][0]
    span_lii = eq["Liu2022"]["Lu"][0] - eq["Liu2022"]["La"][0]
    dspan = span_lii - span_li
    sel_log = math.log10(sf_li / sf_lii)
    check("端点 n 差之差（声称 0.2993）", 0.2993, dspan, 0.001)
    check("解释力（声称 31%）", 0.31, abs(dspan) / sel_log, 0.005)

    print("\n【E】配体浓度影响（声称 11.5× / 21.3×）")
    for src, claim in (("Liu2020", 11.5), ("Liu2022", 21.3)):
        ns = [eq[src][m][0] for m in ORDER]
        check("%s 的 n 极差 → 选择性影响倍数" % src, claim,
              10 ** (max(ns) - min(ns)), 0.1)

    print("\n【F】物理重合对（声称 Sm/Eu 皆重合、Ho/Tm 仅 LI）")
    logL = math.log10(0.024)
    for a, b in (("Sm", "Eu"), ("Ho", "Tm")):
        for src in ("Liu2020", "Liu2022"):
            d = ((eq[src][a][0] * logL + eq[src][a][1])
                 - (eq[src][b][0] * logL + eq[src][b][1]))
            claimed_recombine = (src == "Liu2020") or (a == "Sm")
            v = "重合" if abs(d) < 0.03 else "可分"
            exp = "重合" if claimed_recombine else "可分"
            ok = v == exp
            print("  %-46s ΔlogD=%+.5f  现算 %-4s 声称 %-4s %s"
                  % ("%s %s/%s" % (src, a, b), d, v, exp, "OK" if ok else "★不符"))
            if ok:
                globals()["rows_ok"] = rows_ok + 1
            else:
                globals()["rows_bad"] = rows_bad + 1

    print("\n【G】2D 描述符（声称 12 个中 10 个零信息/不可区分、2 个可区分）")
    desc = list(csv.DictReader(open(
        "PLAN_C/analysis/PC06/PC06_DESCRIPTOR_AUDIT.csv", encoding="utf-8-sig")))
    zero = [r for r in desc if int(r["n_unique_values"]) <= 1]
    ident = [r for r in desc if int(r["n_unique_values"]) > 1
             and r["identical_for_LI_LII"] == "True"]
    usable = [r for r in desc if r["identical_for_LI_LII"] != "True"]
    check("零信息描述符数（声称 3）", 3, len(zero), 0)
    check("不能区分 LI/LII 的数（声称 7）", 7, len(ident), 0)
    check("可区分的数（声称 2）", 2, len(usable), 0)
    for r in usable:
        rel = abs(float(r["LII_value"]) / float(r["LI_value"]) - 1)
        print("    %-12s 相对变化 %.4f（报告声称 4.7%% / 13.7%%）"
              % (r["descriptor"], rel))

    print("\n【H】热力学总表（声称 88 行、TRUE 73 / FALSE 14 / CONDITIONAL 1）")
    if os.path.exists(MASTER):
        import collections
        mr = list(csv.DictReader(open(MASTER, encoding="utf-8-sig")))
        u = collections.Counter(r["usable"] for r in mr)
        check("总表行数（声称 88）", 88, len(mr), 0)
        check("TRUE（声称 73）", 73, u["TRUE"], 0)
        check("FALSE（声称 14）", 14, u["FALSE"], 0)
        check("CONDITIONAL（声称 1）", 1, u["CONDITIONAL"], 0)
        devs = {}
        for r in mr:
            devs.setdefault(r["source"], []).append(abs(float(r["deviation"])))
        for k in sorted(devs):
            print("    %-14s max|dev| = %.2f" % (k, max(devs[k])))
    else:
        print("    [总表不存在]")

    print("\n" + "=" * 88)
    print("核对汇总：符合 %d 项，不符 %d 项" % (rows_ok, rows_bad))
    print("=" * 88)
    return 0 if rows_bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
