import glob
import io
import os

D = 'DECISIONS.md'
s = io.open(D, encoding='utf-8').read()

# 当前状态：花括号引用已被我改成两个 c217 文件
CUR = ('`outputs/c217/C217_METRICS_ADDENDUM.md`、'
       '`outputs/c217/LANTHANIDE_CONTRACTION_EXPLORATORY.md`')
# ★ 正确目标：这些报告文件实际都在 outputs/c215_exec/（LA 报告 + LA_RESULT.json）
NEW = ('`outputs/c215_exec/C217_LA_REPORT.md`、'
       '`outputs/c215_exec/LA_RESULT.json`')

n = s.count(CUR)
s = s.replace(CUR, NEW)
print('把误指向 c217 的引用改回 c215_exec：%d 处' % n)

# 再核查所有 *C217_LA_REPORT* / *LA_RESULT* 引用是否都指向存在的位置
import re
print('\n=== 修正后所有相关引用 ===')
for m in re.finditer(r'`([^`]*C217_LA_REPORT[^`]*)`|`([^`]*LA_RESULT[^`]*)`', s):
    ref = m.group(1) or m.group(2)
    base = ref.split(' §')[0].strip()
    print('  %-60s 存在=%s' % (base, os.path.exists(base)))

io.open(D, 'w', encoding='utf-8', newline='\n').write(s)
