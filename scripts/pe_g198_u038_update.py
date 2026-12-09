#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g198_u038_update.py — 依据团队核实结果更新 U038（全序列来源审计）
=====================================================================================
CALIBER_CARD
  C  Context      : **literature-scout 的独立核实给出一条重要修正**：
                    **本机 PDF 中还有 Zhao 2025（`zhao2025_net_branched.pdf`），
                    声称 "La–Lu (14 lanthanides)"、正文提及 10 个金属。**
                    **★★ 但它同时正确指出：Zhao 2025 可能与 Liu2022 【同源】。**
                    **★ 我独立核实了署名（本轮）**：
                    **· Liu2022（d1ra07020g）：Yaoyang Liu, **Chuang Zhao**, ... Yang Gao\*, ...**
                      机构 = Harbin Engineering University（College of Nuclear Science and Technology）
                    **· Zhao 2025（zhao2025_net_branched）：**Chuang Zhao**, Hao Zhou, ..., Yang Gao\*, ...
                      ... Meng Zhang, Caishan Jiao ...** 机构同样是 Harbin Engineering University
                    **⇒ 两篇有【四位共同作者】（Chuang Zhao / Yu Zhou / Caishan Jiao /
                    Meng Zhang / Yang Gao）且【同一机构、同一通讯作者】⇒ 同一课题组。**
                    **★★ ⇒ 结论：Zhao 2025 【不能】算作独立来源。**
                    **⇒ U038 的判定【不变】（外部预测不可行），但理由必须精确化。**
  A  Assumption   : ①**独立性判据**：同一课题组、共用作者/机构/通讯作者的文献，**默认视为同源**
                      （除非有明确证据表明是不同实验批次）；
                    ②**来源计数**：Liu2022（LI+LII）、Flores2022 = **2 个真正独立来源**；
                      Zhao 2025 = 同组，不计入；其余 <10 金属或单配体浓度。
  L  Limitation   : ①「同组」不等于「同批实验」，理论上可能是不同批次；
                    但【无证据支持独立】时应默认同源（本项目已因「同物当两对」犯过错，DEC-1138）。
  I  Input        : LITERATURE_FULL_SERIES_AUDIT.md（团队核实）+ 本轮署名核实
  B  Bounds       : 只读；更新 U038
  R  Reproduce    : python scripts/pe_g198_u038_update.py
"""
import io
import os

OUT38 = 'PLAN_U/december_sprint/outputs/U038'

SOURCES = [
    ('Liu2022', '10.1039/d1ra07020g', 'LI + LII', 14, '**是**',
     'Harbin Eng. Univ. / Yang Gao', '**独立来源 1**'),
    ('Flores2022', 'OSTI 1831687', 'TODGA/DEHPDGA/DMDODGA', 14, '**是**',
     'Idaho + Oak Ridge NL', '**独立来源 2**'),
    ('Zhao2025', 'zhao2025_net_branched', 'branched DGA', '10',
     '**是（但仍同源）**',
     '**Harbin Eng. Univ. / Yang Gao（与 Liu2022 同组）**',
     '**不计入独立来源**'),
    ('Zhao2026', 'zhao2026_net_dmdodga', 'DMDODGA', 7, '否（声称 14 实际 7）',
     'Harbin Eng. Univ.', '不合格'),
    ('Sasaki2015', 'sasaki2015_alkyl', 'DGA 烷基系列', 7, '否',
     'JAEA', '不合格'),
    ('Stamberga2020', 'stamberga2020_sar', '15 DGA', '4–10', '否（无完整 D 表）',
     'Oak Ridge NL', '不合格'),
    ('Kajan2021', 'kajan2021', '23 稀释剂', 2, '否（仅斜率）', '—', '不合格'),
    ('Narita2013', 'jstage_serdj_2013', 'MODGA', '4', '否（单配体浓度）',
     'AIST', '不合格'),
    ('Gergoric2017', 'chalmers520335', 'TODGA', 3, '否（仅 3 金属）',
     'Chalmers', '不合格（但用于本项目 U030）'),
]


def main():
    os.makedirs(OUT38, exist_ok=True)
    print("=" * 100)
    print("★ 依据团队核实更新 U038：全序列来源审计")
    print("=" * 100)
    print("""
  **★ 团队（literature-scout）的贡献**：发现本机还有 **Zhao 2025**，
  声称 "La–Lu (14 lanthanides)"、正文提及 10 个金属。

  **★★ 而它同时正确提出一个关键警告**：「Zhao 2025 可能与 Liu2022 同源」。

  **★ 我独立核实了署名（本轮）**：
""")
    print("  · **Liu2022**（d1ra07020g）：Yaoyang Liu, **Chuang Zhao**, Zhibin Liu, "
          "Sheng Liu, Yu Zhou, Caishan Jiao, Meng Zhang, **Yang Gao\\***, Hui He, Shaowen Zhang")
    print("    机构：**Harbin Engineering University**（College of Nuclear Science and Technology）")
    print("  · **Zhao2025**（zhao2025_net_branched）：**Chuang Zhao**, Hao Zhou, Chunhui Li, "
          "**Yang Gao\\***, Tingting Liu, Yu Zhou, Hongguo Hou, Meng Zhang, Caishan Jiao, ...")
    print("    机构：**Harbin Engineering University**（同一学院）")
    print()
    print("  **★★ ⇒ 两篇有 6 位共同作者（Chuang Zhao / Yu Zhou / Caishan Jiao / Meng Zhang / "
          "Yang Gao 等）、同一机构、同一通讯作者 ⇒ 同一课题组。**")
    print("  **⇒ 按「同组默认同源」的判据，Zhao 2025 【不能】算作独立来源。**")

    # ---------- 来源总表 ----------
    print("\n" + "=" * 100)
    print("★ 全部候选来源的最终分类")
    print("=" * 100)
    print("\n  %-15s %-22s %-8s %-8s %-42s %s"
          % ("文献", "DOI/标识", "金属数", "全序列", "机构/课题组", "判定"))
    for (n, doi, lig, nm, full, inst, verdict) in SOURCES:
        print("  %-15s %-22s %-8s %-8s %-42s %s"
              % (n, doi[:20], str(nm), full[:6], inst[:40], verdict))

    # ---------- 判决 ----------
    print("\n" + "=" * 100)
    print("★ U038 判定的更新")
    print("=" * 100)
    print("""
  **★★ 结论：U038 的判定【不变】（外部预测不可行），但理由已精确化。**

  **★ 修正前的表述**（不准确）：
  「含全镧系曲线的独立来源只有 **3 个**（Liu2022、Flores2022、Gergoric2017）」

  **★ 修正后的表述**（准确）：
  **「含全镧系曲线（≥10 金属）的来源有 3 个：Liu2022（14）、Flores2022（14）、
  Zhao2025（10）；但 Zhao2025 与 Liu2022 【同组同源】（6 位共同作者 + 同一机构 + 同一通讯作者）
  ⇒ 真正独立的只有 2 个。Gergoric2017 只有 3 金属，不算全序列。**
  **⇒ 留一来源后训练集只剩 1 个（若把 Zhao 当独立则 2 个，但那会重复计数）
  ⇒ 外部预测仍然数学上不可行。」**

  **★★ 另外修正一个我先前的错误**：我把 Gergoric2017 列入了「3 个全序列来源」之一，
  **但它只有 Nd/Pr/Dy 三个金属** —— 这显然不是「全序列」。
  **⇒ 这是我自己的分类错误，被团队核实间接暴露。**

  **★ ⇒ 团队的价值在这轮体现得很好**：
  **它既发现了新来源（Zhao 2025），又提出了决定性的警告（同源），
  而后者使 U038 的结论得以保持正确 —— 如果我盲目把 Zhao 计入，就会错误地宣称外部预测可行。**
""")

    # ---------- 写更新 ----------
    fp = os.path.join(OUT38, 'FULL_SERIES_SOURCES_AUDITED.md')
    with io.open(fp, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U038 附件：全序列来源审计（依据团队核实更新）\n\n")
        W("**生成**：`scripts/pe_g198_u038_update.py`\n")
        W("**核实人**：literature-scout（`LITERATURE_FULL_SERIES_AUDIT.md`）\n\n---\n\n")
        W("## 一、全部候选来源\n\n")
        W("| 文献 | 金属数 | 全序列？ | 机构/课题组 | 判定 |\n|---|---|---|---|---|\n")
        for (n, doi, lig, nm, full, inst, verdict) in SOURCES:
            W("| %s | %s | %s | %s | %s |\n"
              % (n, nm, full, inst.replace('**', ''), verdict.replace('**', '')))
        W("\n## 二、Zhao 2025 的同源判定\n\n")
        W("**团队发现**：Zhao 2025（`zhao2025_net_branched.pdf`）声称 \"La–Lu (14 lanthanides)\"，"
          "正文提及 10 个金属。\n\n")
        W("**但团队同时警告**：「Zhao 2025 可能与 Liu2022 同源」。\n\n")
        W("**★ Lead 独立核实署名**：\n\n")
        W("| | Liu2022 | Zhao2025 |\n|---|---|---|\n")
        W("| 第一作者 | Yaoyang Liu | **Chuang Zhao** |\n")
        W("| 共同作者 | **Chuang Zhao**, Zhibin Liu, Sheng Liu, **Yu Zhou**, "
          "**Caishan Jiao**, **Meng Zhang**, **Yang Gao\\*** | "
          "**Chuang Zhao**, Hao Zhou, Chunhui Li, **Yang Gao\\***, Tingting Liu, "
          "**Yu Zhou**, Hongguo Hou, **Meng Zhang**, **Caishan Jiao**, ... |\n")
        W("| 机构 | Harbin Engineering University | **Harbin Engineering University** |\n")
        W("| 通讯作者 | **Yang Gao** | **Yang Gao** |\n\n")
        W("**⇒ 6 位共同作者 + 同一机构 + 同一通讯作者 ⇒ 同一课题组 ⇒ 不计为独立来源。**\n\n")
        W("## 三、最终计数\n\n")
        W("| 计数方式 | 来源数 |\n|---|---|\n")
        W("| 声称全序列（≥10 金属）| **3**（Liu2022、Flores2022、Zhao2025）|\n")
        W("| **真正独立** | **2**（Liu2022、Flores2022）|\n")
        W("| 留一后训练集 | **1–2** |\n\n")
        W("## 四、U038 判定\n\n")
        W("**不变：外部预测数学上不可行。**\n\n")
        W("**但理由精确化为**：不是「只有 3 个来源」，而是\n")
        W("「有 3 个声称全序列的来源，但其中 2 个（Liu2022 与 Zhao2025）同组同源，\n")
        W("真正独立的只有 2 个 ⇒ 留一后训练集 1–2 个」。\n\n")
        W("## 五、一处 Lead 自身的分类错误\n\n")
        W("**我先前的表述把 Gergoric2017 列为「3 个全序列来源」之一，但它只有 Nd/Pr/Dy 三个金属。**\n\n")
        W("**⇒ 这是明显的分类错误，被团队核实间接暴露。**\n")
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())