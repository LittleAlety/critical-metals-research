import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   - **DEC-1040/1041**：**统一结论的形式化统计支持（分层，效力不同）** ——',
    '>     **★ L1（确定性）**：同一实验内的效应序列非单调 ⇒ 直接否证单调性',
    '>     （**穷举检验，不依赖样本量假设**）：Mowafy 2014 的 ΔlogD 序列非单调（符号在 Sm/Eu→Lu/La 翻转）；',
    '>     本项目 ΔlogSF(LI vs LII) 非单调（**3 处符号翻转**）',
    '>     **★ L2（无功效）**：4 个独立单位中 3 个内部方向冲突 ⇒ **精确二项 p = 0.6250** ⇒ 不能拒绝',
    '>     ⇒ **★ 正确表述为「在可得的独立单位内，未观察到与单调函数一致的证据」**，',
    '>     **而非「已证明选择性不是单调函数」**；并明确三条统计纪律（金属点非独立样本、',
    '>     四次观察非可交换、跨体系不合并）。**核心成果文件 §2.3–2.4 已同步更新**',
]

if 'DEC-1040' not in t:
    m = re.search(r'^.*DEC-1039.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')

t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1041**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1040 %d；DEC-1041 %d；版本 DEC-1041 %d'
      % (chk.count('DEC-1040'), chk.count('DEC-1041'),
         chk.count('已到 **DEC-1041**')))
