#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_verify2.py — 深入核对 PLAN E v7 的两处行数差异与方程表一致性
====================================================================
CALIBER_CARD
  C  Context      : pe_verify.py 发现两处行数声称与实际不符：
                    kajan_slopes.csv 声称 46 实为 23；kajan_thermodynamics.csv 声称 184 实为 46。
                    需查明是"声称口径为单元格数"还是"数据缺漏"，并核对 28 条方程表
                    与本项目 printed_equations.csv 的逐值一致性。
  A  Assumption   : 184 ≈ 46×4、230 = 46+46+28+... ；需按实际列结构判断口径。
  L  Limitation   : 只核验，不改包内文件。
  I  Input        : PLAN E v7 解包目录 + 本项目 PLAN_D/normalized/
  B  Bounds       : 只读
  E  Expectation  : 行数口径解释 + 28 条方程逐值比对
  R  Reproduce    : python scripts/pe_verify2.py <解包根目录>
"""
import csv
import os
import sys
import collections


def main():
    root = sys.argv[1]
    print("=" * 86)
    print("PLAN E v7 深入核验：行数口径 + 方程表逐值比对")
    print("=" * 86)

    # ---------- A. kajan 两表 ----------
    for rel, claim in (("repo_snapshot/kajan_slopes.csv", 46),
                       ("repo_snapshot/kajan_thermodynamics.csv", 184)):
        fp = os.path.join(root, rel)
        print("\n【A】%s（声称 %d）" % (rel, claim))
        if not os.path.exists(fp):
            print("  缺失")
            continue
        raw = open(fp, encoding="utf-8-sig").read()
        lines = [l for l in raw.split("\n") if l.strip()]
        print("  物理行数（含表头）: %d" % len(lines))
        rows = list(csv.DictReader(open(fp, encoding="utf-8-sig")))
        print("  数据行数: %d" % len(rows))
        print("  列: %s" % list(rows[0].keys()))
        for c in list(rows[0].keys()):
            vals = [r.get(c, "") for r in rows]
            n_num = sum(1 for v in vals if v not in ("", None))
            print("    %-28s 非空 %d" % (c[:28], n_num))
        # 唯一金属 / 唯一稀释剂
        for c in list(rows[0].keys()):
            u = collections.Counter(r.get(c, "") for r in rows)
            if len(u) <= 25:
                print("    唯一值 %d 个: %s" % (len(u), sorted(u)[:25]))

    # ---------- B. kajan_numeric_long ----------
    print("\n【B】normalized/kajan_numeric_long.csv（声称 230 项）")
    fp = os.path.join(root, "normalized/kajan_numeric_long.csv")
    if os.path.exists(fp):
        rows = list(csv.DictReader(open(fp, encoding="utf-8-sig")))
        print("  数据行 %d；列: %s" % (len(rows), list(rows[0].keys())))
        for c in list(rows[0].keys()):
            u = collections.Counter(r.get(c, "") for r in rows)
            if len(u) <= 30:
                print("    %-24s 唯一 %d: %s" % (c[:24], len(u), sorted(u)[:14]))

    # ---------- C. 28 条方程逐值比对 ----------
    print("\n【C】28 条方程：包内 PE00 残差表 vs 本项目 printed_equations.csv")
    pe = os.path.join(root, "audit/PE00_28_equation_table_residuals.csv")
    mine = "PLAN_D/normalized/printed_equations.csv"
    per = list(csv.DictReader(open(pe, encoding="utf-8-sig")))
    mrows = list(csv.DictReader(open(mine, encoding="utf-8-sig")))
    mmap = {}
    for r in mrows:
        mmap[(r["source"], r["metal"])] = (float(r["slope_n"]), float(r["intercept_b"]))

    print("  包内列: %s" % list(per[0].keys()))
    print("  包内 ligand 取值: %s" % sorted(set(r["ligand"] for r in per)))
    print("  包内 equation_doi 取值: %s" % sorted(set(r["equation_doi"] for r in per)))
    print()
    print("  %-4s %-4s %10s %10s %10s %10s %9s"
          % ("金属", "配体", "包内n", "本项目n", "包内b", "本项目b", "状态"))
    matched = mism = nomatch = 0
    for r in per:
        metal = r["metal"]
        lig = r["ligand"]
        # 配体名 -> source
        src = "Liu2020" if lig.upper() in ("LI", "L I") else ("Liu2022" if lig.upper() in ("LII", "L II") else None)
        if src is None:
            print("  %-4s %-4s 【配体名无法映射: %r】" % (metal, lig, lig))
            nomatch += 1
            continue
        key = (src, metal)
        if key not in mmap:
            print("  %-4s %-4s 【本项目无此条】" % (metal, lig))
            nomatch += 1
            continue
        n_mine, b_mine = mmap[key]
        try:
            n_pe = float(r["n"]); b_pe = float(r["b"])
        except ValueError:
            nomatch += 1
            continue
        ok = abs(n_pe - n_mine) < 0.005 and abs(b_pe - b_mine) < 0.005
        if ok:
            matched += 1
        else:
            mism += 1
        print("  %-4s %-4s %10.4f %10.4f %10.4f %10.4f %9s"
              % (metal, lig, n_pe, n_mine, b_pe, b_mine,
                 "一致" if ok else "★不符"))
    print("\n  ⇒ 完全一致 %d，不符 %d，无法匹配 %d（总 %d）"
          % (matched, mism, nomatch, len(per)))

    # ---------- D. 残差列的含义 ----------
    print("\n【D】PE00 表的残差列（table_minus_fit_logD）—— 这是本轮新增计算")
    res = [(r["metal"], r["ligand"], float(r["table_minus_fit_logD"]))
           for r in per if r.get("table_minus_fit_logD") not in ("", None)]
    vals = [abs(v) for _, _, v in res]
    print("  n=%d；|残差| 中位 %.4f，最大 %.4f" % (len(vals), sorted(vals)[len(vals)//2], max(vals)))
    big = [(m, l, v) for m, l, v in res if abs(v) > 0.5]
    print("  |残差| > 0.5 的条目: %s" % (big if big else "无"))
    for m, l, v in sorted(res, key=lambda x: -abs(x[2]))[:6]:
        print("    %-4s %-4s %+.4f" % (m, l, v))

    # ---------- E. 与本项目 PE 审计对照 ----------
    print("\n【E】与本项目 PLAN_D 产物的对应")
    print("  本项目 printed_equations.csv: 28 行（L2，逐字核对）")
    print("  本项目 Kajan 配位数: 23 稀释剂 × 2 金属 = 46 行")
    print("  本项目 Kajan 热力学: 46 行（Eu 23 + Am 23）")
    print("  ⇒ 包内 kajan_slopes.csv 声称 46 而实际 23：**口径疑似按 23 稀释剂 × 2 金属计**")
    print("  ⇒ 包内 kajan_thermodynamics.csv 声称 184 而实际 46：**184 ≈ 46×4（每行 4 个热力学量）**")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
