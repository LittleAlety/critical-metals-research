import glob
import io
import re

p = 'scripts/pe_g30_pool_check.py'
t = io.open(p, encoding='utf-8').read()
cands = glob.glob('PLAN_E/**/stamberga2020_table1_15_DGA.csv', recursive=True)
assert cands, 'not found'
target = cands[0].replace('\\', '/')

# 用正则替换掉任何形如 "PLAN_E/g12.../...table1_15_DGA.csv" 的字面量
new, n = re.subn(r'"PLAN_E/g12[^"]*table1_15_DGA\.csv"',
                 '"%s"' % target, t)
print('replacements:', n, '->', target)
io.open(p, 'w', encoding='utf-8', newline='\n').write(new)
