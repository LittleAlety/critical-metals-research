# -*- coding: utf-8 -*-
"""
u37_validate_digitization.py — 用 Table 1 印刷值校验 Figure 4 数字化精度
=====================================================================================
CALIBER_CARD
  C  Context      : 数字化的可信度不能靠自证。**唯一可信的校验**是与同一论文 Table 1
                    的印刷数值比较——二者来自同一实验、同一条件块，若数字化正确，
                    log10(D_table) 应与 digitized logD 一致（±0.1 log 单位内）。
                    ★ 这是「用独立数值源校验图像提取」的正确做法。
  A  Assumption   : Table 1 与 Figure 4 是同一批实验（论文正文明确如此）。
  L. Limitation   : Table 1 只覆盖 La/Sm/Pr/Nd × 配体 1-5，校验覆盖有限。
  I  Input        : U37_PANEL_A_DIGITIZED.csv, PLAN_E/.../stamberga2020_table1_15_DGA.csv
  B  Bounds       : 写 research/validation/u37/
  E  Expectation  : 每对 (配体,金属) 的 |ΔlogD|；给出总体 RMS 与最大偏差。
  R  Reproduce    : python scripts/u37/u37_validate_digitization.py
"""
import csv
import io
import os

import numpy as np

DIG = os.path.join('research', 'experimental_tables', 'u37',
                   'U37_PANEL_A_DIGITIZED.csv')
TAB = os.path.join('PLAN_E', 'g12_stamberga2020',
                   'stamberga2020_table1_15_DGA.csv')
OUTV = os.path.join('research', 'validation', 'u37')

# Table 1 中可用的金属列 -> 元素名
TAB_METALS = {'La': 'D_La', 'Sm': 'D_Sm', 'Pr': 'D_Pr', 'Nd': 'D_Nd'}


def main():
    os.makedirs(OUTV, exist_ok=True)
    tab = {}
    with io.open(TAB, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            lig = r['abbrev'].strip()
            no = r['no'].strip()
            tab[no] = r
    # 打印表内已知映射
    print("=" * 90)
    print("★ Figure 4 数字化 vs Table 1 印刷值 交叉校验")
    print("=" * 90)

    dig = list(csv.DictReader(io.open(DIG, encoding='utf-8')))

    pairs = []
    for r in dig:
        lig = r['ligand']
        el = r['element']
        if el not in TAB_METALS:
            continue
        tr = tab.get(lig)
        if not tr:
            continue
        d_txt = tr.get(TAB_METALS[el], '').strip()
        if not d_txt:
            continue
        try:
            D = float(d_txt)
        except ValueError:
            continue
        if D <= 0:
            continue          # log10(0) 未定义，跳过
        logD_tab = np.log10(D)
        logD_dig = float(r['logD_digitized'])
        pairs.append((r['panel'], lig, el, D, logD_tab, logD_dig,
                      logD_dig - logD_tab))

    print("\n  %-4s %-4s %-4s %-10s %-10s %-10s %s"
          % ("panel", "配体", "金属", "D_table", "logD_table", "logD_dig", "Δ"))
    for p in pairs:
        print("  %-4s %-4s %-4s %-10.4g %-10.3f %-10.3f %+.3f" % p)

    if not pairs:
        print("\n  **无可比对项**（Table1 的金属列或配体不匹配）")
        return 1

    deltas = np.array([p[6] for p in pairs])
    rms = float(np.sqrt(np.mean(deltas ** 2)))
    mx = float(np.max(np.abs(deltas)))
    med = float(np.median(np.abs(deltas)))
    print("\n" + "=" * 90)
    print("  可比对项: %d" % len(pairs))
    print("  |ΔlogD| 中位: %.3f" % med)
    print("  |ΔlogD| RMS : %.3f" % rms)
    print("  |ΔlogD| 最大: %.3f" % mx)
    verdict = ('PASS' if mx <= 0.25 and rms <= 0.12 else
               ('MARGINAL' if mx <= 0.5 else 'FAIL'))
    print("\n  **判定: %s**（合格阈: RMS≤0.12 且 最大≤0.25）" % verdict)

    p = os.path.join(OUTV, 'DIGITIZATION_VALIDATION.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['panel', 'ligand', 'element', 'D_table', 'logD_table',
                    'logD_digitized', 'delta'])
        w.writerows(pairs)
        w.writerow([])
        w.writerow(['SUMMARY', 'n=%d' % len(pairs), 'median|d|=%.3f' % med,
                    'rms=%.3f' % rms, 'max=%.3f' % mx, 'verdict=' + verdict, ''])
    print("\n-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())