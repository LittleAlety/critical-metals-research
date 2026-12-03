"""PLAN D 步骤 A 修订：四张图元数据（已逐一目视核对图注与坐标轴）。

修订原因：初版把 Liu2022 Fig3 记为 p.4、Fig4 记为 p.3，且未记录双 y 轴与 panel 结构。
实际核对结果：
  Liu2022 Fig3 = PDF p.2（printed p.791），双 panel + 双 y 轴，**只有 LII**
  Liu2022 Fig4 = PDF p.3（printed p.792），3 panel，log-log
"""
import csv
import io
import os

REPO = r'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
FP = os.path.join(REPO, 'PLAN_D', 'raw', 'figure_crops', '_FIGURE_REGISTRY.csv')

FIGS = [
    dict(
        fig_id='Liu2020_Fig2', source='Liu2020', doi='10.1007/s10967-020-07242-1',
        pdf_page=3, printed_page=411, panel='single panel',
        x_label='[HNO3] (mol L^-1)', x_range='0 - 6.5', x_scale='linear',
        y_label='D_Ln', y_range='0.01 - ~2000', y_scale='log',
        n_curves=14,
        curves_legend='Lu, Yb, Tm, Er, Ho, Dy, Tb, Gd, Eu, Sm, Nd, Pr, Ce, La（自上而下）',
        error_bars='present；原文未定义 SD/SE（Experimental 只写 error within 5%）',
        dual_y='no',
        caption=('Effect of HNO3 concentration on the distribution ratios of Ln(III) by DMDODGA '
                 'in 40/60 (V/V)% 1-octanol/kerosene, O:A=1:1, [Ln(III)]=3 mmol/L, [DMDODGA]=0.024 mol/L'),
        condition_summary='DMDODGA 0.024 M; 40/60 1-octanol/kerosene; O:A=1:1; [Ln]=3 mM; HNO3 0-6 M',
        digitization_note='x 线性、y 对数；y 轴主刻度 0.01/0.1/1/10/100/1000，次刻度需从对数空间插值'),
    dict(
        fig_id='Liu2020_Fig3', source='Liu2020', doi='10.1007/s10967-020-07242-1',
        pdf_page=5, printed_page=413, panel='3 panels：La-Nd / Sm-Dy / Ho-Lu',
        x_label='log[DMDODGA]', x_range='-2.2 - -0.8', x_scale='linear（变量本身已是 log）',
        y_label='logD_Ln', y_range='-1.0 - 4.5（各 panel 略异）', y_scale='linear（变量本身已是 log）',
        n_curves=14,
        curves_legend='p1: La,Ce,Pr,Nd；p2: Sm,Eu,Gd,Tb,Dy；p3: Ho,Er,Tm,Yb,Lu',
        error_bars='present（较小）',
        dual_y='no',
        caption=('Effect of free DMDODGA concentration on the distribution ratios of Ln(III) by DMDODGA '
                 'in 40/60 (V/V)% 1-octanol/kerosene, O:A=1:1, [Ln(III)]=3 mmol/L, [HNO3]=3 mol/L'),
        condition_summary='DMDODGA 变化；40/60 1-octanol/kerosene；O:A=1:1；[Ln]=3 mM；3 M HNO3',
        digitization_note=('**★ 每个 panel 内印有拟合方程（含斜率=配位数 n）**：'
                           'p1 y=3.0950x+3.7359 / y=2.1132x+3.8448 / y=2.1586x+3.6938 / y=2.0339x+3.2965；'
                           'p2 y=2.9494x+6.7932 / y=2.9558x+6.7111 / y=2.8480x+6.3790 / y=2.8473x+6.3325 / y=3.0270x+6.2837；'
                           'p3 y=3.0372x+7.2277 / y=2.9722x+7.0110 / y=3.0353x+7.2181 / y=2.9071x+6.8410 / y=3.0621x+7.0424'
                           '⇒ **可用斜率反推曲线归属，不必靠颜色猜测**'),
    ),
    dict(
        fig_id='Liu2022_Fig3', source='Liu2022', doi='10.1039/d1ra07020g',
        pdf_page=2, printed_page=791, panel='2 panels（左 6 金属 / 右 8 金属）',
        x_label='[HNO3] (mol/L)', x_range='0 - 6', x_scale='linear',
        y_label='D_Ln（双 y 轴）', y_range='左轴 0-14 / 右轴 0-500', y_scale='linear（非对数！）',
        n_curves=14,
        curves_legend='左：Gd,Eu,Sm,Nd,Pr,Ce,La；右：La,Yb,Tm,Er,Ho,Dy,Tb（需逐一核对）',
        error_bars='present',
        dual_y='**YES — 双 y 轴（左 0-14，右 0-500）**',
        caption=('Fig. 3 Effect of HNO3 on the extraction of Ln(III) by LII in 40/60 (v/v)% '
                 'n-octanol/kerosene (O : A = 1 : 1, [Ln3+]init = 3 mM)'),
        condition_summary='**仅 LII**；40/60 n-octanol/kerosene；O:A=1:1；[Ln]=3 mM；HNO3 0-6 M；30 min；298 K(推定)',
        digitization_note=('**★ 关键：这是双 y 轴且 y 为线性（不是对数）** ⇒ 必须分别标定左右轴；'
                           '**只有 LII，没有 LI** ⇒ 无法从这张图得到 LI/LII 的酸度响应对照'),
    ),
    dict(
        fig_id='Liu2022_Fig4', source='Liu2022', doi='10.1039/d1ra07020g',
        pdf_page=3, printed_page=792, panel='3 panels：Nd-Pr-Ce-La / Dy-Tb-Gd-Eu-Sm / Lu-Yb-Tm-Er-Ho',
        x_label='log[L]', x_range='-2.0 - -0.8', x_scale='linear（变量本身已是 log）',
        y_label='logD_Ln', y_range='-1.0 - 4.0（各 panel 略异）', y_scale='linear（变量本身已是 log）',
        n_curves=14,
        curves_legend='p1: Nd,Pr,Ce,La；p2: Dy,Tb,Gd,Eu,Sm；p3: Lu,Yb,Tm,Er,Ho',
        error_bars='present（较小）',
        dual_y='no',
        caption=('Fig. 4 Dependency of logD_Ln on extractant concentration in 40/60 (v/v)% n-octanol/kerosene '
                 '(O : A = 1 : 1), [Ln3+]init = 3 mM, [LII] = 0.012-0.12 M'),
        condition_summary='**仅 LII**（0.012-0.12 M）；40/60 n-octanol/kerosene；O:A=1:1；[Ln]=3 mM；3 M HNO3',
        digitization_note=('**★ 每个 panel 内印有拟合方程**：'
                           'p1 y=1.8854x+4.7528 / y=1.7733x+4.1997 / y=1.4337x+2.5489 / y=1.1918x+1.5865；'
                           'p2 y=2.5087x+6.6335 / y=2.4538x+5.3090 / y=2.0948x+3.4685 / y=1.7955x+3.2679 / y=1.8600x+2.8680；'
                           'p3 y=3.1408x+6.3161 / y=3.0726x+6.4179 / y=3.0973x+6.6725 / y=2.6733x+5.2296 / y=2.8729x+5.6548'
                           '⇒ **同样可用斜率反推归属；且这些斜率就是配位数 n**'),
    ),
]

with io.open(FP, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(FIGS[0].keys()))
    w.writeheader()
    w.writerows(FIGS)

print('=== 四张图元数据（已目视核对）===')
for f_ in FIGS:
    print(f"  {f_['fig_id']:16s} PDF p.{f_['pdf_page']:<2d} printed p.{f_['printed_page']:<3d} "
          f"dual_y={f_['dual_y'][:5]:6s} y={f_['y_scale'][:20]}")
    print(f"      {f_['caption'][:110]}")
print(f'\n已写: {FP}')
