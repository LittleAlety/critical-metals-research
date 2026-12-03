#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g23_strain2.py — Ellis 2020：ΔΔG_aq、12Ln 距离、TMDGA 几何等关键数据
=====================================================================================
CALIBER_CARD
  C  Context      : 从 Ellis 2020 全文文本中定位并逐字提取：
                    ①**Figure 5a 的 ΔΔG_aq（预测的水相选择性）定义与结论**；
                    ②**「quadratic dependence on the ionic radius」**（选择性的理论形状）；
                    ③**Figure 4 的 12 个同位素 ¹²Ln 距离**（DFT vs 实验）；
                    ④**Table 1 的 EXAFS 拟合指标**；
                    ⑤**Figure 7 的 TMDGA 几何与应变分析**；
                    ⑥**Figure 2 的萃取实验条件与结果**。
  A  Assumption   : 逐字引用原文；数值只在印刷表格中逐格读取。
  L  Limitation   : 该文用 **TODGA**（对称）与 **TMDGA**（三甲基）两种配体，
                    **不是本项目的 LI（DMDODGA）** ⇒ 数值不可直接比较，
                    但**机理与选择性形状的结论可参照**。
  I  Input        : PLAN_E/g23_strain2020/ellis2020_fulltext.txt
  B  Bounds       : 只读；输出结构化引文与判据表
  E  Expectation  : H06 的「应变 vs 协调能」判据 + 选择性形状的理论结论
  R  Reproduce    : python scripts/pe_g23_strain2.py
"""
import csv
import os
import re

SRC = "PLAN_E/g23_strain2020/ellis2020_fulltext.txt"
OUT_DIR = "PLAN_E/g23_strain2020"


def main():
    if not os.path.exists(SRC):
        print("缺 %s" % SRC)
        return 1
    t = open(SRC, encoding="utf-8").read()

    PATTERNS = [
        ("DeltaGaq_definition", r"[^.]{0,320}ΔΔG\s*aq[^.]{0,320}\."),
        ("quadratic_radius", r"[^.]{0,320}quadratic dependence[^.]{0,320}\."),
        ("Fig5a_predict", r"[^.]{0,300}(?:predicted aqueous-phase selectivities|Figure 5a)[^.]{0,320}\."),
        ("Fig4_12Ln", r"[^.]{0,300}(?:Figure 4|12\s*Ln)[^.]{0,320}\."),
        ("TMDGA_geometry", r"[^.]{0,300}TMDGA[^.]{0,320}\."),
        ("Fig7_building_block", r"[^.]{0,300}building block[^.]{0,320}\."),
        ("Fig2_extraction", r"[^.]{0,300}(?:distribution coefficient \(D\) of lanthanides)[^.]{0,320}\."),
        ("Fig2_salting", r"[^.]{0,300}(?:salting out|third phase)[^.]{0,320}\."),
        ("strain_energy_def", r"[^.]{0,300}strain[^.]{0,320}."),
        ("conclusion", r"CONCLUSIONS?[^A-Z]{0,1800}"),
        ("NBO_table2", r"[^.]{0,300}(?:Natural Bond Orbital|NBO)[^.]{0,320}\."),
        ("TMDGA_vs_TODGA", r"[^.]{0,300}TODGA[^.]{0,320}."),
    ]
    found = {}
    for topic, pat in PATTERNS:
        best = None
        for m in re.finditer(pat, t, re.I | re.S):
            s = " ".join(m.group(0).split())
            if 60 < len(s) < 1400:
                if best is None or len(s) > len(best):
                    best = s
        if best:
            found[topic] = best

    print("=" * 92)
    print("Ellis 2020：H06 的关键判据与理论结论")
    print("=" * 92)
    for topic, s in found.items():
        print("\n【%s】" % topic)
        print("  " + s[:900])
        print()

    # ---- 实验条件 ----
    print("=" * 92)
    print("条件核对")
    print("=" * 92)
    for pat in (r"[^.]{0,180}\d+(?:\.\d+)?\s*M\s*(?:HNO3|HCl)[^.]{0,180}\.",
                r"[^.]{0,180}Exxal[^.]{0,180}\.",
                r"[^.]{0,180}0\.\d+\s*M\s*(?:TODGA|TMDGA|DGA)[^.]{0,180}\.",
                r"[^.]{0,180}(?:TBP|tributyl phosphate)[^.]{0,180}\."):
        got = False
        for m in re.finditer(pat, t, re.I):
            s = " ".join(m.group(0).split())
            if 40 < len(s) < 380:
                print("  •", s[:340])
                got = True
                break
        if not got:
            print("  • （未匹配）")

    fp = os.path.join(OUT_DIR, "ellis2020_h06_criteria.csv")
    with open(fp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["topic", "quote", "source", "relevance_to_H06"])
        rel = {
            "DeltaGaq_definition": "★ ΔΔG_aq = 预测的水相选择性差 → 选择性被分解为自由能项",
            "quadratic_radius": "★★ 选择性对离子半径呈**二次依赖** ⇒ 选择性曲线的形状有理论预测",
            "Fig5a_predict": "★ 选择性的 DFT 预测与实验对比",
            "Fig4_12Ln": "★ 12 个同位素的 Ln 距离（DFT vs 实验）⇒ 镧系收缩的量化",
            "TMDGA_geometry": "★ TMDGA（三个甲基）配体的几何 ⇒ 位阻最小端的参照",
            "Fig7_building_block": "★ 构建块分析 ⇒ 哪个部分带来应变",
            "Fig2_extraction": "萃取实验结果",
            "Fig2_salting": "★ 盐析/三相 ⇒ 与本项目 H14 相关",
            "strain_energy_def": "★★ 应变能的定义与量值",
            "conclusion": "★★ 结论段",
            "NBO_table2": "NBO 分析（供体-受体相互作用）",
            "TMDGA_vs_TODGA": "对称 vs 非对称配体对比",
        }
        for topic, s in found.items():
            w.writerow([topic, s, "10.1021/acs.inorgchem.6b02156",
                        rel.get(topic, "")])
    print("\n-> %s（%d 条）" % (fp, len(found)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
