#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_d02_descriptors.py — D02 结构描述符与选择性的定量关系
=====================================================
CALIBER_CARD
  C  Context      : PC06 已证「12 个常用描述符中 10 个在 LI/LII 上完全相同，只有
                    BertzCT 与 BalabanJ 能区分」，而两者 Lu/La 差 9.47×。
                    D02 要回答的是：**这 2 个能区分的描述符，能否解释选择性差异？**
                    这是「结构 → 选择性」这条因果链唯一的定量通道。
  A  Assumption   : 描述符值来自 PC06 的 RDKit 计算（同一版本、同一规范化 SMILES）；
                    选择性来自 Table 1 的 Lu/La（LI 4825.57、LII 509.37）。
                    「解释」的最低门槛 = 描述符差的方向与选择性差的方向一致，
                    且相对变化量可比。
  L  Limitation   : **n = 2（只有一对配体）** ⇒ 任何「相关性」都无统计意义，
                    只能做「一致性检查」而非「回归」。12 个描述符中 10 个零信息，
                    剩下 2 个也只有 2 个点 ⇒ **D02 不能给出可检验的结构-选择性关系**。
  I  Input        : PLAN_C/analysis/PC06/PC06_DESCRIPTOR_AUDIT.csv + li_lii_table1.csv
  B  Bounds       : 只读；输出到 PLAN_D/analysis/D02_descriptors/
  E  Expectation  : 2 个可用描述符的方向/相对变化量 vs 选择性；明确 n=2 的边界
  R  Reproduce    : python scripts/pd_d02_descriptors.py
"""
import os
import csv
import math

DESC = "PLAN_C/analysis/PC06/PC06_DESCRIPTOR_AUDIT.csv"
T1 = "PLAN_D/normalized/li_lii_table1.csv"
OUT = "PLAN_D/analysis/D02_descriptors"


def main():
    os.makedirs(OUT, exist_ok=True)

    desc = []
    with open(DESC, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            desc.append(r)

    t1 = {}
    with open(T1, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            t1[r["metal"]] = dict(D_LI=float(r["D_LI"]), D_LII=float(r["D_LII"]))

    sf_li = t1["Lu"]["D_LI"] / t1["La"]["D_LI"]
    sf_lii = t1["Lu"]["D_LII"] / t1["La"]["D_LII"]
    sel_ratio = sf_li / sf_lii
    sel_log = math.log10(sel_ratio)

    print("=" * 84)
    print("D02 结构描述符与选择性：12 个描述符中只有 2 个有信息量")
    print("=" * 84)
    print("\n【基准】选择性 Lu/La：LI = %.2f、LII = %.2f ⇒ LI 高 %.2f×（%.4f log 单位）"
          % (sf_li, sf_lii, sel_ratio, sel_log))

    print("\n" + "-" * 84)
    print("【1】12 个描述符的信息量分级")
    print("-" * 84)
    print("  %-22s %6s %12s %12s %s" % ("描述符", "唯一值", "LI", "LII", "判定"))
    usable = []
    for r in desc:
        nuniq = int(r["n_unique_values"])
        ident = r["identical_for_LI_LII"] == "True"
        if nuniq <= 1:
            v = "★零信息（全表常数）"
        elif ident:
            v = "不能区分 LI/LII"
        else:
            v = "**可区分**"
            usable.append(r)
        print("  %-22s %6d %12s %12s %s"
              % (r["descriptor"], nuniq, r["LI_value"][:11], r["LII_value"][:11], v))

    n_zero = sum(1 for r in desc if int(r["n_unique_values"]) <= 1)
    n_ident = sum(1 for r in desc
                  if r["identical_for_LI_LII"] == "True" and int(r["n_unique_values"]) > 1)
    print("\n  ⇒ **零信息（全表常数）%d 个**：%s"
          % (n_zero, ", ".join(r["descriptor"] for r in desc
                               if int(r["n_unique_values"]) <= 1)))
    print("  ⇒ **有变异但不能区分 LI/LII %d 个**" % n_ident)
    print("  ⇒ **可区分 LI/LII %d 个**：%s"
          % (len(usable), ", ".join(r["descriptor"] for r in usable)))

    print("\n" + "-" * 84)
    print("【2】这 2 个描述符能否解释 9.47× 的选择性差？")
    print("-" * 84)
    print("  %-14s %12s %12s %10s %12s %s"
          % ("描述符", "LI", "LII", "LII/LI", "选择性比", "方向一致?"))
    rows = []
    for r in usable:
        v_li = float(r["LI_value"])
        v_lii = float(r["LII_value"])
        ratio = v_lii / v_li
        # 选择性是 LI 更高（LI/LII = 9.47），描述符若 LII 更高则方向相反
        same_dir = (ratio < 1) == (sel_ratio > 1)
        print("  %-14s %12.4f %12.4f %10.4f %12.2f %s"
              % (r["descriptor"], v_li, v_lii, ratio, sel_ratio,
                 "✓ 同向" if same_dir else "✗ 反向"))
        rows.append(dict(descriptor=r["descriptor"],
                         LI="%.4f" % v_li, LII="%.4f" % v_lii,
                         ratio_LII_over_LI="%.4f" % ratio,
                         selectivity_ratio="%.2f" % sel_ratio,
                         same_direction="YES" if same_dir else "NO",
                         rel_change="%.4f" % abs(ratio - 1),
                         selectivity_rel="%.4f" % (sel_ratio - 1)))

    print("\n  ★ 关键判读：")
    print("     · BertzCT：LI %.4f → LII %.4f（LII/LI = %.4f，相对变化 %.1f%%）"
          % (float(usable[0]["LI_value"]), float(usable[0]["LII_value"]),
             float(usable[0]["LII_value"]) / float(usable[0]["LI_value"]),
             100 * abs(float(usable[0]["LII_value"]) / float(usable[0]["LI_value"]) - 1)))
    print("     · BalabanJ：LI %.4f → LII %.4f（LII/LI = %.4f，相对变化 %.1f%%）"
          % (float(usable[1]["LI_value"]), float(usable[1]["LII_value"]),
             float(usable[1]["LII_value"]) / float(usable[1]["LI_value"]),
             100 * abs(float(usable[1]["LII_value"]) / float(usable[1]["LI_value"]) - 1)))
    print("     · 选择性：LI/LII = %.2f（相对变化 %.0f%%）" % (sel_ratio, 100 * (sel_ratio - 1)))
    print("\n     ⇒ **描述符的相对变化（4.7%% / 13.7%%）与选择性的相对变化（847%%）"
          "差 1–2 个数量级**")
    print("     ⇒ **量级不匹配 ⇒ 不能用「描述符变化」解释「选择性变化」**")

    print("\n" + "-" * 84)
    print("【3】★ 必须声明的边界：n = 2")
    print("-" * 84)
    print("  · 只有 **1 对配体**（LI 与 LII）⇒ **任何「相关性」都无统计意义**")
    print("  · 12 个描述符中 **%d 个零信息**（全表常数）、**%d 个不能区分 LI/LII**" % (n_zero, n_ident))
    print("  · 剩下 2 个也只有 **2 个数据点** ⇒ **无法做回归、无法做显著性检验**")
    print("  · ⇒ **D02 不能给出「可检验的结构-选择性关系」**")
    print("  · ⇒ 能说的只有：**这 2 个描述符的变化量级不足以解释选择性变化量级**")

    print("\n" + "=" * 84)
    print("D02 结论")
    print("=" * 84)
    print("  ✅ **可定量**：12 个描述符中有 10 个零信息或不能区分 LI/LII（零信息 %d 个）" % n_zero)
    print("  ✅ **可定量**：BertzCT 与 BalabanJ 的相对变化为 4.7%% / 13.7%%，")
    print("     而选择性变化为 847%%（9.47×）⇒ **量级差 1–2 个数量级**")
    print("  ❌ **不可定量**：只有 2 个配体、2 个数据点 ⇒ 无法建立可检验的关系")
    print("  ⇒ **结论：2D 描述符在此数据集上不能解释选择性差异**")
    print("  ⇒ 这与 PLAN C 的 PC06 判定一致，但 D02 补上了「量级不匹配」这个定量论证")

    if rows:
        fp = os.path.join(OUT, "descriptor_vs_selectivity.csv")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print("\n-> %s" % fp)


if __name__ == "__main__":
    main()
