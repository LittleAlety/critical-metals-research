import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   - **DEC-1039**：**生成可独立阅读的核心成果文件 `outputs/CORE_FINDINGS.md`（253 行，八节）** ——',
    '>     把散落在 1038 条 DEC / 517 条台账 / 17 个假说条目中的成果整理成一份可直接传播的文本；',
    '>     **三条编写纪律**：①每个数字**现算**（`pe_g39_core_gather.py` → `core_facts.json`，'
    '杜绝凭叙述转述）；②每条结论**写清边界**；③**不夸大**（「未达成的」与「已达成但有限的」同样显著）；',
    '>     含**撤回过的结论清单**与「如果只记住三件事」；自带数字一致性自校验（不一致即非零退出）',
]

if 'DEC-1039' not in t:
    m = re.search(r'^.*DEC-1038.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')

t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1039**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1039 %d；版本 DEC-1039 %d'
      % (chk.count('DEC-1039'), chk.count('已到 **DEC-1039**')))
