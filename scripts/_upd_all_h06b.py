import io
import re

P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()

# 1) 判定升级
old = '''    ("H06", "镧系收缩结合增益与配位应变竞争",
     "PENDING",'''
if old in s:
    s = s.replace(old, '''    ("H06", "镧系收缩结合增益与配位应变竞争",
     "SUPPORTED_WEAK（★ 本轮升级）",''', 1)
    print('判定已升级')
else:
    print('判定锚点未找到')

# 2) 依据文本：定位 H06 元组的范围并整体替换
i = s.find('    ("H06",')
if i < 0:
    print('H06 元组未找到')
    raise SystemExit(1)
j = s.find('    ("H07",', i)
if j < 0:
    print('H07 元组未找到')
    raise SystemExit(1)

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
     "⇒ **★ 应变项方向依赖配体骨架 ⇒ 机制竞争胜负随配体而变**",
     "C493,C494,C495,C539,C540",
     "**「结合增益」一侧的同体系定量值**（Zhao Table 1 的键长与 MBO 可作部分替代）",
     "文献可得 / 计算", "—"),
'''
s = s[:i] + NEW_BLOCK + s[j:]
print('依据已替换')

io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)

# 3) PROJECT_STATE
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
