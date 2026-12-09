import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1220/1221**：**★★★★ U030 的 +0.15 log 偏置已定位到 Dy panel，且判明是「零点错」** —— '
    '**★ 三角定位**：设 δ_Nd/δ_Dy/δ_Pr，则 `偏差(Dy/Nd)=δ_Dy−δ_Nd`、`偏差(Dy/Pr)=δ_Dy−δ_Pr`，'
    '**相减 = δ_Pr − δ_Nd**；**实测偏差(Dy/Nd)=+0.176（SD 0.157，n=15）、'
    '偏差(Dy/Pr)=+0.103（SD 0.125，n=25）、差 −0.073 < 0.1** => '
    '**Nd 与 Pr 相对偏置一致 => 主源是 Dy panel => 只需平移 Dy 的 logD，不必重做 Nd/Pr 提取**；',
    '>     **★★ 偏置性质**：`偏差 = −0.050·logD_Dy + 0.256`（r=−0.345，RMS 0.130）=> '
    '**a≈0 ⇒ 零点错**；按浓度：**0.01M +0.238（SD 0.210）**、0.05M +0.155(0.044)、'
    '0.10M +0.135(0.147)、0.20M +0.067(0.104)、0.40M +0.156(0.054)；'
    '**①偏差全为正（+0.07~+0.24）⇒ 系统性同向 ②但 0.01M 处 SD 0.210 ≫ 偏置 0.15** => '
    '**低浓度主要误差是识别噪声而非偏置** => **修正建议分层：排序/趋势分析无需修正；'
    '绝对 SF 值应直接用 Table 2 印刷值；不要简单减 0.15（0.01M 会引入更大相对误差）**。',
]
if 'DEC-1220' not in t:
    m = re.search(r'^.*DEC-1219.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1221**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1220 %d; version %d' % (chk.count('DEC-1220'), chk.count('已到 **DEC-1221**')))