import csv
import io
import re

# ---------- 1) 修正转录表：TODGA Nd 1.56 → 1.57 ----------
SRC = 'PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv'
rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))
n_fixed = 0
for r in rows:
    if (r['normalized_ligand'] == 'TODGA' and r['metal'] == 'Nd'
            and r['D'].strip() == '1.56'):
        r['D'] = '1.57'
        r['notes'] = (r.get('notes', '') +
                      ' [2026-12-04 修正：原文印刷为 1.57，此前误录 1.56；'
                      'DEC-1101]').strip()
        n_fixed += 1
with open(SRC, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print('转录表修正：%d 处（TODGA Nd 1.56 → 1.57）' % n_fixed)

# 重算 SF(Nd/Dy) 序列
LIGS = ["TBDGA", "THDGA", "TODGA", "TDDGA"]
CH = {"TBDGA": "C4", "THDGA": "C6", "TODGA": "C8", "TDDGA": "C12"}
def D(lig, m):
    return float([r['D'] for r in rows
                  if r['normalized_ligand'] == lig and r['metal'] == m][0])
print('\n修正后的 SF(Nd/Dy) 序列：')
seq = []
for lig in LIGS:
    sf = D(lig, 'Nd') / D(lig, 'Dy')
    seq.append((CH[lig], sf))
    print('  %s %.4f' % (CH[lig], sf))
mono = all(b <= a for a, b in zip([s for _, s in seq], [s for _, s in seq][1:]))
print('  ⇒ 严格单调下降 =', mono)

# ---------- 2) 终态总表脚本：H04 升级 ----------
P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()
i = s.find('    ("H04",')
j = s.find('    ("H05",', i)
assert i > 0 and j > i
NEW_H04 = '''    ("H04", "正构链长的最优区间",
     "SUPPORTED_WEAK（★ 本轮升级）",
     "① 本项目正构 C4/C6/C8/C12 的 SF(Nd/Dy) **严格单调**下降（修正后 0.5098/0.4110/"
     "0.3634/0.2950，跨度 1.73×）—— 但 SF 与 D 是不同的响应（见⑤）"
     "② **★★ Mowafy Table 1 原文级验证后（80 值逐格核对，79 一致 + 1 处转录误差已修正）**："
     "**8 金属中 7 个的 D 序列非单调** —— 6 个 **C6 峰**（Sm 3.72/Eu 3.41/Gd 4.11/"
     "Dy 5.62/Er 6.12/Lu 6.95）+ La 的 C8 下探-C12 回升；"
     "**Dy/Er/Lu 还有 C8 下探、C12 回升的二段非单调**；**唯一例外 Nd 严格单调** "
     "⇒ **最优链长 = C6（多数金属）** "
     "③ **★ 与 SF 的并列关系**：Nd 的 D 峰在 C4、Dy 的 D 峰在 C6 ⇒ "
     "**SF(Nd/Dy) 单调下降与 D 的 C6 峰不矛盾**（分子分母各自达峰，比值可单调）"
     "⇒ **精确表述：「萃取能力（D）存在最优链长（C6，多数金属）；"
     "分离能力（SF）在同区间单调变化 —— 二者是不同的响应」** "
     "④ **★ Sasaki 2001 独立印证**：n-dodecane 中 C6→C8 平坦（−0.05 log）、"
     "C8→C10 下降（−0.42 log）⇒ 两套文献、两种稀释剂都支持「非单调/平坦段」 "
     "⑤ **★ 稀释剂依赖**：toluene 单调下降 vs n-dodecane C6–C8 平坦 ⇒ "
     "**「最优区间」必须在特定稀释剂内陈述（DEC-921）** "
     "⑥ **★ 修正记录**：Mowafy 表注豁免列表笔误（应为 La 和 Nd，误写 La 和 Sm）；"
     "本项目转录 TODGA Nd 1.56→1.57（SF C8 0.3611→0.3634，不改变结论）",
     "C572,C573,C574,C575,C576,C577",
     "更密的链长点（C5/C7/C10 在甲苯体系）；C14/C16；多金属对",
     "文献可得", "—"),
'''
s = s[:i] + NEW_H04 + s[j:]
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
print('总表脚本 H04 已升级')

# ---------- 3) PROJECT_STATE ----------
P3 = 'PROJECT_STATE.md'
st = io.open(P3, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1099~1101**：**H04 升级 PENDING -> SUPPORTED_WEAK（本项目第五个 '
    'SUPPORTED_WEAK）** —— **Mowafy Table 1 原文级验证（80 值逐格核对，79 一致 + '
    '1 处转录误差已修正：TODGA Nd 1.56->1.57）**后：**8 金属中 7 个的 D 序列非单调**'
    '（6 个 C6 峰 + La 下探-回升；Dy/Er/Lu 还有 C8 下探、C12 回升）；'
    '**唯一例外 Nd 严格单调** => **最优链长 = C6**；',
    '>     **与 SF 的并列关系**：Nd 的 D 峰在 C4、Dy 的 D 峰在 C6 => '
    '**SF(Nd/Dy) 单调下降与 D 的 C6 峰不矛盾**（分子分母各自达峰，比值可单调）'
    '=> **精确表述：「萃取能力（D）存在最优链长（C6，多数金属）；'
    '分离能力（SF）在同区间单调变化 —— 二者是不同的响应」**；',
    '>     **两处修正**：Mowafy 表注豁免列表笔误（应为 La 和 Nd，误写 La 和 Sm）；'
    '本项目转录 TODGA Nd 1.56->1.57（SF C8 0.3611->0.3634，不改变结论）；'
    '**「读取过」!= 「验证过」**：决定结论的转录表应做原文级复核。',
]
if 'DEC-1099' not in st:
    m = re.search(r'^.*DEC-1098.*$', st, re.M)
    if m:
        st = st[:m.end()] + "\n" + "\n".join(BLOCK) + st[m.end():]
        print('PROJECT_STATE 已更新')
    else:
        print('NO ANCHOR'); raise SystemExit(1)
else:
    print('already present')
st = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1101**', st)
io.open(P3, 'w', encoding='utf-8', newline='\n').write(st)
chk = io.open(P3, encoding='utf-8').read()
print('DEC-1099 %d；版本 %d' % (chk.count('DEC-1099'), chk.count('已到 **DEC-1101**')))
