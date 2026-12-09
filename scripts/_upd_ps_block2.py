import io

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
before = t

t = t.replace('已到 **DEC-1026**', '已到 **DEC-1035**')
t = t.replace('2026-12-03 23:45 更新', '2026-12-04 13:20 更新')
t = t.replace('2026-12-04 11:40 更新', '2026-12-04 13:20 更新')
t = t.replace('2026-12-04 12:15 更新', '2026-12-04 13:20 更新')
t = t.replace('2026-12-04 12:45 更新', '2026-12-04 13:20 更新')

io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('changed:', before != chk)
print('DEC-1035 出现 %d 次' % chk.count('DEC-1035'))
print('13:20 更新 出现 %d 次' % chk.count('13:20 更新'))
for i, l in enumerate(chk.split('\n')[:25], 1):
    if 'DEC-10' in l or '更新' in l:
        print('  L%d: %s' % (i, l[:110]))
