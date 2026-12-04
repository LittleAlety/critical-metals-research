import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1222/1223**：**★★★★★ 我的 UT03 判决被自己的检查推翻 —— 0.01 M 段提取不可靠** —— '
    '**上一步我说「Toluene 的 Nd/Dy 绝对 logD 都单调 ⇒ SF 无峰 ⇒ UT03 的峰是比值产物」，'
    '但没检查前提「我的提取能否复现 Table 2 的 SF」**；'
    '**实测 Toluene 0.01M：我的 SF 52.99 vs Table2 14.0 = 3.8 倍**、Cyclohexanone 0.01M 2.11 倍 ⇒ '
    '**0.01M 段不可信（正是 DEC-1221 标 SD 0.210 最大处）** => '
    '**①0.05–0.40M 比值中位 1.29–1.43、异常 0/15 ⇒ 可信；②0.01M 异常 2/5 ⇒ 不可信；'
    '③不能用「显示单调」否定 UT03 的峰（峰正依赖 0.01→0.05 段）** => '
    '**UT03 的峰仍是【未证实也未否证】的印刷数据特征**；',
    '>     **★★ 新判据（DEC-1223）**：**用「逐浓度比值的中位数 vs 离散度」分离常数偏置与识别错误** —— '
    '**中位 1.29–1.43（各浓度）⇒ 系统性高 30–40%，与 DEC-1221 的 +0.15 log 完全吻合（10^0.15=1.41）'
    '⇒ 全局常数偏置、不影响排序**；**离散度才是可信度判据：0.05–0.40M 范围 1.18–1.70（窄）⇒ 可信；'
    '0.01M 范围 0.89–3.79（宽 4 倍）⇒ 不可信** => '
    '**某浓度段「与外部印刷值比值」的离散度显著大于其他段 ⇒ 该段是【曲线识别】问题而非标定问题**'
    '（标定问题会让各段同向偏移、不改离散度）=> **比逐点比对有效**。',
]
if 'DEC-1222' not in t:
    m = re.search(r'^.*DEC-1221.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1223**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1222 %d; version %d' % (chk.count('DEC-1222'), chk.count('已到 **DEC-1223**')))