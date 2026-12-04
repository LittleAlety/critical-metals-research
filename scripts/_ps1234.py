import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1234~1236**：**★★★★★ 自查通过：放开共享 D_max 后 P2 仍最优，但一条证据需降级** —— '
    '**上轮担心**：DEC-1230 让 P2 用 1 个共享 D_max（6 参数），可能靠少 4 参数占 AICc 便宜；'
    '**本轮检验**：**P2-free（逐 Dmax，10 参数）AICc=−56.9（Δ0.1、RMSE 0.1567 最低）**、'
    '**P2 共享版 −57.0**、**P0-free（最自由，逐 K 与 n，10 参数）−32.5（差 24.6）** => '
    '**①共享约束没带来实质优势（Δ 仅 0.1）②同一参数个数下（10 vs 10）有平台仍显著优于无平台** => '
    '**「存在真实平台」不依赖共享约束，稳健**；',
    '>     **★★ 但一条证据变弱（修正 DEC-1232 证据二）**：**P2-free 的 logK 排序 = Hexane 0.896 > '
    'Cyclohexanone 0.860 > Solvent 70 0.842 > 1-Octanol 0.840 > Toluene 0.576** => '
    '**1-Octanol 排到 Toluene 前，与原文（toluene > 1-octanol）不符** => '
    '**「logK 完全复现文献顺序」只在共享 D_max 下成立，不能作独立确证**；'
    '**且 D_max 跨 12 倍（Hexane 582 → 1-Octanol 48.7）=> 「所有稀释剂天花板相同」不被支持** => '
    '**修正表述：「有平台」稳健，但「平台高度因稀释剂而异」**；',
    '>     **★★★ 纪律第十七条（DEC-1236）**：**任何时候给模型加「物理上合理的共享约束」，'
    '必须同时报告【放开该约束】的版本** —— 因为共享约束有**双重效应：①减少参数（AICc 红利）'
    '②改变其他参数最优值（可能制造伪一致）**；本轮两重效应都出现（红利 0.1 很小、但伪一致明显：'
    'logK 排序从 5/5 变 4/5）=> **推论：「模型自己恢复出文献顺序」这类证据，'
    '只有在【约束最少】的版本里才可信**（DEC-1219 的延伸）。',
]
if 'DEC-1234' not in t:
    m = re.search(r'^.*DEC-1233.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1236**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1234 %d; version %d' % (chk.count('DEC-1234'), chk.count('已到 **DEC-1236**')))