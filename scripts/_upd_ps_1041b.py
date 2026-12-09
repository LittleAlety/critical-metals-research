import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   - **DEC-1041**：**L2 层（跨独立单位）检验功效不足**，故统一结论的正确表述必须降级为',
    '>     「**在可得的独立单位内，未观察到与单调函数一致的证据**」（而非「已证明非单调」）；',
    '>     4 个独立单位中 3 个内部方向冲突 ⇒ **精确二项 p = 0.6250 ⇒ 不能拒绝**；',
    '>     并明确三条统计纪律：金属点非独立样本、四次观察非可交换重复、跨体系不合并',
]

if 'DEC-1041' not in t:
    m = re.search(r'^.*DEC-1040.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')

io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1040 %d；DEC-1041 %d'
      % (chk.count('DEC-1040'), chk.count('DEC-1041')))
