import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1215/1216**：**★★★★★ U030 关键路径正式结案** —— '
    '**终态数据（figure-extractor 最终版，我已逐项核验）**：**73 点 = Nd 25 + Pr 23 + Dy 25**；'
    '`diluent` 全 `UNASSIGNED`（它未做分配）；**图例已完全剔除**（ligand_M>0.45 的点数 = **0**）；'
    '**各金属归列**：Nd 5/5/5/5/5、Pr 5/5/5/**4**/**4**、Dy 5/5/5/5/5；'
    '**我在这份最终数据上重跑分配：偏差 SD 中位 = 0.166**（逐稀释剂 Hexane 0.133 / '
    'Cyclohexanone 0.058 / Toluene 0.166 / Solvent 70 0.201 / 1-Octanol 0.253，全 <0.3）=> **分配可信**；',
    '>     **★ 结案条件全满足**：①73 点缺 2 有明确原因 ②每点有 page/figure/像素/panel 独立标定 '
    '③无插值无推测 ④**Nd↔Dy 差值与 Table 2 独立印刷 SF 一致（SD 0.166）=> 交叉验证通过**；',
    '>     **★★ 口径更正（DEC-1216）**：它说「Pr 缺在 0.03 M 和 0.30 M」，'
    '**实际缺在 0.20 M 与 0.40 M**（归列 5/5/5/4/4）；**0.03/0.30 根本不在名义序列'
    '（0.01/0.05/0.10/0.20/0.40）里** => 下游若按此插值或加权会完全错位 => '
    '**与 DEC-921 同族：引用缺测位置必须用【名义序列】标签，不能用实测值的小数部分**。',
]
if 'DEC-1215' not in t:
    m = re.search(r'^.*DEC-1214.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1216**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1215 %d; version %d' % (chk.count('DEC-1215'), chk.count('已到 **DEC-1216**')))