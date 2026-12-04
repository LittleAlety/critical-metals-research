import io

p = 'scripts/_append_dec1091.py'
t = io.open(p, encoding='utf-8').read()

old = '''    ("DEC-1093",
     "【★★★★★★ ★ 一次「结论先于数据」的即时纠正（DEC-1072 的第二次应用）+ "
     "H07 的第二对确认】 "
     "**★ 纠正事件**：`pe_g92_liu2021_analysis.py` 的浓度维度结论**预写为**
     "「排序在 0.072 M 处反转（LII 优）」，**而实测数据显示三个浓度下 Lᴵ 全部更优**"
     "（比值 1.227 / 1.275 / 1.099），**没有反转** ⇒ **立即重写为与数据一致的表述**。''''''

new = '''    ("DEC-1093",
     "【★★★★★★ ★ 一次「结论先于数据」的即时纠正（DEC-1072 的第二次应用）+ "
     "H07 的第二对确认】 "
     "**★ 纠正事件**：`pe_g92_liu2021_analysis.py` 的浓度维度结论**预写为**"
     "「排序在 0.072 M 处反转（LII 优）」，**而实测数据显示三个浓度下 Lᴵ 全部更优**"
     "（比值 1.227 / 1.275 / 1.099），**没有反转** ⇒ **立即重写为与数据一致的表述**。'''

if old in t:
    t = t.replace(old, new)
    print('fixed line 52 issue')
else:
    print('anchor not found, trying direct fix')
    # 直接把裸换行字符串替换
    t = t.replace('**预写为**\n     "「排序在', '**预写为**"\n     "「排序在')

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)

import ast
try:
    ast.parse(t)
    print('语法 OK')
except SyntaxError as e:
    print('SyntaxError line', e.lineno, ':', e.text)
