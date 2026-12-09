import io
import re

# 1) 修脚本（供未来复跑）
p = 'scripts/_append_dec1020.py'
t = io.open(p, encoding='utf-8').read()
if '14/14' in t:
    t = t.replace('"**LI 优于 LII 的元素 = 14/14**（含 La/Ce 例外，见下）；"',
                  '"**LI 优于 LII 的元素 = 12/14**（仅 La 与 Ce 例外：La 0.7368、Ce 0.6509）；"')
    t = t.replace('"**轻稀土 La–Nd 的 D 比中位数 ≈ 0.71（LI 略低）**，"',
                  '"**D 比（Pr→Lu）：1.4577 / 1.2239 / 4.1075 / 6.0903 / 12.1747 / 4.9671 / '
                  '6.6282 / 6.4530 / 9.0978 / 9.5535 / 5.7389 / 6.9806 ⇒ 除 La/Ce 外全部 > 1**；"')
    t = t.replace('"**重稀土 Gd–Lu 的 D 比中位数 ≈ 7.6（LI 显著高）** "',
                  '"**轻稀土段 La–Nd 中位数 1.2239；重稀土段 Gd–Lu 中位数 6.9806** "')
    t = t.replace('"而不是「所有元素的 D」** —— La/Ce 上 LI 的 D 反而略低于 LII"',
                  '"而不是「所有元素的 D」** —— **只有 La 与 Ce 上 LI 的 D 略低于 LII**"')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
    print('脚本已修正')

# 2) 直接改 DECISIONS.md 中已写入的那一条
d = 'DECISIONS.md'
s = io.open(d, encoding='utf-8').read()
n = 0
reps = [
    ("**LI 优于 LII 的元素 = 14/14**（含 La/Ce 例外，见下）；",
     "**LI 优于 LII 的元素 = 12/14**（仅 La 与 Ce 例外：La 0.7368、Ce 0.6509）；"),
    ("**轻稀土 La–Nd 的 D 比中位数 ≈ 0.71（LI 略低）**，",
     "**D 比（Pr→Lu）：1.4577 / 1.2239 / 4.1075 / 6.0903 / 12.1747 / 4.9671 / 6.6282 / "
     "6.4530 / 9.0978 / 9.5535 / 5.7389 / 6.9806 ⇒ 除 La/Ce 外全部 > 1**；"),
    ("**重稀土 Gd–Lu 的 D 比中位数 ≈ 7.6（LI 显著高）**",
     "**轻稀土段 La–Nd 中位数 1.2239；重稀土段 Gd–Lu 中位数 6.9806**"),
    ("而不是「所有元素的 D」** —— La/Ce 上 LI 的 D 反而略低于 LII",
     "而不是「所有元素的 D」** —— **只有 La 与 Ce 上 LI 的 D 略低于 LII**"),
]
for a, b in reps:
    if a in s:
        s = s.replace(a, b)
        n += 1
io.open(d, 'w', encoding='utf-8', newline='\n').write(s)
print('DECISIONS.md 修正 %d 处' % n)

# 3) 判定表与汇总报告
for f in ('PLAN_C/PLAN_C_COMPLETION_REPORT.md',
          'outputs/H01_H17_CONSOLIDATED_REVIEW.md'):
    x = io.open(f, encoding='utf-8').read()
    m = 0
    for a, b in [
        ("轻稀土 La–Nd 的 D 比中位数 ≈ **0.71**、重稀土 Gd–Lu ≈ **7.6**",
         "**LI 优于 LII 的元素 12/14**（仅 La/Ce 例外）；"
         "轻稀土段 La–Nd 中位数 **1.2239**、重稀土段 Gd–Lu 中位数 **6.9806**"),
        ("轻稀土 La–Nd 的 D 比中位数 ≈ **0.71**，重稀土 Gd–Lu ≈ **7.6**",
         "**LI 优于 LII 的元素 12/14**（仅 La/Ce 例外）；"
         "轻稀土段 La–Nd 中位数 **1.2239**、重稀土段 Gd–Lu 中位数 **6.9806**"),
        ("均衡提高的是**重端相对轻端的富集**，**不是所有元素的 D**",
         "均衡提高的是**重端相对轻端的富集**，**不是所有元素的 D**（**仅 La 与 Ce 例外**）"),
    ]:
        if a in x:
            x = x.replace(a, b)
            m += 1
    io.open(f, 'w', encoding='utf-8', newline='\n').write(x)
    print('%s 修正 %d 处' % (f, m))
