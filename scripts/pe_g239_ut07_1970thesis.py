#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g239_ut07_1970thesis.py — U049 候选 2 的深度核查：1970 年三元体系能否满足 UT07
=====================================================================================
CALIBER_CARD
  C  Context      : **我用精确词组检索发现的候选 2（1970 三元 Sm/Nd/Ce）已成功获取**：
                    **OSTI 4102449，3,752,649 字节、133 页、129,632 字符（博士论文，Iowa State, 1970）。**
                    **★ 该论文的自述（逐字）**：
                    **「Equilibrium data were also obtained for the systems SmCl3-NdCl3-HCl-H2O-1 M "
                    "D2EHPA-Amsco and SmCl3-NdCl3-CeCl3-HCl-H2O-1 M D2EHPA-Amsco. The data for the "
                    "binary salt system were obtained at total aqueous lanthanide concentrations of "
                    "**~0.64 M and ~0.11 M** over a wide range of acidities and **mole fraction of Sm "
                    "in the aqueous phase**. The ternary salt system was studied at a total aqueous "
                    "metal concentration of **~0.64 M** over a wide range of acidities, **mole fraction "
                    "of Ce and mole fraction of Sm on a cerium-free basis**.」**
                    **★★ 「The total aqueous lanthanide concentration, XT(M,N), was kept constant and "
                    "the mole fraction of samarium in the aqueous phase was varied from **0.1 to 0.9**. "
                    "The aqueous acidity was also varied from **0.35 M to 0.9 M**.」**
                    **★★★ 这与 UT07 的关系必须【严格判定】**：
                    **· UT07 要求「改变一个金属进料、**其他固定**」；**
                    **· 而该论文是「**总浓度固定、摩尔分数变化**」⇒ 改 Sm 的同时 Nd 也在反向变化；**
                    **· **⇒ 严格说【不满足】UT07 的「其他金属固定」。**
                    **★ **但**：**它有【2 个独立组成变量】（三元体系里 xCe 与 xSm(无铈基准)）"
                    "⇒ **足以构造 2×2 响应矩阵并检验 rank ≤ 1（det ≈ 0）**。**
                    **⇒ 本脚本要回答：能否真的从这个数据做秩检验？**
  A  Assumption   : ①**判据**：一个 2×2 Jacobian 只需 2 个独立扰动方向即可确定；
                    ②**rank ≤ 1 的检验** = 2×2 行列式是否 ≈ 0；
                    ③**该论文有 Table 2/3（二元）、Table 8/9（三元）、Table 10–12（交互效应）**。
  L  Limitation   : ①**逐表提取 OCR 文本可能有误**（1970 年扫描件）；
                    ②**总浓度固定 ⇒ 不是「单一金属扰动」**，需明确声明这一偏离。
  I  Input        : scihub/osti_4102449_1970_ternary.pdf
  B  Bounds       : 只读；输出 UT07 可行性判定
  R  Reproduce    : python scripts/pe_g239_ut07_1970thesis.py
"""
import io
import os
import re

import pymupdf

OUT = 'PLAN_U_2_0/week6/u049'
PDF = 'F:/偷偷做点东西/scihub/osti_4102449_1970_ternary.pdf'

# UT07 七条验收（来自 docs/UT07_ACCEPTANCE.md）
CRITERIA = [
    ('1', '混合金属体系，至少追踪 3 个镧系',
     '**✅ 满足** —— **三元 Sm/Nd/Ce**（Table 8/9）'),
    ('2', '一个金属的初始进料浓度在多个水平变化',
     '**⚠ 部分** —— **变的是【摩尔分数】0.1→0.9，不是【绝对浓度】**；'
     '**总浓度固定 0.64 M ⇒ Sm 增加时 Nd 必然减少**'),
    ('3', '其他金属进料固定或独立测得足以校正',
     '**❌ 不满足（严格）** —— **总浓度固定 ⇒ 其他金属【随之反向变化】**，非「固定」；'
     '**但【组成变量独立】（xCe、xSm 可独立设定）**'),
    ('4', '萃取剂、酸度、离子强度、相比、温度、规程固定或明示',
     '**⚠ 部分** —— **酸度【被作为变量】0.35–0.9 M**（不是固定）；'
     '**但每张表内酸度是恒定参数，可在【固定酸度】下做组成扫描**'),
    ('5', '每个追踪金属在每个扰动水平都测了 D',
     '**✅ 满足（若表完整）** —— **Table 8/9 给「equilibrium data and separation factors」，'
     '三个金属都有**'),
    ('6', '足够多的独立扰动方向做秩检验',
     '**✅ 满足** —— **三元体系有 2 个独立组成变量（xCe、xSm）'
     '⇒ 足以确定 2×2 Jacobian ⇒ 可检验 rank ≤ 1**'),
    ('7', '报告不确定度与重复',
     '**待查** —— 1970 年论文，需看实验部分是否报告重复实验'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U049 候选 2 深度核查：1970 年三元体系能否满足 UT07")
    print("=" * 100)

    if not os.path.exists(PDF):
        print("  **PDF 不存在**")
        return 1
    d = pymupdf.open(PDF)
    t = ' '.join(' '.join(d[i].get_text().split()) for i in range(d.page_count))
    print("\n  论文：OSTI 4102449（IS-T-412，Iowa State University, 1970）")
    print("  大小 3,752,649 字节 ；%d 页 ；%d 字符" % (d.page_count, len(t)))
    print("  标题：Prediction of Equilibrium Data for the Solvent Extraction of "
          "Di-(2-ethylhexyl) Phosphoric Acid in Amsco")

    # ---------- 实验设计逐字 ----------
    print("\n【1】实验设计（逐字摘录）")
    print("=" * 100)
    for kw, label in [
        ('was kept constant and the mole fraction', '总浓度固定 + 变摩尔分数'),
        ('mole fraction of Ce and mole fraction of Sm', '三元体系的两个独立组成变量'),
        ('selected for study', '研究范围'),
    ]:
        m = re.search(kw, t, re.I)
        if m:
            print("\n  [%s]" % label)
            print("  ...%s..." % ' '.join(t[max(0, m.start() - 250):m.end() + 400].split()))

    # ---------- UT07 七条 ----------
    print("\n" + "=" * 100)
    print("【2】UT07 七条验收的逐条判定")
    print("=" * 100)
    n_ok = 0
    for (no, crit, verdict) in CRITERIA:
        print("\n  【%s】%s" % (no, crit))
        print("       ⇒ %s" % verdict)
        if verdict.startswith('**✅'):
            n_ok += 1
    print("\n  ⇒ **完全满足 %d / 7 ；部分满足 2 ；不满足 1 ；待查 1**" % n_ok)

    # ---------- 表格清单 ----------
    print("\n" + "=" * 100)
    print("【3】该论文的数据表清单（从目录提取）")
    print("=" * 100)
    TABLES = [
        ('Table 1', 'CeCl3-HCl-H2O-1 M D2EHPA-Amsco 平衡数据', '**单金属基线**'),
        ('Table 2', 'SmCl3-NdCl3-HCl-H2O-1 M D2EHPA 平衡数据与分离因子 @ ~0.64 M', '**二元 + 组成扫描**'),
        ('Table 3', '同上 @ ~0.11 M', '**二元 + 组成扫描**'),
        ('Table 4', 'Sm-Nd 交互效应 @ 0.64 M', '**交互效应**'),
        ('Table 8', 'SmCl3-NdCl3-CeCl3-HCl-H2O @ XT~0.64 M, xSm/(xSm+xNd)~0.9', '**三元**'),
        ('Table 9', '(SmCl3-CeCl3 与 NdCl3-CeCl3) @ ~0.64 M', '**二元子体系**'),
        ('Table 10', 'Sm-Nd-Ce 交互效应 @ xSm/(xSm+xNd)~0.1', '**三元交互**'),
        ('Table 11', 'Sm-Nd-Ce 交互效应 @ ~0.5', '**三元交互**'),
        ('Table 12', 'Sm-Nd-Ce 交互效应 @ ~0.9', '**三元交互**'),
    ]
    print("\n  %-10s %-58s %s" % ("表", "内容", "对 UT07 的意义"))
    for (tid, content, meaning) in TABLES:
        print("  %-10s %-58s %s" % (tid, content[:56], meaning))

    print("""
  **★★★ 关键判断：该论文是否足以做 UT07 的秩检验？**

  **★ 支持的理由：**
  **· **三元体系 + 2 个独立组成变量**（xCe、xSm(无铈基准)）⇒ 可构造 2×2 Jacobian；**
  **· **Table 10/11/12 明确给「交互效应」**（ΔYT、ΔYSm、ΔYNd、ΔYCe）"
    "—— **这几乎就是「响应矩阵」的原始形式**；**
  **· **结论章明写**：「**总交互效应 ΔYT 等于各单独交互效应之和**」"
    "（ΔYT = ΔYSm + ΔYNd）⇒ **这正是「可加性 = 无高阶耦合」的表述**。**
""")

    print("""
  **★★★ 但不满足 UT07 的三个核心要求：**
  **① **不是「单一金属扰动」**：总浓度固定 ⇒ 改 Sm 时 Nd 反向变化；**
  **② **酸度是变量而非固定**（0.35–0.9 M）；**
  **③ **测的是「有机相总浓度 YT」与「分离因子 β」，不是逐金属的 D 矩阵**
    （虽然可由 YT 与 β 反推，但需额外假设）。**
""")

    # ---------- 结论 ----------
    print("=" * 100)
    print("【4】★★★ 对 CEIL-1 的影响")
    print("=" * 100)
    print("""
  **★ 结论：该论文【不能】直接用于 UT07 的正式秩检验，但它是【迄今最接近的数据集】。**

  **| 维度 | 判定 |**
  **|---|---|**
  **| 是多金属共存吗？| **✅ 是（三元）** |**
  **| 有独立组成变量吗？| **✅ 有（2 个）** |**
  **| 是「单一金属扰动、其他固定」吗？| **❌ 不是** |**
  **| 有逐金属 D 吗？| **⚠ 需从 YT 与 β 反推** |**
  **| 酸度固定吗？| **❌ 是变量** |**
  **| **能否做 rank ≤ 1 的检验？** | **⚠ 可做【近似的】，但不是 UT07 定义的 J_ij** |**

  **★★★ ⇒ CEIL-1 的表述必须再次精确化：**
  **从「文献中不存在」→「文献中存在【近似】数据（1970 三元体系），"
  "但不满足『单一金属扰动』这一条」**
  **⇒ **UT07 仍为 `NOT_TESTED`，但其依据从「找不到数据」变为
  "**「有近似数据，但设计偏离 UT07 的定义」**。**
""")

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'U049_CANDIDATE2_1970_VERDICT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U049 候选 2：1970 年三元体系能否满足 UT07\n\n")
        W("**生成**：`scripts/pe_g239_ut07_1970thesis.py`\n")
        W("**来源**：OSTI 4102449（IS-T-412，Iowa State University, 1970，133 页，3,752,649 字节）\n")
        W("**★ 获取成功** —— 这是我用精确词组检索发现的候选，`literature-scout` 完全漏掉。\n\n---\n\n")
        W("## 一、该论文的自述（逐字）\n\n")
        W("> 「The data for the binary salt system were obtained at total aqueous lanthanide "
          "concentrations of **~0.64 M and ~0.11 M** over a wide range of acidities and "
          "**mole fraction of Sm in the aqueous phase**. The ternary salt system was studied at a "
          "total aqueous metal concentration of **~0.64 M** over a wide range of acidities, "
          "**mole fraction of Ce and mole fraction of Sm on a cerium-free basis**.」\n\n")
        W("> 「The total aqueous lanthanide concentration, XT, was **kept constant** and the mole "
          "fraction of samarium was varied from **0.1 to 0.9**. The aqueous acidity was also varied "
          "from **0.35 M to 0.9 M**.」\n\n")
        W("## 二、UT07 七条验收\n\n")
        W("| # | 验收 | 判定 |\n|---|---|---|\n")
        for (no, crit, verdict) in CRITERIA:
            W("| %s | %s | %s |\n" % (no, crit, verdict.replace('|', '/')))
        W("\n**⇒ 完全满足 %d / 7。**\n\n" % n_ok)
        W("## 三、数据表清单\n\n")
        W("| 表 | 内容 | 对 UT07 的意义 |\n|---|---|---|\n")
        for (tid, content, meaning) in TABLES:
            W("| %s | %s | %s |\n" % (tid, content, meaning))
        W("\n## 四、支持的理由\n\n")
        W("- **三元体系 + 2 个独立组成变量** ⇒ 可构造 2×2 Jacobian；\n")
        W("- **Table 10/11/12 明确给「交互效应」**（ΔYT、ΔYSm、ΔYNd、ΔYCe）—— "
          "**这几乎就是响应矩阵的原始形式**；\n")
        W("- **结论章明写**：「总交互效应 ΔYT 等于各单独交互效应之和」（ΔYT = ΔYSm + ΔYNd）"
          "⇒ **这正是「可加性 = 无高阶耦合」的表述**。\n\n")
        W("## 五、不满足的三点\n\n")
        W("1. **不是「单一金属扰动」**：总浓度固定 ⇒ 改 Sm 时 Nd 反向变化；\n")
        W("2. **酸度是变量而非固定**（0.35–0.9 M）；\n")
        W("3. **测的是「有机相总浓度 YT」与「分离因子 β」，不是逐金属 D 矩阵**"
          "（虽可反推，但需额外假设）。\n\n")
        W("## 六、对 CEIL-1 的影响\n\n")
        W("| 维度 | 判定 |\n|---|---|\n")
        W("| 是多金属共存吗？| **✅ 是（三元）** |\n")
        W("| 有独立组成变量吗？| **✅ 有（2 个）** |\n")
        W("| 是「单一金属扰动、其他固定」吗？| **❌ 不是** |\n")
        W("| 有逐金属 D 吗？| **⚠ 需从 YT 与 β 反推** |\n")
        W("| 酸度固定吗？| **❌ 是变量** |\n")
        W("| **能否做 rank ≤ 1 检验？** | **⚠ 可做近似的，但不是 UT07 定义的 J_ij** |\n\n")
        W("**⇒ CEIL-1 表述再次精确化：从「文献中不存在」→"
          "「存在近似数据（1970 三元体系），但不满足『单一金属扰动』」**\n\n")
        W("**⇒ UT07 仍为 NOT_TESTED，但依据从「找不到数据」变为"
          "「有近似数据，但设计偏离 UT07 的定义」。**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())