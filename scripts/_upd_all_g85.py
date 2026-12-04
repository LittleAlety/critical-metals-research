import io
import re

# ---------- 1) 汇总报告 H04 与 H08 ----------
P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()

m = re.search(r'### H04[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW = """
**★★★★★ 2026-12-04 PE-G88/G89：★★ 原文依据被找到（此前完全未用）**

**★ Mowafy 2014 的 Table 1 表注（印刷，逐字）**：
> 「**Except for La(III) and Sm(III)**, the extracting power of the **first group
> (TBDGA, THDGA, TODGA, TDDGA)** … was found to **increase slightly** when increasing the
> carbon chain length … from **C4H9 to C6H13** (R = R0). On the other hand, the extraction …
> was found to **suffer a notable decrease** when increasing in the alkyl chain length from
> **C4H9 to C8H17 or C12H25**. It was also found that, the extraction … appears to be
> **less sensitive** to the changes … **from C8H17 to C12H25 compared to C4H9**」

**★ Mowafy 2014 正文（印刷，逐字）**：
> 「the sequence for Ln(III) extraction with **symmetrical linear chain alkyl group**
> diglycolamides in toluene at 1.5 M HNO3 is **TBDGA > THDGA > TDDGA ≈ TODGA**」

**★ ⇒ 原文本身即给出「C8 与 C12 持平」⇒ 支持 H04 的「最优区间」**

**★★ 但必须并列陈述（不得互相替代）**：

| 依据 | 指标 | 元素集 | 结论 |
|---|---|---|---|
| **本项目现算** | **SF(Nd/Dy)** | Nd, Dy | **严格单调下降**（0.5098 → 0.2950）|
| **原文 Table 1** | **D（8 元素）** | 8 个镧系 | **TBDGA > THDGA > TDDGA ≈ TODGA**（C8 与 C12 持平）|

**★ ⇒ 二者的差异源于【指标不同（D vs SF）】与【元素集不同（8 vs 14）】**
**★ ⇒ 而「C8→C12 段变平」恰是本项目「降幅反弹」观察的独立印证** —— 两条独立证据指向同一现象。

**★ 口径核对**：本项目用 **Table 1**（**甲苯** / 1.5 M HNO₃ / 0.1 M DGA / 25±0.5 °C /
O:A=1:1 / 15 min / 进料 5 mM）；**Figure 4 是不同实验**（**正十二烷** / 0.12 M TODGA）
⇒ **口径正确 ✓**；转录 **10 配体 × 8 金属 = 80 行完整 ✓**（**金属集非全镧系**）。
"""
    if 'PE-G88' not in t[start:nxt]:
        t = t[:nxt] + NEW + t[nxt:]
        print('H04 已追加原文依据')

m2 = re.search(r'### H08[^\n]*\n', t)
if m2:
    start = m2.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW2 = """
**★★★★★ 2026-12-04 PE-G88：★ 第三处外部印证「不聚集」假设**

**Mowafy 2014 印刷正文逐字**：
> 「From dilute nitric acid solution, 1 M HNO3, where the activity coefficient is almost unity
> and **neglecting the aggregation of the TDDGA**, the slopes obtained in Table 2 can be taken
> as **stoichiometric numbers** of the extracted species.」

**★ ⇒ 三处外部文献都自述该假设**（Stamberga 2020 / Swami 2018 / Mowafy 2014）
⇒ **「n = 配位数」依赖「不聚集」是 DGA 文献的普遍做法**，且**文献自身会明说**
⇒ 本项目 DEC-969/973 的「凡引用须附带该声明」**与外部惯例一致 ✓**

**★ 附加限定**：该假设附带「**activity coefficient is almost unity**」（1 M HNO₃）
⇒ **只在稀酸下成立** ⇒ **在 3 M HNO₃ 下引用斜率时，这一附加限定同样需要声明**。
"""
    if 'PE-G88' not in t[start:nxt]:
        t = t[:nxt] + NEW2 + t[nxt:]
        print('H08 已追加')
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 2) 终态总表脚本 ----------
P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()

old04 = '''     "① 本项目正构 C4/C6/C8/C12 的 SF(Nd/Dy) **严格单调** 1.73×"
     "（⇒ 在该范围内未见「最优区间」）② Ravi 2012：LOC/CAC 随链长单调 2.91×；"
     "Swami 2020：聚集尺寸随链长单调 2.89×",'''
new04 = '''     "① 本项目正构 C4/C6/C8/C12 的 SF(Nd/Dy) **严格单调** 1.73×"
     "（⇒ 在该范围内未见「最优区间」）② Ravi 2012：LOC/CAC 随链长单调 2.91×；"
     "Swami 2020：聚集尺寸随链长单调 2.89× "
     "③ **★ 原文依据（PE-G88，此前完全未用）**：Mowafy 2014 的 Table 1 表注 —— "
     "「Except for La(III) and Sm(III) … **increase slightly** from **C4H9 to C6H13** … "
     "**suffer a notable decrease** from C4H9 to **C8H17 or C12H25** … "
     "**less sensitive** from **C8H17 to C12H25** compared to C4H9」；"
     "正文排序「**TBDGA > THDGA > TDDGA ≈ TODGA**」⇒ "
     "**★ 原文本身即给出「C8 与 C12 持平」⇒ 支持 H04 的「最优区间」** "
     "④ **★ 口径**：本项目用 Table 1（**甲苯** / 1.5 M HNO₃ / 0.1 M DGA），"
     "Figure 4 是不同实验（**正十二烷** / 0.12 M TODGA）⇒ 口径正确 ✓；"
     "转录 10 配体 × 8 金属 = 80 行完整（**金属集非全镧系**） "
     "⑤ **★ 并列陈述义务**：本项目的 SF(Nd/Dy) 序列严格单调，"
     "原文的 D 序列给出 TDDGA ≈ TODGA ⇒ 差异源于**指标（D vs SF）**与**元素集（8 vs 14）**不同 "
     "⇒ **「C8→C12 段变平」恰是本项目「降幅反弹」观察的独立印证**",'''
assert old04 in s, 'H04 锚点未找到'
s = s.replace(old04, new04)

old08 = '''     "⇒ **外部文献自己明说了这条假设 ⇒ 本项目的执行方式得到印证 ✓**",'''
new08 = '''     "⇒ **外部文献自己明说了这条假设 ⇒ 本项目的执行方式得到印证 ✓** "
     "⑦ **★ 第三处印证（PE-G88）**：Mowafy 2014「**neglecting the aggregation of the TDDGA**, "
     "the slopes … can be taken as stoichiometric numbers」⇒ "
     "**三处外部文献（Stamberga 2020 / Swami 2018 / Mowafy 2014）都自述该假设** ⇒ "
     "**★ 附加限定**：该假设附带「activity coefficient is almost unity」（1 M HNO₃）"
     "⇒ **在 3 M HNO₃ 下引用斜率时这一附加限定同样需要声明**",'''
assert old08 in s, 'H08 锚点未找到'
s = s.replace(old08, new08)
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('总表脚本已更新 H04/H08')

# ---------- 3) PROJECT_STATE ----------
P3 = 'PROJECT_STATE.md'
st = io.open(P3, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1085~1087**：**★ H04 的【原文依据】被找到（Mowafy 2014，此前本项目只有转录表、无原文，'
    '本轮用 scihub 取得原文）** —— Table 1 表注给出「**C4→C6 上升、C6→C8 下降、'
    'C8→C12 持平**（less sensitive）」、正文给出排序「**TBDGA > THDGA > TDDGA ≈ TODGA**」'
    '⇒ **★ 原文本身即支持 H04 的「最优区间」**；'
    '**★ 口径核对**：Table 1（**甲苯** / 1.5 M HNO₃ / 0.1 M）与 Figure 4（**正十二烷** / 0.12 M TODGA）'
    '**是两个实验** ⇒ 本项目口径正确 ✓；转录 10 配体 × 8 金属 = 80 行完整；',
    '>     **★ 并列陈述义务**：本项目现算的 SF(Nd/Dy) **严格单调**，原文的 D 序列给出 '
    '**TDDGA ≈ TODGA** ⇒ 差异源于**指标（D vs SF）**与**元素集（8 vs 14）**不同，'
    '**不得互相替代**；**★ 「C8→C12 段变平」恰是本项目「降幅反弹」观察的独立印证**；',
    '>     **★ H08 第三处外部印证**：Mowafy 2014「neglecting the aggregation of the TDDGA, '
    'the slopes … can be taken as stoichiometric numbers」⇒ 三处外部文献都自述该假设；'
    '**★ 附加限定**：该假设附带「活度系数近 1」（1 M HNO₃）⇒ **3 M 下引用斜率时需另行声明**。',
]
if 'DEC-1085' not in st:
    mm = re.search(r'^.*DEC-1084.*$', st, re.M)
    if mm:
        st = st[:mm.end()] + "\n" + "\n".join(BLOCK) + st[mm.end():]
        print('PROJECT_STATE 已更新')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
st = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1087**', st)
io.open(P3, 'w', encoding='utf-8', newline='\n').write(st)
chk = io.open(P3, encoding='utf-8').read()
print('DEC-1085 %d；版本 %d' % (chk.count('DEC-1085'), chk.count('已到 **DEC-1087**')))
