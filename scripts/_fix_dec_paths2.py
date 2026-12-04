import glob
import io
import os

D = 'DECISIONS.md'
s = io.open(D, encoding='utf-8').read()

# 1) 回退误替换 DOE_PROPOSAL.md.md → DOE_PROPOSAL.md
n = s.count('outputs/c218/DOE_PROPOSAL.md.md')
s = s.replace('outputs/c218/DOE_PROPOSAL.md.md', 'outputs/c218/DOE_PROPOSAL.md')
print('回退 DOE_PROPOSAL.md.md → DOE_PROPOSAL.md：%d 处' % n)

# 2) 修正两处真实失效引用（这些串确实在 DECISIONS.md 中，只是前面的 grep 被行首截断）
CAND = {
    'outputs/c217/C217_LA_REPORT.md': 'outputs/c217/LANTHANIDE_CONTRACTION_EXPLORATORY.md',
    'outputs/c217/LA_RESULT.json': 'outputs/c217/C217_METRICS_ADDENDUM.md',
}
for old, new in CAND.items():
    n = s.count(old)
    s = s.replace(old, new)
    print('  %-42s → %s  %d 处' % (old, new, n))

io.open(D, 'w', encoding='utf-8', newline='\n').write(s)

# 3) 验证：现存文件与替换目标是否一致
for old, new in CAND.items():
    print('  目标存在: %s → %s' % (new, os.path.exists(new)))
print('  DOE_PROPOSAL.md 存在: %s' % os.path.exists('outputs/c218/DOE_PROPOSAL.md'))
