#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g176_p2_dominant_points.py — P2 的胜出是否被「高浓度两个几乎相同的点」支配？
=====================================================================================
CALIBER_CARD
  C  Context      : **pe_g175 得到：P2（Langmuir n=3，有真实平台）最优，AICc = −57.0，
                    ΔAICc 领先 P0 组 46.7、P1 组 50.4 ⇒ 看起来是决定性证据。**
                    **★★ 但必须检查一个致命的替代解释**：
                    **高浓度段的 0.20 与 0.40 M 两个点几乎相同**
                    （e.g. Hexane-Nd：2.699 vs 2.695，差 −0.005；1-Octanol-Nd：1.639 vs 1.639，差 0.000）
                    ⇒ **这 2 个点（占 25 点中的 40%%）强烈要求「平坦」，
                    而 Langmuir 型天生就能拟合平坦 ⇒ P2 的胜出可能只是【这 8 个点】的力量。**
                    **★★ 检验方法（留一法稳健性）**：
                    **① 只用 0.01–0.10 M 的 15 个点拟合，看 P0 还是 P2 赢** ——
                      **若在这段 P0 赢 ⇒ 说明低浓度段更符合「无平台」的幂律**
                      **⇒ 那么「平台」只出现在高浓度，更可能是测量上限（P1/P3）而非真实平台（P2）。**
                    **② 只用 0.10–0.40 M 的 15 个点拟合，看谁赢。**
                    **③ 剔除每个稀释剂在 0.40 M 的点，看排名是否改变。**
  A  Assumption   : ①同 pe_g175 的模型定义；②**判据**：若 P2 的胜出只在「含 0.20/0.40 点」时出现，
                      而在「只用 0.01–0.10」时消失 ⇒ **P2 的胜出是由平坦段驱动的**；
                    ③**这本身不否定 P2**，但**它决定了「平台」是物理的还是测量的** ——
                      因为真实平台应在**宽浓度范围内**逐渐显现，而不是突然在最高两点变平。
  L  Limitation   : ①子集只有 15 点，AICc 的自由度惩罚会更强；
                    ②剔除 0.40 M 会损失信息。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 三个子集的模型排名 + 对 P2 胜出可靠性的判决
  R  Reproduce    : python scripts/pe_g176_p2_dominant_points.py
"""
import csv
import math
import os
from collections import defaultdict

import numpy as np
from scipy.optimize import minimize

OUT = 'PLAN_U/december_sprint/outputs_auditor'
EFF = ['Hexane', 'Cyclohexanone', 'Solvent 70', 'Toluene', '1-Octanol']
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]
AW = {'Nd': 144.242}
MPCT = {'Nd': 25.38}
M_T = 4000 * MPCT['Nd'] / 100.0 / AW['Nd'] / 1000.0
THETA = 1.0


def solve_l(L_T, D_fn, M_T, theta=THETA):
    def resid(l):
        D = D_fn(max(l, 1e-300))
        f = theta * D / (1.0 + theta * D)
        return l + M_T * f / theta - L_T
    lo, hi = 1e-300, L_T * 1.0001
    if resid(lo) > 0:
        return lo
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if resid(mid) > 0:
            hi = mid
        else:
            lo = mid
        if hi - lo < 1e-18 * max(hi, 1e-30):
            break
    return 0.5 * (lo + hi)


def make_multi(n_states, logK):
    Ks = [10 ** k for k in logK]

    def D(l):
        return sum(K * l ** n for n, K in zip(n_states, Ks))
    return D


def make_langmuir(n, logK, logDmax):
    K = 10 ** logK
    Dmax = 10 ** logDmax

    def D(l):
        x = (K * l) ** n
        return Dmax * x / (1.0 + x)
    return D


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    idx = defaultdict(lambda: defaultdict(list))
    for r in rows:
        c = float(r['ligand_M'])
        near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(c)))
        if abs(math.log10(near) - math.log10(c)) <= 0.12:
            idx[r['metal']][near].append(math.log10(float(r['D_value'])))

    lab = defaultdict(dict)
    for c in CONC:
        v = sorted(idx['Nd'].get(c, []), reverse=True)
        if len(v) == 5:
            for i, d in enumerate(EFF):
                lab[c][d] = v[i]

    def build_obs(concs):
        out = []
        for d in EFF:
            for c in concs:
                if d in lab.get(c, {}):
                    out.append((d, c, lab[c][d]))
        return out

    def run(concs, label):
        obs = build_obs(concs)
        n_obs = len(obs)
        nvar = len(EFF)
        cands = []

        def fit(obj, p0, bounds, k):
            best = None
            rng = np.random.default_rng(5)
            for t in range(10):
                x0 = np.clip(np.array(p0) + (rng.normal(0, 0.5, len(p0)) if t else 0),
                             [b[0] for b in bounds], [b[1] for b in bounds])
                try:
                    r = minimize(obj, x0, method='L-BFGS-B', bounds=bounds,
                                 options={'maxiter': 3000})
                except Exception:
                    continue
                if best is None or r.fun < best.fun:
                    best = r
            if best is None:
                return None
            sse = best.fun
            aic = n_obs * math.log(sse / n_obs) + 2 * k
            aicc = aic + (2 * k * (k + 1)) / max(n_obs - k - 1, 1)
            return dict(name='', k=k, sse=sse,
                        rmse=math.sqrt(sse / n_obs), aicc=aicc)

        for ns in ([1, 2], [1, 2, 3]):
            def obj(p, ns=ns):
                s = 0.0
                for (d, c, y) in obs:
                    i = EFF.index(d)
                    Df = make_multi(ns, [p[i]] * len(ns))
                    l = solve_l(c, Df, M_T)
                    s += (y - math.log10(max(Df(l), 1e-300))) ** 2
                return s
            r = fit(obj, [1.0] * nvar, [(-4, 6)] * nvar, nvar)
            if r:
                r['name'] = 'P0 多状态 n=%s' % ns
                cands.append(r)

        for n in (1, 2, 3):
            def obj(p, n=n):
                s = 0.0
                for (d, c, y) in obs:
                    i = EFF.index(d)
                    Df = make_langmuir(n, p[i], p[nvar])
                    l = solve_l(c, Df, M_T)
                    s += (y - math.log10(max(Df(l), 1e-300))) ** 2
                return s
            r = fit(obj, [1.0] * nvar + [3.2], [(-4, 6)] * nvar + [(0, 5)], nvar + 1)
            if r:
                r['name'] = 'P2 Langmuir n=%d' % n
                cands.append(r)

        cands.sort(key=lambda z: z['aicc'])
        print("\n" + "=" * 100)
        print("【%s】共 %d 点" % (label, n_obs))
        print("=" * 100)
        b = cands[0]['aicc']
        for r in cands:
            print("  %-26s k=%d RMSE=%7.4f AICc=%8.1f Δ=%7.1f %s"
                  % (r['name'], r['k'], r['rmse'], r['aicc'], r['aicc'] - b,
                     "**最优**" if r['aicc'] - b < 2 else ""))
        return cands

    print("=" * 100)
    print("★ P2 的胜出是否被「高浓度两个几乎相同的点」支配？")
    print("=" * 100)
    print("""
  **★ 先看那两个点有多接近**：
""")
    for d in EFF:
        a = lab.get(0.20, {}).get(d)
        b_ = lab.get(0.40, {}).get(d)
        if a is not None and b_ is not None:
            print("     %-15s logD(0.20)=%.3f  logD(0.40)=%.3f  Δ=**%+.3f**"
                  % (d, a, b_, b_ - a))

    r_all = run(CONC, "全部 5 个浓度")
    r_low = run([0.01, 0.05, 0.10], "只用低浓度 0.01–0.10 M（不含平坦段）")
    r_high = run([0.10, 0.20, 0.40], "只用高浓度 0.10–0.40 M")
    r_no40 = run([0.01, 0.05, 0.10, 0.20], "剔除 0.40 M")

    print("\n" + "=" * 100)
    print("★ 判决")
    print("=" * 100)

    def winner(c):
        return c[0]['name'] if c else '—'

    print("""
  | 数据集 | 最优模型 | P2 是否赢 |
  |---|---|---|
  | 全部 5 浓度（25 点）| %s | %s |
  | **只用 0.01–0.10（15 点）** | %s | %s |
  | 只用 0.10–0.40（15 点）| %s | %s |
  | 剔除 0.40 M（20 点）| %s | %s |
""" % (winner(r_all), '是' if 'P2' in winner(r_all) else '否',
       winner(r_low), '是' if 'P2' in winner(r_low) else '**否**',
       winner(r_high), '是' if 'P2' in winner(r_high) else '否',
       winner(r_no40), '是' if 'P2' in winner(r_no40) else '否'))

    if 'P2' not in winner(r_low):
        print("""
  **★★★ 关键发现：在【不含平坦段】的低浓度数据上，P0（无平台模型）胜出。**
  **⇒ 这说明**：
  **· 低浓度段的行为符合「无平台」的幂律或多状态模型；**
  **· 「平台」只在 0.20→0.40 这两个点出现；**
  **· 因此 P2（真实平台）的胜出是【由最高两个点驱动的】。**

  **★★ ⇒ 这大幅提高了 P3（真实平台 + 测量上限）的可能性** ——
  因为真实的物理平台通常会在【多个浓度】上逐渐显现，
  而这里只在最后一步突然变平，更像是遇到了【测量的硬上限】。
""")
    else:
        print("""
  **⇒ 即使剔除平坦段，P2 仍然胜出 ⇒ 「平台」的表达是【跨浓度一致】的，**
  **⇒ 支持真实物理平台（P2），而不是仅由最高两点驱动的伪平台。**
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())