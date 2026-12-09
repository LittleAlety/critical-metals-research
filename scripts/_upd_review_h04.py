import io
import re

# ---------- 1) 汇总报告 H04 条目 ----------
P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()
m = re.search(r'### H04[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW = """
**★★★★ 2026-12-04 PE-G51~G54：性质改变 —— 已有单调数据 + 一个非单调信号**

**★ 本项目的正构链长序列（现算，L2）**

| 链长 | 配体 | D_Nd | D_Dy | **SF(Nd/Dy)** | 逐段降幅 |
|---|---|---|---|---|---|
| C4 | TBDGA | 2.6100 | 5.1200 | **0.5098** | −19.4% |
| C6 | THDGA | 2.3100 | 5.6200 | **0.4110** | −12.1% |
| C8 | TODGA | 1.5600 | 4.3200 | **0.3611** | **−18.3%（反弹）** |
| C12 | TDDGA | 1.4100 | 4.7800 | **0.2950** | — |

- **严格单调下降，跨度 1.728×；在 C4–C12 区间内未观察到「最优区间」**
- **★ 但 C8→C12 的降幅（−18.3%）大于 C6→C8（−12.1%）**
  ⇒ **「降幅非单调」是「最优区间」可能存在的第一个信号**
- 单调外推给出 C14 ≈ 0.229、C16 ≈ 0.178 ⇒ 不存在最优区间（**外推，非数据**）

**★ 外部对照（Ravi 2016 印刷正文，L2）**
- 链长共识：「the distribution ratio of trivalent metal ions **increased upon decreasing
  the chain length**」⇒ **与本项目方向一致 ✓**
- **Am 与 Eu 在配体维度上同序**（TODGA > DEHDODGA > TEHDGA）⇒ 本项目的 SF 趋势**不是金属特异的**

**★ ⇒ 判定维持 PENDING，但性质改变**：从「缺数据」变为
「**已有数据给出单调趋势，而可能的非单调信号出现在 C8→C12 的降幅反弹上**」
**★ 缺口精确化**：同一介质/同一配体浓度/同一金属对下的 **正构 C10、C14、C16** 的 D 值或 SF。
"""
    if 'PE-G51' not in t[start:nxt]:
        t = t[:nxt] + NEW + t[nxt:]
        print('H04 updated')
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 2) 核心成果文件：统一结论表述精化 ----------
P2 = 'outputs/CORE_FINDINGS.md'
c = io.open(P2, encoding='utf-8').read()
OLD = """> **在 DGA–镧系溶剂萃取体系中，「配体结构 → 镧系选择性」不是一个函数关系。**
> 选择性由**多个正交维度**共同决定，且**这些维度之间存在交互作用** ——
> 改变其中一维，会改变另一维上的排序。
> 任何用**单一标量**（如「位阻」「亲脂性」「均衡度」）解释选择性的模型，
> 都会被同一体系的反例推翻。"""

NEW = """> **在 DGA–镧系溶剂萃取体系中，「配体结构 → 镧系选择性」不是一个函数关系。**
> 选择性由**多个正交维度**共同决定，且**这些维度之间存在交互作用** ——
> 改变其中一维，会改变另一维上的排序。
> 任何用**单一标量**（如「位阻」「亲脂性」「均衡度」）解释选择性的模型，
> 都会被同一体系的反例推翻。

**★ 精确化（2026-12-04 PE-G54 补充）**：上述结论指的是
**「结构变化的效应符号」随金属对翻转**（本项目 Ln 与 Stamberga Ln 的实测）；
而**「配体之间的绝对排序」在某些维度上仍可一致**
（Ravi 2016 原文：Am 与 Eu 在支化序列上给出**同一排序**
TODGA > DEHDODGA > TEHDGA）。**⇒ 二者互补，不矛盾。**"""

if OLD in c:
    c = c.replace(OLD, NEW, 1)
    print('CORE_FINDINGS 统一结论已精化')
else:
    print('CORE_FINDINGS 锚点未找到')
io.open(P2, 'w', encoding='utf-8', newline='\n').write(c)
