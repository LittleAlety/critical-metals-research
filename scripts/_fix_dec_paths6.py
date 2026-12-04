import io
import os
import re

D = 'DECISIONS.md'
s = io.open(D, encoding='utf-8').read()

# 该花括号集合引用列出的 5 个文件，全部实际位于 outputs/c215_exec/
OLD = ('`outputs/c217/{C217_LA_REPORT.md, C217_LBC_REPORT.md, LA_RESULT.json, '
       'LB_RESULT.json, LA_SINGLE_SOURCE.csv}`')
NEW = ('`outputs/c215_exec/{C217_LA_REPORT.md, C217_LBC_REPORT.md, LA_RESULT.json, '
       'LB_RESULT.json, LA_SINGLE_SOURCE.csv}`')

n = s.count(OLD)
s = s.replace(OLD, NEW)
print('花括号集合引用目录修正：%d 处' % n)

# 顺便核查 c217 目录里是否真有这 5 个文件（若有则原引用正确）
for f in ('C217_LA_REPORT.md', 'C217_LBC_REPORT.md', 'LA_RESULT.json',
          'LB_RESULT.json', 'LA_SINGLE_SOURCE.csv'):
    print('  c217/%-26s 存在=%-5s | c215_exec/%-26s 存在=%s'
          % (f, os.path.exists('outputs/c217/' + f), f,
             os.path.exists('outputs/c215_exec/' + f)))

io.open(D, 'w', encoding='utf-8', newline='\n').write(s)

# 全量复核
print('\n=== 全量复核 DEC 中的路径引用 ===')
raw = set(re.findall(r'`((?:PLAN_[A-Z]|outputs|scripts)/[^`]+)`', s))
miss = []
for q in sorted(raw):
    k = re.split(r'\s*[（(]', q.split(' §')[0].split(' (')[0].split(' +')[0]
                 .rstrip('/,;'))[0]
    if '{' in k:
        head, tail = k.split('{', 1)
        for part in tail.split('}', 1)[0].split(','):
            c = (head + part.strip()).rstrip('/')
            if os.path.exists(c):
                k = c
                break
        else:
            k = head + tail.split('}', 1)[0].split(',')[0].strip()
    if not re.search(r'\.(md|json|csv|txt|py|png|jpe?g|svg|pdf|xlsx?)$', k):
        continue
    if not os.path.exists(k):
        miss.append(k)
print('真实失效引用: %d' % len(miss))
for m in miss:
    print('  ✘ %s' % m)
