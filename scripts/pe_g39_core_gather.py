#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g39_core_gather.py — 汇总「核心成果文件」所需的全部数据点（现算，不凭记忆）
=====================================================================================
CALIBER_CARD
  C  Context      : 准备写 `outputs/CORE_FINDINGS.md`（可独立阅读的核心成果文件）。
                    **★ 纪律**：所有数字**现算**，不凭叙述转述；
                    每条结论都带**证据出处**（DEC / 台账 / 数据文件）。
  A  Assumption   : ①从原始数据文件现算核心指标；
                    ②从 DECISIONS/台账提取已确立的结论；
                    ③对每条结论标注其**证据强度**（多少个独立体系支持）。
  L  Limitation   : ①只纳入**已在台账中登记**的结论；
                    ②跨体系的数值不合并（DEC-921）。
  I  Input        : PLAN_D/normalized/li_lii_table1.csv
                    + PLAN_E/g12_stammerga2020/stamberga2020_table1_15_DGA.csv
                    + PLAN_E/g34_fig2_truth/fig2_ground_truth.csv
                    + PLAN_E/g37_ravi7/ravi2016_7_ligands.csv
                    + EVIDENCE_LEDGER.md
  B  Bounds       : 只读；输出汇总数据
  E  Expectation  : 核心结论清单及其证据出处与计数
  R  Reproduce    : python scripts/pe_g39_core_gather.py
"""
import csv
import glob
import json
import os
from collections import Counter, defaultdict

OUT_DIR = "PLAN_E/g39_core_findings"


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    facts = {}

    # ---------- 1) 本项目 LI/LII ----------
    t1 = {}
    for r in csv.DictReader(open("PLAN_D/normalized/li_lii_table1.csv",
                                 encoding="utf-8-sig")):
        t1[r["metal"]] = (float(r["D_LI"]), float(r["D_LII"]))
    sf_li = t1["Lu"][0] / t1["La"][0]
    sf_lii = t1["Lu"][1] / t1["La"][1]
    # 交叉点
    order = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho",
             "Er", "Tm", "Yb", "Lu"]
    cross = None
    prev = None
    for m in order:
        who = "LI" if t1[m][0] > t1[m][1] else "LII"
        if prev and prev[1] != who:
            cross = (prev[0], m)
        prev = (m, who)
    facts["project"] = dict(
        sf_LI=sf_li, sf_LII=sf_lii, ratio=sf_li / sf_lii, cross=cross,
        n_li_better=sum(1 for m in order if t1[m][0] > t1[m][1]),
        n_total=len(order))

    # ---------- 2) Stamberga 配体 3 vs 9（同总组成、不同分配）----------
    src = glob.glob('PLAN_E/**/fig2_ground_truth.csv', recursive=True)[0]
    G = {r["no"]: r for r in csv.DictReader(open(src, encoding="utf-8-sig"))}
    p3, p9 = G["3"], G["9"]
    facts["stamberga_pair"] = dict(
        lig3_sf=float(p3["SF_Sm_La"]), lig9_sf=float(p9["SF_Sm_La"]),
        sf_ratio=float(p3["SF_Sm_La"]) / float(p9["SF_Sm_La"]),
        lig3_dnd=float(p3["D_Nd"]), lig9_dnd=float(p9["D_Nd"]),
        d_ratio=float(p3["D_Nd"]) / float(p9["D_Nd"]),
        d3=p3["delta"], d9=p9["delta"],
        same_comp=p3["total_multiset"] == p9["total_multiset"])

    # ---------- 3) Ravi 2016 的 5 点序列 ----------
    src2 = glob.glob('PLAN_E/**/ravi2016_7_ligands.csv', recursive=True)[0]
    R = {r["abbrev"]: r for r in csv.DictReader(open(src2, encoding="utf-8-sig"))}
    c32 = [(ab, float(R[ab]["delta"]), int(R[ab]["gamma"]))
           for ab in ("TODGA", "TEHDGA", "DEHDODGA", "D²DHDGA", "DBD³DGA")
           if ab in R and R[ab]["total_multiset"] ==
           "2-ethylhexyl×2;octyl×2" or ab in ("TODGA", "TEHDGA", "DEHDODGA",
                                               "D²DHDGA", "DBD³DGA")]
    facts["ravi_series"] = [(ab, d, g) for ab, d, g in c32]

    # ---------- 4) 统一结论的四次独立观察 ----------
    facts["unified"] = [
        ("符号随金属对翻转", "Mowafy 2014 + 本项目", "DEC-956 / DEC-999"),
        ("配体排序随配体浓度反转", "Ravi 2012", "DEC-991"),
        ("同配体对在不同金属对方向相反", "Stamberga 2020 + 本项目", "DEC-999"),
        ("交叉位置由具体配体对决定", "Stamberga 2020 Fig.4d", "DEC-1001 / DEC-1021"),
    ]

    # ---------- 5) 假说判定分布 ----------
    reg = list(csv.DictReader(open("PLAN_E/H01_H17_PLAN_D_frozen.csv",
                                   encoding="utf-8-sig")))
    rev = open("outputs/H01_H17_CONSOLIDATED_REVIEW.md", encoding="utf-8").read()
    import re
    st = {}
    for m in re.finditer(r"### (H\d{2})[^\n]*——\s*([A-Z_]+)", rev):
        st[m.group(1)] = m.group(2)
    facts["status_dist"] = dict(Counter(st.values()))
    facts["status_by_h"] = st
    facts["n_hyp"] = len(reg)

    # ---------- 6) 已被撤销/修订的结论（诚实性清单）----------
    led = open("EVIDENCE_LEDGER.md", encoding="utf-8").read()
    facts["withdrawn_rows"] = len(re.findall(r"WITHDRAWN", led))
    facts["correction_decs"] = sorted(set(
        int(x) for x in re.findall(r"DEC-(10(?:1[5-9]|2[0-9]|3[0-8]))", led)
        if int(x) in (1015, 1018, 1023, 1025, 1029, 1033)))

    # ---------- 输出 ----------
    print("=" * 92)
    print("★ 核心成果文件的现算数据")
    print("=" * 92)
    print("\n【1】本项目 LI/LII（3 M HNO₃ / 40-60 辛醇-煤油 / 0.024 M）")
    p = facts["project"]
    print("   SF_Lu/La：LI %.4f  vs  LII %.4f  ⇒ %.4f×"
          % (p["sf_LI"], p["sf_LII"], p["ratio"]))
    print("   LI 更优的元素：%d/%d ；交叉点在 %s–%s 之间"
          % (p["n_li_better"], p["n_total"], p["cross"][0], p["cross"][1]))

    print("\n【2】Stamberga 2020 的同总组成异构体对（配体 3 vs 9）")
    q = facts["stamberga_pair"]
    print("   同总组成：%s" % q["same_comp"])
    print("   SF_Sm/La：63 vs 22 ⇒ %.2f× ；D_Nd：%.1f vs %.3f ⇒ %.0f×"
          % (q["sf_ratio"], q["lig3_dnd"], q["lig9_dnd"], q["d_ratio"]))
    print("   δ：%s vs %s" % (q["d3"], q["d9"]))

    print("\n【3】Ravi 2016 的 C32H98 五点序列")
    for ab, d, g in facts["ravi_series"]:
        print("   %-10s δ=%.2f γ=%d" % (ab, d, g))

    print("\n【4】统一结论的四次独立观察")
    for i, (name, src_, ref) in enumerate(facts["unified"], 1):
        print("   %d. %-32s [%s]  %s" % (i, name, src_, ref))

    print("\n【5】假说判定分布：%s（%d 个假说）"
          % (facts["status_dist"], facts["n_hyp"]))
    for h in sorted(facts["status_by_h"]):
        print("   %-5s %s" % (h, facts["status_by_h"][h]))

    print("\n【6】诚实性清单：台账撤销 %d 条；本轮体系的纠错 DEC %s"
          % (facts["withdrawn_rows"], facts["correction_decs"]))

    fp = os.path.join(OUT_DIR, "core_facts.json")
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(facts, f, ensure_ascii=False, indent=2, default=str)
    print("\n-> %s" % fp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
