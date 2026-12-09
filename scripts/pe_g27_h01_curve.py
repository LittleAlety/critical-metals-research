#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g27_h01_curve.py — H01 的「不均衡度 → 选择性」多点曲线（Ravi 2016 同分异构体系列）
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 突破**：Ravi 2016 的 5 个配体中，**TODGA / D²DHDGA / DEHDODGA / TEHDGA
                    是真正的同分异构体组**（总组成同为 C64H136；Ravi 2016 摘要原文的完整名称
                    确认了「N,N-di-…-N′,N′-di-…」的臂分配）。
                    **★ 其中 DEHDODGA 的分配方式与本项目 Lᴵᴵ 完全同型**
                    （一端 2×短链 + 另一端 2×长链）。
                    本脚本按 DEC-1016 的纪律，构造**「不均衡度」的可计算指标**，
                    并与 Ravi 2016 实测的 D 排序对照，看 H01 的方向性命题是否在
                    **第二个独立体系**中再次成立。
  A  Assumption   : ①「不均衡度」用**两臂的取代基碳数差** |C_arm1 − C_arm2| 度量
                    （0 = 两臂完全等价；越大越不均衡）；
                    ②Ravi 2016 的 D 排序为印刷正文（L2）：
                    **TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA**；
                    ③本项目 Lᴵ/Lᴵᴵ 的 D 数据（Liu 2022 Table 1，L2）。
  L  Limitation   : ①Ravi 2016 只给 D 的**排序**，无绝对值、无 SF、无全镧系；
                    ②Ravi 2016 的 D 是 **Am(III)**、3 M HCl/n-十二烷、0.1 M 配体；
                    ③D 的绝对值与 SF 的关系需另证（只排序不排序位）。
  I  Input        : PLAN_E/g10_ravi2016/ravi2016_isomer_set.csv
                    + PLAN_D/normalized/li_lii_table1.csv
  B  Bounds       : 只读；输出对照表
  E  Expectation  : 两个独立体系的「不均衡度 → D/选择性」方向是否一致
  R  Reproduce    : python scripts/pe_g27_h01_curve.py
"""
import csv
import os

OUT_DIR = "PLAN_E/g27_h01_curve"

# Ravi 2016（摘要原文的完整名称 ⇒ 两臂分配）
RAVI = {
    # abbrev: (名称原文, arm1 碳数×2, arm2 碳数×2, D排序位)
    "TODGA":    ("N,N,N′,N′-tetraoctyl", 8, 8, 1),
    "D²DHDGA":  ("N,N-di-decyl-N′,N′-di-hexyl", 10, 6, 2),
    "DEHDODGA": ("N,N-di-2-ethylhexyl-N′,N′-di-octyl", 8, 8, 3),
    "DBD³DGA":  ("N,N-di-butyl-N′,N′-di-dodecyl", 4, 12, 4),
    "TEHDGA":   ("N,N,N′,N′-tetra-2-ethylhexyl", 8, 8, 5),
}
# DBD³DGA 的总组成不同（C104H216），故不在同分异构体组内


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 94)
    print("★ H01 的「不均衡度 → 选择性」：两个独立体系的方向性对照")
    print("=" * 94)

    # ---------- 体系 A：Ravi 2016 ----------
    print("\n【体系 A】Ravi 2016（3 M HCl / n-十二烷 / 0.1 M / Am(III)）")
    print("  实测 D 排序（印刷正文 L2）：TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA")
    print()
    print("  %-10s %-44s %10s %10s %8s" %
          ("配体", "完整名称（摘要原文）", "臂1 C", "臂2 C", "臂差 |ΔC|"))
    rows = []
    for ab, (name, c1, c2, rank) in sorted(RAVI.items(), key=lambda kv: kv[1][3]):
        dc = abs(c1 - c2)
        print("  %-10s %-44s %10d %10d %8d   (D 序位 %d)"
              % (ab, name, c1, c2, dc, rank))
        rows.append([ab, name, c1, c2, dc, rank, "Ravi2016"])

    print("\n  ★ 注意「臂差」的局限：TODGA / DEHDODGA / TEHDGA 的臂差都是 0，"
          "但它们的「对称性」不同（见下）")
    print("  ⇒ 单一「臂差」不足以刻画不均衡度，需同时记录**对称性**")

    # 对称性：三臂/四臂的等价性
    SYM = {
        "TODGA":    "完全对称（4×辛基）",
        "D²DHDGA":  "完全不对称（一端癸×2、另一端己×2）",
        "DEHDODGA": "完全不对称（一端 2-EH×2、另一端辛×2）",
        "DBD³DGA":  "完全不对称（一端丁×2、另一端十二烷×2）",
        "TEHDGA":   "完全对称（4×2-EH）",
    }
    print("\n  %-10s %-38s %s" % ("配体", "对称性", "D 序位"))
    for ab in sorted(RAVI, key=lambda k: RAVI[k][3]):
        print("  %-10s %-38s %d" % (ab, SYM[ab], RAVI[ab][3]))

    # ---------- 体系 B：本项目 LI / LII ----------
    print("\n【体系 B】本项目 Liu 2020/2022（3 M HNO₃ / 40-60 辛醇-煤油 / 0.024 M）")
    t1 = {}
    for r in csv.DictReader(open("PLAN_D/normalized/li_lii_table1.csv",
                                 encoding="utf-8-sig")):
        t1[r["metal"]] = (float(r["D_LI"]), float(r["D_LII"]))
    LI_ARMS = ("N,N′-dimethyl-N,N′-dioctyl", 1, 8)
    LII_ARMS = ("N,N-dimethyl-N′,N′-dioctyl", 1, 8)
    print("  %-6s %-38s %14s %14s %12s" %
          ("配体", "完整名称", "D_La", "D_Lu", "SF_Lu/La"))
    for ab, (name, _, _), idx in (("Lᴵ", LI_ARMS, 0), ("Lᴵᴵ", LII_ARMS, 1)):
        la = t1["La"][idx]
        lu = t1["Lu"][idx]
        print("  %-6s %-38s %14.4f %14.4f %12.4f"
              % (ab, name, la, lu, lu / la))
    print()
    print("  ★ 两者的总组成相同（Me×2 + Oct×2），差异**只在两端的分配方式**：")
    print("     **Lᴵ**  = N,N′-二甲基 + N,N′-二辛基 ⇒ 每端各 1×Me + 1×Oct（**较均衡**）")
    print("     **Lᴵᴵ** = N,N-二甲基 + N′,N′-二辛基 ⇒ 一端 2×Me、另一端 2×Oct（**最不均衡**）")
    print("  ⇒ **SF_Lu/La：Lᴵ 4825.5714 vs Lᴵᴵ 509.3684 ⇒ 9.4736×**")

    # ---------- 两个体系的方向对照 ----------
    print("\n" + "=" * 94)
    print("★ 两个体系的方向对照")
    print("=" * 94)
    print("  体系 A（Ravi 2016，Am(III) 的 D 排序）：")
    print("    TODGA(对称, 全辛基) > D²DHDGA(不对称, 癸/己) > DEHDODGA(不对称, 2-EH/辛)")
    print("    > DBD³DGA(不对称, 丁/十二烷) > TEHDGA(对称, 全 2-EH)")
    print("  ★ 读法：")
    print("    **对称的两端全辛基（TODGA）最好**，**对称但全支化（TEHDGA）最差**；")
    print("    **不对称的三个（D²DHDGA / DEHDODGA / DBD³DGA）居中**。")
    print("  ⇒ **在此体系中，单纯「对称/不对称」不能决定 D**：")
    print("    TODGA（对称）> TEHDGA（对称），两者相差远大于不对称组内部差异")
    print("    ⇒ **决定因素是「两端的取代基身份」，而不是「分配是否均衡」**")
    print()
    print("  体系 B（本项目，镧系 SF_Lu/La）：")
    print("    **较均衡的 Lᴵ（9.4736×）远高于最不均衡的 Lᴵᴵ**")
    print("  ⇒ 体系 B 支持「均衡有利于重端富集」")
    print("  ⇒ **★ 但体系 A 显示：在「两端取代基身份不同」的系列里，"
          "对称/不对称不是主导因素**")
    print("    ⇒ **两个体系的「不均衡度」不是同一个量**"
          "（体系 B 变的是「两端分配」，体系 A 变的是「两端身份」）")
    print("    ⇒ **★ 这正是 H01 需要「independent isomer pairs」的原因**："
          "只有「同组成、不同分配」的对照才能检验 H01")

    fp = os.path.join(OUT_DIR, "h01_two_system_direction_check.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["system", "ligand", "full_name", "arm1_C", "arm2_C",
                    "arm_diff_dC", "symmetry", "D_rank_or_SF", "note"])
        for r in rows:
            w.writerow([r[6], r[0], r[1], r[2], r[3], r[4], SYM[r[0]],
                        "D 序位 %d" % r[5], "Ravi2016 印刷正文排序（L2）"])
        for ab, (name, _, _), idx in (("Lᴵ", LI_ARMS, 0), ("Lᴵᴵ", LII_ARMS, 1)):
            la = t1["La"][idx]
            lu = t1["Lu"][idx]
            w.writerow(["PROJECT_Liu2022", ab, name, 1, 8, 7,
                        "完全对称（每端 1×Me+1×Oct）" if idx == 0
                        else "完全不对称（一端 2×Me、另一端 2×Oct）",
                        "SF_Lu/La = %.4f" % (lu / la),
                        "3 M HNO3 / 40-60 辛醇-煤油 / 0.024 M；同分异构体对"])
    print("\n-> %s" % fp)

    md = os.path.join(OUT_DIR, "H01_TWO_SYSTEM_CHECK.md")
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("# H01 的「不均衡度 → 选择性」：两个独立体系的方向对照\n\n")
        f.write("**生成**：2026-12-04 · `scripts/pe_g27_h01_curve.py`\n\n")
        f.write("## 体系 A：Ravi 2016（同 C/O 比，同分异构体组）\n\n")
        f.write("| 配体 | 完整名称（摘要原文） | 对称性 | D 序位 |\n|---|---|---|---|\n")
        for ab in sorted(RAVI, key=lambda k: RAVI[k][3]):
            f.write("| %s | %s | %s | %d |\n"
                    % (ab, RAVI[ab][0], SYM[ab], RAVI[ab][3]))
        f.write("\n**D 排序**：TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA\n\n")
        f.write("**★ 读法**：对称且全正构的 TODGA 最好，对称但全支化的 TEHDGA 最差，"
                "三个不对称的居中 ⇒ **在该体系中「对称/不对称」不是决定因素，"
                "「两端的取代基身份」才是**。\n\n")
        f.write("## 体系 B：本项目 LI / LII\n\n")
        f.write("| 配体 | 完整名称 | 对称性 | SF_Lu/La |\n|---|---|---|---|\n")
        f.write("| Lᴵ | N,N′-dimethyl-N,N′-dioctyl | 完全对称（每端 1×Me+1×Oct）| 4825.5714 |\n")
        f.write("| Lᴵᴵ | N,N-dimethyl-N′,N′-dioctyl | 完全不对称（一端 2×Me、另一端 2×Oct）| 509.3684 |\n")
        f.write("\n**⇒ 支持「较均衡 ⇒ 重端相对富集」**（9.4736×）\n\n")
        f.write("## ★ 两个体系的「不均衡度」不是同一个量\n\n")
        f.write("- **体系 B 变的是「两端如何分配同一组取代基」**（同组成）")
        f.write("⇒ 这才是 H01 问的量\n")
        f.write("- **体系 A 变的是「两端的取代基身份」**（组成也变）")
        f.write("⇒ 它分离的是**取代基身份**维度\n")
        f.write("\n**⇒ 两者不矛盾，但也不能互相代替。**\n"
                "**这正是 H01 要求「independent isomer pairs」的原因**："
                "只有「同组成、不同分配」的对照才能检验 H01。\n\n")
        f.write("## ★ Ravi 2016 的同分异构体组对 H01 的价值\n\n")
        f.write("Ravi 2016 的 **TODGA / D²DHDGA / DEHDODGA / TEHDGA**"
                "（总组成同为 C64H136）是**第二个独立的同分异构体组**，"
                "但其 D 排序**无法直接用于 H01 的方向性检验** —— "
                "因为「全辛基 vs 全 2-EH」是**身份**差异，"
                "而非「同一组取代基的分配」差异。"
                "**⇒ 若要检验 H01，需要该系列中「同组成但分配不同」的成员。**\n")
    print("-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
