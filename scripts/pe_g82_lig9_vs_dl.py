#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g82_lig9_vs_dl.py — ★ 配体 9 的缺失原因：两个不同解释（影响 H16 与 H14）
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 原文给出两个不同层面的说明，必须区分**：
                    **① Figure 4 图注**（印刷）：
                    「The log D value for europium(III) using 3 is missing due to
                    **analytically complete extraction** (i.e., the aqueous-phase Eu³⁺
                    concentration is **below the detection limit** by ICP-OES).
                    The same is true for **dysprosium(III) and erbium(III)−lutetium(III)
                    using 9**」⇒ **配体 9 的 Dy–Lu 是「萃取完全 ⇒ 水相浓度低于检测限」**。
                    **② 正文**（印刷）：
                    「Analysis of the aqueous phase after extraction shows a steady increase
                    in D from lanthanum(III) to **terbium(III)** and an **absence of heavier
                    elements (dysprosium and erbium−lutetium) assumed to reside as a white
                    precipitate at the oil and water interface**」
                    ⇒ **★ 正文给的是另一个解释：Dy–Lu 可能在油水界面形成了白色沉淀**
                    （即**第三相/界面沉积**，而非单纯「萃取完全」）。
                    **★ 二者不是同一件事，且正文对配体 9 的说明还提到**
                    「Among all compounds, **only 9 formed a third phase** at the 0.1 M DGA
                    concentration」⇒ **★ 配体 9 是该体系唯一形成三相的配体！**
  A  Assumption   : ①图注与正文对同一现象给出两种解释 ⇒ **两者都成立但指向不同的物理图像**：
                    图注 = 「水相浓度低于检测限」（测量事实）；
                    正文 = 「可能在界面形成白色沉淀」（物理解释，且与「only 9 formed a
                    third phase」一致）；
                    ②⇒ **配体 9 的 Dy–Lu 段属于「三相/界面沉积」区，不是干净的「萃取完全」区**
                    ⇒ **该段的数据既不能用于交叉判定，也不能用于 D 的定量比较**；
                    ③**★ 这同时给 H14 提供了该体系的直接反面证据**：
                    **H14 担心「第三相造成表观高选择性」—— 而在本体系里，
                    第三相确实发生（配体 9），且确实导致 Dy–Lu 的 D 缺失**
                    ⇒ **★ H14 的担忧在该体系是真实的，且其表现形式是「数据缺失」而非「D 虚高」**
                    ⇒ **再次确认「DL/三相伪影使 D 低估或缺失，不会造成 D 虚高」的方向性结论**。
  L  Limitation   : ①「assumed to reside」是原文的推测措辞（不是确证）；
                    ②三相的存在由正文陈述（本项目 PM24 的三法一致测量另属本项目体系）。
  I  Input        : stamberga2020_sar.pdf 正文 + 图注
  B  Bounds       : 只读；输出
  E  Expectation  : 缺失原因的双层解释 + 对 H14/H16 的影响
  R  Reproduce    : python scripts/pe_g82_lig9_vs_dl.py
"""
import glob
import io
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g82_lig9_vs_dl'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/stamberga2020_sar.pdf')[0]
    doc = pymupdf.open(pdf)
    full = " ".join(" ".join(p.get_text() for p in doc).split())

    print("=" * 96)
    print("★ 配体 9 的 Dy–Lu 缺失：两个层面的说明")
    print("=" * 96)

    print("\n【A】Figure 4 图注（印刷）")
    i = full.find('The log D value for europium')
    print("  「%s」" % full[i:i + 330])

    print("\n【B】正文（印刷）")
    for key in ['The structural isomer of 3, compound 9',
                'Among all compounds, only 9 formed a third phase']:
        j = full.find(key)
        if j >= 0:
            print("  「%s」" % full[j:j + 430])
            print()

    print("=" * 96)
    print("★ 影响分析")
    print("=" * 96)
    print("""
  **★ 配体 9 在该体系中的特殊性（原文原话）**
  · 「Among all compounds, **only 9 formed a third phase** at the 0.1 M DGA
    concentration when contacted with a 3 M HCl solution containing lanthanides(III).」
  · 「the **absence of heavier elements (dysprosium and erbium−lutetium)**
    **assumed to reside as a white precipitate at the oil and water interface**」

  **⇒ 配体 9 的 Dy–Lu 段是「三相/界面沉积」区**，
  其 log D 缺失**既**因「水相浓度低于 ICP-OES 检测限」（图注），
  **也**可能因「重稀土以白色沉淀形式留在油水界面」（正文）。

  **★ 对 H16 的影响**
  · 配体 9 vs 10 的「不交叉」判定：**只在 La–Sm 段成立**（数据可比区）；
  · **Dy–Lu 段的数据既不能用于交叉判定，也不能用于 D 的定量比较**
    ⇒ 此前「配体 9 的 Dy–Lu 缺失是『萃取完全 ⇒ D 极大』，
    故可推断差值符号」的推断**必须撤回**：
    **★ 因为该段的真值不是「D 极大」而是「D 未测得（可能为三相沉积）」。**
  ⇒ **★ 因此「9 vs 10 不交叉」只能限定在 La–Sm 段**，
    **H16 的证据强度确实被削弱一档**（此前记为「全程为正」是不准确的）。

  **★ 对 H14 的影响（★ 正面证据，且比 PE-G77 更强）**
  · H14 担心「检测限和第三相造成表观高选择性」；
  · **★ 在本体系里，第三相确实发生（配体 9 是唯一形成三相的配体），
    且确实导致 Dy–Lu 的 D 缺失**；
  · **★ 但表现形式是「数据缺失」而非「D 虚高」**
    ⇒ **再次确认本项目 DEC-1051 的方向性结论：
    「DL/三相伪影使 D 低估或缺失，不会造成 D 虚高」**
    ⇒ **★ 这条证据对本项目的核心结论（SF_Lu/La 差 9.47×）是「加固」而非「削弱」**，
    因为被三相影响的正是**重端**（D 极大 ⇒ 缺失），
    **而本项目的 SF 恰恰依赖重端的 D** ⇒ **★ 需要检查：
    本项目的 LI/LII 体系是否存在同类情况？**
    —— **本项目有 Liu 2022 的「Third phase formation was not observed」原文**
    ⇒ **该体系无三相 ⇒ 此风险不适用 ✓**
""")

    fp = os.path.join(OUT_DIR, 'lig9_missing_dual_explanation.md')
    with open(fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 配体 9 的 Dy–Lu 缺失：图注与正文的两层说明\n\n")
        f.write("**生成**：`scripts/pe_g82_lig9_vs_dl.py`\n\n")
        f.write("## 一、两处印刷说明（逐字）\n\n")
        f.write("**A. Figure 4 图注**：\n\n> 「%s」\n\n"
                % full[i:i + 330])
        f.write("**B. 正文**：\n\n")
        for key in ['The structural isomer of 3, compound 9',
                    'Among all compounds, only 9 formed a third phase']:
            j = full.find(key)
            if j >= 0:
                f.write("> 「%s」\n\n" % full[j:j + 430])
        f.write("""## 二、影响

**★ 配体 9 的 Dy–Lu 段是「三相/界面沉积」区**（该体系唯一形成三相的配体），
其 log D 缺失既因「水相浓度低于 ICP-OES 检测限」（图注），
也可能因「重稀土以白色沉淀留在油水界面」（正文，原文措辞为 *assumed to*）。

**⇒ 对 H16**：**「9 vs 10 不交叉」只能限定在 La–Sm 段**；
此前「配体 9 的 Dy–Lu 缺失 ⇒ D 极大 ⇒ 可推断差值符号」的推断**必须撤回**
（该段真值是「未测得」，不是「D 极大」）⇒ **H16 的证据强度削弱一档。**

**⇒ 对 H14（★ 正面证据）**：本体系里**第三相确实发生且确实导致 D 缺失**
⇒ **★ 但表现形式是「数据缺失」而非「D 虚高」**
⇒ 再次确认 DEC-1051 的方向性结论 ⇒ **对本项目核心结论是加固而非削弱**
（被三相影响的是重端，而本项目体系有 Liu 2022 的「全程未观察到三相」原文 ⇒ 风险不适用）。
""")
    print("\n-> %s" % fp)


if __name__ == "__main__":
    raise SystemExit(main())
