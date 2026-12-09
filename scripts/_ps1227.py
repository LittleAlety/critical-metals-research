import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1227~1229**：**★★★★★ UT06 逐稀释剂检验：10/10 违反，但「原因」不能唯一归因** —— '
    '**检验**：`ΔlogD = logD(0.40) − logD(0.20)` 逐稀释剂逐金属；下界 **(2,4)=0.6021（退化）**、'
    '**(2,3)=0.6209**、**(3,4)=0.9614**；**三种组合下均违反 10/10**'
    '（Nd Δ = −0.005/0.009/0.187/0.360/0.000；Dy Δ = −0.004/−0.011/−0.009/−0.048/0.000）=> '
    '**(2,4) 退化无区分力；(2,3)/(3,4) 非退化才有效** => '
    '**把此前「Dy 违反 0.6015」（只依赖 L 翻倍）升级为「非退化组合也违反」**；',
    '>     **★★ 天花板假说被否证（饱和点 D 跨 26.7 倍）**：天花板预测「所有稀释剂同一 D 处截断」，'
    '**实测饱和点 1-Octanol-Nd D≈44、Hexane-Nd 500、Cyclohexanone-Nd 347、1-Octanol-Dy 147、'
    'Toluene/Solvent70-Dy 969、Cyclohexanone-Dy 974、Hexane-Dy 1160** => **D 跨 44–1160、logD 跨 1.43** '
    '=> 同一仪器上限不可能有此跨度 => **否证**；**决定性反例：1-Octanol 的 Nd 在 D≈44 就饱和而 '
    'Hexane 的 Dy 到 1160** => **低 D 处饱和必是真实化学饱和（P0）；高 D 处（≈1000）可能含测量上限（P1）'
    '=> 两机制并存可分离**；',
    '>     **★★ UT06 从「否定性证据」降级为「限定适用范围内」**：表观幂律指数 Nd 2.30/3.35/2.20/**0.37**、'
    'Dy 1.70/2.58/1.00/**−0.05** => **低浓度接近 n=2–3（与 UT05 一致）、高浓度骤降** => '
    '**严格表述：「UT06 在 0.20→0.40M 段失效且存在真实饱和，但部分饱和点接近 D≈1000 上限，'
    '不能排除测量天花板 => 不能用来【否定】固定正状态模型，只能说明【0.20M 以上 D 增长远低于 n=2–4 幂律预期】」** '
    '=> **证据级别 = E1（描述性）而非 E2（结构性反驳）**。',
]
if 'DEC-1227' not in t:
    m = re.search(r'^.*DEC-1226.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1229**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1227 %d; version %d' % (chk.count('DEC-1227'), chk.count('已到 **DEC-1229**')))