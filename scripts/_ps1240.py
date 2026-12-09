import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1240~1242**：**★★★★★ 首次跨数据集验证：n 跨度 0.92 与 Kajan 2021 的 0.96 几乎相同** —— '
    '**检验**：Langmuir 的 n 若为真实协同指数，则应随稀释剂变化（Kajan 2021 核心结论）；'
    '**放开为逐稀释剂 K 与 n（11 参数/25 点）**：**Hexane 3.081 / Cyclohexanone 2.724 / Solvent 70 2.715 / '
    'Toluene 2.625 / 1-Octanol 2.166** ⇒ **跨度 0.92**；**Kajan（Eu，23 稀释剂）跨度 0.96（Eu）/1.45（Am）** '
    '=> **几乎相同**；**且族趋势完全一致：Kajan 烷烃(3.3–3.7)>仲酮(2.84–3.00)>伯醇(2.74–2.80) vs '
    '本拟合 3.08>2.72>2.17** => **两个独立数据集（不同金属、不同实验室、不同方法）给出一致的族序**；',
    '>     **★★★ 但只是趋势一致，不是配位数已被识别（三条限制）**：①**概念不同**（Kajan 的 n 是 log-log 斜率，'
    '本拟合是 Langmuir 全曲线协同指数）②**金属不同**（Eu/Am vs Nd/Pr/Dy）③**参数饱和**'
    '（AICc −56.1 与共享 n 的 −57.0 几乎相同 ⇒ 自由拟合不比共享更好）=> '
    '**n=3 应视为【有效协同指数】而非【真实配位数】；证据级别 = 独立趋势确认（E1→E2 之间），不是 E4**；',
    '>     **★★ 部分打破「Gergoric 数据集特有」的怀疑（DEC-1242）**：DEC-1239 曾指出三金属一致不能排除'
    '数据集共同系统误差；**Kajan 2021 是完全独立数据集**，**本拟合的 n 跨度与族趋势与之一致** => '
    '**「n 依赖稀释剂」这一【规律】不是 Gergoric 的伪影**；**但【没】验证「存在平台（P2）」'
    '（Kajan 的 n 是低浓度斜率、与高浓度饱和无关）** => '
    '**要验证平台需另一配体在宽浓度范围的 D 数据（Narita 2013 / Kajan 2021 / OSTI 1831687）**。',
]
if 'DEC-1240' not in t:
    m = re.search(r'^.*DEC-1239.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1242**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1240 %d; version %d' % (chk.count('DEC-1240'), chk.count('已到 **DEC-1242**')))