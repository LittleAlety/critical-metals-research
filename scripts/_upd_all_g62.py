import io
import re

# ---------- 1) 汇总报告 H06 追加本轮 ----------
P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()
m = re.search(r'### H06[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW = """
**★★★★★ 2026-12-04 PE-G62：首次实现「3 个 DFT 点锚定 14 个实验点」**

**★ 前提**：**Zhao 2026 的配体 DMDODGA = 本项目 Lᴵ**，且条件与本项目完全相同
（3 M HNO₃ / 40-60 辛醇-煤油）⇒ 可直接对接。

**★ 检验①**：以 **Ellis 2020 明确给出的先验形状**（「a quadratic dependence on the ionic
radius」）为模型 `logD = a·(1/r)² + b·(1/r) + c`（**不是事后拟合**），
用 Zhao 的 **La/Eu/Yb 三点**定系数（a = +12.6124、b = −14.0802、c = +2.4966），预测其余 11 元素。

| | 残差范围 | **RMS 残差** | 离群点 |
|---|---|---|---|
| 11 个非锚点 | −0.347（Nd）… +0.377（Er） | **0.2291 log（1.69 倍）** | **无** |

**⇒ 通过事先声明的 0.5 log（3 倍）阈值。**

**★ 边界**：①三个锚点不是随机的（覆盖两端与中部）⇒ **不能声称「3 点即可预测全序列」**，
只能说「**该二次形状能同时容纳 3 个 DFT 锚点与 11 个独立实验点**」；②DFT 气相 vs 实验液相；
③Shannon 半径为外部常数。

**★ 检验②：「竞争」的定量含义**

| 金属 | O_ether (Å) | MBO_avg | D(Lᴵ) | logD |
|---|---|---|---|---|
| La | 2.724 | 0.208 | 0.28 | −0.5528 |
| Eu | 2.548 | 0.215 | 49.21 | 1.6921 |
| Yb | 2.464 | 0.221 | 1035.87 | 3.0153 |

- **MBO_avg 只变 6.3%**；醚氧键长缩短 0.260 Å
- **而 logD 变 3.568 个数量级**

**⇒ 若只有「结合增益」一个因素，6.3% 的变化不可能产生 3.57 个数量级的差异
⇒ 必然存在另一个主导因素与之竞争或放大。**

**★ ⇒ H06 的精化表述**：
> **「结合增益（及其应变代价）在镧系上的变化幅度，远小于萃取选择性的变化幅度
> ⇒ 竞争的结果由其他维度决定；且应变项的方向依赖配体骨架。」**

**★ 附带纠错**：首版 Gd 出现 +0.86 log 假离群点 ⇒ 回查发现 **Shannon 八配位半径中
Gd 被误写为 1.000 Å（实为 0.938）** ⇒ 修正后 RMS 残差由 0.3461 降至 0.2291 log。
**★ 纪律：离群点先查输入，不是先归因于模型；外部常数表同样需要核查。**
"""
    if 'PE-G62' not in t[start:nxt]:
        t = t[:nxt] + NEW + t[nxt:]
        print('H06 已追加 PE-G62')
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 2) 终态总表生成脚本 ----------
P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()
old = '''     "**「结合增益」一侧的同体系定量值**（Zhao Table 1 的键长与 MBO 可作部分替代）",
     "文献可得 / 计算", "—"),'''
new = '''     "④ **★ 3 个 DFT 点锚定 14 个实验点通过**：以 Ellis 的先验二次形状 "
     "logD = a(1/r)²+b(1/r)+c，用 Zhao 的 La/Eu/Yb 三点定系数 "
     "⇒ 11 个非锚点的 RMS 残差 **0.2291 log（1.69 倍）**，无离群点 "
     "⑤ **★ 「竞争」的定量含义**：MBO_avg La→Yb 仅变 **6.3%**（0.208→0.221，"
     "醚氧键长缩短 0.260 Å），**而 logD 变 3.568 个数量级** "
     "⇒ 若只有「结合增益」一个因素则不可能 ⇒ **必然有另一主导因素竞争/放大**",
     "C493,C494,C495,C539,C540,C542,C543",
     "**「结合增益」一侧的同体系定量值**（Zhao Table 1 的键长与 MBO 已部分覆盖）"
     "与本项目 SF 的定量对应",
     "文献可得 / 计算", "—"),'''
assert old in s, 'H06 缺口锚点未找到'
s = s.replace(old, new, 1)
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('总表脚本已更新')

# ---------- 3) PROJECT_STATE ----------
P3 = 'PROJECT_STATE.md'
st = io.open(P3, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1063~1065**：**首次实现「3 个 DFT 点锚定 14 个实验点」** —— '
    'Zhao 2026 的配体 = 本项目 Lᴵ、条件相同 ⇒ 以 Ellis 的**先验**二次形状 '
    '`logD = a(1/r)²+b(1/r)+c` 用 La/Eu/Yb 三点定系数 '
    '⇒ **11 个非锚点的 RMS 残差 = 0.2291 log（1.69 倍）**，无离群点，'
    '**通过事先声明的 0.5 log 阈值**；',
    '>     **★「竞争」的定量含义**：**MBO_avg La→Yb 仅变 6.3%**（醚氧键长缩短 0.260 Å），'
    '**而 logD 变 3.568 个数量级** ⇒ **若只有「结合增益」一个因素则不可能** '
    '⇒ **必然有另一主导因素竞争/放大** ⇒ **H06 精化为「结合增益（及其应变代价）的变化幅度'
    '远小于萃取选择性的变化幅度 ⇒ 竞争结果由其他维度决定；且应变项方向依赖配体骨架」**；',
    '>     **★ 纠错记录**：首版 Gd 假离群点（+0.86 log）⇒ 回查发现 **Shannon 八配位半径'
    '把 Gd 误写为 1.000 Å（实为 0.938）** ⇒ 修正后 RMS 由 0.3461 降至 0.2291 log '
    '⇒ **纪律：离群点先查输入，不是先归因于模型；外部常数表同样需核查**。',
]
if 'DEC-1063' not in st:
    mm = re.search(r'^.*DEC-1062.*$', st, re.M)
    if mm:
        st = st[:mm.end()] + "\n" + "\n".join(BLOCK) + st[mm.end():]
        print('PROJECT_STATE 已更新')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
st = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1065**', st)
io.open(P3, 'w', encoding='utf-8', newline='\n').write(st)
chk = io.open(P3, encoding='utf-8').read()
print('DEC-1063 %d；版本 %d' % (chk.count('DEC-1063'), chk.count('已到 **DEC-1065**')))
