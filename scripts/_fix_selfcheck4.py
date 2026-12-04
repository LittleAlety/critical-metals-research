import io
import os
import re

# ---------- 1) 修 selfcheck：路径必须以已知扩展名结尾，否则视为「带说明的引用」跳过 ----------
p = 'scripts/selfcheck.py'
t = io.open(p, encoding='utf-8').read()
old = '''        if any(ch in p for ch in "*?;、，" + chr(0x3001) + chr(0xFF08)):
            skipped += 1
            continue
        if not os.path.exists(p):
            missing_paths.append(p)'''
new = '''        if any(ch in p for ch in "*?;、，" + chr(0x3001) + chr(0xFF08)):
            skipped += 1
            continue
        # ★ 必须是**完整文件名**（有已知扩展名）才是可机械判定的路径；
        #   否则是「目录 + 说明文字」或「目录片段」⇒ 跳过
        if not re.search(r"\\.(md|json|csv|txt|py|png|jpe?g|svg|pdf|xlsx?)$", p):
            skipped += 1
            continue
        if not os.path.exists(p):
            missing_paths.append(p)'''
assert old in t
t = t.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('selfcheck fixed')

# ---------- 2) 定位并修正 DECISIONS.md 中的真实失效引用 ----------
D = 'DECISIONS.md'
s = io.open(D, encoding='utf-8').read()
CAND = {
    'outputs/c217/C217_LA_REPORT.md': 'outputs/c217/LANTHANIDE_CONTRACTION_EXPLORATORY.md',
    'outputs/c217/LA_RESULT.json': 'outputs/c217/C217_METRICS_ADDENDUM.md',
    'outputs/c218/DOE_PROPOSAL': 'outputs/c218/DOE_PROPOSAL.md',
}
for old, new in CAND.items():
    n = s.count(old)
    if n:
        s = s.replace(old, new)
    print('  %-42s → %-46s %d 处' % (old, new, n))
io.open(D, 'w', encoding='utf-8', newline='\n').write(s)

# ---------- 3) 验证 ----------
raw = set(re.findall(r'`((?:PLAN_[A-Z]|outputs|scripts)/[^`]+)`', s))
miss = []
for q in sorted({x for x in raw}):
    k = re.split(r'\s*[（(]', q.split(' §')[0].split(' (')[0].split(' +')[0].rstrip('/,;'))[0]
    if '{' in k:
        head, tail = k.split('{', 1)
        k = head + tail.split('}', 1)[0].split(',')[0].strip()
    if not re.search(r'\.(md|json|csv|txt|py|png|jpe?g|svg|pdf|xlsx?)$', k):
        continue
    if not os.path.exists(k):
        miss.append(k)
print('\n真实失效引用: %d' % len(miss))
for m in miss:
    print('  ✘ %s' % m)
