#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g34_fig2_ground_truth.py — 以 Figure 2 结构图为准，重算 Stamberga 配体的臂分配与 δ
=====================================================================================
CALIBER_CARD
  C  Context      : **★ Figure 2 的结构图是权威，Table 1 的臂写法不可靠。**
                    PE-G33 直接读图确认：
                    **配体 9**：左 N = **2×正辛基**，右 N = **2×甲基**
                    ⇒ 总组成 Me×2 + Oct×2，**分配方式 = 全部辛基在一端、全部甲基在另一端**
                    **配体 3 (DMDODGA)**：每臂 = 1×甲基 + 1×辛基
                    ⇒ 总组成 Me×2 + Oct×2，**分配方式 = 每臂各一个**
                    ⇒ **★ 配体 3 与配体 9 是真正的「同总组成、不同分配」对**
                    **配体 10**：左 N = 1×辛基 + 1×甲基，右 N = 2×辛基
                    ⇒ 总组成 Me×1 + Oct×3（**与 3/9 不同**）
                    **★ ⇒ 这修正了 PE-G31 的解析（Table 1 的写法把配体 9 的两臂写成了"
                    "「n-octyl, methyl | n-octyl, methyl」，与结构图不符）。**
  A  Assumption   : ①结构以 **Figure 2 的图内结构式**为准；
                    ②每臂恒有 2 个 N-取代基（四取代基 DGA）；
                    ③δ = |C₁−C₂|/(C₁+C₂)，γ = 两臂基团种类是否相同。
  L  Limitation   : ①Figure 2 的支化位置（δ/γ/ε）由目视读图判定，
                       支化基团的碳数按其主链 + 支链总数给出；
                    ②本脚本只处理**结构图中可直接确认**的配体（1,2,3,9,10,11,13,14,15）。
  I  Input        : PLAN_E/g33_fig2_structures/figs/*.png（结构图）+ Stamberga Table 1
  B  Bounds       : 只读；输出以结构图为准的组成表
  E  Expectation  : 修正后的 δ/γ 与「同组成不同分配」组
  R  Reproduce    : python scripts/pe_g34_fig2_ground_truth.py
"""
import csv
import glob
import os
from collections import Counter, defaultdict

OUT_DIR = "PLAN_E/g34_fig2_truth"

# ★ 以 Figure 2 结构图为准的臂分配（每个元素是该臂上的 2 个 N-取代基）
FIG2 = {
    # no: (arm1 的 2 个基团, arm2 的 2 个基团, 读图依据)
    "1":  (["octyl", "octyl"], ["octyl", "octyl"], "TODGA：四正辛基"),
    "2":  (["2-ethylhexyl", "2-ethylhexyl"], ["2-ethylhexyl", "2-ethylhexyl"],
          "TEHDGA：四 2-乙基己基"),
    "3":  (["methyl", "octyl"], ["methyl", "octyl"],
          "DMDODGA：每臂 1×甲基 + 1×正辛基"),
    "4":  (["methyl", "methyl"], ["2-ethylhexyl", "2-ethylhexyl"],
          "一端 2×甲基、另一端 2×2-乙基己基"),
    "5":  (["methyl", "methyl"], ["4-butyldecyl", "4-butyldecyl"],
          "一端 2×甲基、另一端 2×4-丁基癸基"),
    "6":  (["methyl", "methyl"], ["5,9-dimethyldecyl", "5,9-dimethyldecyl"],
          "一端 2×甲基、另一端 2×5,9-二甲基癸基"),
    "7":  (["ethyl", "ethyl"], ["octyl", "octyl"],
          "一端 2×乙基、另一端 2×正辛基"),
    "8":  (["propyl", "propyl"], ["octyl", "octyl"],
          "一端 2×丙基、另一端 2×正辛基"),
    "9":  (["octyl", "octyl"], ["methyl", "methyl"],
          "★ 结构图：左 N 两条正辛基链、右 N 两条短甲基链"),
    "10": (["octyl", "methyl"], ["octyl", "octyl"],
          "★ 结构图：左 N 一辛一甲、右 N 两条辛基链"),
    "11": (["2-methyldec-2a-nyl", "2-methyldec-2a-nyl"], [],
           "二取代基：单一臂"),
    "13": (["octyl", "octyl"], ["3,5-trimethylhexyl", "3,5-trimethylhexyl"],
           "一端 2×辛基、另一端 2×3,5-三甲基己基"),
    "14": (["octyl", "octyl"], ["4-butyldecyl", "4-butyldecyl"],
           "一端 2×辛基、另一端 2×4-丁基癸基"),
    "15": (["octyl", "octyl"], ["5,9-dimethyldecyl", "5,9-dimethyldecyl"],
           "一端 2×辛基、另一端 2×5,9-二甲基癸基"),
}
RAD = {"methyl": 1, "ethyl": 2, "propyl": 3, "butyl": 4, "hexyl": 6,
       "octyl": 8, "decyl": 10, "dodecyl": 12, "2-ethylhexyl": 8,
       "4-butyldecyl": 14, "5,9-dimethyldecyl": 12,
       "3,5-trimethylhexyl": 9, "2-methyldec-2a-nyl": 11}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    src = glob.glob('PLAN_E/**/stamberga2020_table1_15_DGA.csv',
                    recursive=True)[0].replace('\\', '/')
    S = {r["no"]: r for r in csv.DictReader(open(src, encoding="utf-8-sig"))}

    print("=" * 100)
    print("★ 以 Figure 2 结构图为准的臂分配与 δ/γ")
    print("=" * 100)
    rows = []
    for no, (a1, a2, why) in sorted(FIG2.items(), key=lambda kv: int(kv[0])):
        try:
            c1 = sum(RAD[x] for x in a1)
            c2 = sum(RAD[x] for x in a2)
        except KeyError:
            continue
        if c1 + c2 == 0:
            continue
        M = Counter(a1 + a2)
        delta = abs(c1 - c2) / (c1 + c2)
        gamma = 0 if set(a1) == set(a2) else 1
        r = S.get(no, {})
        print("  %-4s 臂1={%-28s} 臂2={%-30s} δ=%.4f γ=%d  SF_Sm/La=%-5s D_Nd=%-8s"
              % (no, ",".join(a1), ",".join(a2), delta, gamma,
                 r.get("SF_Sm_La", "-"), r.get("D_Nd", "-")))
        print("       总组成 = %-30s  读图依据：%s"
              % (";".join("%s×%d" % (k, v) for k, v in sorted(M.items())), why))
        rows.append([no, r.get("abbrev", ""), ",".join(a1), ",".join(a2),
                     ";".join("%s×%d" % (k, v) for k, v in sorted(M.items())),
                     c1, c2, c1 + c2, "%.4f" % delta, gamma,
                     r.get("SF_Sm_La", ""), r.get("D_Nd", ""), why])

    # ---- 分组 ----
    print("\n" + "=" * 100)
    print("★ 按总组成分组（以结构图为准）")
    print("=" * 100)
    g = defaultdict(list)
    for r in rows:
        g[r[4]].append(r)
    groups = []
    for k, v in sorted(g.items(), key=lambda kv: -len(kv[1])):
        if len(v) > 1:
            ds = set(r[8] for r in v)
            print("  ★★★ 同组成组（%d 个）：%s   δ 值：%s"
                  % (len(v), k, sorted(ds)))
            for r in v:
                print("       %-4s %-9s δ=%-7s γ=%d  SF_Sm/La=%-5s D_Nd=%s"
                      % (r[0], r[1] or "—", r[8], r[9], r[10], r[11]))
            groups.append((k, v, len(ds) > 1))
        else:
            r = v[0]
            print("     单个：%-4s %-9s %-30s δ=%-7s γ=%d  SF_Sm/La=%-5s"
                  % (r[0], r[1] or "—", k, r[8], r[9], r[10]))

    print("\n" + "=" * 100)
    print("★ 「同组成 + 不同分配」⇒ 可并入同一条 δ 曲线")
    print("=" * 100)
    usable = [(k, v) for k, v, diff in groups if diff]
    if not usable:
        print("  ★ 无")
    for k, v in usable:
        print("\n  ★★★ 总组成 %s" % k)
        for r in v:
            print("       %-4s %-9s δ=%-7s γ=%d  SF_Sm/La=%-5s  SF_Nd/Pr=%s"
                  % (r[0], r[1] or "—", r[8], r[9], r[10], r[9]))

    fp = os.path.join(OUT_DIR, "fig2_ground_truth.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["no", "abbrev", "arm1_fig2", "arm2_fig2", "total_multiset",
                    "arm1_C", "arm2_C", "total_C", "delta", "gamma",
                    "SF_Sm_La", "D_Nd", "figure2_evidence"])
        w.writerows(rows)
    print("\n-> %s（%d 行）" % (fp, len(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
