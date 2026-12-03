#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1018.py — ★ 修正 DEC-1016 的过度推广：真正的同分异构体对**存在**（DEC-1018/1019）
============================================================
CALIBER_CARD
  C  Context      : PE-G25 系统性审计发现 **DEC-1016 的推论过度推广**，须修正。
  A  Assumption   : 纯文本插入 + 台账修订。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 修正 DEC-1016 的过度推论；记录 LI/LII 是真正的同分异构体对
  R  Reproduce    : python scripts/_append_dec1018.py
"""
import re

DECS = [
    ("DEC-1018",
     "【★★★★★★ ★★ 修正 DEC-1016 的过度推广：「已取得文献中真正的同分异构体对为零」"
     "**是错的** —— 存在，而且是本项目最核心的那一对】 "
     "**★ 错误的来源**：DEC-1016 的推论只基于 **Stamberga 2020 一家**的 15 个配体，"
     "**未检查 Kolesar 2024 的 16 个**（以及本项目自己的 LI/LII）。"
     "**★ 系统性审计（`scripts/pe_g25_composition_audit.py`，按总 (C,H) 分组，"
     "与命名无关的独立判据）的结果**："
     "**① 本项目的 LI 与 LII 本身就是真正的同分异构体对** —— "
     "Liu 2022 原文两处独立写明："
     "「**N,N′-dimethyl-N,N′-dioctyl diglycolamide (Lᴵ)** and "
     "**N,N-dimethyl-N′,N′-dioctyl diglycolamide (Lᴵᴵ)**」，"
     "并自述为「**Two isomeric diglycolamide (DGA) extractants**」"
     "⇒ **Lᴵ = 每臂各 1×甲基 + 1×辛基（Me×2 + Oct×2）**；"
     "**Lᴵᴵ = 一端 2×甲基、另一端 2×辛基（Me×2 + Oct×2）** "
     "（合成路线亦印证：Lᴵᴵ 由二辛基二乙醇胺酸（DODGAA）制得）"
     "⇒ **★ 总组成完全相同 ⇒ 真正的同分异构体对**，"
     "**且其差异正是「两端取代基的分配方式」** ⇒ **这正是 H01 所要求的"
     "「matched N substitution arrangements」**。"
     "**② Kolesar 2024 的 16 个 DGA 中存在 6 个同分异构体组**："
     "**C12H25**（pyrODGA / morODGA，环大小不同）、"
     "**C14H30**（HODGA / EDdDGA）、"
     "**C16H34**（**EHODGA / HDDGA / BDdDGA**，3 个一组）、"
     "**C18H38**（ODDGA / HDdDGA）、"
     "**C20H42**（EHDdDGA / ODdDGA）"
     "⇒ **H01 所需的「同一组成、不同分配」的对照实际有多组可得。**"
     "**★ ⇒ DEC-1016 的纪律本身（必须比较总组成）完全正确且极有价值；"
     "被修正的只是它那句过度推广的推论。**",
     "PLAN_E/g25_composition_audit/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1019",
     "【★★★★★ ★ H01 的判定依据因此升级：其核心对照已被证明是最干净的那一类】 "
     "**★ H01 的原始定义**：「两端酰胺取代基分布均衡有利重稀土选择性」；"
     "`new_data_required`：「**matched N substitution arrangements**」。"
     "**★ 现状**：**Lᴵ 与 Lᴵᴵ 满足该要求**（总组成相同、仅分配方式不同、"
     "同批次同条件、14 元素全序列、**Li vs La 的 9.4736×**）。"
     "**★ 因此 H01 的问题不是「数据不可得」，而是「命题的方向性尚未被检验」**。"
     "**★ 方向性检验的思路（本项目已有素材）**："
     "「分布越均衡 ⇒ 重稀土选择性越高」⇒ 预测 **SF_Lu/La 随不均衡度单调**。"
     "**本项目可用的素材**："
     "**① Kolesar 的 6 个同分异构体组**（含 C16H34 的 3 个一组）"
     "⇒ 若其中有全镧系或重端 SF 数据，可做「不均衡度 → SF」的排序检验；"
     "**② Stamberga 的配体 9（Me×2+Oct×2，两端各「辛基+甲基」）与配体 3"
     "（Me×1+Oct×1，**二取代基**）虽**不是**同分异构体，但**配体 9 恰是"
     "「完全均衡」的一种**，可作为方向性检验的一个端点。",
     "PLAN_E/g25_composition_audit/all_ligands_by_formula.csv",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C496",
     "★ 系统性总组成审计：Kolesar 2024 的 16 个 DGA 含 **6 个同分异构体组** —— "
     "C12H25（pyrODGA/morODGA）、C14H30（HODGA/EDdDGA）、"
     "C16H34（EHODGA/HDDGA/BDdDGA）、C18H38（ODDGA/HDdDGA）、C20H42（EHDdDGA/ODdDGA）、"
     "C9H20（MODGA）",
     "DERIVED（总 (C,H) 分组，与命名无关）",
     "PLAN_E/g25_composition_audit/all_ligands_by_formula.csv; DEC-1018",
     "★★ 修正 DEC-1016 的过度推论；★ H01 所需的「同组成不同分配」对照**实际有多组可得**"),
    ("C497",
     "★ 本项目 LI 与 LII 的组成核实（Liu 2022 原文两处）："
     "Lᴵ = N,N′-dimethyl-N,N′-dioctyl；Lᴵᴵ = N,N-dimethyl-N′,N′-dioctyl；"
     "原文自述为「Two **isomeric** diglycolamide extractants」⇒ "
     "**总组成相同（Me×2+Oct×2）⇒ 真正的同分异构体对**",
     "OBSERVED（印刷原文，L2）",
     "PLAN_E/g25_composition_audit/; DEC-1018",
     "★★ **H01 的核心对照正是「matched N substitution arrangements」本身**"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add2 = ""
    for cid, claim, kind, src, note in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    p3 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t3 = open(p3, encoding="utf-8").read()
    old = "⇒ **H01 的「matched N substitution arrangements」在现有文献中不可得**。"
    new = ("⇒ **H01 的「matched N substitution arrangements」在现有文献中不可得**"
           "（⚠ **该推论已由 DEC-1018 修正：实际上有多组可得，"
           "且本项目的 LI/LII 本身即为最干净的一对**）。")
    if old in t3:
        t3 = t3.replace(old, new, 1)
    open(p3, "w", encoding="utf-8", newline="\n").write(t3)

    # 汇总报告中的对应表述
    p4 = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"
    t4 = open(p4, encoding="utf-8").read()
    o4 = ("**★ 直接后果**：**已取得文献中真正的「同总组成异构体对」为零**\n"
          "⇒ **H01 的「matched N substitution arrangements」在现有文献中不可得**。")
    n4 = ("**⚠ 【2026-12-04 PE-G25 修正 · DEC-1018】** 上句「为零 / 不可得」**是错的** ——\n"
          "该推论只查了 Stamberga 一家。**系统审计后**：\n"
          "- **本项目的 LI 与 LII 本身就是真正的同分异构体对**"
          "（Liu 2022 原文自述为「Two **isomeric** diglycolamide extractants」：\n"
          "  Lᴵ = N,N′-dimethyl-N,N′-dioctyl；Lᴵᴵ = N,N-dimethyl-N′,N′-dioctyl\n"
          "  ⇒ 总组成相同 Me×2+Oct×2，仅分配方式不同）\n"
          "- **Kolesar 2024 的 16 个 DGA 中有 6 个同分异构体组**\n"
          "  （C12H25、C14H30、**C16H34 三者一组**、C18H38、C20H42 等）\n"
          "⇒ **H01 的「matched N substitution arrangements」实际有多组可得**，"
          "**且本项目的核心对照就是其中最干净的一对**。")
    if o4 in t4:
        t4 = t4.replace(o4, n4, 1)
        open(p4, "w", encoding="utf-8", newline="\n").write(t4)
        print("汇总报告已修正")
    else:
        print("[警告] 汇总报告锚点未找到")

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
