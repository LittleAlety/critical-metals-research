import io
import re

p = 'scripts/pe_g44_h07_assess.py'
t = io.open(p, encoding='utf-8').read()

# Liu2022 的引文：正则在 "D_Ln" 中间遇到下划线/空格差异；改用更宽松的匹配
old = '        ("shape_and_max", r"[^.]{0,340}maximum value of D[^.]{0,340}\\."),'
new = '        ("shape_and_max", r"[^.]{0,200}increases and then slightly decreases[^.]{0,400}\\."),'
if old in t:
    t = t.replace(old, new)
    print('shape_and_max regex fixed')
else:
    print('anchor missing')

# no_third_phase / mechanism 在 Liu2022 的匹配：允许 "H+" 中的 + 号导致断句
old2 = '        ("mechanism", r"[^.]{0,340}competitive effect of H[^.]{0,340}\\."),'
new2 = '        ("mechanism", r"[^.]{0,340}competitive effect of H\\+[^.]{0,340}\\."),'
if old2 in t:
    t = t.replace(old2, new2)
    print('mechanism regex fixed')

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('written')
