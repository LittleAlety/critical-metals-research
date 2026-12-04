import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   - **DEC-1038**：**提交门禁固化** —— `scripts/commit_gate.sh`（链接检查 + 11 项一致性自检，',
    '>     **以退出码判定，任一 FAIL 即不得提交**）；当前 **PASS 11 / WARN 0 / FAIL 0**',
]

if 'DEC-1038' not in t:
    m = re.search(r'^.*DEC-1037.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')

t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1038**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

chk = io.open(P, encoding='utf-8').read()
print('DEC-1038 %d；版本 DEC-1038 %d'
      % (chk.count('DEC-1038'), chk.count('已到 **DEC-1038**')))
