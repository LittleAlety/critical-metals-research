import io
import re

P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()

# ---- H02 整体替换 ----
i = s.find('    ("H02",')
j = s.find('    ("H03",', i)
assert i > 0 and j > i
NEW_H02 = '''    ("H02", "支化越靠近酰胺氮，重稀土选择性抑制越强",
     "PENDING（★ 状态修正：家族存在、数据已在手，但位置与链长不可分离）",
     "★ **所需「支化位置序列」本项目早已拥有**：**Stamberga 2020 Table 1 的 "
     "4(β)/5(δ)/6(ε)**（数据已在 `stamberga2020_table1_15_DGA.csv`，L2，±1σ），"
     "原文逐字确认三者是「**moving the branching point further away from the binding site "
     "… (from β in 4 to δ in 5 to ε-carbon in 6)**」的序列 "
     "★ **实测走向与 H02 预测相反**：**SF_Sm/La 4(β)=56 → 5(δ)=20 → 6(ε)=13 严格单调降**"
     "（H02 预测 β 最小，实测 β 最大）；SF_Nd/Pr 2.5/1.0/1.8 与 D_Nd 11.7/0.60/2.66 非单调 "
     "★ **但混淆真实存在**：原文「4 has **nearly 2 times fewer carbon atoms** than 5 and 6」"
     "⇒ **趋势混入链长效应**（本项目链长序列已证 SF 随链长单调降）"
     "⇒ **否定判定仍不可下** ⇒ **H02 改为「家族存在，但位置序列与链长不可分离」**",
     "C604,C606",
     "**干净的「β→δ→ε 同碳数位置序列」**（4 与 5/6 碳数不同 ⇒ 需同等碳数的多位置配体系列）；"
     "该对照的 14 镧系 D 序列（Table 1 只有 La/Sm/Nd/Pr 四点）",
     "文献可得（但需更高纯度设计）/ 化学合成", "变量在可及化学空间中不可分离（非数据问题）"),
'''
s = s[:i] + NEW_H02 + s[j:]

# ---- H03 补入干净配对（3 vs 4）----
old03 = '''     "★ **子命题 B 获支持**：Stamberga 同体系三点显示**位阻对 D_Nd 影响跨 5670×**'''
new03 = '''     "★ **子命题 B 获干净定量确认（PE-G118，DEC-1130）**：**3 vs 4 是同碳数、"
     "同甲基数、仅支化位置不同的配对**（原文：「3 and 4 have the same overall carbon count」）"
     "⇒ **β-支化使 D 降 83–98%**（D_La −83%、D_Sm −84%、D_Nd −97.6%）**而 SF 仅降 11%**"
     "（SF_Sm/La 63→56）⇒ **支化对强度的影响是它对选择性影响的 7–9 倍** "
     "★ **另一组对照**：Stamberga 同体系三点显示**位阻对 D_Nd 影响跨 5670×**'''
if old03 in s:
    s = s.replace(old03, new03, 1)
    print('H03 已补干净配对')
else:
    print('H03 锚点未找到')

io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('H02/H03 已更新')