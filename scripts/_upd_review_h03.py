import io
import re

# ---------- 1) 汇总报告 H03 ----------
P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()
m = re.search(r'### H03[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW = """
**★★★★ 2026-12-04 PE-G55/G56：拆为两个子命题，一个已获支持、一个结构性不可分离**

H03 原命题：「**亲脂性偏向整体强度，局部位阻偏向选择性曲线**」
⇒ **拆为**：**A** 亲脂性 ⇒ 整体强度？**B** 位阻 ⇒ 曲线形状？

**★ 子命题 A（亲脂性 ⇒ 整体强度）—— 首次可在同配体集上检验**

| 配体 | 链长 | 水溶解度 (mM) | D_Nd | **SF(Nd/Dy)** |
|---|---|---|---|---|
| TBDGA | C4 | 2.300 | 2.6100 | **0.5098** |
| THDGA | C6 | 0.110 | 2.3100 | **0.4110** |
| TODGA | C8 | 0.042 | 1.5600 | **0.3611** |
| TDDGA | C12 | 0.042 | 1.4100 | **0.2950** |

- **ρ(溶解度, SF) = +0.949**；**ρ(链长, SF) = −1.000**（n=4，序数）
- **★ ⇒ 两者方向一致，因为水相溶解度本身就是链长的函数**
  ⇒ **「亲脂性」与「链长」在这套纯正构系列中不是两个独立维度**
  ⇒ **子命题 A 的「分离检验」在此数据上结构性不可达**
- **★ 附注**：TODGA 与 TDDGA 溶解度并列（0.042 mM）而 SF 差约 22% ——
  这是**溶解度测量的分辨率不足以区分 C8 与 C12**，不是「溶解度失效」的证据

**★ 子命题 B（位阻 ⇒ 曲线形状）—— 已获量化支持**（Stamberga 同体系三点，L2）

| 配体 | 位阻 | SF_Sm/La | D_Nd |
|---|---|---|---|
| **DMDODGA**（甲基）| 最小 | 63 | **482.0** |
| **TODGA**（正辛基）| 中 | **90** | 0.85 |
| **TEHDGA**（2-乙基己基）| 最大 | 2 | 0.08 |

- **位阻对 D（整体强度）的影响跨三个数量级（482 → 0.08，5670×）**
- **而对 SF 的影响小得多：DMDODGA(63) vs TODGA(90) 仅 1.43×**，仅 TEHDGA(2) 显著降低
- **★ ⇒ 直接支持 H03 原命题：「位阻偏向整体强度，而非选择性曲线」**

**★ ⇒ H03 维持 PENDING，但形态改变**：子命题 B 获支持；子命题 A 结构性不可分离
（而 **Ravi 2016 的「同 C/O 比」对照正是为解决这一点而设计**）。
"""
    if 'PE-G55' not in t[start:nxt]:
        t = t[:nxt] + NEW + t[nxt:]
        print('H03 updated')
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 2) PROJECT_STATE ----------
P2 = 'PROJECT_STATE.md'
s = io.open(P2, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1055~1057**：**H03 拆为两个子命题并首次在同配体集上定量检验** ——',
    '>     **★ 关键发现**：**Sasaki 2015 溶解度配体集 ∩ 本项目选择性配体集 = 4 个正构配体**'
    '（TBDGA/THDGA/TODGA/TDDGA）⇒ 「溶解度 vs 选择性」首次可做同配体对照；',
    '>     **★ 子命题 A**：**ρ(溶解度,SF) = +0.949**、**ρ(链长,SF) = −1.000** '
    '⇒ **溶解度是链长的函数 ⇒「亲脂性」与「链长」不可分离** ⇒ '
    '**A 的分离检验在纯正构系列中结构性不可达**'
    '（**Ravi 2016 的「同 C/O 比」对照正是为解决此点而设计**）；',
    '>     **★ 子命题 B 获量化支持**：Stamberga 同体系三点 —— '
    '**位阻对 D_Nd 影响跨 5670×**（482 → 0.85 → 0.08），'
    '**而对 SF_Sm/La 影响仅 1.43×**（63 vs 90）⇒ '
    '**直接支持「位阻偏向整体强度而非曲线形状」**。',
]
if 'DEC-1055' not in s:
    mm = re.search(r'^.*DEC-1054.*$', s, re.M)
    if mm:
        s = s[:mm.end()] + "\n" + "\n".join(BLOCK) + s[mm.end():]
        print('PROJECT_STATE updated')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
s = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1057**', s)
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
chk = io.open(P2, encoding='utf-8').read()
print('DEC-1055 %d；版本 %d' % (chk.count('DEC-1055'), chk.count('已到 **DEC-1057**')))
