import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1243~1245**：**★★★★★ 术语澄清 + E5 不可达的边界声明** —— '
    '**★ 术语混淆（必须澄清）**：本研究的「平台」= **浓度平台**（固定条件、改变 [TODGA]、横轴 log[TODGA]）；'
    '**OSTI 1831687 的「plateau」= 序列平台**（固定条件、改变金属 La→Lu、横轴原子序数），'
    '原文「for mid and heavy Ln, the trend starts to plateau, implying poor intra-Ln separation」；'
    '**OSTI 还有第三个用法**（Ln–O 键长收缩在 Gd 处停止 = 结构参数沿序列的平台）=> '
    '**引用 OSTI 的 plateau 支持 P2 就是跨口径拼接（DEC-921）** => '
    '**纪律第十九条：凡引用「plateau/平台/饱和」必须写明「沿哪个轴饱和」（浓度轴/序数轴/结构参数轴）**；',
    '>     **★★★ E5 在本项目文献集下【不可达】**：判据需 ≥4 个不同 [配体] × 绝对 D；'
    '**Narita 2013 配体固定 0.1M MODGA（改酸浓度）✗、OSTI 横轴是金属序数 ✗、Kajan 的 n 是斜率（横轴稀释剂）✗** => '
    '**「浓度平台」证据只能停留在 Gergoric 单一数据集内**；**这不是结论弱，而是文献集缺数据结构**；'
    '**需要的数据形式：「同一配体、≥4 个递增配体浓度（跨度 ≥1.5 数量级）、同一金属/稀释剂/温度的绝对 D」'
    '—— 正是 Gergoric Fig.3 的形式，也是它稀缺的原因**；',
    '>     **★★ PLAN U 结论边界正式确立（DEC-1245）**：**浓度平台存在（P2）= E2**'
    '（四模型领先 46.7/50.4、四子集稳健、放开约束后 Δ 24.5/17.0/22.7、三金属 3/3）；'
    '**n 随稀释剂变化 = E1→E2**（跨度 0.92 vs Kajan 0.96、族趋势一致但非同轴）；'
    '**UT06 下界失效 = E1**；**UT03 峰值 = PENDING**；**UT02 = NOT_IDENTIFIABLE**；'
    '**E4 与 E5 均未达成且 E5 有结构性原因** => '
    '**「平台是否存在于其他配体体系」「n 是否为真实配位数」两者都无法用现有文献集判定**。',
]
if 'DEC-1243' not in t:
    m = re.search(r'^.*DEC-1242.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1245**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1243 %d; version %d' % (chk.count('DEC-1243'), chk.count('已到 **DEC-1245**')))