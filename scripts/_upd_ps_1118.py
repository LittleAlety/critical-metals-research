import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1118~1120**：**温度维度不可作第三个单变量隔离 + 强焓熵补偿 + 两条温度推论** —— '
    '**Kajan 2021 有 288/298/308 K 三点与逐稀释剂 ΔH/ΔS，但没有逐温度 x 逐稀释剂 x 逐金属的 D/SF 矩阵** '
    '=> 只能回答「温度改驱动力」，不能回答「温度改选择性排序」'
    '=> **温度维度 ✗ 不可隔离**（对照：酸根 ✓、稀释剂 ✓）'
    '=> **维度隔离需要「在他维固定下覆盖该维」的数据**；',
    '>     **★★ 强焓熵补偿（r = +0.997，n=23）**：**ΔH 跨度 103.6 kJ/mol（5.48x）** 但 '
    '**ΔG 跨度仅 24.6 kJ/mol（1.72x）** => **焓的大幅差异几乎全部被熵抵消** '
    '=> **新纪律：报告 ΔH/ΔS 差异前必须查补偿（|r|>0.9 则只能用 ΔG）**；'
    '★ 附带真发现：**2-Octanone 是唯一 ΔS>0（熵驱动）的稀释剂**；',
    '>     **★ 温度维度两条推论（van\'t Hoff 外推，非实测）**：'
    '①**2-Octanone 因 ΔS>0 随温度变强、排名上升**（288 K 第 13 -> 308 K 第 11）=> 三温度完整排序不同；'
    '②**最强/最弱 ΔG 跨度随温度缩小**（26.6->24.7->22.7 kJ/mol）=> **升温削弱「稀释剂」维度** '
    '=> **★ 各维度的相对权重也随条件改变**；**幅度小且未经独立检验，已标注为推论**。',
]
if 'DEC-1118' not in t:
    m = re.search(r'^.*DEC-1117.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1120**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1118 %d；版本 %d' % (chk.count('DEC-1118'), chk.count('已到 **DEC-1120**')))