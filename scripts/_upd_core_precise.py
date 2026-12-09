import io

P2 = 'outputs/CORE_FINDINGS.md'
c = io.open(P2, encoding='utf-8').read()

OLD = ("> 任何用**单一标量**（如「位阻」「亲脂性」「均衡度」）解释选择性的模型，"
       "都会被同一体系的反例推翻。")

NEW = ("> 任何用**单一标量**（如「位阻」「亲脂性」「均衡度」）解释选择性的模型，"
       "都会被同一体系的反例推翻。\n"
       "\n"
       "**★ 精确化（2026-12-04 PE-G54 补充）**：上述结论指的是\n"
       "**「结构变化的效应符号」随金属对翻转**（本项目 Ln 与 Stamberga Ln 的实测）；\n"
       "而**「配体之间的绝对排序」在某些维度上仍可一致**\n"
       "（Ravi 2016 原文：Am 与 Eu 在支化序列上给出**同一排序**\n"
       "TODGA > DEHDODGA > TEHDGA）。**⇒ 二者互补，不矛盾。**")

assert OLD in c, 'anchor not found'
c = c.replace(OLD, NEW, 1)
io.open(P2, 'w', encoding='utf-8', newline='\n').write(c)
chk = io.open(P2, encoding='utf-8').read()
print('精化已加:', '精确化（2026-12-04 PE-G54 补充）' in chk)
