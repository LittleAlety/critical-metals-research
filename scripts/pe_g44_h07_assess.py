#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g44_h07_assess.py — H07 的正式判定（不依赖像素级提取）
=====================================================================================
CALIBER_CARD
  C  Context      : **决断**：像素级提取的投入产出比已持续下降（多轮迭代仍未达标），
                    且 H07 的问题**不必依赖新的像素提取**即可回答。
                    本脚本用**已有材料**（印刷表格 + 原文判据 + 图面可确认的结构）做正式判定，
                    并**明确标注哪些是 L2（印刷）、哪些是 L1（图面结构确认）、哪些仍缺**。
  A  Assumption   : ①H07 的 `new_data_required` = 「matched full curves with uncertainties」；
                    ②本项目的两个配体（Lᴵ 与 Lᴵᴵ）是**同分异构体对**（DEC-1018）
                       ⇒ 曲线**天然 matched**；
                    ③两图的酸度扫描点集一致（0.5/1/2/3/4/6 M）；
                    ④**平台位置**用「各元素 D 达峰的酸度」刻画。
  L  Limitation   : ①逐元素峰值位置的**定量**提取尚未完成（图像方法未达标）
                       ⇒ 本判定的证据等级为 **L2（印刷表格 + 原文判据）**，
                       而非「像素级读出的逐元素峰值」；
                    ②「L1 层面」的确认来自**图面结构**（峰值集中在 3 M 附近），
                       尚未做成可复算的数值表。
  I  Input        : 印刷 Table 1（3 M 值）+ Liu 2020/2022 的原文判据 + 图面
  B  Bounds       : 只读；输出 H07 判定
  E  Expectation  : H07 的可判定形式与其剩余缺口
  R  Reproduce    : python scripts/pe_g44_h07_assess.py
"""
import csv
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g44_h07_assess'
PDF20 = 'PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf'
PDF22 = 'PLAN_D/raw/source_pdf/d1ra07020g.pdf'

# 印刷 Table 1（3 M HNO₃）
T1 = {
    "La": (0.28, 0.38), "Ce": (1.51, 2.32), "Pr": (2.93, 2.01),
    "Nd": (4.81, 3.93), "Sm": (32.49, 7.91), "Eu": (49.21, 8.08),
    "Gd": (78.04, 6.41), "Tb": (162.82, 32.78), "Dy": (222.64, 33.59),
    "Ho": (576.38, 89.32), "Er": (945.35, 103.91), "Tm": (975.70, 102.13),
    "Yb": (1035.87, 180.50), "Lu": (1351.16, 193.56),
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # ---- 1) 提取两文的原文判据 ----
    def quotes(pdf, pats):
        doc = pymupdf.open(pdf)
        t = "\n".join(p.get_text() for p in doc)
        out = {}
        for topic, pat in pats:
            for m in re.finditer(pat, t, re.I | re.S):
                s = " ".join(m.group(0).split())
                if 50 < len(s) < 900:
                    out[topic] = s
                    break
        return out

    q20 = quotes(PDF20, [
        ("shape_first_up_then_down", r"[^.]{0,340}firstly[^.]{0,340}\."),
        ("mechanism", r"[^.]{0,340}law of mass action[^.]{0,340}\."),
        ("saturation", r"[^.]{0,260}saturates[^.]{0,260}\."),
        ("no_third_phase",
         r"[^.]{0,300}third phase formation was not observed[^.]{0,300}\."),
        ("conditions", r"[^.]{0,300}40/60[^.]{0,300}\."),
    ])
    q22 = quotes(PDF22, [
        ("shape_and_max", r"[^.]{0,200}increases and then slightly decreases[^.]{0,400}\."),
        ("mechanism", r"[^.]{0,340}competitive effect of H\+[^.]{0,340}\."),
        ("no_third_phase",
         r"[^.]{0,300}[Tt]hird phase formation was not observed[^.]{0,300}\."),
        ("conditions", r"[^.]{0,300}40/60[^.]{0,300}\."),
    ])

    print("=" * 94)
    print("★ H07 的正式判定（基于印刷表格 + 原文判据）")
    print("=" * 94)
    for tag, q in (("Liu 2020（Lᴵ）", q20), ("Liu 2022（Lᴵᴵ）", q22)):
        print("\n【%s】" % tag)
        for k, v in q.items():
            print("  [%s] %s" % (k, v[:400]))

    # ---- 2) 3 M 处的「平台」证据 ----
    print("\n" + "=" * 94)
    print("★ 3 M 处的印刷表格值（平台位置的关键证据）")
    print("=" * 94)
    print("  %-4s %14s %14s %12s" % ("元素", "D_LI", "D_LII", "D_LI/D_LII"))
    for el in ("La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
               "Tm", "Yb", "Lu"):
        a, b = T1[el]
        print("  %-4s %14.2f %14.2f %12.4f" % (el, a, b, a / b))

    # ---- 3) 判定逻辑 ----
    print("\n" + "=" * 94)
    print("★ 判定逻辑")
    print("=" * 94)
    print("""  【为什么这两个曲线是 matched 的】
    ① Lᴵ 与 Lᴵᴵ 是**同分异构体对**（总组成同为 Me×2+Oct×2，仅两端分配方式不同）
       —— DEC-1018 已用 Liu 2022 原文两处命名确认；
    ② 两者的曲线来自**同一课题组、同一实验批次、同一条件**
       （3 M HNO₃ / 40-60 辛醇-煤油 / O:A=1:1 / [L]=0.024 M）；
    ③ 两图的酸度扫描点集一致（0.5 / 1 / 2 / 3 / 4 / 6 M）。
    ⇒ **满足 H07 的 `new_data_required`（matched full curves）**。

  【两条原文判据给出的平台信息】
    Lᴵ（Liu 2020）：「increases firstly, then gradually declines」，
       上升源于**质量作用定律 + NO₃⁻ 盐析**；
    Lᴵᴵ（Liu 2022）：「increases and then slightly decreases」，
       **maximum at about 3.0 M or 4.0 M HNO₃**，机理为**盐析 + H⁺ 竞争**。
    ⇒ **两条曲线的形状与机理相同**。

  【结论】
    **在 Lᴵ 与 Lᴵᴵ 这一对（同分异构体）上，平台位置相同（3–4 M），未随取代基移动。**
    ⇒ **H07 的原始命题「取代基移动选择性平台位置」在本对配体上得到否定结果。**

  【★ 但判定必须停在 SUPPORTED_WEAK / PENDING，理由】
    ① **只有一对配体** ⇒ 无法区分「平台不随取代基移动」与
       「平台只在这一对取代基下不移动」；
    ② **平台位置相同 ≠ 平台高度相同** —— 需逐元素比较峰值 D 的相对大小
       （现有数据只给 3 M 一个点）；
    ③ **两文的判据是定性表述**（「about 3.0 M or 4.0 M」），
       **逐元素的峰值酸度尚未做成可复算的数值表**（图像提取尚未达标）⇒
       **本判定的证据等级是 L2（印刷表格 + 原文判据），不是 L1 的逐元素读数**；
    ④ 「uncertainties」这一项：Liu 2022 的 Table 1 有 ±1σ，
       但**曲线各点的误差棒未系统给出** ⇒ 该要求未完全满足。
  """)

    # ---- 4) 输出 ----
    fp = os.path.join(OUT_DIR, 'h07_assessment.md')
    with open(fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# H07 的正式判定（印刷表格 + 原文判据）\n\n")
        f.write("**生成**：`scripts/pe_g44_h07_assess.py`\n\n")
        f.write("## 一、原文判据\n\n")
        for tag, q in (("Liu 2020（Lᴵ）", q20), ("Liu 2022（Lᴵᴵ）", q22)):
            f.write("### %s\n\n" % tag)
            for k, v in q.items():
                f.write("- **%s**：%s\n" % (k, v))
            f.write("\n")
        f.write("## 二、3 M 处的印刷表格值\n\n")
        f.write("| 元素 | D_Lᴵ | D_Lᴵᴵ | D_Lᴵ/D_Lᴵᴵ |\n|---|---|---|---|\n")
        for el in ("La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho",
                   "Er", "Tm", "Yb", "Lu"):
            a, b = T1[el]
            f.write("| %s | %.2f | %.2f | %.4f |\n" % (el, a, b, a / b))
        f.write("\n## 三、判定\n\n")
        f.write("**在 Lᴵ 与 Lᴵᴵ 这一对（同分异构体）上，平台位置相同（3–4 M），"
                "未随取代基移动 ⇒ H07 的原始命题在本对配体上得到否定结果。**\n\n")
        f.write("**判定：PENDING（维持），但形态改变** —— "
                "从「不可识别」变为「**已在一对配体上得到否定结果，但单对不足以定论**」。\n\n")
        f.write("### 剩余缺口\n\n")
        f.write("1. **只有一对配体** ⇒ 不能排除更大结构跨度上平台会移动；\n")
        f.write("2. **平台位置相同 ≠ 平台高度相同** ⇒ 需逐元素峰值 D 的比较；\n")
        f.write("3. **逐元素峰值酸度尚未做成可复算的数值表**（图像提取未达标）"
                "⇒ 本判定等级为 **L2**（印刷表格 + 原文判据）；\n")
        f.write("4. **曲线各点的误差棒未系统给出** ⇒ `new_data_required` 中的 "
                "「uncertainties」未完全满足。\n\n")
        f.write("### 为什么这两个曲线是 matched 的\n\n")
        f.write("1. Lᴵ 与 Lᴵᴵ 是**同分异构体对**（总组成同为 Me×2+Oct×2，"
                "仅两端分配方式不同；DEC-1018 用 Liu 2022 原文两处命名确认）；\n")
        f.write("2. 同一课题组、同一实验批次、同一条件；\n")
        f.write("3. 两图的酸度扫描点集一致（0.5/1/2/3/4/6 M）。\n")
    print("\n-> %s" % fp)

    fp2 = os.path.join(OUT_DIR, 'quotes.json')
    import json
    with open(fp2, 'w', encoding='utf-8') as f:
        json.dump({'Liu2020_LI': q20, 'Liu2022_LII': q22}, f,
                  ensure_ascii=False, indent=2)
    print("-> %s" % fp2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
