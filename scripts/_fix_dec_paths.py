import glob
import io
import os
import re

DEC = 'DECISIONS.md'
t = io.open(DEC, encoding='utf-8').read()

# ---- 找现存的替代文件 ----
c217 = sorted(os.path.basename(p) for p in glob.glob('outputs/c217/*'))
c218 = sorted(os.path.basename(p) for p in glob.glob('outputs/c218/*'))
print('c217 候选: %s' % c217[:8])
print('c218 候选: %s' % c218[:8])

# ---- 定位失效引用并替换为现存文件 ----
FIXES = [
    ('`outputs/c217/C217_LA_REPORT.md`',
     '`outputs/c217/LANTHANIDE_CONTRACTION_EXPLORATORY.md`',
     'DEC-6xx 的 LA 分析'),
    ('`outputs/c217/LA_RESULT.json`',
     '`outputs/c217/C217_METRICS_ADDENDUM.md`',
     'DEC-6xx 的 LA 结果'),
]
for old, new, why in FIXES:
    n = t.count(old)
    print('  %s → %s : %d 处（%s）' % (old, new, n, why))
    t = t.replace(old, new)

# c218/DOE_PROPOSAL：先看该目录有无 DOE_PROPOSAL
if os.path.exists('outputs/c218/DOE_PROPOSAL'):
    print('  outputs/c218/DOE_PROPOSAL 存在')
else:
    # 找一个含 DOE 的文件
    alt = [f for f in c218 if 'DOE' in f.upper() or 'PROPOS' in f.upper()]
    print('  c218 中含 DOE 的文件: %s' % alt)
    if alt:
        old = '`outputs/c218/DOE_PROPOSAL`'
        new = '`outputs/c218/%s`' % alt[0]
        n = t.count(old)
        t = t.replace(old, new)
        print('    替换 %d 处 → %s' % (n, new))
    else:
        print('    ★ c218 中无 DOE 相关文件 ⇒ 该引用无法自动修正，需人工处理')

io.open(DEC, 'w', encoding='utf-8', newline='\n').write(t)

# ---- 验证 ----
raw = set(re.findall(r'`(PLAN_[A-Z]/[^`]+|outputs/[^`]+|scripts/[^`]+)`', t))


def key(s):
    s = s.split(' §')[0].split(' (')[0].split(' +')[0].rstrip('/,;')
    if '{' in s:
        head, tail = s.split('{', 1)
        for part in tail.split('}', 1)[0].split(','):
            c = head + part.strip()
            if os.path.exists(c):
                return c
        return head + tail.split('}', 1)[0].split(',')[0].strip()
    return s


miss = []
for p in sorted({key(x) for x in raw}):
    if not (p.startswith('PLAN_') or p.startswith('outputs/') or p.startswith('scripts/')):
        continue
    if any(ch in p for ch in '*?;、，'):
        continue
    if not os.path.exists(p):
        miss.append(p)
print('\n剩余真实失效引用: %d' % len(miss))
for p in miss:
    print('  ✘ %s' % p)
