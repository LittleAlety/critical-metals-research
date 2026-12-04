import io
import re

# ---------- 1) 汇总报告 H06 ----------
P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()
t2 = re.sub(r'### H06[^\n]*—— PENDING',
            '### H06 镧系收缩结合增益与配位应变竞争 —— SUPPORTED_WEAK（★ 本轮升级）', t)
if t2 != t:
    print('H06 标题已更新')
t = t2
m = re.search(r'### H06[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW = """
**★★★★★ 2026-12-04 PE-G58~G61：判定升级 PENDING → SUPPORTED_WEAK**

**★ 关键突破 1：Zhao 2026 的「预组织能」≡ Ellis 2020 的「strain energy」**

- **逐字定义**：
  - Zhao 2026：「The pre-organization energy of a ligand refers to **the energy required for
    the ligand molecule to adjust its own structure in order to better coordinate with a metal
    ion before the coordination occurs**」（PBE0/6-311G(d)/RECP 气相）
  - Ellis 2020：「ΔΔEstrain (kcal/mol) denotes **strain energy per ligand upon complexation
    with Gd(III)/Lu(III) relative to complexation with La(III)**」
- **数值反算自校验**（Zhao Table 2 给出 `free_ligand_E_a_u`、`n`、`preorg_ligands_E_a_u`）：
  `preorg_energy = E(配合物中的配体) − n×E(自由配体)`
  ⇒ La/Eu/Yb 反算值与印刷值差 **−1.087 / −0.587 / −1.870 kJ/mol**
  ⇒ **全部在「E 列只印 3 位小数」的舍入容差（±4）内 ⇒ 定义核实成立**
- **⇒ H06 的「形变能」一侧在「本项目条件 + 本项目配体（DMDODGA = Lᴵ）」上已具备数据**

**★ 关键突破 2：定量冲突 ⇒ 一条更强的结论**

| 金属 | Ellis 2020 ΔΔE_steric（TMDGA, HCl） | Zhao 2026 预组织能 Δ vs La（DMDODGA, 本项目条件）|
|---|---|---|
| La | 0.00 | 0.000 |
| Eu | **+0.345** | **−0.249** |
| Yb | **+0.870** | **−1.402** |
| Lu | **+0.890** | （未测）|

**★ 三种解释逐一排除**：
1. **记号方向** —— **不能解释**：Ellis 正文「a steeper increase in ΔΔEstrain for smaller Ln(III)」
   意味着「小离子处应变能更高」，与 Zhao 的「小离子处预组织能更低」在**物理上**相反；
2. **参考态不同** —— **已排除**（反算证实公式与基准相同）；
3. **★ 配体与体系不同（最可能）** —— TMDGA（两臂 n-C8）vs DMDODGA（Me + n-C8）。

**★ ⇒ 应变项的方向依赖配体骨架 ⇒ 「收缩结合增益 vs 配位应变竞争」的胜负随配体而变**
**★ ⇒ H06 由「机制待定」推进到「机制本身是配体依赖的」这一更强命题**

**★ 仍缺的**：「结合增益」一侧的同体系定量值（Zhao 的 Table 1 键长与 MBO 可作部分替代）；
以及本项目的 SF 数据与该机制的定量对应。
"""
    if 'PE-G58' not in t[start:nxt]:
        t = t[:nxt] + NEW + t[nxt:]
        print('H06 条目已更新')
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 2) 终态总表生成脚本：H06 升级 ----------
P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()
old = '''    ("H06", "镧系收缩结合增益与配位应变竞争",
     "PENDING",'''
new = '''    ("H06", "镧系收缩结合增益与配位应变竞争",
     "SUPPORTED_WEAK（★ 本轮升级）",'''
assert old in s, 'H06 锚点未找到'
s = s.replace(old, new, 1)

old2 = '''     "Ellis 2020（ORNL，萃取+XAS+DFT）：① 应变能 ΔΔE_strain 对离子半径呈**二次依赖**；"
     "② 预测选择性 ΔΔG_aq(La/Ln) 对 1/r，La 0→Lu≈8.8 kcal/mol；③ 机制「收缩越强 ⇒ 结合增益越大，"
     "**但应变涨得更快 ⇒ 重端分离能力下降**」；④ Table 2（NBO）每配体总稳定化能 "
     "La 148.4→Eu 164.8→Lu 183.4 kcal/mol，**而 Ln 电荷 +2.19→+2.07**",
     "C493,C494,C495",
     "本项目介质/配体下的复现（该文为 TODGA/TMDGA + HCl）",
     "文献可得 / 计算", "—"),'''
new2 = '''     "① Ellis 2020（ORNL，萃取+XAS+DFT）：应变能 ΔΔE_strain 对离子半径呈**二次依赖**；"
     "预测选择性 ΔΔG_aq(La/Ln) 对 1/r，La 0→Lu≈8.8 kcal/mol；机制「收缩越强 ⇒ 结合增益越大，"
     "**但应变涨得更快 ⇒ 重端分离能力下降**」；Table 2（NBO）每配体总稳定化能 "
     "La 148.4→Eu 164.8→Lu 183.4 kcal/mol，而 Ln 电荷 +2.19→+2.07 "
     "② **★ Zhao 2026（DMDODGA = 本项目 Lᴵ，本项目条件）的「预组织能」"
     "与 Ellis 的「strain energy」是同一物理量**（逐字定义 + 数值反算自校验："
     "La/Eu/Yb 差 −1.087/−0.587/−1.870 kJ/mol，在舍入容差内）"
     "③ **★ 定量冲突**：Eu +0.345 vs −0.249、Yb +0.870 vs −1.402 kcal/mol（每配体）"
     "⇒ 逐一排除「记号方向」「参考态」，**剩下「配体不同」** "
     "⇒ **★ 应变项方向依赖配体骨架 ⇒ 机制竞争胜负随配体而变**",
     "C493,C494,C495,C539,C540",
     "**「结合增益」一侧的同体系定量值**（Zhao Table 1 的键长与 MBO 可作部分替代）",
     "文献可得 / 计算", "—"),'''
assert old2 in s, 'H06 依据锚点未找到'
s = s.replace(old2, new2, 1)
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('总表生成脚本已更新 H06')

# ---------- 3) PROJECT_STATE ----------
P3 = 'PROJECT_STATE.md'
st = io.open(P3, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1060~1062**：**H06 升级 PENDING → SUPPORTED_WEAK（★ 本项目最强的一次推进）** ——',
    '>     **★ 突破一**：**Zhao 2026 的「预组织能」≡ Ellis 2020 的「strain energy」**'
    '（逐字定义 + **数值反算自校验**：差 −1.087/−0.587/−1.870 kJ/mol，在「E 列只印 3 位小数」的'
    '舍入容差内）⇒ **H06 的「形变能」一侧在本项目条件 + 本项目配体（DMDODGA = Lᴵ）上已具备数据**；',
    '>     **★ 突破二**：**定量冲突**（Eu +0.345 vs −0.249、Yb +0.870 vs −1.402 kcal/mol 每配体）'
    '⇒ 逐一排除「记号方向」「参考态」，**剩下「配体不同」（TMDGA vs DMDODGA）** '
    '⇒ **★ 应变项方向依赖配体骨架 ⇒ 「收缩结合增益 vs 配位应变竞争」的胜负随配体而变** '
    '⇒ H06 由「机制待定」推进到**「机制本身是配体依赖的」**这一更强命题；',
    '>     **★ 方法学（DEC-1062）**：「同名量不同向」的标准处置流程：'
    '核定义（逐字）→ 数值反算自校验 → 逐一排除三种解释 → 若最终为体系差异则**该冲突即结论**。',
]
if 'DEC-1060' not in st:
    mm = re.search(r'^.*DEC-1059.*$', st, re.M)
    if mm:
        st = st[:mm.end()] + "\n" + "\n".join(BLOCK) + st[mm.end():]
        print('PROJECT_STATE 已更新')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
st = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1062**', st)
io.open(P3, 'w', encoding='utf-8', newline='\n').write(st)
chk = io.open(P3, encoding='utf-8').read()
print('DEC-1060 %d；版本 %d' % (chk.count('DEC-1060'), chk.count('已到 **DEC-1062**')))
