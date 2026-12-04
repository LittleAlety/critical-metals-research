import glob
import io
import os

D = 'DECISIONS.md'
s = io.open(D, encoding='utf-8').read()

OLD = '`outputs/c217/{LA_RESULT.json, C217_LA_REPORT.md}`'
NEW = ('`outputs/c217/C217_METRICS_ADDENDUM.md`、'
       '`outputs/c217/LANTHANIDE_CONTRACTION_EXPLORATORY.md`')

n = s.count(OLD)
s = s.replace(OLD, NEW)
print('花括号集合引用修正：%d 处' % n)
io.open(D, 'w', encoding='utf-8', newline='\n').write(s)

for f in ('outputs/c217/C217_METRICS_ADDENDUM.md',
          'outputs/c217/LANTHANIDE_CONTRACTION_EXPLORATORY.md'):
    print('  目标存在 %s → %s' % (f, os.path.exists(f)))
