import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1138~1140**：**★★★ H07 改判为 NOT_SUPPORTED（在可得数据上）+ 一个计数错误的纠正** —— '
    '**① 计数错误**：此前写「第二对确认（Liu 2021）」，但 **Liu 2021 的 LI/LII 与本项目的 Lᴵ/Lᴵᴵ 是【同一对分子】**'
    '（该文 LI 还引自 Liu 2020）=> **在 Zhao α/β 之前本项目只有一对同分异构体**；'
    '与 DEC-1068「同名不同物」相对，这是「**同物被当成两对**」=> **记号纪律必须双向**；',
    '>     **② 真正的第二对独立同分异构体**：Zhao 2025 的 **α/β**（6 元素 x 5 酸度）—— '
    '**逐元素峰值酸度 5/6 相同**（La 3.0/3.0 但 D=0.5=0.5 为平局、Pr 4/4、Tb 4/4、Er 4/4、Yb 4/4），'
    '**仅 Eu 不同**（α 4 M vs β 3 M）；**12 条曲线全部「有峰/谷」** => **平台真实存在但两曲线位置基本重合**；',
    '>     **③ 改判**：**两对独立对、20 个「配体对 x 元素」比较中 19 个显示平台不移动** => '
    '**H07 从 PENDING 改为 NOT_SUPPORTED（在可得数据上）**；'
    '**但不是「已证明不成立」**（DEC-1103：独立单位只有 2 个）=> 表述为'
    '「未观察到 + 不被支持」；**缺口 2/3 已满足，「误差棒」剩余但不改变方向**；'
    '**判定词表新增 NOT_SUPPORTED 类别**（语义：命题可测、数据也有，但结果与命题相反；'
    '区别于 PENDING 与 NOT_IDENTIFIABLE）；',
    '>     **★ 四文档同步**（吸取 DEC-1103 教训）：汇总报告标题 + 判定计数表、'
    'PLAN_C 新增 PE-G124 块、终态总表生成器、PROJECT_STATE；'
    '**新分布：SUPPORTED_WEAK 5 / PARTIAL_DESCRIPTIVE 1 / NOT_SUPPORTED 1 / PENDING 6 / NOT_IDENTIFIABLE 4**。',
]
if 'DEC-1138' not in t:
    m = re.search(r'^.*DEC-1137.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1140**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1138 %d；版本 %d' % (chk.count('DEC-1138'), chk.count('已到 **DEC-1140**')))