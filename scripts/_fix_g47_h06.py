import io
import re

P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()

# 找到 H06 元组，把它重写为 8 元组
i = s.find('    ("H06",')
j = s.find('    ("H07",', i)
assert i > 0 and j > i

NEW_BLOCK = '''    ("H06", "镧系收缩结合增益与配位应变竞争",
     "SUPPORTED_WEAK（★ 本轮升级）",
     "① Ellis 2020（ORNL，萃取+XAS+DFT）：应变能 ΔΔE_strain 对离子半径呈**二次依赖**；"
     "预测选择性 ΔΔG_aq(La/Ln) 对 1/r，La 0→Lu≈8.8 kcal/mol；机制「收缩越强 ⇒ 结合增益越大，"
     "**但应变涨得更快 ⇒ 重端分离能力下降**」；Table 2（NBO）每配体总稳定化能 "
     "La 148.4→Eu 164.8→Lu 183.4 kcal/mol，而 Ln 电荷 +2.19→+2.07 "
     "② **★ Zhao 2026（DMDODGA = 本项目 Lᴵ，本项目条件）的「预组织能」"
     "与 Ellis 的「strain energy」是同一物理量**（逐字定义 + 数值反算自校验："
     "La/Eu/Yb 差 −1.087/−0.587/−1.870 kJ/mol，在舍入容差内）"
     "③ **★ 定量冲突**：Eu +0.345 vs −0.249、Yb +0.870 vs −1.402 kcal/mol（每配体）"
     "⇒ 逐一排除「记号方向」「参考态」，**剩下「配体不同」** "
     "⇒ **★ 应变项方向依赖配体骨架 ⇒ 机制竞争胜负随配体而变** "
     "④ **★ 3 个 DFT 点锚定 14 个实验点通过**：以 Ellis 的先验二次形状 "
     "logD = a(1/r)²+b(1/r)+c，用 Zhao 的 La/Eu/Yb 三点定系数 "
     "⇒ 11 个非锚点的 RMS 残差 **0.2291 log（1.69 倍）**，无离群点 "
     "⑤ **★ 「竞争」的定量含义**：MBO_avg La→Yb 仅变 **6.3%**（0.208→0.221，"
     "醚氧键长缩短 0.260 Å），**而 logD 变 3.568 个数量级** "
     "⇒ 若只有「结合增益」一个因素则不可能 ⇒ **必然有另一主导因素竞争/放大**",
     "C493,C494,C495,C539,C540,C542,C543",
     "**「结合增益」一侧的同体系定量值**（Zhao Table 1 的键长与 MBO 已部分覆盖）"
     "与本项目 SF 的定量对应",
     "文献可得 / 计算", "—"),
'''
s = s[:i] + NEW_BLOCK + s[j:]
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('H06 元组已修正为 8 字段')
