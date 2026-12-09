import io
import re

p = 'scripts/selfcheck.py'
t = io.open(p, encoding='utf-8').read()

old = """    ranges = re.findall(r"DEC-(\\d+)\\s*[~～-]\\s*(\\d+)", t_ps)
    covered = set()
    for a, b in ranges:
        for d in range(int(a), int(b) + 1):
            covered.add(d)"""

new = """    ranges = re.findall(r"DEC-(\\d+)\\s*[~～/]\\s*(\\d+)", t_ps)
    covered = set()
    for a, b in ranges:
        for d in range(int(a), int(b) + 1):
            covered.add(d)
    # 形如「DEC-1048/1049」或「DEC-1048~1049」的并列表述也算覆盖
    for grp in re.findall(r"DEC-(\\d+(?:\\s*[~～/]\\s*\\d+)+)", t_ps):
        for num in re.findall(r"\\d+", grp):
            covered.add(int(num))"""

assert old in t
t = t.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
