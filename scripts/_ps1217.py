import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1217~1219**：**★★★★★ 抓到自己的循环论证，并给出无循环的替代方法** —— '
    '**★ 循环**：DEC-1215/1216 我用「Table 2 的 SF 配对」定 Dy 标签、又用「ΔlogD − logSF 的 SD」验证 '
    '=> **残差已被优化过 => 构造性**；**发现线索**：**用原文效率顺序检查 Dy 自己的 D 排序，仅 2/5 列符合**'
    '（0.01: Solvent70>Cyclohexanone；0.10/0.20: Cyclohexanone>Hexane）=> SF 配对与效率顺序冲突；',
    '>     **★★ 无循环方法**：**原文效率顺序对 Nd 与 Dy 都适用 => 两者各自按 logD 降序贴同一顺序、'
    '配对 i↔i => 完全不用 SF 分配 => SF 成为真独立验证**；'
    '**结果（25 点）**：**偏差均值 +0.150、SD 0.139、|偏差| 中位 0.134、最大正 +0.578、最大负 −0.124** => '
    '**①排序正确（SD 0.139 << 0.3）=> 「哪个稀释剂选择性更高」可信**；'
    '**②但存在 +0.150 log 系统偏置（实测 SF 比 Table 2 高 1.41 倍）=> Dy/Nd 跨 panel 相对标定偏置**；'
    '**可能来源：Nd panel y 步长 1.0 而 Pr/Dy 是 0.5 => Nd 的 logD 可能被读低** '
    '=> **用 SF 时应除以 1.41 或直接用 Table 2 的 SF**；',
    '>     **★★★ 纪律第十四条（DEC-1219）**：**同一件事上我犯了两次方法错**（①以为 SF 能定标签，'
    '实则 SF 只给比率、能定配对不能定标签；②声称「效率顺序与 SF 两独立来源自洽 SD 0.111」，'
    '实则那是用 SF 定过标签后算的、伪独立）=> **共同结构：总想把两个来源用在同一件事上，'
    '没先分清每个来源能确定什么**（效率顺序→定标签；SF→定配对）=> '
    '**声称「两来源独立验证」前必须写出「A 能确定什么 / B 能确定什么 / 是否用在同一环节」；'
    '任一来源参与了构造就不能再作验证**（DEC-1102、DEC-1212 的补充）。',
]
if 'DEC-1217' not in t:
    m = re.search(r'^.*DEC-1216.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1219**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1217 %d; version %d' % (chk.count('DEC-1217'), chk.count('已到 **DEC-1219**')))