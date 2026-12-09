import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1106~1109**：**新增数据源 OSTI 1831687（Flores 2022）+ 跨文献验证成功** —— '
    '**★ 该文含 DMDODGA（= 本项目 LI）与 TODGA 的全镧系液-液序列**，'
    '**条件与 Stamberga 2020 逐项相同**（3 M HCl / 0.1 M DGA / Isopar-L+30% Exxal-13 / '
    '25 °C / O:A=1:1 / 1 h / 0.5 mM each）；开放获取（39 页，无需 scihub）；',
    '>     **★★ 提取方法升级：「文本层刻度 + 矢量标记」** —— 该图 y 轴 12 个刻度数字与 '
    'x 轴 15 个元素符号**都在 PDF 文本层** => 标定残差 **1e-6**（本项目迄今最干净的一次）；'
    '**归属由原文自证**（平均 logD：DMDODGA 2.127 > DEHPDGA 2.051 > TODGA 1.014）；',
    '>     **★★★ 跨文献验证成功**：OSTI 的 TODGA vs Stamberga 的 TODGA —— '
    '**MAD 0.035 log、MAX 0.082**（10 元素）=> '
    '**① 本项目此前的位图像素提取首次获得外部验证**；'
    '**② 两实验室实验可复现性良好** => 增强本项目使用外部文献数值的合法性；'
    '**★ 缺口**：Stamberga 配体 3（DMDODGA）此前从未提取 => 无其跨文献对照，'
    '但 OSTI 现提供其全 15 元素序列；',
    '>     **★ 两项定量结论**：①**DMDODGA vs TODGA 无交叉但收敛**（Δ +1.75->+0.61）；'
    'vs DEHPDGA 3 处近噪声交叉 => H16 获又一体系支持、但同分异构体对缺口未闭合；'
    '②**原文「plateau onset at about Gd」过强** —— 「轻段陡、重段平」3/3 成立（比 2.05-3.41），'
    '但平台起点各配体不同（TODGA Ce->Pr、DEHPDGA Pr->Nd、DMDODGA Sm->Gd）**仅 1/3 含 Gd** '
    '=> 须弱化为「中重稀土段」。',
]
if 'DEC-1106' not in t:
    m = re.search(r'^.*DEC-1105.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1109**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1106 %d；版本 %d' % (chk.count('DEC-1106'), chk.count('已到 **DEC-1109**')))