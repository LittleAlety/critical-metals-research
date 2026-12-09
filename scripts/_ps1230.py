import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1230~1233**：**★★★★★★ PLAN U 核心命题首次获拟合层面证据：P2（真实平台）最优** —— '
    '**按 PLAN_U/EVIDENCE_STANDARD.md 规定顺序建模**（物理→真实浓度 C_true=M/(1+θD)→测量模型 H→观测）；'
    '**AICc：P2 Langmuir n=3 = −57.0 最优；P2 n=2 −49.5(Δ7.6)；P3 n=2+上限 −48.5(Δ8.6)；'
    'P0 最优 −10.3(Δ46.7)；P1 最优 −6.6(Δ50.4)** => **P2 相对 P0/P1 优势 Δ>40，压倒性** => '
    '**本项目第一次出现「有真实平台」显著优于「无平台」的定量证据**；',
    '>     **★★ P2 胜出非高浓度两点驱动（四子集全检）**：0.20/0.40 两点几乎相同（Hexane-Nd 2.699 vs 2.695）；'
    '**四子集重拟合：全部5浓度→P2 n=3；只用0.01–0.10（不含平坦段）→P2 n=3；'
    '只用0.10–0.40→P2 n=2；剔除0.40→P2 n=3** => **即使完全剔除平坦段 P2 仍胜 => 平台表达跨浓度一致** => '
    '**排除伪平台的关键检验通过**；',
    '>     **★★★ P2 参数的两个独立物理自洽证据（DEC-1232）**：**①共享 D_max = 10^2.533 = 341**'
    '（5 稀释剂共享，物理合理：若上限来自第一配位层饱和/位阻则与稀释剂无关）；'
    '**②logK 排序（模型自己拟合、未被约束）：Hexane 9.70 > Cyclohexanone 7.82 > Solvent 70 6.78 > '
    'Toluene 3.65 > 1-Octanol 3.11 => 与原文效率顺序 5/5 完全一致** => '
    '**标签正确 + 模型形式正确，互相印证**；**且 D_max=341 ≪ 1000 测量上限 => 平台不在仪器上限处**；',
    '>     **★ 与 DEC-1228 双确认（DEC-1233）**：DEC-1228 用「饱和点 D 跨 26.7 倍」描述性否证天花板；'
    '**本轮模型层面确认：P2 共享 D_max=341，而实测最高 1160 看似矛盾实则自洽** '
    '（Langmuir 渐近趋近 D_max；1160 是单点读数，高 D 处 C_aq 只剩 0.09%、ICP 误差放大 1000 倍）=> '
    '**D_max=341 是全曲线拟合值，比单点稳** => **「饱和主要是真实物理平台而非测量天花板」= E1→E2 升级**。',
]
if 'DEC-1230' not in t:
    m = re.search(r'^.*DEC-1229.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1233**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1230 %d; version %d' % (chk.count('DEC-1230'), chk.count('已到 **DEC-1233**')))