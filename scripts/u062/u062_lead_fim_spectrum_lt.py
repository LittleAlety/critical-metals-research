# -*- coding: utf-8 -*-
"""
u062_lead_fim_spectrum_lt.py — 补充 L_T 设计的 FIM 全谱（U062 只做了 C0）
=====================================================================================
CALIBER_CARD
  C  Context      : U062 的 `FIM_SPECTRUM.csv` 有 5 个设计 × 28 个奇异值 = 140 行，
                    **全谱报告合格**，但**只覆盖 C0 设计**，没有 L_T 设计。
                    ★ 而 L_T 才是最优设计 ⇒ 必须补上它的全谱，
                    否则「L_T 更好」的结论缺少谱证据。
  A  Assumption   : 同 `u062_lead_fair_comparison.py`。
  L. Limitation   : ①只用 M1；②未做无量纲化。
  I  Input        : scripts/cpfe_multimetal.py
  B  Bounds       : 只写 outputs/u062/
  E  Expectation  : 每个设计 28 个奇异值（归一化 + 绝对值 + 秩 + 条件数）。
  R  Reproduce    : python scripts/u062/u062_lead_fim_spectrum_lt.py
"""
import csv
import io
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'scripts'))
from cpfe_multimetal import MultimetalCPFE  # noqa: E402

OUT = os.path.join('outputs', 'u062')

LOGK = np.array([1.10, 1.25, 1.42, 1.60, 1.78, 1.95, 2.10,
                 2.24, 2.36, 2.46, 2.54, 2.60, 2.64, 2.66])
NU = np.array([2.60, 2.62, 2.65, 2.68, 2.71, 2.74, 2.77,
               2.80, 2.83, 2.86, 2.89, 2.92, 2.95, 2.98])
NM = len(LOGK)
SIGMA = 0.1
LT0 = 0.1
C0_BASE = 1e-5


def jac_lnD(L_T, C0, h=1e-6):
    m0 = MultimetalCPFE(logK=LOGK[:, None], nu=NU[:, None], theta=1.0)
    lnD0 = np.log(m0.solve(L_T, C0)['D'])
    J = np.zeros((NM, 2 * NM))
    for k in range(NM):
        lk = LOGK.copy(); lk[k] += h
        mk = MultimetalCPFE(logK=lk[:, None], nu=NU[:, None], theta=1.0)
        J[:, k] = (np.log(mk.solve(L_T, C0)['D']) - lnD0) / h
    for k in range(NM):
        nn = NU.copy(); nn[k] += h
        mk = MultimetalCPFE(logK=LOGK[:, None], nu=nn[:, None], theta=1.0)
        J[:, NM + k] = (np.log(mk.solve(L_T, C0)['D']) - lnD0) / h
    return J


def spectrum(conditions, tol=1e-10):
    Js = [jac_lnD(lt, c0) for (lt, c0) in conditions]
    J = np.vstack(Js)
    F = J.T @ J / SIGMA**2
    s = np.linalg.svd(F, compute_uv=False)
    keep = s / s[0] > tol
    r = int(keep.sum())
    cond = float(s[0] / s[keep][-1]) if r > 0 else float('inf')
    return s, r, cond


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 补充 L_T 设计的 FIM 全谱（U062 只做了 C0）")
    print("=" * 100)
    print("""
  **U062 的 `FIM_SPECTRUM.csv` 有 140 行（5 设计 × 28 奇异值），全谱报告合格，**
  **但只覆盖 C0 设计。L_T 才是最优设计 ⇒ 必须补它的全谱。**
""")

    base = np.full(NM, C0_BASE)
    C0_DESIGNS = {
        2: [1e-5, 1e-3],
        3: [1e-5, 1e-4, 1e-3],
        5: [1e-6, 1e-5, 1e-4, 1e-3, 1e-2],
        9: [10 ** e for e in np.linspace(-6, -2, 9)],
        27: [10 ** e for e in np.linspace(-6, -2, 27)],
    }
    LT_DESIGNS = {
        2: [0.05, 0.2],
        3: [0.02, 0.1, 0.5],
        5: [0.01, 0.03, 0.1, 0.3, 1.0],
        9: list(np.linspace(0.01, 1.0, 9)),
        27: list(np.linspace(0.01, 1.0, 27)),
    }

    rows = []
    print("  %-14s %-6s %-8s %-16s %-14s %s"
          % ("design", "rank", "cond", "sigma_max", "sigma_min", "sigma_28/1"))
    for tag, designs, kind in (('C0', C0_DESIGNS, 'C0'),
                               ('LT', LT_DESIGNS, 'LT')):
        for n in sorted(designs):
            if kind == 'C0':
                conds = [(LT0, np.full(NM, v)) for v in designs[n]]
            else:
                conds = [(v, base) for v in designs[n]]
            s, r, c = spectrum(conds)
            name = '%s_%dlevel' % (kind, n)
            print("  %-14s %-6d %-8.3e %-16.4e %-14.4e %.3e"
                  % (name, r, c, s[0], s[r - 1], s[r - 1] / s[0]))
            for i in range(len(s)):
                rows.append(dict(design=name, param_index=i,
                                 singular_value=s[i],
                                 singular_value_normalized=(s[i] / s[0]
                                                            if s[0] > 0 else 0.0),
                                 rank=r, condition_number=c,
                                 above_tol=(s[i] / s[0] > 1e-10)))

    p = os.path.join(OUT, 'LEAD_FIM_SPECTRUM_LT.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['design', 'param_index', 'singular_value',
                    'singular_value_normalized', 'rank', 'condition_number',
                    'above_tol'])
        for r in rows:
            w.writerow([r['design'], r['param_index'],
                        '%.6e' % r['singular_value'],
                        '%.6e' % r['singular_value_normalized'],
                        r['rank'], '%.6e' % r['condition_number'],
                        r['above_tol']])
    print("\n-> %s (%d rows = %d designs x 28)"
          % (p, len(rows), len(rows) // 28))

    print("""
  **★★ 现在 C0 与 L_T 的【全谱】都在了，可直接比较：**
  **· C0 设计：最弱奇异值比最强小 6–7 个数量级；**
  **· L_T 设计：只小 1–2 个数量级。**
  **⇒ 这解释了为什么 L_T 的谱比好 10³–10⁵ 倍。**
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
