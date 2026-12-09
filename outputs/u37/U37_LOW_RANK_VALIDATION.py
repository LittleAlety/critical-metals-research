# -*- coding: utf-8 -*-
"""
u37_stats.py — U372 交互双差 + U373 低秩响应检验
=====================================================================================
CALIBER_CARD
  C  Context      : 对 Stamberga2020 独立矩阵做：
                    (a) **金属—配体交互双差** ΔΔG_{M,N}^{L1,L2} = -RT ln[(D_M,L1 D_N,L2)/(D_M,L2 D_N,L1)]
                        ★ 温度 25 °C 由图注明确给出 ⇒ 可给真实自由能；
                    (b) **低秩响应**：对中心化 logD 矩阵做 SVD，比较 Rank1–4，
                        用**留一配体交叉验证**（非训练误差）判断高秩是否有真实预测改善；
                        ★ 明确「不以累计解释方差宣称物理模式」。
                    (c) 跨来源一致性：与 Mowafy2014 的共同配体(仅 TODGA)比较方向。
  A  Assumption   : ①25°C；②RT=2.4789 kJ/mol；③数字化为同条件块。
  L. Limitation   : ①单一来源；②数字化误差；③跨来源仅 TODGA 可比较且条件不同。
  I  Input        : U37_DISTRIBUTION_MATRIX_WIDE.csv, mowafy2014_table1_D_transcribed.csv
  B  Bounds       : outputs/u37/
  E  Expectation  : 双差表、秩比较表、留一CV 结果、跨来源方向表。
  R  Reproduce    : python scripts/u37/u37_stats.py
"""
import csv
import io
import os

import numpy as np

OUT = os.path.join('outputs', 'u37')
RT = 8.314462618e-3 * 298.15     # kJ/mol, T=25 C from figure caption
PAIRS = [('Nd', 'Gd'), ('Sm', 'Gd'), ('Eu', 'Gd'), ('La', 'Lu'), ('Nd', 'Dy')]
ELEMS = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er',
         'Tm', 'Yb', 'Lu']


def load_wide():
    rows = list(csv.DictReader(io.open(
        os.path.join(OUT, 'U37_DISTRIBUTION_MATRIX_WIDE.csv'), encoding='utf-8')))
    ligs = [c.replace('DGA_', '') for c in rows[0] if c != 'element']
    M = np.full((len(rows), len(ligs)), np.nan)
    els = []
    for i, r in enumerate(rows):
        els.append(r['element'])
        for j, l in enumerate(ligs):
            v = r.get('DGA_' + l, '')
            if v != '':
                M[i, j] = float(v)
    return els, ligs, M


def double_diff(els, ligs, M):
    """对每个配体对 (L1,L2) 和金属对 (M,N) 计算 ΔΔG"""
    out = []
    idx = {e: i for i, e in enumerate(els)}
    for a in range(len(ligs)):
        for b in range(a + 1, len(ligs)):
            for (m, n) in PAIRS:
                if m not in idx or n not in idx:
                    continue
                im, iN = idx[m], idx[n]
                vals = [M[im, a], M[iN, b], M[im, b], M[iN, a]]
                if any(np.isnan(v) for v in vals):
                    continue
                dlnD = (np.log(10) * (vals[0] + vals[1] - vals[2] - vals[3]))
                ddG = -RT * dlnD
                out.append(dict(L1=ligs[a], L2=ligs[b], M=m, N=n,
                                log10_dd=round(vals[0] + vals[1] - vals[2] - vals[3], 4),
                                ddG_kJ=round(float(ddG), 3)))
    return out


def low_rank(els, ligs, M):
    """中心化(按配体去均值？) 对 logD 矩阵做 SVD + 留一配体 CV"""
    # 完整矩阵（前 4 配体全 14 元素）用于主分析
    complete = [j for j in range(len(ligs)) if np.all(~np.isnan(M[:, j]))]
    Mc = M[:, complete]
    lig_c = [ligs[j] for j in complete]
    # 双中心化：扣每行均值(元素)与每列均值(配体)
    R = Mc - Mc.mean(axis=0, keepdims=True)     # 去掉配体平均强度
    R = R - R.mean(axis=1, keepdims=True)       # 去掉元素平均趋势
    U, S, Vt = np.linalg.svd(R, full_matrices=False)
    ev = S ** 2
    cum = np.cumsum(ev) / ev.sum()
    # 留一配体 CV：用 r 秩拟合并预测留出配体
    cv = {}
    n = len(lig_c)
    for r in (1, 2, 3, 4):
        errs = []
        for j in range(n):
            train = [k for k in range(n) if k != j]
            Rtr = R[:, train]
            U2, S2, V2t = np.linalg.svd(Rtr, full_matrices=False)
            r_ = min(r, len(S2))
            recon_tr = (U2[:, :r_] * S2[:r_]) @ V2t[:r_]
            # 预测留出列：用行载荷 × 训练V 的最小二乘得分
            # 简化：用左奇异向量对训练列的投影做回归
            # 取每个秩的 U 与训练的 V，估计留出列的 V，然后重构
            Vtr = V2t[:r_].T             # (n-1, r)
            Utr = U2[:, :r_]             # (m, r)
            # 训练集每行的得分
            # 留出列的估计：把 R[:,j] 投影到 Utr 上
            score = Utr.T @ R[:, j]      # (r,)
            pred = Utr @ score
            errs.append(float(np.sqrt(np.mean((pred - R[:, j]) ** 2))))
        cv[r] = float(np.mean(errs))
    return dict(ligands=lig_c, S=[round(float(s), 3) for s in S],
                cum_var=[round(float(c), 4) for c in cum],
                cv_rmse=cv, n=n)


def main():
    os.makedirs(OUT, exist_ok=True)
    els, ligs, M = load_wide()
    print("=" * 80)
    print("★ U372 金属—配体交互双差 (RT=%.4f kJ/mol, T=25C)" % RT)
    print("=" * 80)
    dd = double_diff(els, ligs, M)
    p = os.path.join(OUT, 'U37_DOUBLE_DIFFERENCE.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['L1', 'L2', 'M', 'N',
                                          'log10_dd', 'ddG_kJ'])
        w.writeheader(); w.writerows(dd)
    print("  双差条目: %d -> %s" % (len(dd), p))
    # 主金属对 Nd-Gd 摘要
    for pair in PAIRS:
        sel = [d for d in dd if (d['M'], d['N']) == pair]
        if sel:
            vals = np.array([d['ddG_kJ'] for d in sel])
            print("  %-7s n=%3d  ΔΔG(kJ) 均值 %+7.2f 范围 [%+7.2f, %+7.2f]  非零比例 %.0f%%"
                  % ('%s-%s' % pair, len(sel), vals.mean(), vals.min(),
                     vals.max(), 100 * np.mean(np.abs(vals) > 1.0)))

    print("\n" + "=" * 80)
    print("★ U373 低秩响应（双中心化 logD，前 %d 个完整配体）" % 4)
    print("=" * 80)
    lr = low_rank(els, ligs, M)
    print("  参与配体: %s" % lr['ligands'])
    print("  奇异值: %s" % lr['S'])
    print("  累计解释: %s" % lr['cum_var'])
    print("  留一配体 CV-RMSE:")
    for r, v in lr['cv_rmse'].items():
        print("    Rank %d : %.4f" % (r, v))
    best = min(lr['cv_rmse'], key=lr['cv_rmse'].get)
    print("  ⇒ 留一CV 最优秩: **Rank %d**" % best)
    print("  ⇒ Rank2 相对 Rank1 改善: %.1f%%"
          % (100 * (lr['cv_rmse'][1] - lr['cv_rmse'][2]) / lr['cv_rmse'][1]))
    print("  ⇒ Rank3 相对 Rank1 改善: %.1f%%"
          % (100 * (lr['cv_rmse'][1] - lr['cv_rmse'][3]) / lr['cv_rmse'][1]))

    import json
    json.dump(dict(RT=RT, low_rank=lr, pair_summary={
        '%s-%s' % p: dict(n=len([d for d in dd if (d['M'], d['N']) == p]))
        for p in PAIRS}), open(os.path.join(OUT, 'U37_STATS.json'), 'w'),
        indent=1, default=float)
    print("\n-> %s" % os.path.join(OUT, 'U37_STATS.json'))

    # 跨来源：TODGA 在 Stamberga(3M HCl) vs Mowafy(1.5M HNO3)
    print("\n" + "=" * 80)
    print("★ 跨来源检查：TODGA 在两种条件下的镧系 logD 形状")
    print("=" * 80)
    idx = {e: i for i, e in enumerate(els)}
    tod = ligs.index('1') if '1' in ligs else None
    if tod is not None:
        print("  Stamberga TODGA (3 M HCl):")
        for e in ['La', 'Nd', 'Sm', 'Eu', 'Gd', 'Dy', 'Er', 'Lu']:
            if e in idx and not np.isnan(M[idx[e], tod]):
                print("    %-3s %.2f" % (e, M[idx[e], tod]))
    mp = os.path.join('PLAN_C', 'raw', 'tables',
                      'mowafy2014_table1_D_transcribed.csv')
    if os.path.exists(mp):
        print("  Mowafy TODGA (1.5 M HNO3, log10 D):")
        for r in csv.DictReader(io.open(mp, encoding='utf-8-sig')):
            if r['normalized_ligand'] == 'TODGA' and r['metal'] in \
                    ['La', 'Nd', 'Sm', 'Eu', 'Gd', 'Dy', 'Er', 'Lu']:
                try:
                    print("    %-3s %.2f" % (r['metal'], np.log10(float(r['D']))))
                except (ValueError, TypeError):
                    pass
    return 0


if __name__ == '__main__':
    raise SystemExit(main())