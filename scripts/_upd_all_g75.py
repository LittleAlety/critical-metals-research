import io
import re

# ---------- 1) 汇总报告 H16 与 H14 ----------
P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()

m = re.search(r'### H16[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW = """
**★★★★★ 2026-12-04 PE-G76~G82：★ 旧资产审计 —— 核心证据的表述须限定**

**★ 新发现的印刷证据**（Stamberga 2020 Figure 4 图注，此前未被本项目读取）：
> 「The log D value for **europium(III) using 3** is missing due to **analytically complete
> extraction** (i.e., the aqueous-phase Eu³⁺ concentration is **below the detection limit** by
> ICP-OES). The same is true for **dysprosium(III) and erbium(III)−lutetium(III) using 9**」

**★ 正文**：「Among all compounds, **only 9 formed a third phase**……」
「the **absence of heavier elements (dysprosium and erbium−lutetium) assumed to reside as a
white precipitate at the oil and water interface**」

**★ ⇒ 配体 9 的 Dy–Lu 段是「三相/界面沉积」区**

| 配体对 | 区间 | log D 差 | 结论 |
|---|---|---|---|
| **9 vs 10**（同总组成）| **La–Sm**（唯一可比区）| **+0.965 … +2.118（全为正）** | **在该区间不交叉** |
| 1 vs 9（非同总组成）| La–Sm | −1.589 … −2.635（全为负）| 配体 9 在 La 处已远高于配体 1 |

**★ 修正**：
- 「差值**全程**为正」⇒ **只能限定为「在可观测区间（La–Sm）内」**
- 「缺失 = D 极大 ⇒ 可推断差值符号」的推断**撤回**（该段真值是「未测得」）
- **总体结论方向不变**（同总组成对不交叉 ⇒ 对称性不是唯一决定因素），**但证据强度削弱一档**

**★ 附带**：**「配体 3 vs 9 是同分异构体对」经原文确证**（「The structural isomer of 3,
compound 9」）⇒ **H01/H15 的同分异构体对清单可加入该对**（总组成 Me×2+Oct×2，仅分配不同）。
"""
    if 'PE-G76' not in t[start:nxt]:
        t = t[:nxt] + NEW + t[nxt:]
        print('H16 已追加限定')

m2 = re.search(r'### H14[^\n]*\n', t)
if m2:
    start = m2.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW2 = """
**★★★★★ 2026-12-04 PE-G77~G82：★ 获得外部体系的正面证据 ⇒ 核心结论被加固**

**★ 外部实例**：在 Stamberga 2020 的体系中，**配体 9 是唯一形成三相的配体**，
且其 Dy–Lu 的 log D **确实缺失** ⇒ **H14 所担心的现象在该体系真实发生过。**

**★ 但关键在表现形式**：
| 形式 | 方向 | 对「表观高选择性」的影响 |
|---|---|---|
| **三相/检测限 ⇒ D 被低估或缺失** | **向下** | **不会造成 D 虚高** |
| （假想的）D 被虚高 | 向上 | 会造成表观高选择性 |

⇒ **再次确认 DEC-1051 的方向性结论：DL/三相伪影使 D 低估或缺失，不会造成 D 虚高。**

**★ 对本项目的核查**：被三相影响的正是**重端**（D 极大 ⇒ 缺失），
而本项目的 SF_Lu/La **恰恰依赖重端的 D** ⇒ 必须核查本项目体系：
**Liu 2022 印刷原文「Third phase formation was not observed」（0.5–6 M HNO₃ 全程）**
⇒ **本项目体系无三相 ⇒ 该风险不适用 ✓**
⇒ **★ 本项目的核心结论（SF_Lu/La 差 9.47×）因本轮外部核查而被加固。**
"""
    if 'PE-G77' not in t[start:nxt]:
        t = t[:nxt] + NEW2 + t[nxt:]
        print('H14 已追加')
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 2) 终态总表脚本：H16 依据、H14 依据 ----------
P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()

old16 = '''     "① 像素级提取（图内提取，自校验 0.037 log）测得 Stamberga Fig.4d："
     "**配体 9 vs 10 差值全程为正 ⇒ 不交叉**；**TODGA(1) vs 配体 9（非异构体对）反而在 "
     "La–Ce 交叉**；本项目 LI/LII 在 Ce–Pr 交叉 "
     "② ⇒ **交叉位置由「具体配体对」决定，而非由对称性决定** ⇒ 表述须修正为"
     "「特定配体对的交叉位置可被实验测定，但其位置不由对称性单一决定」",'''
new16 = '''     "① 像素级提取（图内提取，自校验 0.037 log）测得 Stamberga Fig.4d："
     "**配体 9 vs 10 的 log D 差值在可观测区间（La–Sm）为正（+0.965…+2.118）⇒ 该区间不交叉**；"
     "**配体 1 vs 9 在 La–Sm 差值全为负**（配体 9 在 La 处已远高于配体 1）；"
     "本项目 LI/LII 在 Ce–Pr 交叉 "
     "② ★ **限定（PE-G78/G82）**：Stamberga Fig.4 图注（印刷）记载**配体 9 的 Dy–Lu 的 log D 缺失**"
     "（萃取完全 ⇒ 水相浓度低于 ICP-OES 检测限；正文：**配体 9 是该体系唯一形成三相的配体**，"
     "Dy–Lu「assumed to reside as a white precipitate at the oil and water interface」）"
     "⇒ **该段既不能用于交叉判定也不能用于 D 的定量比较** ⇒ 「全程为正」的表述已撤回 "
     "③ ⇒ **交叉位置由「具体配体对」决定，而非由对称性决定** ⇒ 表述须修正为"
     "「特定配体对的交叉位置可被实验测定，但其位置不由对称性单一决定」",'''
assert old16 in s, 'H16 依据锚点未找到'
s = s.replace(old16, new16)

old14 = '''     "① **本体系已被直接排除**：Liu 2022 原文「Third phase formation was not observed during all "
     "the extraction processes」（0.5–6 M HNO₃）⇒ 本项目 9.47× 不可能是三相伪影 "
     "② 但**检测限（DL）在本项目始终未记录** ⇒ 「异常高 D 是否为 DL 伪影」仍未排除",'''
new14 = '''     "① **本体系已被直接排除**：Liu 2022 原文「Third phase formation was not observed during all "
     "the extraction processes」（0.5–6 M HNO₃）⇒ 本项目 9.47× 不可能是三相伪影 "
     "② 但**检测限（DL）在本项目始终未记录** ⇒ 「异常高 D 是否为 DL 伪影」仍未排除 "
     "③ **★ 外部正面证据（PE-G77/G82）**：Stamberga 2020 体系中**配体 9 是唯一形成三相的配体**，"
     "其 Dy–Lu 的 log D **确实缺失** ⇒ **H14 所担心的现象在外部体系真实发生过**；"
     "但表现形式是**「数据缺失」而非「D 虚高」** ⇒ **再次确认 DEC-1051 的方向性结论** "
     "④ **★ 方向性论证（PE-G49）**：D = C_org/C_aq，C_aq 接近 DL ⇒ **D 被低估 ⇒ SF 被低估** "
     "⇒ **DL 不可能是 9.4736× 的来源**；唯一敏感点为分母端 La（D_La = 0.28/0.38），"
     "而 **Stamberga 独立体系对同一配体测得 D_La = 4.13（同数量级）⇒ 风险低**",'''
assert old14 in s, 'H14 依据锚点未找到'
s = s.replace(old14, new14)

io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('总表脚本已更新 H16/H14')

# ---------- 3) PROJECT_STATE ----------
P3 = 'PROJECT_STATE.md'
st = io.open(P3, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1075~1078**：**★ 旧资产审计第一轮（用印刷正文重新检视旧结论）—— 三处修正** —— '
    '**① H16 的核心证据须限定**：Stamberga Fig.4 图注（印刷，此前未读取）记载'
    '**配体 9 的 Dy–Lu 的 log D 缺失**（图注：萃取完全 ⇒ 低于 ICP-OES 检测限；'
    '正文：**配体 9 是该体系唯一形成三相的配体**，Dy–Lu「assumed to reside as a white precipitate」）'
    '⇒ **「9 vs 10 差值全程为正」不准确，只能限定为「La–Sm 段」**；'
    '**「缺失 = D 极大 ⇒ 可推断符号」的推断撤回** ⇒ **H16 结论方向不变但强度削弱一档**；',
    '>     **② H14 获外部正面证据**：第三相在 Stamberga 体系**确实发生且确实导致 D 缺失** '
    '⇒ **但表现为「数据缺失」而非「D 虚高」** ⇒ 再次确认 DEC-1051 的方向性结论 '
    '⇒ **本项目核心结论（9.47×）被加固**（Liu 2022 原文「全程未观察到三相」⇒ 风险不适用）；',
    '>     **③ 配体 9 身份冲突裁决**：`cross_check.csv` 的 δ=0.0000 有误；'
    '**DEC-1029（Figure 2 结构图）+ 原文「The structural isomer of 3, compound 9」双证** '
    '⇒ 配体 9 = Me×2+Oct×2（δ=0.7778）⇒ **「配体 3 vs 9 是同分异构体对」成立** '
    '⇒ **H01/H15 的同分异构体对清单可加入该对**。',
]
if 'DEC-1075' not in st:
    mm = re.search(r'^.*DEC-1074.*$', st, re.M)
    if mm:
        st = st[:mm.end()] + "\n" + "\n".join(BLOCK) + st[mm.end():]
        print('PROJECT_STATE 已更新')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
st = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1078**', st)
io.open(P3, 'w', encoding='utf-8', newline='\n').write(st)
chk = io.open(P3, encoding='utf-8').read()
print('DEC-1075 %d；版本 %d' % (chk.count('DEC-1075'), chk.count('已到 **DEC-1078**')))
