import io
import re

# ---------- 1) 汇总报告 H02 ----------
P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()
t2 = re.sub(r'### H02[^\n]*—— NOT_IDENTIFIABLE',
            '### H02 支化越靠近酰胺氮，重稀土选择性抑制越强 —— PENDING（★ 本轮升级）', t)
if t2 != t:
    print('H02 标题已更新')
t = t2
m = re.search(r'### H02[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    NEW = """
**★★★★★ 2026-12-04 PE-G63~G66：重大修正 —— 所需配体家族存在**

**★ 原文全名（逐字）**：「N,N′-dimethyl-N,N′-di(**1-ethylhexyl**) diglycolamide
(DMDEHDGA, LI) and N,N′-dimethyl-N,N′-di(**2-ethylhexyl**) diglycolamide
(DMD2EHDGA, LII)」

**★ 变量控制表**

| 变量 | Zhao2025 对照 | 本项目 Lᴵ/Lᴵᴵ |
|---|---|---|
| 总组成（分子式）| **相同**（Me×2 + C8H17×2）| 相同（Me×2 + n-C8×2）|
| 链长 | **相同**（C8）| 相同（C8）|
| 支化次数 | **相同**（2）| 0 |
| **放开的唯一变量** | **支化位置（α vs β）** | 两端取代基的分配方式 |

**★ 条件核对（DEC-921 逐项通过）**：40/60 辛醇-煤油、3 M HNO₃、3 mM 示踪、25 °C、
三次平行 RSD<5% ⇒ **与本项目几乎完全一致 ⇒ D 序列口径可比**

**★ ⇒ 修正 DEC-1006 的「该配体家族目前不存在」判断。**

**★ 机制层关键发现（原文）**
> 「In Lᴵ, with an α-ethylhexyl alkyl chain, the **charge distribution between the two
> O_amide atoms is relatively uniform**. However, in Lᴵᴵ, with a β-ethylhexyl alkyl chain,
> it is **not uniform**」
> 且 α 位的 **O_amide 平均 ESP 更高**

**★ ★★ 这直接与本项目 H01 的「两端取代基分布均衡」形成机制层对应**：
**「分布均衡」在 Zhao 的体系里具体表现为「两端酰胺氧的电荷分布均匀」，
而 Zhao 的 α/β 对照恰恰就是「电荷分布均匀 vs 不均匀」的对照。**

**★ ⇒ 本项目迄今最强的一条跨体系机制对应**：
本项目 Lᴵ/Lᴵᴵ（分配方式不同 ⇒ 电荷分布不同 ⇒ SF_Lu/La 差 **9.47×**）
与 Zhao 2025 的 α/β 对照（支化位置不同 ⇒ 电荷分布不同 ⇒ 萃取性能不同）
**在「电荷分布均匀性」这一个机制变量上完全对应。**

**★ 剩余缺口**：①≥3 个位置点以建立单调性；②该对照的 14 镧系 D 序列；
③本项目自身配体的位置对照（需合成，超出本项目范围）

**★ 记号冲突（已登记）**：Zhao 2025 与本项目**都用「Lᴵ/Lᴵᴵ」**但指不同分子
⇒ 今后跨文献引用必须写全名或带来源标注。
"""
    if 'PE-G63' not in t[start:nxt]:
        t = t[:nxt] + NEW + t[nxt:]
        print('H02 条目已更新')
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 2) 终态总表生成脚本：H02 升级 ----------
P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()
i = s.find('    ("H02",')
j = s.find('    ("H03",', i)
assert i > 0 and j > i
NEW_BLOCK = '''    ("H02", "支化越靠近酰胺氮，重稀土选择性抑制越强",
     "PENDING（★ 本轮升级）",
     "★ **重大修正：所需配体家族存在** —— Zhao 2025 的 DMDEHDGA（α-位，1-ethylhexyl）"
     "与 DMD2EHDGA（β-位，2-ethylhexyl）是**同一分子式 Me×2+C8H17×2、"
     "仅支化位置不同**的纯位置对照（原文全名逐字核实 + DEC-1016 总组成判据通过）；"
     "条件与本项目几乎完全一致（40/60 辛醇-煤油、3 M HNO₃、3 mM、25 °C、三次平行）"
     "⇒ **修正 DEC-1006 的「该家族目前不存在」判断** "
     "★ 原文方向：「the Lᴵ (branched chain in the **α-position**) outperforms ligand Lᴵᴵ "
     "(branched chain in the **β-position**) in extraction performance」 "
     "★ **机制层关键发现**：α 位支化的配体**两端酰胺氧的电荷分布更均匀**，β 位则不均匀；"
     "且 α 位的 O_amide 平均 ESP 更高 "
     "⇒ **与本项目 H01「两端取代基分布均衡」形成机制层对应**（本项目迄今最强的跨体系机制对应）",
     "C545,C546",
     "**① ≥3 个位置点**以建立「越靠近越强」的单调性；"
     "**② 该对照的 14 镧系 D 序列**（用于与本项目 SF 对接）；"
     "**③ 本项目自身配体的位置对照**（化学合成，超出本项目范围）",
     "文献可得", "变量在可及化学空间中不可分离（非数据问题）"),
'''
s = s[:i] + NEW_BLOCK + s[j:]
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('总表脚本已更新 H02')

# ---------- 3) PROJECT_STATE ----------
P3 = 'PROJECT_STATE.md'
st = io.open(P3, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1066~1068**：**H02 重大修正 —— 所需配体家族存在** —— '
    '**Zhao 2025 的 DMDEHDGA（α-位）/ DMD2EHDGA（β-位）是同一分子式 Me×2+C8H17×2、'
    '仅支化位置不同的纯位置对照**（原文全名逐字 + DEC-1016 判据通过），'
    '条件与本项目几乎完全一致 ⇒ **修正 DEC-1006 的「该家族目前不存在」判断**；',
    '>     **★ 机制层关键发现**：**α 位支化的配体，两端酰胺氧的电荷分布更均匀**（β 位不均匀），'
    '且 α 位 O_amide 平均 ESP 更高 '
    '⇒ **与本项目 H01「两端取代基分布均衡」形成机制层对应** '
    '⇒ **本项目迄今最强的一条跨体系机制对应**'
    '（本项目 Lᴵ/Lᴵᴵ 分配不同 ⇒ 电荷分布不同 ⇒ SF_Lu/La 差 9.47×，与之完全对应）；',
    '>     **★ 记号冲突已登记**：Zhao 2025 与本项目**都用「Lᴵ/Lᴵᴵ」但指不同分子** '
    '⇒ **今后跨文献引用必须写全名或带来源标注**（DEC-1068 四条处置规范）；',
    '>     **★ ⇒ NOT_IDENTIFIABLE 由 5 降为 4，H02 转 PENDING。**',
]
if 'DEC-1066' not in st:
    mm = re.search(r'^.*DEC-1065.*$', st, re.M)
    if mm:
        st = st[:mm.end()] + "\n" + "\n".join(BLOCK) + st[mm.end():]
        print('PROJECT_STATE 已更新')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
st = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1068**', st)
io.open(P3, 'w', encoding='utf-8', newline='\n').write(st)
chk = io.open(P3, encoding='utf-8').read()
print('DEC-1066 %d；版本 %d' % (chk.count('DEC-1066'), chk.count('已到 **DEC-1068**')))
