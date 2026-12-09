import io
import re

P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()

# ---- H12 ----
m = re.search(r'### H12[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW12 = """
**★★★★ 2026-12-04 PE-G45/G46：可析出一个已成立的子命题**

**★ 同一体系内的直接证据**（Swami 2018 IECR, Nd(III), 全部 L2 印刷结论段）：

| 量 | 排序 |
|---|---|
| 自聚集倾向 | THDGA < TODGA < TDDGA < TDdDGA |
| **载金属后聚集尺寸** | **TDdDGA < TDDGA < TODGA < THDGA（方向相反！）** |
| 载金属后分散性 | THDGA < TODGA < TDDGA < TDdDGA |
| **Nd(III) 装载量** | **TDdDGA < TDDGA < TODGA < THDGA（短链装载更多）** |
| **三相倾向** | **TDdDGA < TDDGA < TODGA < THDGA（短链更易三相）** |

**★ 结构要点：「自聚集倾向」与「载金属后聚集尺寸」方向相反，
而「Nd 装载量」与「三相倾向」同向**
⇒ **聚集行为与性能的关系在同一体系内即是非单调的。**

**★ 子命题成立：「结构/条件 → 聚集量与性能量均非单调」**
**★ 原命题维持 NOT_IDENTIFIABLE**：它要求**同条件的「聚集量 × 性能量」配对测量**
（`new_data_required` 明写「DLS/SAXS with same-condition extraction data」），
而本项目的聚集数据来自**不同文献、不同条件**。
"""
    if 'PE-G45' not in t[start:nxt]:
        t = t[:nxt] + NEW12 + t[nxt:]
        print('H12 updated')

# ---- H17 ----
m = re.search(r'### H17[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW17 = """
**★★★★ 2026-12-04 PE-G45/G46：拆成三个子命题，其中两个已成立**

原命题「配体溶解度与有机相聚集调节表观萃取选择性」把**三个不同的量**当成一个链条。
正确处理是拆分：

| 子命题 | 状态 | 证据 |
|---|---|---|
| **① 水相溶解度随链长/支化的单调性** | **已成立** | Sasaki 2015（L2）：TMDGA/TEDGA 无限溶解 → TPDGA **57** → TBDGA **2.3** → TADGA **0.27** → THDGA **0.110** → TODGA/TDDGA **0.042 mM**（**跨 4 个数量级，严格单调**）|
| **② 聚集随链长/支化** | **已成立** | Swami 2018/2020 的聚集排序（L2，见 H12 条目）|
| **③ 三者与选择性的同条件配对关系** | **确认不可达** | Sasaki 的溶解度序列与本项目的选择性数据**不在同一配体集上** ⇒ 无同条件配对 |

**★ ⇒ ①②已可判定（SUPPORTED_WEAK 级），③ 明确不可达 ⇒ 原命题维持 NOT_IDENTIFIABLE。**
"""
    if 'PE-G45' not in t[start:nxt]:
        t = t[:nxt] + NEW17 + t[nxt:]
        print('H17 updated')

io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('PE-G45 出现 %d 次' % chk.count('PE-G45'))
print('含 2410（应保留，H15 相关）:', '2410' in chk)
