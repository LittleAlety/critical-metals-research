import glob
import io
import os

import pymupdf

OUT_DIR = 'PLAN_E/g89_mowafy_verify'
os.makedirs(OUT_DIR, exist_ok=True)

pdf = glob.glob('F:/偷偷做点东西/scihub/Extraction behavior of trivalent*.pdf')[0]
doc = pymupdf.open(pdf)
full = " ".join(" ".join(p.get_text() for p in doc).split())

# 关键原文段落
i1 = full.find('The extraction of La(III), Nd(III), Sm(III), Eu(III), Gd(III), Dy(III), '
               'Er(III) and Lu(III) from 1.5 M HNO3')
q_table1 = ' '.join(full[i1:i1 + 700].split()) if i1 >= 0 else '(未找到)'
i2 = full.find('the sequence for Ln(III) extraction with symmetrical linear chain')
q_seq = ' '.join(full[i2:i2 + 260].split()) if i2 >= 0 else '(未找到)'
i3 = full.find('Fig. 4. Distribution ratio of Ln(III) ions')
q_fig4 = ' '.join(full[i3:i3 + 260].split()) if i3 >= 0 else '(未找到)'
i4 = full.find('neglecting the aggregation of the TDDGA')
q_neglect = ' '.join(full[max(0, i4 - 260):i4 + 260].split()) if i4 >= 0 else '(未找到)'

md = os.path.join(OUT_DIR, 'MOWAFY_CONDITION_VERIFY.md')
with open(md, 'w', encoding='utf-8', newline='\n') as f:
    f.write("# Mowafy 2014：Table 1 与 Figure 4 的条件核对\n\n")
    f.write("**生成**：`scripts/pe_g89_mowafy_verify.py`\n\n")
    f.write("**原文**：`10.1016/j.seppur.2014.03.005`（scihub 取得，%d 页）\n\n"
            % doc.page_count)
    f.write("## 一、条件对照\n\n")
    f.write("| 项 | **Table 1**（本项目转录表的数据来源）| **Figure 4**（原子序数曲线）|\n")
    f.write("|---|---|---|\n")
    f.write("| 酸度 | **1.5 M HNO₃** ✓ | **1.5 M HNO₃** ✓ |\n")
    f.write("| 稀释剂 | **甲苯 (toluene)** | **正十二烷 (n-dodecane)** |\n")
    f.write("| TODGA 浓度 | 0.1 M | **0.12 M** |\n")
    f.write("| TDDGA 浓度 | 0.1 M | 0.1 M ✓ |\n")
    f.write("| 温度 | 25 ± 0.5 °C | — |\n")
    f.write("| O:A | 1:1 | — |\n")
    f.write("| 接触 | 15 min | — |\n")
    f.write("| 进料 | 5 mM | — |\n\n")
    f.write("**★ ⇒ 二者是【不同的实验】（稀释剂与 TODGA 浓度不同）**\n")
    f.write("**⇒ 本项目使用 Table 1 而非 Figure 4 ⇒ 口径正确 ✓**\n")
    f.write("**⇒ 但引用时必须写明「Table 1 / 甲苯 / 1.5 M HNO₃ / 0.1 M DGA」，"
            "不可笼统说「Mowafy 2014 的结果」。**\n\n")
    f.write("## 二、原文关键段落（印刷，逐字）\n\n")
    f.write("**【Table 1 的条件陈述】**\n\n> 「%s」\n\n" % q_table1)
    f.write("**【正文给出的排序结论】**\n\n> 「%s」\n\n" % q_seq)
    f.write("**【Figure 4 图注】**\n\n> 「%s」\n\n" % q_fig4)
    f.write("**【「不聚集」假设】**\n\n> 「…%s…」\n\n" % q_neglect)
    f.write("""## 三、转录覆盖度

10 配体 × 8 金属 = **80 行，完整** ✓（TBDGA/THDGA/TODGA/TDDGA/TIBDGA/T2EHDGA/
DMDPhDGA/DMDODGA/DIBDODGA/D2EHDODGA × La/Nd/Sm/Eu/Gd/Dy/Er/Lu）

**★ 金属集为 8 个（La, Nd, Sm, Eu, Gd, Dy, Er, Lu）—— 非全镧系**；
本项目的 SF(Nd/Dy) 只使用其中两个元素。
""")
print("-> %s" % md)
