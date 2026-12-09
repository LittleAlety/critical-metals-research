import io
import re

P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()

# 定位 H08 元组并整体替换
i = s.find('    ("H08",')
j = s.find('    ("H09",', i)
assert i > 0 and j > i

NEW_BLOCK = '''    ("H08", "1:2/1:3物种竞争导致浓度依赖选择性",
     "SUPPORTED_WEAK",
     "① 本项目 28 条印刷方程（斜率=配位数）② Nd 纸 ESI-MS ③ Tokheim 浓度扫描斜率 2.93–3.36 "
     "④ Zhao 2026 ESI-MS m/z 668/672/685 = 1:3；⑤ n 对酸度不敏感、"
     "**但对链长/取代基尺寸/立体位阻敏感**（三个维度） "
     "⑥ **★ 前提获外部印证（PE-G86）**：Stamberga 2020 印刷原文自述其斜率解释的前提 —— "
     "「Here we are **assuming that aggregation and organic-phase nonideality can be neglected "
     "in interpretation of the slopes**」⇒ "
     "**★ 这正是本项目 H08 的关键前提**（DEC-969/973 要求凡引用「n = 配位数」须附带该声明）"
     "⇒ **外部文献自己明说了这条假设 ⇒ 本项目的执行方式得到印证 ✓**",
     "C437,C437,C437,C437,C559",
     "「不聚集」前提的直接检验（同体系 DLS + 斜率）；n 与选择性的定量映射（现知只解释 31%）",
     "文献可得 / 新实验", "—"),
'''
s = s[:i] + NEW_BLOCK + s[j:]
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('H08 元组已替换')
