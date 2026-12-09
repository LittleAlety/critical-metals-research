"""PLAN D 步骤 A：原图归档 + 四张图的元数据登记。

只读复制原始 PDF（不修改），并把已渲染的页面登记到 manifest。
"""
import csv
import hashlib
import io
import os
import shutil

SRC = {
    'Liu2020': r'F:/偷偷做点东西/稀土萃取数据集（by lunwen）/s10967-020-07242-1.pdf',
    'Liu2022': r'F:/偷偷做点东西/稀土萃取数据集（by lunwen）/d1ra07020g.pdf',
}
REPO = r'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
RAW = os.path.join(REPO, 'PLAN_D', 'raw')

# 四张图的元数据（步骤 C 之前必须先固定）
FIGS = [
    dict(fig_id='Liu2020_Fig2', source='Liu2020', doi='10.1007/s10967-020-07242-1',
         pdf_page=3, printed_page=411, panel='single',
         x_label='[HNO3] (mol/L)', x_range='0 - 6.5', x_scale='linear',
         y_label='D_Ln', y_range='0.01 - ~2000', y_scale='log',
         n_curves=14, curves_legend='Lu,Yb,Tm,Er,Ho,Dy,Tb,Gd,Eu,Sm,Nd,Pr,Ce,La',
         error_bars='present (both axes implied)',
         caption='Effect of HNO3 concentration on the distribution ratios of Ln(III) by DMDODGA '
                 'in 40/60 (V/V)% 1-octanol/kerosene, O:A=1:1, [Ln(III)]=3 mmol/L, [DMDODGA]=0.024 mol/L',
         condition_summary='DMDODGA 0.024 M; 40/60 1-octanol/kerosene; O:A=1:1; [Ln]=3 mM; T=298 K (assumed)',
         note='每条曲线上有误差棒；x 轴为线性，y 轴为对数'),
    dict(fig_id='Liu2020_Fig3', source='Liu2020', doi='10.1007/s10967-020-07242-1',
         pdf_page=5, printed_page=413, panel='3 panels (La-Nd / Sm-Dy / Ho-Lu)',
         x_label='log[DMDODGA]', x_range='-2.2 - -0.8', x_scale='linear (log-log plot)',
         y_label='logD_Ln', y_range='-1.0 - 4.5', y_scale='linear (log-log plot)',
         n_curves=14, curves_legend='panel1 La,Ce,Pr,Nd; panel2 Sm,Eu,Gd,Tb,Dy; panel3 Ho,Er,Tm,Yb,Lu',
         error_bars='present (small)',
         caption='Effect of free DMDODGA concentration on the distribution ratios of Ln(III) by DMDODGA '
                 'in 40/60 (V/V)% 1-octanol/kerosene, O:A=1:1, [Ln(III)]=3 mmol/L, [HNO3]=3 mol/L',
         condition_summary='DMDODGA variable; 40/60 1-octanol/kerosene; O:A=1:1; [Ln]=3 mM; 3 M HNO3',
         note='**★ 每个 panel 内印有拟合方程（含斜率=配位数 n）⇒ 可用斜率反推曲线归属，不必靠颜色猜**'),
    dict(fig_id='Liu2022_Fig3', source='Liu2022', doi='10.1039/d1ra07020g',
         pdf_page=4, printed_page=793, panel='see caption',
         x_label='[HNO3] (mol/L)', x_range='0.5 - 6', x_scale='linear',
         y_label='D_Ln', y_range='unknown', y_scale='log (likely)',
         n_curves=None, curves_legend='LI 与 LII 各一组（需核对图注）',
         error_bars='unknown',
         caption='(需从 PDF 第4页读取)',
         condition_summary='LI: 40/60 1-octanol/kerosene; LII: 同；3 mM Ln',
         note='**待确认：Fig 3 的确切图注与 panel 结构**'),
    dict(fig_id='Liu2022_Fig4', source='Liu2022', doi='10.1039/d1ra07020g',
         pdf_page=3, printed_page=792, panel='3 panels (La-Nd / Dy-Sm? / Lu-Ho?)',
         x_label='log[L]', x_range='-2.0 - -0.8', x_scale='linear (log-log plot)',
         y_label='logD_Ln', y_range='-1.0 - 4.0', y_scale='linear (log-log plot)',
         n_curves=14, curves_legend='panel1 Nd,Pr,Ce,La; panel2 Dy,Tb,Gd,Eu,Sm; panel3 Lu,Yb,Tm,Er,Ho',
         error_bars='present (small)',
         caption='Dependency of logD_Ln on extractant concentration in 40/60 (v/v)% n-octanol/kerosene '
                 '(O:A=1:1), [Ln3+]init=3 mM, [LII]=0.012-0.12 M',
         condition_summary='LII variable 0.012-0.12 M; 40/60 n-octanol/kerosene; O:A=1:1; [Ln]=3 mM',
         note='**★ 每个 panel 内印有拟合方程（含斜率）⇒ 可用斜率反推曲线归属**'),
]


def main():
    os.makedirs(os.path.join(RAW, 'source_pdf'), exist_ok=True)

    rows = []
    for name, src in SRC.items():
        assert os.path.exists(src), src
        b = open(src, 'rb').read()
        dst = os.path.join(RAW, 'source_pdf', os.path.basename(src))
        shutil.copy2(src, dst)
        rows.append(dict(
            source=name, file=os.path.basename(src), bytes=len(b),
            sha256=hashlib.sha256(b).hexdigest(),
            original_path=src, read_only_copy=dst))

    mp = os.path.join(RAW, 'source_pdf', '_PDF_MANIFEST.csv')
    with io.open(mp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['source', 'file', 'bytes', 'sha256', 'original_path', 'read_only_copy'])
        w.writeheader()
        w.writerows(rows)

    print('=== 步骤 A：PDF 归档 ===')
    for r in rows:
        print(f"  {r['source']:10s} {r['bytes']:9d} B  {r['sha256'][:16]}")

    # 图元数据登记
    fp = os.path.join(RAW, 'figure_crops', '_FIGURE_REGISTRY.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(FIGS[0].keys()))
        w.writeheader()
        w.writerows(FIGS)

    print(f'\n=== 四张图登记 ===')
    for f_ in FIGS:
        print(f"  {f_['fig_id']:16s} {f_['source']:9s} PDF p.{f_['pdf_page']:<2d} "
              f"x={f_['x_scale']:26s} y={f_['y_scale']}")
    print(f'\n已写:\n  {mp}\n  {fp}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
