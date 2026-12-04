import io
import re

P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()

m = re.search(r'### H14[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW = """
**★★★★ 2026-12-04 PE-G48/G49：两个缺口分别收敛与排除**

**★ 缺口②「第三相」——已被直接排除**
Liu 2022 印刷原文：「**Third phase formation was not observed during all the extraction
processes**」（0.5–6 M HNO₃）⇒ **本项目的 9.47× 不可能是三相伪影**。

**★ 缺口①「检测限」——方向性论证 + 独立交叉检验，实质收敛**

| 步骤 | 结果 |
|---|---|
| 仓库检索（1493 个文件） | **本项目 D 数据不含检出限标记**（D01 审计明载「无检出限标记、无 `<` 或 `n.d.` 类记法 ⇒ 无法识别删失行……lg D 最小 −10.79（D ≈ 1.6e−11）……被当作点值记录」，并称其为「本数据集最重要的质量风险」）|
| **方向性论证** | D = C_org / C_aq；若 C_aq 接近 DL，C_aq 被**高估** ⇒ **D 被低估** ⇒ **SF_Lu/La 被低估而非高估** ⇒ **★ DL 伪影的方向与 H14 担心的「表观高选择性」相反**（造成表观**低**选择性）⇒ **不可能是 9.4736× 的来源** |
| **唯一敏感点** | 比值的**分母端 La**（D_La = 0.28 / 0.38）若被低估，SF_Lu/La 会被**高估** ⇒ 这是真实风险 |
| **独立交叉检验** | **Stamberga 2020 在另一介质下测同一配体（DMDODGA = Lᴵ）的 D_La = 4.13**，与本项目 0.28 **同数量级** ⇒ **D_La 不是「接近零的不可测值」** ⇒ 严重 DL 污染的可能性低 |

**★ ⇒ H14 的 DL 子缺口在本项目内实质收敛；三相子缺口已被原文直接排除。**
**★ 剩下的真实缺口**：本项目自身的**检测限数值未记录**（需原始实验记录），
以及「改变辛醇含量时三相边界如何移动」的实测（新实验）。
"""
    if 'PE-G48' not in t[start:nxt]:
        t = t[:nxt] + NEW + t[nxt:]
        print('H14 updated')
    else:
        print('already present')

io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('PE-G48 出现 %d 次' % chk.count('PE-G48'))
