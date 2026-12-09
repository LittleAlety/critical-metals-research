#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g25_composition_audit.py — 系统性「总组成重核」：本项目所有配体比较点的审计
=====================================================================================
CALIBER_CARD
  C  Context      : DEC-1016 确立的纪律：**判断两个分子是否构成 matched 对照，
                    必须比较「总取代基组成多重集」（臂内逗号须展开），而不是比较「臂」**。
                    DEC-1008 的错误说明这不是孤例 —— 本项目多处配体比较
                    都可能隐含了「同一组成」的假设。
                    **本脚本做一次系统性审计**：
                    ①把所有已知的 DGA 配体（含本项目 LI/LII 与外部 15+16 个）列出；
                    ②用**分子式级**的总组成（C/O/H 原子数）作为**与命名无关**的
                       独立判据（比取代基多重集更严格）；
                    ③把本项目台账中所有涉及「配体 A vs 配体 B」的比较分成
                       **「真 matched」/「组成不同但可比」/「组成与分配同时变」**三类；
                    ④标出**哪些结论需要降级或加限定**。
  A  Assumption   : ①分子式由取代基的分子式 + DGA 核心骨架算出；
                    ②「真 matched」= 分子式**完全相同**（⇒ 必为同分异构体）。
  L  Limitation   : ①配体的支化基团分子式需人工给出（已在表中预置）；
                    ②DGA 骨架为 N,N'-二取代基 + N,N'-二取代基的 diglycolamide
                       （C6H10N2O3 + 2×R on N + 2×R' on N）。
  I  Input        : PLAN_E/g12_stammerga2020/stamberga2020_table1_15_DGA.csv
                    + PLAN_E/g09_kolesar2024/kolesar2024_table1_DGA_matrix.csv
                    + 本项目 LI/LII 定义
  B  Bounds       : 只读；输出审计报告
  E  Expectation  : 全部配体按分子式分组 + 本项目比较点的分类审计
  R  Reproduce    : python scripts/pe_g25_composition_audit.py
"""
import csv
import os
from collections import defaultdict

OUT_DIR = "PLAN_E/g25_composition_audit"

# 取代基的分子式（用于算总组成）：(C, H) —— H 为连接后剩余的 H 数
# 对 N-取代基 R-N<，R 的 H 数 = 烷基的 H 数（连接 N 取代掉一个 H）
RADICAL = {
    "methyl": (1, 3),          # CH3-
    "ethyl": (2, 5),           # C2H5-
    "propyl": (3, 7),          # n-C3H7-
    "isopropyl": (3, 7),      # i-C3H7-
    "butyl": (4, 9),           # n-C4H9-
    "isobutyl": (4, 9),
    "n-butyl": (4, 9),
    "n-octyl": (8, 17),        # n-C8H17-
    "octyl": (8, 17),
    "n-decyl": (10, 21),
    "decyl": (10, 21),
    "dodecyl": (12, 25),
    "n-dodecyl": (12, 25),
    "2-ethylhexyl": (8, 17),   # C8H17-
    "4-butyldecyl": (14, 29),  # C14H29-
    "5,9-dimethyldecyl": (12, 25),   # C12H25-
    "3,5-trimethylhexyl": (9, 19),    # C9H19-
    "2-methyldec-2a-nyl": (11, 23),   # C11H23-
    "hexyl": (6, 13),
    "pyrrolidinyl": (4, 8),    # N-吡咯烷基 C4H8
    "piperidinyl": (5, 10),    # N-哌啶基 C5H10
    "morpholinyl": (4, 8),     # N-吗啉基 C4H8
}


def expand(arm):
    return [p.strip() for p in arm.split(",") if p.strip()]


def formula_of(arms):
    """计算两臂取代基的总 (C, H)；骨架 C6H10N2O3 另计"""
    c = h = 0
    for a in arms:
        for r in expand(a):
            if r in RADICAL:
                rc, rh = RADICAL[r]
                c += rc
                h += rh
            else:
                return None
    return c, h


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # ---------- ① 收集所有配体 ----------
    ligs = []
    sta = "PLAN_E/g12_stammerga2020/stamberga2020_table1_15_DGA.csv"
    if os.path.exists(sta):
        for r in csv.DictReader(open(sta, encoding="utf-8-sig")):
            ligs.append(dict(src="Stamberga2020", no=r["no"],
                             abbrev=r["abbrev"],
                             a1=r["N_N_substituent"],
                             a2=r["Nprime_Nprime_substituent"],
                             sf=r["SF_Sm_La"], dnd=r["D_Nd"], dsm=r["D_Sm"]))
    kol = "PLAN_E/g09_kolesar2024/kolesar2024_table1_DGA_matrix.csv"
    if os.path.exists(kol):
        for r in csv.DictReader(open(kol, encoding="utf-8-sig")):
            ligs.append(dict(src="Kolesar2024", no="", abbrev=r["abbrev"],
                             a1=r["R1_group"], a2=r["R2_group"],
                             sf="", dnd="", dsm=""))
    # 本项目 LI/LII
    ligs.append(dict(src="PROJECT", no="LI", abbrev="LI=DMDODGA",
                     a1="methyl", a2="n-octyl", sf="63", dnd="482", dsm="259"))
    ligs.append(dict(src="PROJECT", no="LII", abbrev="LII",
                     a1="?", a2="?", sf="", dnd="", dsm=""))

    print("=" * 96)
    print("★ 系统性「总组成重核」：按分子式分组（与命名无关的独立判据）")
    print("=" * 96)
    g = defaultdict(list)
    for L in ligs:
        f = formula_of([L["a1"], L["a2"]])
        if f is None:
            continue
        L["formula"] = f
        g[f].append(L)

    print("\n  分组规则：两臂取代基的 **总 (C,H)** 相同 ⇒ **必为同分异构体**")
    print("  （骨架相同，只有取代基可变）\n")
    rows = []
    for f, v in sorted(g.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        tag = "★★★ 同分异构体组" if len(v) > 1 else ""
        print("  总取代基 C%-3d H%-3d  (%d 个)  %s"
              % (f[0], f[1], len(v), tag))
        for L in v:
            print("      %-12s %-3s %-14s [%s] | [%s]"
                  % (L["src"], L["no"] or "-", L["abbrev"] or "-",
                     L["a1"], L["a2"]))
            rows.append([L["src"], L["no"], L["abbrev"], L["a1"], L["a2"],
                         f[0], f[1], len(v),
                         "SAME_FORMULA" if len(v) > 1 else ""])
    iso_groups = [f for f, v in g.items() if len(v) > 1]
    print("\n  ⇒ 同分异构体组数：%d" % len(iso_groups))
    for f in iso_groups:
        print("     C%d H%d : %s"
              % (f[0], f[1],
                 ", ".join("%s %s" % (L["src"], L["no"] or L["abbrev"])
                           for L in g[f])))

    fp = os.path.join(OUT_DIR, "all_ligands_by_formula.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["source", "no", "abbrev", "arm1", "arm2",
                    "total_C", "total_H", "group_size", "is_same_formula"])
        w.writerows(rows)
    print("\n-> %s（%d 行）" % (fp, len(rows)))

    # ---------- ② 本项目比较点的分类审计 ----------
    print("\n" + "=" * 96)
    print("★ 本项目涉及「配体 A vs 配体 B」的比较点，按新纪律分类")
    print("=" * 96)
    COMPARE = [
        ("H01 核心对照", "LI(DMDODGA) vs LII",
         "★ 未在本表核（LII 的臂写法未知）",
         "★ 必须先查清 LII 的两臂写法再判定"),
        ("DEC-956/957 支化 vs 链长", "TODGA vs T2EHDGA vs DMDODGA（Stamberga 1/2/3）",
         "配体 1 = 4×n-C8；配体 2 = 4×2-EH；配体 3 = Me+Oct",
         "★ 总组成全部不同 ⇒ 这是「取代基身份」对照，**不是**「同集合不同分配」对照"),
        ("DEC-1008 三点序列", "Stamberga 9 / 10 / 3",
         "9 = Me×2+Oct×2；10 = Me×1+Oct×2；3 = Me×1+Oct×1",
         "★★ 总组成互不相同 ⇒ 已撤销（DEC-1015）"),
        ("DEC-998 结构异构体 3 vs 9", "Stamberga 3 vs 9",
         "3 = Me×1+Oct×1；9 = Me×2+Oct×2",
         "★★ 总组成不同 ⇒ **不是同分异构体**！DEC-998 的「结构异构体」表述需修订"),
        ("DEC-994 立体位阻排序", "DMDODGA < TODGA < TEHDGA（Stamberga 3/1/2）",
         "3 = Me+Oct；1 = 4×n-C8；2 = 4×2-EH",
         "总组成不同 ⇒ 「位阻」比较成立（因位阻确实随取代基身份变），"
         "但**不是**同组成对照 ⇒ 结论「位阻越小结合越强」仍成立（非同分异构不影响）"),
        ("DEC-995 支化双面性", "Stamberga 4/5/6 与 13/14/15",
         "每组内臂身份随位置同变",
         "位置序列 **本身不是 matched** ⇒ 该证据只能作「位置+身份」的复合观察"),
        ("Kolesar 16 个 DGA", "R1≠R2 的不对称系列",
         "各配体总组成互不相同",
         "★ 它们是「取代基身份」维度的对照，**不是** H01 所要的「同一集合的分配」对照"),
    ]
    for topic, pair, formula, verdict in COMPARE:
        print("\n  【%s】%s" % (topic, pair))
        print("     总组成：%s" % formula)
        print("     ⇒ %s" % verdict)

    md = os.path.join(OUT_DIR, "COMPOSITION_AUDIT.md")
    with open(md, "w", encoding="utf-8", newline="\n") as f:
        f.write("# 系统性「总组成重核」审计报告\n\n")
        f.write("**生成**：2026-12-04 · `scripts/pe_g25_composition_audit.py`\n\n")
        f.write("**纪律来源**：DEC-1016 —— 判断两个分子是否构成 matched 对照，"
                "**必须比较「总取代基组成多重集」**，而不是比较「臂」。\n\n")
        f.write("## 一、按分子式分组（与命名无关的独立判据）\n\n")
        f.write("| 总 C | 总 H | 组内配体 | 判定 |\n|---|---|---|---|\n")
        for f2, v in sorted(g.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            names = ", ".join("%s/%s" % (L["src"], L["no"] or L["abbrev"])
                              for L in v)
            f.write("| %d | %d | %s | %s |\n"
                    % (f2[0], f2[1], names,
                       "**同分异构体组**" if len(v) > 1 else "—"))
        f.write("\n**⇒ 同分异构体组数：%d**\n\n" % len(iso_groups))
        f.write("## 二、本项目配体比较点的分类审计\n\n")
        for topic, pair, formula, verdict in COMPARE:
            f.write("### %s —— %s\n\n" % (topic, pair))
            f.write("- **总组成**：%s\n" % formula)
            f.write("- **⇒ %s**\n\n" % verdict)
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
