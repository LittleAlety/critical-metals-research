import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1110/1111**：**同一配体（DMDODGA = 本项目 LI）在两种介质中的选择性相差 10-42 倍** —— '
    '**口径**：相同 = 配体/酸度(3 M)/温度(25 °C)；**不同 = 酸根(HNO3 vs HCl)、'
    '稀释剂(40-60 辛醇/煤油 vs Isopar-L+30% Exxal-13)、[L](0.024 vs 0.1 M)、进料(3 mM vs 0.5 mM each)** '
    '=> 绝对 D 不可比，只比 SF；',
    '>     **SF 对照**：**Lu/La 4826(HNO3) vs 167.9(HCl) = 28.7x**；Yb/La 3700 vs 95.28（38.8x）；'
    'Er/La 42.2x；Tm/La 42.4x；Dy/La 10.7x；Gd/La 5.3x；Nd/La 仅 1.5x '
    '=> **比值随轻重对变重而增大 => 介质效应本身是金属对依赖的**（不是全局缩放）；'
    '**★ 归因边界：不可归因于单一「酸根」（同时有稀释剂/浓度/进料三处差异）**；',
    '>     **形状对照**：DMDODGA 的 logD 增量 —— HNO3 **12/12 全正**（严格单调，跨度 3.68 log）'
    'vs HCl **3 处负增量**（Sm->Gd、Tb->Dy、Dy->Ho，跨度 2.23 log）；'
    '**Spearman ρ = +0.434（部分相似）** '
    '=> **同一配体在不同介质中曲线形状与单调性都不同**（支持统一结论）；'
    '**★ 但本对照是「同一配体 x 不同介质」，不等于 H16 所需的「同分异构体对 x 同一介质」'
    '=> H16 缺口不因此闭合**。',
]
if 'DEC-1110' not in t:
    m = re.search(r'^.*DEC-1109.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1111**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1110 %d；版本 %d' % (chk.count('DEC-1110'), chk.count('已到 **DEC-1111**')))