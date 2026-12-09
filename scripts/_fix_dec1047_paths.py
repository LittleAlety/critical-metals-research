import io
import re

# ---------- 1) 修正 DECISIONS.md 中的路径 ----------
D = 'DECISIONS.md'
t = io.open(D, encoding='utf-8').read()
n = t.count('PLAN_E/g08_swami2018_pm/swami2018_qualitative_orders.csv')
t = t.replace('PLAN_E/g08_swami2018_pm/swami2018_qualitative_orders.csv',
              'PLAN_E/g04_swami2018/swami2018_qualitative_orders.csv')
io.open(D, 'w', encoding='utf-8', newline='\n').write(t)
print('DECISIONS 路径修正：%d 处' % n)

# ---------- 2) 补 PROJECT_STATE 对 DEC-1043 的提及 ----------
P = 'PROJECT_STATE.md'
s = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1043**：**H07 的四个剩余缺口** —— ①只有一对配体；②平台位置相同 ≠ 平台高度相同；'
    '③逐元素峰值酸度未做成可复算数值表（**判定等级 L2**）；④曲线各点误差棒未系统给出',
]
if 'DEC-1043' not in s:
    m = re.search(r'^.*DEC-1042.*$', s, re.M)
    if m:
        s = s[:m.end()] + "\n" + "\n".join(BLOCK) + s[m.end():]
        print('DEC-1043 inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('DEC-1043 already present')
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1043 %d' % chk.count('DEC-1043'))
