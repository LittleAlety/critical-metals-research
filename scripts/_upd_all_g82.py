import io
import re

# ---------- 1) 汇总报告 H06 与 H08 ----------
P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()

m = re.search(r'### H06[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW = """
**★★★★★ 2026-12-04 PE-G86/G87：★ 表述须补两条限定**

**★ 限定①（Ellis 2020，印刷正文）**：
> 「**the magnitude of predicted selectivity pertaining to aqueous-phase systems is
> consistently larger than in the extraction studies**」

⇒ **ΔΔG_aq(La/Ln) 的 8.8 kcal/mol 是**上界性质**，不可当作实测值。

**★ 限定②（Zhao 2026，「n」的两个含义）**：

| 量 | 含义 | 值 | 条件 |
|---|---|---|---|
| **n_struct** | 配合物中的**配体数** | **3**（[Ln·L3]³⁺，配位数 6）| **溶液**（NMR 滴定 / ESI-MS）|
| **n_slope** | 斜率法的金属:配体比 | **2:1**（**只对 La 陈述**）| **萃取体系** |

原文：「the formation of complexes with **various structures in the extraction system**」
⇒ **PE-G62 的反算用 n_struct = 3，且反算自校验通过 ⇒ 数值不受影响 ✓**
⇒ **但该量宜改称「配合物相对于 3 个自由配体的构象重排能（含配位数假设）」**
"""
    if 'PE-G86' not in t[start:nxt]:
        t = t[:nxt] + NEW + t[nxt:]
        print('H06 已追加限定')

m2 = re.search(r'### H08[^\n]*\n', t)
if m2:
    start = m2.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW2 = """
**★★★★★ 2026-12-04 PE-G86：★ 关键前提获外部印证**

**Stamberga 2020 印刷正文逐字**：
> 「Here we are **assuming that aggregation and organic-phase nonideality can be neglected
> in interpretation of the slopes**」

**★ ⇒ 这正是本项目 H08 的关键前提**（「n = 配位数」的解读依赖「萃取剂不聚集」，
DEC-969/973 要求：凡引用「n = 配位数」必须附带该声明）
⇒ **外部文献自己明说了这条假设 ⇒ 本项目的执行方式得到印证 ✓**
"""
    if 'PE-G86' not in t[start:nxt]:
        t = t[:nxt] + NEW2 + t[nxt:]
        print('H08 已追加印证')
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 2) 终态总表脚本 ----------
P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()

old06 = '''     "⇒ **★ 应变项方向依赖配体骨架 ⇒ 机制竞争胜负随配体而变** "'''
new06 = '''     "⇒ **★ 应变项方向依赖配体骨架 ⇒ 机制竞争胜负随配体而变** "
     "⑥ **★ 两条限定（PE-G86/G87）**："
     "**① Ellis 原文「the magnitude of predicted selectivity pertaining to aqueous-phase systems "
     "is consistently larger than in the extraction studies」** ⇒ "
     "**ΔΔG_aq 的 8.8 kcal/mol 是上界性质**，不可当作实测；"
     "**② 「n」有两个含义**：n_struct = 3（溶液，[Ln·L3]³⁺）vs n_slope = 2:1（萃取体系，"
     "**只对 La 陈述**）⇒ PE-G62 的反算用 n_struct=3 **不受影响 ✓**（反算自校验仍通过），"
     "但该量宜改称「**配合物相对于 3 个自由配体的构象重排能（含配位数假设）**」",'''
assert old06 in s, 'H06 锚点未找到'
s = s.replace(old06, new06)

old08 = '''     "④ n 对酸度不敏感、**但对链长/取代基尺寸/立体位阻敏感**（三个维度）",'''
new08 = '''     "④ n 对酸度不敏感、**但对链长/取代基尺寸/立体位阻敏感**（三个维度） "
     "⑤ **★ 前提获外部印证（PE-G86）**：Stamberga 2020 印刷原文自述其斜率解释的前提 —— "
     "「Here we are **assuming that aggregation and organic-phase nonideality can be neglected "
     "in interpretation of the slopes**」⇒ "
     "**★ 这正是本项目 H08 的关键前提**（DEC-969/973 要求凡引用「n = 配位数」须附带该声明）"
     "⇒ **外部文献自己明说了这条假设 ⇒ 本项目的执行方式得到印证 ✓**",'''
assert old08 in s, 'H08 锚点未找到'
s = s.replace(old08, new08)
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('总表脚本已更新 H06/H08')

# ---------- 3) PROJECT_STATE ----------
P3 = 'PROJECT_STATE.md'
st = io.open(P3, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1082~1084**：**★ 正文限定句审计（与图注审计合流）** —— '
    '`scripts/pe_g86_body_audit.py` 两级筛选（限定语 ∧ 与本项目相关）'
    '⇒ 11 篇文献 43 条命中，**3 条有实质影响**：'
    '**① Stamberga 自述「假设聚集与有机相非理想性可忽略」⇒ 印证 H08 的关键前提**；'
    '**② Ellis「预测选择性系统性大于实测」⇒ 限定 H06 的 8.8 kcal/mol 为上界**；'
    '**③ Ravi 2016「仅在 0.1–3 M 比较 D」**；',
    '>     **★ 「n」的两个含义厘清**：Zhao 2026 的 **n_struct = 3**（溶液 [Ln·L3]³⁺）'
    'vs **n_slope = 2:1**（萃取体系，只对 La 陈述）**不矛盾**（原文：「various structures '
    'in the extraction system」）⇒ **PE-G62 的反算不受影响 ✓**（自校验仍通过），'
    '**但该量宜改称「配合物相对于 3 个自由配体的构象重排能（含配位数假设）」**；',
    '>     **★ 纪律确立**：**图注/表注决定「哪些点不能用」，正文限定句决定「结论能推多远」**'
    '⇒ 两条路径都不需要新数据 ⇒ 已固化为两个可复用脚本 '
    '`pe_g83_caption_audit.py` + `pe_g86_body_audit.py`。',
]
if 'DEC-1082' not in st:
    mm = re.search(r'^.*DEC-1081.*$', st, re.M)
    if mm:
        st = st[:mm.end()] + "\n" + "\n".join(BLOCK) + st[mm.end():]
        print('PROJECT_STATE 已更新')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
st = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1084**', st)
io.open(P3, 'w', encoding='utf-8', newline='\n').write(st)
chk = io.open(P3, encoding='utf-8').read()
print('DEC-1082 %d；版本 %d' % (chk.count('DEC-1082'), chk.count('已到 **DEC-1084**')))
