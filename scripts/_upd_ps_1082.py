import io
import re

P3 = 'PROJECT_STATE.md'
st = io.open(P3, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1082~1084**：**★ 正文限定句审计（与图注审计合流）** —— '
    '`scripts/pe_g86_body_audit.py` 两级筛选（限定语 ∧ 与本项目相关）'
    '⇒ 11 篇文献 43 条命中，**3 条有实质影响**：'
    '**① Stamberga 自述「假设聚集与有机相非理想性可忽略」⇒ 印证 H08 的关键前提**；'
    '**② Ellis「预测选择性系统性大于实测」⇒ 限定 H06 的 8.8 kcal/mol 为上界**；'
    '**③ Ravi 2016「仅在 0.1–3 M 比较 D」**；',
    '>     **★ 「n」的两个含义厘清**：Zhao 2026 的 **n_struct = 3**（溶液 [Ln·L3]³⁺）'
    'vs **n_slope = 2:1**（萃取体系，只对 La 陈述）**不矛盾**（原文：「various structures '
    'in the extraction system」）⇒ **PE-G62 的反算不受影响 ✓**（自校验仍通过），'
    '**但该量宜改称「配合物相对于 3 个自由配体的构象重排能（含配位数假设）」**；',
    '>     **★ 纪律确立**：**图注/表注决定「哪些点不能用」，正文限定句决定「结论能推多远」**'
    '⇒ 两条路径都不需要新数据 ⇒ 已固化为两个可复用脚本 '
    '`pe_g83_caption_audit.py` + `pe_g86_body_audit.py`。',
]
if 'DEC-1082' not in st:
    mm = re.search(r'^.*DEC-1081.*$', st, re.M)
    if mm:
        st = st[:mm.end()] + "\n" + "\n".join(BLOCK) + st[mm.end():]
        print('PROJECT_STATE 已更新')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
st = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1084**', st)
io.open(P3, 'w', encoding='utf-8', newline='\n').write(st)
chk = io.open(P3, encoding='utf-8').read()
print('DEC-1082 %d；DEC-1084 %d；版本 %d'
      % (chk.count('DEC-1082'), chk.count('DEC-1084'),
         chk.count('已到 **DEC-1084**')))
