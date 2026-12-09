import io
import re

P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()

i = s.find('    ("H08",')
j = s.find('    ("H09",', i)
assert i > 0 and j > i

NEW = '''    ("H08", "1:2/1:3 物种竞争导致浓度依赖选择性",
     "SUPPORTED_WEAK",
     "① 本项目 28 条印刷方程（斜率=配位数）② Nd 纸 ESI-MS ③ Tokheim 浓度扫描斜率 2.93–3.36 "
     "④ Zhao 2026 ESI-MS m/z 668/672/685 = 1:3；⑤ n 对酸度不敏感、"
     "**但对链长/取代基尺寸/立体位阻敏感**（三个维度）"
     "⑥ **★ 前提获三处外部印证（PE-G86/G88）**：Stamberga 2020「assuming that aggregation and "
     "organic-phase nonideality can be neglected in interpretation of the slopes」；"
     "Swami 2018「organic phases and metal ions do not aggregate」；"
     "Mowafy 2014「neglecting the aggregation of the TDDGA, the slopes … can be taken as "
     "stoichiometric numbers」（附「活度系数近 1」仅在稀酸成立）"
     "⑦ **★★ n 不是结构常数（PE-G110，DEC-1115/1116）**：Kajan 2021 —— "
     "同一 TODGA / 同一 4 M HNO₃ / 同一 298 K，**只换稀释剂，n 从 2.43 变到 3.70（1.52×）**；"
     "且 **n 的金属依赖性随稀释剂出现/消失**（n(Eu)−n(Am)：烷烃 +0.02 在噪声内、"
     "仲醇 +0.35 远超不确定度）"
     "⑧ **★ 最终立场（DEC-1117）**：**n 既不是配位数（依赖不聚集前提），也不是结构常数"
     "（依赖稀释剂，1.52×）⇒ n 只能作为「该介质下的表观化学计量」使用，不可跨介质迁移**；"
     "**但 H08 的核心不受损** —— 其断言是「物种分布随条件改变」，而 n 从 2.43 到 3.70 正是该点的标志",
     "C437,C559,C590,C591,C592",
     "「不聚集」前提的直接检验（同体系 DLS + 斜率）；"
     "**n 与选择性的定量映射（现知只解释 31%，且 n 本身非结构常数 ⇒ 该映射更难成立）**",
     "文献可得 / 新实验", "—"),
'''
s = s[:i] + NEW + s[j:]
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('H08 条目已更新')