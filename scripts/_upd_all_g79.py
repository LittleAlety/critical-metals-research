import io
import re

# ---------- 1) 汇总报告 H12 ----------
P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()
m = re.search(r'### H12[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW = """
**★★★★★ 2026-12-04 PE-G85：★ 子命题获原文级自证**

**Swami 2018 印刷结论段逐字**：
> 「The tendency of self-aggregation increased in the order **THDGA < TODGA < TDDGA < TDdDGA**.
> **In contrast to this**, the aggregation tendency of acid or Nd(III) extracted organic phase
> increased in order **TDdDGA < TDDGA < TODGA < THDGA**」

**★ ⇒ 原文本身就用「In contrast to this」指出两个方向相反**
⇒ 子命题「结构/条件 → 聚集量与性能量均非单调」由「本项目解读」升级为**原文级自证**。

**★ 附带核实**：本项目的五条 Swami 排序转录与原文**逐条对应，无误**。
"""
    if 'PE-G85' not in t[start:nxt]:
        t = t[:nxt] + NEW + t[nxt:]
        print('H12 已追加')
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 2) 终态总表脚本：H12 依据 ----------
P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()
old = '''     "★ **子命题「结构/条件 → 聚集量与性能量均非单调」已成立**（Swami 2018 IECR, Nd, L2）："
     "**自聚集倾向** THDGA<TODGA<TDDGA<TDdDGA 与 **载金属后聚集尺寸** "
     "TDdDGA<TDDGA<TODGA<THDGA **方向相反**；**Nd 装载量**与**三相倾向**同向。"
     "★ 原命题仍需**同条件的「聚集量 × 性能量」配对测量**，本项目聚集数据来自不同文献、不同条件",'''
new = '''     "★ **子命题「结构/条件 → 聚集量与性能量均非单调」已成立**（Swami 2018 IECR, Nd, L2）："
     "**自聚集倾向** THDGA<TODGA<TDDGA<TDdDGA 与 **载金属后聚集尺寸** "
     "TDdDGA<TDDGA<TODGA<THDGA **方向相反**；**Nd 装载量**与**三相倾向**同向。"
     "★ **原文级自证（PE-G85）**：Swami 印刷结论段用「**In contrast to this**」"
     "明确指出两个方向相反 ⇒ 子命题不再是本项目的解读，而是原文自述 "
     "★ 原命题仍需**同条件的「聚集量 × 性能量」配对测量**，本项目聚集数据来自不同文献、不同条件",'''
assert old in s, 'H12 依据锚点未找到'
s = s.replace(old, new)
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('总表脚本已更新 H12')

# ---------- 3) PROJECT_STATE ----------
P3 = 'PROJECT_STATE.md'
st = io.open(P3, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1079~1081**：**★「图注/脚注审计」系统化为独立审计路径** —— '
    '`scripts/pe_g83_caption_audit.py` 批量提取 **11 篇关键文献 × 约 130 条图注/表注**，'
    '用 32 条限定语关键词自动筛查 ⇒ 13 条命中（**3 条有实质影响**）；'
    '**★ 该路径不需要任何新数据，只需完整读一遍图注/脚注/结论段**；',
    '>     **★ 三条限定的核实结果**：①Stamberga Fig.3 的「**>97% 萃取**」红线 —— '
    '**影响为零**（本项目未转录该图，风险已登记）；'
    '②Ellis Fig.2 的「**配位数 = 9 假设**」—— **影响有限**'
    '（本项目用 Zhao 2026 DFT + 自有实验 logD，不依赖其曲线）；'
    '③Swami Fig.6 的「**THDGA 在 2 M HNO₃ 形成三相**」—— **影响为零**'
    '（Figure 6 本身用 3 M；两条排序已分别标注）'
    '⇒ **★ 保留长期限定：酸度 ≤ 2 M 的 THDGA 聚集数据不可用**；',
    '>     **★ H12 子命题获原文级自证**：Swami 印刷结论段用「**In contrast to this**」'
    '明确指出自聚集倾向与载酸/载金属后聚集倾向**方向相反** '
    '⇒ 由「本项目解读」升级为**原文自述**；本项目五条排序转录与原文逐条对应无误。',
]
if 'DEC-1079' not in st:
    mm = re.search(r'^.*DEC-1078.*$', st, re.M)
    if mm:
        st = st[:mm.end()] + "\n" + "\n".join(BLOCK) + st[mm.end():]
        print('PROJECT_STATE 已更新')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
st = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1081**', st)
io.open(P3, 'w', encoding='utf-8', newline='\n').write(st)
chk = io.open(P3, encoding='utf-8').read()
print('DEC-1079 %d；版本 %d' % (chk.count('DEC-1079'), chk.count('已到 **DEC-1081**')))
