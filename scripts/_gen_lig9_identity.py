import glob
import io
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g81_lig9_identity'
os.makedirs(OUT_DIR, exist_ok=True)

pdf = glob.glob('F:/偷偷做点东西/scihub/stamberga2020_sar.pdf')[0]
doc = pymupdf.open(pdf)
full = " ".join(" ".join(p.get_text() for p in doc).split())

i = full.find('The structural isomer of 3, compound 9')
quote1 = full[i:i + 430] if i >= 0 else '(未找到)'
j = full.find('Among all compounds, only 9 formed a third phase')
quote2 = full[j:j + 430] if j >= 0 else '(未找到)'

md = os.path.join(OUT_DIR, 'lig9_identity.md')
with open(md, 'w', encoding='utf-8', newline='\n') as f:
    f.write("# 配体 9 的结构身份裁决\n\n")
    f.write("**生成**：`scripts/pe_g81_lig9_identity.py` + `_gen_lig9_identity.py`\n\n")
    f.write("## 一、冲突\n\n")
    f.write("| 来源 | 配体 9 的记法 | δ |\n|---|---|---|\n")
    f.write("| `PLAN_E/g32_cross_check/cross_check.csv` | octyl+methyl, octyl+methyl | **0.0000** |\n")
    f.write("| **DEC-1029（读 Figure 2 结构图）** | 左 N 两条正辛基链、右 N 两条短甲基链 | **0.7778** |\n\n")
    f.write("## 二、裁决依据（两条独立证据）\n\n")
    f.write("**① Stamberga 2020 正文（印刷，逐字）**：\n\n")
    f.write("> 「%s」\n\n" % quote1)
    f.write("**② DEC-1029 的读图路径**：Figure 2 的**结构图**"
            "（DEC-1029 已确立「**结构图优先**」纪律）\n\n")
    f.write("## 三、裁决结论\n\n")
    f.write("**★ DEC-1029 正确；`cross_check.csv` 的 δ=0.0000 有误。**\n\n")
    f.write("- 配体 9 = **Me×2 + Oct×2**（总组成与配体 3 相同），"
            "但两端分配方式不同 ⇒ **δ = 0.7778、γ = 1**\n")
    f.write("- 原文「**The structural isomer of 3, compound 9**」确证二者为**同分异构体对**\n")
    f.write("- **「配体 3 vs 9 是同分异构体对」成立** ⇒ "
            "**H01/H15 的同分异构体对清单可加入该对**\n\n")
    f.write("## 四、影响范围\n\n")
    f.write("- **不影响** H16 的判据①（9 vs 10 的比较，两者都是 Stamberga 内部配体）\n")
    f.write("- **影响**「配体 9 与配体 3 是否为同分异构体对」的表述 —— 实为**成立**\n")
    f.write("- **处置**：**不静默改写历史 CSV**（DEC-961 纪律），"
            "改为在台账与 DEC 中登记该冲突与裁决\n\n")
    f.write("## 五、正文相关段落（印刷）\n\n")
    f.write("> 「%s」\n\n" % quote2)
    f.write("**★ 注**：「Among all compounds, **only 9 formed a third phase**」"
            "是外部体系里「三相确实发生」的干净实例。\n")
print("-> %s" % md)
