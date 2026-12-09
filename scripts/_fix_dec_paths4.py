import glob
import io
import os

D = 'DECISIONS.md'
s = io.open(D, encoding='utf-8').read()

print('=== 核查 c215_exec 目录 ===')
if os.path.isdir('outputs/c215_exec'):
    for f in sorted(os.listdir('outputs/c215_exec'))[:30]:
        print('   ', f)
else:
    print('   outputs/c215_exec 目录不存在')

print('\n=== 搜索 C217_LA_REPORT.md 的所有可能位置 ===')
for p in glob.glob('outputs/**/C217_LA_REPORT.md', recursive=True):
    print('   ', p)
for p in glob.glob('outputs/**/LA_RESULT.json', recursive=True):
    print('   ', p)
for p in glob.glob('outputs/**/C217_LBC_REPORT.md', recursive=True):
    print('   ', p)
for p in glob.glob('outputs/**/LB_RESULT.json', recursive=True):
    print('   ', p)
for p in glob.glob('outputs/**/*LA*REPORT*.md', recursive=True):
    print('   (LA报告)', p)
