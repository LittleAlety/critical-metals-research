import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1121~1123**：**新增数据源 Gergoric 2017 + 实测的二阶交互** —— '
    'Gergoric et al.（*J. Sustainable Metallurgy* 3(3), 638-645，Chalmers 开放获取）的 '
    '**SF(Dy/Nd) 二维矩阵（5 稀释剂 x 5 浓度，每格带 ± 不确定度）**：'
    'Solvent70 39.0±1.1 -> 2.5±0.4（**15.6x**）；Hexane 30.8±0.5 -> 1.5±0.2（**20.5x，末端回升**）；',
    '>     **★★★ 实测的二阶交互**：稀释剂间 SF 比值 **1.27 -> 1.48 -> 1.33 -> 3.14 -> 1.67**（非单调，'
    '峰值 3.14x @0.20 M）；**稀释剂排序在 0.05 M 处反转**（0.01 M：Solvent70 39.0>Hexane 30.8；'
    '0.05 M：Hexane 9.2>Solvent70 6.2，差 3.0 远超不确定度 0.8），0.10 M 起又反转回来 '
    '=> **「哪个稀释剂更好」在浓度轴上反转两次** => '
    '**★ 这比 DEC-1120 的 van\'t Hoff 推论强得多（实测 vs 外推）**；'
    '**且与 DEC-991「配体排序随浓度反转」同型、主体换成稀释剂 => 非配体特有**；',
    '>     **★ DEC-1072 第三次应用**：预写结论「差距随浓度压缩」与实测（非单调 + 3.14x 尖峰 + 两次反转）'
    '完全不符，已即时重写；**纠错后结论更强**（反转 > 压缩）=> '
    '**预写结论不仅可能过强，也可能过弱或方向错**。',
]
if 'DEC-1121' not in t:
    m = re.search(r'^.*DEC-1120.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1123**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1121 %d；版本 %d' % (chk.count('DEC-1121'), chk.count('已到 **DEC-1123**')))