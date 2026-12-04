import io
import re

p = 'scripts/pe_g62_zhao_anchor.py'
t = io.open(p, encoding='utf-8').read()

old = '''SHANNON8 = {
    "La": 1.216, "Ce": 1.114, "Pr": 1.028, "Nd": 1.000, "Pm": 0.970,
    "Sm": 0.958, "Eu": 0.947, "Gd": 1.000, "Tb": 0.923, "Dy": 0.912,
    "Ho": 0.901, "Er": 0.890, "Tm": 0.880, "Yb": 0.868, "Lu": 0.861,
}'''

new = '''# ★ Shannon 八配位 Ln³⁺ 半径（Å）
#   ★ 修正记录：初版误将 Gd 写作 1.000（那是 Nd 的值），
#   导致 Gd 的 1/r = Nd 的 1/r ⇒ 预测值被强制等于 Nd 的预测值
#   ⇒ 出现 +0.86 log 的假离群点。**离群点触发输入核查**（DEC-961 的同族纪律）。
SHANNON8 = {
    "La": 1.216, "Ce": 1.114, "Pr": 1.028, "Nd": 1.000, "Pm": 0.970,
    "Sm": 0.958, "Eu": 0.947, "Gd": 0.938, "Tb": 0.923, "Dy": 0.912,
    "Ho": 0.901, "Er": 0.890, "Tm": 0.880, "Yb": 0.868, "Lu": 0.861,
}'''

assert old in t
t = t.replace(old, new)

# 加一条离群点检查（自校验）
old2 = '''    rms = math.sqrt(sum(r * r for r in res) / len(res))'''
new2 = '''    rms = math.sqrt(sum(r * r for r in res) / len(res))
    # ★ 离群点检查：残差 > 3 倍或 < 1/3 倍者单独列出并**触发输入核查**
    outliers = [(el, r) for el, r in zip(
        [e for e in ORDER if e not in anchor], res)
        if abs(r) > 0.48 or (r < 0 and 10 ** r < 0.33)]
    if outliers:
        print("\\n  ★ 离群点（|残差| > 0.48 log 或倍数 > 3）：")
        for el, r in outliers:
            print("     %-4s 残差 %+.4f log（%.2f 倍）⇒ **须回查该元素的输入数据**"
                  % (el, r, 10 ** r))'''
assert old2 in t
t = t.replace(old2, new2)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
