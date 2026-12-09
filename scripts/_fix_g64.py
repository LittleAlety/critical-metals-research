import io
import re

p = 'scripts/pe_g64_zhao2025_cmp.py'
t = io.open(p, encoding='utf-8').read()

# carbons 返回 int，调用处误当可迭代
t = t.replace("sum(carbons(LI))", "carbons(LI)")
t = t.replace("sum(carbons(LII))", "carbons(LII)")

# carbons 里有个无意义的表达式
t = t.replace("            n += None if False else 0\n", "            n += 0\n")

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
