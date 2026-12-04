import io
import re

# ---------- 1) 终态总表：H16 → SUPPORTED_WEAK ----------
P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()
i = s.find('    ("H16",')
j = s.find('    ("H17",', i)
assert i > 0 and j > i
NEW16 = '''    ("H16", "配体结构决定镧系选择性曲线的交叉位置",
     "SUPPORTED_WEAK（★ 2026-12-04 升级，PE-G130）",
     "① 像素级提取（图内提取，自校验 0.037 log）测得 Stamberga Fig.4d："
     "**配体 9 vs 10 的 log D 差值在可观测区间（La–Sm）为正（+0.965…+2.118）⇒ 该区间不交叉**；"
     "**配体 1 vs 9 在 La–Sm 差值全为负** "
     "② ★ 限定（PE-G78/G82）：Stamberga Fig.4 图注记载**配体 9 的 Dy–Lu 的 log D 缺失**"
     "（萃取完全 ⇒ 低于 ICP-OES 检测限；正文：**配体 9 是该体系唯一形成三相的配体**）"
     "⇒ 该段既不能用于交叉判定也不能用于 D 的定量比较 ⇒ 「全程为正」的表述已撤回 "
     "③ ⇒ **交叉位置由「具体配体对」决定，而非由对称性决定** "
     "④ **★★ 缺口完全闭合（PE-G130，DEC-1144/1145）**：**四项要求本来都已满足** —— "
     "同分异构体对 ✓（Lᴵ/Lᴵᴵ）、同一介质 ✓（3 M HNO₃ / 40/60 正辛醇-煤油 / [L]=0.024 M）、"
     "**逐元素 14 个 ✓**、**误差棒 ✓（`li_lii_table1.csv` 本来就有 unc_LI 与 unc_LII 两列）** "
     "⑤ **实测交叉在 Ce–Pr**：La 0.737、Ce 0.651（Lᴵᴵ 更高）→ **Pr 1.458（Lᴵ 更高）**；"
     "**14/14 个元素的 |ΔD| 均超两侧不确定度之和**；Pr 处 2.93±0.02 vs 2.01±0.03"
     "（Δ=0.92 对不确定度和 0.05 ⇒ **超 18 倍**）⇒ **交叉不是噪声** "
     "⑥ **★★ 第二对（α/β，Zhao 2025，6 元素 × 5 酸度）**：**3/6 有交叉**（Pr 2.09 M、"
     "Er 2.22 M、Tb 2.82/3.16 M 两次）、**3/6 全程无交叉**（La、Eu、Yb）"
     "⇒ **交叉的存在性本身随元素而变** "
     "⑦ **⇒ 精化形式获支持**：**「交叉的存在性与位置都是『配体对 × 金属对』的联合属性」**"
     "—— 既不是配体对单独属性（α/β 有 3 个元素无交叉），也不是金属对单独属性 "
     "**★ 只能是 WEAK**：仅两对独立对；**Lᴵ/Lᴵᴵ 的 Lᴵ 列是跨研究转抄（原文「Literature 16 "
     "Previous study」）⇒ 该对对比是跨研究比较**；α/β 只有 6 元素 5 酸度点",
     "C521,C569,C619,C620,C621",
     "全 14 元素的 α/β 逐元素交叉；更密酸度点（α/β 现 5 点）；"
     "**两组配体在同一实验室、同一介质下重新测量**（消除 Lᴵ 跨研究转抄带来的系统偏移）",
     "文献可得 / 新实验（但已不改变结论方向）", "—"),
'''
s = s[:i] + NEW16 + s[j:]
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('终态总表 H16 已升级')

# ---------- 2) 汇总报告：H16 标题 ----------
REV = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(REV, encoding='utf-8').read()
m = re.search(r'### H16[^\n]*', t)
assert m, 'H16 标题未找到'
old = m.group(0)
new = re.sub(r'——\s*[A-Z_]+[^\n]*',
             '—— SUPPORTED_WEAK（★ 2026-12-04 升级，PE-G130）', old)
if new == old:
    new = old + '（★ 升级 SUPPORTED_WEAK，PE-G130）'
t = t.replace(old, new, 1)

# 计数表：PENDING 6 → 5，SUPPORTED_WEAK 5 → 6
mp = re.search(r'\|\s*PENDING\s*\|\s*\*\*(\d+)\*\*\s*\|([^|]*)\|', t)
assert mp, 'PENDING 行未找到'
np_ = int(mp.group(1))
plist = mp.group(2)
newplist = re.sub(r'H16[、,]?\s*', '', plist)
t = t[:mp.start()] + '| PENDING | **%d** |%s|' % (np_ - 1, newplist) + t[mp.end():]

ms = re.search(r'\|\s*SUPPORTED_WEAK\s*\|\s*\*\*(\d+)\*\*\s*\|([^|]*)\|', t)
assert ms, 'SUPPORTED_WEAK 行未找到'
ns = int(ms.group(1))
slist = ms.group(2).rstrip()
t = t[:ms.start()] + '| SUPPORTED_WEAK | **%d** |%s H16 |' % (ns + 1, slist) + t[ms.end():]
io.open(REV, 'w', encoding='utf-8', newline='\n').write(t)
print('汇总报告：H16 标题 + 计数表已更新（SUPPORTED_WEAK %d→%d，PENDING %d→%d）' % (ns, ns+1, np_, np_-1))