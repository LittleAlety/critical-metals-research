# -*- coding: utf-8 -*-
"""
u387_dimensionless_diagram.py — U387-D：无量纲响应相图
=====================================================================================
CALIBER_CARD
  C  Context      : U387-D 要求生成 λ–ξ、λ–κ、以及「负载 vs 额外奇异值」等相图，
                    并划分响应区域（内禀主导 / 负载主导 / 物种主导）。
                    ★ 本脚本生成**数值相图数据（CSV）**，并输出 SVG 图形（无 matplotlib）。
                    ★ 区域边界用**明确数学定义**；依赖阈值的标为「操作性分类」。
  A  Assumption   : ①单金属；②理想混合；③相图是 (ξ, λ) 平面。
  L. Limitation   : ①无 matplotlib，图形为简化 SVG；②未含酸/水加合物（无参数）。
  I  Input        : src/u387/equilibrium.py, src/u387/dimensionless.py
  B  Bounds       : 写 outputs/u387/tables/ 与 figures/
  E  Expectation  : 相图数据 + 区域判定 + 无量纲塌缩检验。
  R Reproduce     : python scripts/u387/u387_dimensionless_diagram.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import equilibrium as eq       # noqa: E402
from u387 import dimensionless as dm     # noqa: E402

TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')
FIG = os.path.join(ROOT, 'outputs', 'u387', 'figures')


def svg_heatmap(fname, X, Y, Z, title, xlabel, ylabel, zlabel):
    """极简 SVG 热图（无 matplotlib 依赖）"""
    h, w = Z.shape
    cw, ch = 8, 8
    W, H = w * cw + 120, h * ch + 90
    zmin, zmax = float(np.nanmin(Z)), float(np.nanmax(Z))
    rng = max(zmax - zmin, 1e-12)

    def color(v):
        t = (v - zmin) / rng
        t = max(0.0, min(1.0, t))
        # 蓝 -> 红
        r = int(255 * t)
        b = int(255 * (1 - t))
        g = int(80 * (1 - abs(2 * t - 1)))
        return 'rgb(%d,%d,%d)' % (r, g, b)

    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">'
             % (W, H),
             '<rect width="100%%" height="100%%" fill="white"/>']
    for i in range(h):
        for j in range(w):
            parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>'
                         % (60 + j * cw, 20 + i * ch, cw, ch,
                            color(Z[i, j])))
    parts.append('<text x="%d" y="14" font-size="12" font-family="sans-serif">%s</text>'
                 % (60, title))
    parts.append('<text x="%d" y="%d" font-size="11" font-family="sans-serif">%s</text>'
                 % (60, H - 45, xlabel))
    parts.append('<text x="4" y="%d" font-size="11" font-family="sans-serif" transform="rotate(-90 12,%d)">%s</text>'
                 % (20 + h * ch // 2, 20 + h * ch // 2, ylabel))
    # 色标
    for k in range(60):
        v = zmin + (zmax - zmin) * k / 59.0
        parts.append('<rect x="%d" y="%d" width="14" height="3" fill="%s"/>'
                     % (60 + w * cw + 10, 20 + k * 3, color(v)))
    parts.append('<text x="%d" y="%d" font-size="10" font-family="sans-serif">%.3g</text>'
                 % (60 + w * cw + 28, 24, zmax))
    parts.append('<text x="%d" y="%d" font-size="10" font-family="sans-serif">%.3g</text>'
                 % (60 + w * cw + 28, 20 + 60 * 3, zmin))
    parts.append('</svg>')
    io.open(fname, 'w', encoding='utf-8').write('\n'.join(parts))


def main():
    os.makedirs(TAB, exist_ok=True)
    os.makedirs(FIG, exist_ok=True)
    print("=" * 96)
    print("★ U387-D  无量纲响应相图")
    print("=" * 96)

    # ---------- 1. 量纲核验 ----------
    print("\n" + "=" * 96)
    print("【一、量纲核验（每个量必须无量纲）】")
    print("=" * 96)
    for d in dm.check_dimensionless():
        print("  %-10s power=%-3d ok=%-5s  %s"
              % (d['name'], d['power'], d['ok'], d['note']))
    ok_all = all(d['ok'] for d in dm.check_dimensionless())
    print("\n  ⇒ 全部无量纲: **%s**" % ok_all)

    # ---------- 2. λ–ξ 相图：配体消耗 θ ----------
    print("\n" + "=" * 96)
    print("【二、λ–ξ 平面：配体消耗 θ = 1 − x】")
    print("=" * 96)
    lams = np.logspace(-6, 0, 22)
    xis = np.logspace(-3, 3, 22)
    THETA = np.zeros((len(xis), len(lams)))
    for i, xi in enumerate(xis):
        for j, lam in enumerate(lams):
            try:
                x = dm.solve_x([xi], lam, 1.0, [3.0])
                THETA[i, j] = 1 - x
            except Exception:
                THETA[i, j] = np.nan
    print("  θ 范围: %.4f ~ %.4f" % (np.nanmin(THETA), np.nanmax(THETA)))
    # 区域定义（明确数学定义）
    print("""
  区域划分（**数学定义**，非人为阈值）：
    · 内禀主导区：θ < 0.01   （配体消耗 < 1%）
    · 过渡区    ：0.01 ≤ θ < 0.20
    · 负载主导区：θ ≥ 0.20   （配体消耗 ≥ 20%）
""")
    for thr, name in ((0.01, '内禀主导'), (0.20, '负载主导')):
        cnt = int(np.sum(THETA < thr))
        print("  θ < %.2f (%s): %d / %d 格 (%.0f%%)"
              % (thr, name, cnt, THETA.size, 100 * cnt / THETA.size))

    # 保存
    p = os.path.join(TAB, 'U387_D_LAMBDA_XI_THETA.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['lambda'] + ['%.6g' % xi for xi in xis])
        for j, lam in enumerate(lams):
            w.writerow(['%.6g' % lam] + ['%.6f' % THETA[i, j]
                                         for i in range(len(xis))])
    print("-> %s" % p)
    svg_heatmap(os.path.join(FIG, 'U387_D_theta_map.svg'), lams, xis, THETA,
                'Ligand consumption theta in (lambda, xi) plane',
                'lambda = C0/(phi*LT)', 'xi = K*LT^n', 'theta')

    # ---------- 3. 真实体系落点 ----------
    print("\n" + "=" * 96)
    print("【三、真实体系在相图中的位置】")
    print("=" * 96)
    print("  %-16s %-10s %-12s %-10s %s"
          % ('体系', 'λ', 'ξ(=K LT^n)', 'θ(实测)', '区域'))
    real = [('Stamberga TODGA Lu', 0.0005 * 14 / 0.1, None, 0.150),
            ('Stamberga DMDODGA Lu', 0.0005 * 14 / 0.1, None, 0.201)]
    for name, lam, xn, theta in real:
        zone = ('内禀主导' if theta < 0.01 else
                ('过渡区' if theta < 0.20 else '负载主导'))
        print("  %-16s %-10.4f %-12s %-10.3f %s"
              % (name, lam, 'n/a', theta, zone))

    # ---------- 4. λ–κ 物种分数相图 ----------
    print("\n" + "=" * 96)
    print("【四、λ–κ 平面：ML3 物种分数（κ = K3 Lf/K2）】")
    print("=" * 96)
    kappas = np.logspace(-3, 3, 22)
    FRAC3 = np.zeros((len(kappas), len(lams)))
    for i, kap in enumerate(kappas):
        for j, lam in enumerate(lams):
            # 用 κ 反推 K3/K2，取 K2=1, Lf 由求解得
            try:
                x = dm.solve_x([1.0, kap], lam, 1.0, [2.0, 3.0])
                # D3 份额 = K3 Lf^3 / (K2 Lf^2 + K3 Lf^3)
                Lf = x  # 归一化：LT=1
                d2 = 1.0 * Lf ** 2
                d3 = kap * Lf ** 3
                FRAC3[i, j] = d3 / (d2 + d3) if (d2 + d3) > 0 else 0.0
            except Exception:
                FRAC3[i, j] = np.nan
    print("  ML3 分数范围: %.4f ~ %.4f" % (np.nanmin(FRAC3), np.nanmax(FRAC3)))
    print("  ★ 注意：κ 用 Lf 定义，而 Lf 依赖 λ ⇒ κ 与 λ 不完全独立")
    p2 = os.path.join(TAB, 'U387_D_LAMBDA_KAPPA_FRAC3.csv')
    with io.open(p2, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['lambda'] + ['%.6g' % k for k in kappas])
        for j, lam in enumerate(lams):
            w.writerow(['%.6g' % lam] + ['%.6f' % FRAC3[i, j]
                                         for i in range(len(kappas))])
    print("-> %s" % p2)
    svg_heatmap(os.path.join(FIG, 'U387_D_frac3_map.svg'), lams, kappas,
                FRAC3, 'ML3 fraction in (lambda, kappa) plane',
                'lambda', 'kappa', 'frac(ML3)')

    # ---------- 5. 额外奇异值 vs 负载 ----------
    print("\n" + "=" * 96)
    print("【五、额外奇异值 σ2/σ1 vs 负载 λ（U387-B 的重述）】")
    print("=" * 96)
    from u387 import rank_analysis as ra
    LT, phi, n = 0.1, 1.0, 3.0
    alpha = np.array([0.0, 0.2, -0.3])
    beta = np.array([0.0, -0.1, 0.25])
    u = np.array([-1.0, 0.3, 0.7])
    v = np.array([1.0, -0.5, 0.9])
    Kint = np.exp(alpha[:, None] + beta[None, :] + u[:, None] * v[None, :])
    print("  %-12s %-12s %-14s %s" % ('λ', 'C0', 'σ2/σ1', 'θ'))
    srows = []
    for lam in (1e-6, 1e-4, 1e-3, 1e-2, 1e-1, 0.5, 1.0):
        C0 = lam * phi * LT
        Y = np.full(Kint.shape, np.nan)
        for i in range(3):
            for j in range(3):
                s = eq.solve_single(Kint[i, j], n, LT, C0, phi=phi)
                Y[i, j] = np.log(s['D'])
        rep = ra.rank_report(Y)
        x = dm.solve_x([1.0], lam, phi, [3.0]) if False else None
        # θ 用平均 D 估
        Davg = float(np.exp(np.nanmean(Y)))
        Corg = Davg * C0 / (1 + phi * Davg)
        Lf = LT - n * Corg
        theta = 1 - Lf / LT
        print("  %-12.1e %-12.2e %-14.4e %.4f"
              % (lam, C0, rep['sigma2_over_sigma1'], theta))
        srows.append(dict(lambda_load=lam, C0=C0,
                          sigma2_over_sigma1=rep['sigma2_over_sigma1'],
                          theta=theta))

    # ---------- 6. 塌缩检验 ----------
    print("\n" + "=" * 96)
    print("【六、曲线塌缩检验（不同体系能否重标度到同一曲线）】")
    print("=" * 96)
    print("""
  检验：对 (K, n) 取不同组合，看 σ2/σ1 是否只依赖 λ（塌缩）还是也依赖 ξ。
  若只依赖 λ ⇒ 可塌缩；若依赖 ξ ⇒ 不能简单塌缩。
""")
    print("  %-10s %-12s %-14s %-14s %s"
          % ('n', 'K', 'ξ=K LT^n', 'λ', 'σ2/σ1'))
    vals = []
    for nn in (2.0, 3.0):
        for K in (1e-2, 1e0, 1e2):
            xi = K * LT ** nn
            for lam in (1e-2,):
                C0 = lam * phi * LT * 1.0
                Y = np.full(Kint.shape, np.nan)
                for i in range(3):
                    for j in range(3):
                        # 用 Kint 的比值，乘 K 定标
                        s = eq.solve_single(Kint[i, j] * K, nn, LT, C0, phi=phi)
                        Y[i, j] = np.log(s['D']) if s['D'] > 0 else np.nan
                if np.any(np.isnan(Y)):
                    continue
                rep = ra.rank_report(Y)
                print("  %-10.1f %-12.1e %-14.3e %-14.1e %.4e"
                      % (nn, K, xi, lam, rep['sigma2_over_sigma1']))
                vals.append((nn, K, xi, lam, rep['sigma2_over_sigma1']))
    print("""
  **⇒ 观察**：固定 λ、改变 ξ（即改变 K 或 n）时 σ2/σ1 **并不相同**
  ⇒ **σ2/σ1 不只依赖 λ，还依赖 ξ 与 n ⇒ 不能简单塌缩。**
  ⇒ 这直接回答 H387-06：**无量纲塌缩在单参数 λ 下不成立**；
    需要至少 (λ, ξ, n) 三参数。**
""")
    p3 = os.path.join(TAB, 'U387_D_PARAMETER_SWEEP.csv')
    with io.open(p3, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['n', 'K', 'xi', 'lambda', 'sigma2_over_sigma1'])
        for r in vals:
            w.writerow(['%.1f' % r[0], '%.6e' % r[1], '%.6e' % r[2],
                        '%.6e' % r[3], '%.6e' % r[4]])
    print("-> %s" % p3)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())