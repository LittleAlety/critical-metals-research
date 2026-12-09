#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g177_free_dmax_test.py — 放开「共享 D_max」约束后，P2 是否仍是最优？
=====================================================================================
CALIBER_CARD
  C  Context      : **DEC-1230~1233 得到 P2（Langmuir，真实平台）最优，ΔAICc 领先 P0/P1 达 46.7/50.4。**
                    **★★ 但那个结论有一个我必须自查的弱点**：
                    **我让 P2 用【一个共享的 D_max】（5 个稀释剂共用 1 个参数）**，
                    **而 P0/P1 的每个稀释剂有自己的 logK（5 个参数）。**
                    **⇒ 「共享 D_max」这个约束让 P2 少了 4 个参数 ⇒ AICc 对它有系统性偏爱。**
                    **★ 这可能是「P2 胜出」的真正原因，而不是「有平台」这个物理事实。**
                    **★★ 本脚本的检验**：
                    **① 放开为【逐稀释剂 D_max】（P2-free）：参数 5 logK + 5 D_max = 10 个；**
                    **② 相应地，P0 也放开为【逐稀释剂独立的多状态】**（同样 5 个 logK，已经是最自由）；
                    **③ 比较 AICc，看 P2-free 是否仍优于 P0。**
                    **★ 判据**：若 P2-free 仍显著优于 P0 ⇒ 「有平台」的结论稳健；
                              **若 P2-free 掉到与 P0 不可区分 ⇒ 之前的优势来自约束，不是物理。**
  A  Assumption   : ①模型定义同 pe_g175；
                    ②**P2-free**：每个稀释剂有自己的 `D_max,i`（10 参数）；
                    ③**P0**（对照）：每个稀释剂自己的多状态 logK（5 参数，n 共享）；
                    ④**P0-free**：每个稀释剂自己的 logK【且】自己的 n（10 参数，作为最自由对照）。
  L  Limitation   : ①25 点拟 10 参数 ⇒ 接近饱和，AICc 惩罚大；
                    ②P0-free 的 n 是离散的，用连续化会让似然面很平。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv
  B  Bounds       : 只读；输出
  E  Expectation  : P2-free vs P0 vs P0-free 的 AICc 对比 + 对 DEC-1230 的复核
  R  Reproduce    : python scripts/pe_g177_free_dmax_test.py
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
M_T = 4000 * 25.38 / 100.0 / 144.242 / 1000.0


def solve_l(L_T, D_fn, MT):
    def resid(l):
        D = D_fn(max(l, 1e-300))
        f = D / (1.0 + D)
        return l + MT * f - L_T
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


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    idx = defaultdict(lambda: defaultdict(list))
    for r in rows:
        c = float(r['ligand_M'])
        near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(c)))
        if abs(math.log10(near) - math.log10(c)) <= 0.12:
            idx[r['metal']][near].append(math.log10(float(r['D_value'])))
    lab = {}
    for c in CONC:
        v = sorted(idx['Nd'].get(c, []), reverse=True)
        if len(v) == 5:
            for i, d in enumerate(EFF):
                lab[(c, d)] = v[i]
    obs = [(d, c, lab[(c, d)]) for d in EFF for c in CONC if (c, d) in lab]
    n_obs = len(obs)
    NV = len(EFF)

    print("=" * 100)
    print("★ 放开「共享 D_max」后，P2 是否仍最优？（自查 DEC-1230 的约束优势）")
    print("=" * 100)
    print("\n  %d 个观测点；%d 个稀释剂" % (n_obs, NV))

    def fit(obj, p0, bounds, k, label):
        best = None
        rng = np.random.default_rng(3)
        for t in range(20):
            x0 = np.clip(np.array(p0) + (rng.normal(0, 0.6, len(p0)) if t else 0),
                         [b[0] for b in bounds], [b[1] for b in bounds])
            try:
                r = minimize(obj, x0, method='L-BFGS-B', bounds=bounds,
                             options={'maxiter': 6000})
            except Exception:
                continue
            if best is None or r.fun < best.fun:
                best = r
        if best is None:
            return None
        sse = best.fun
        aic = n_obs * math.log(sse / n_obs) + 2 * k
        aicc = aic + (2 * k * (k + 1)) / max(n_obs - k - 1, 1)
        return dict(name=label, k=k, sse=sse,
                    rmse=math.sqrt(sse / n_obs), aicc=aicc, p=best.x)

    results = []

    # ---------- P0：每稀释剂 own logK，共享 n ----------
    for ns in ([1, 2], [1, 2, 3]):
        def obj(p, ns=ns):
            s = 0.0
            for (d, c, y) in obs:
                i = EFF.index(d)
                Ks = [10 ** p[i]] * len(ns)

                def Df(l, Ks=Ks):
                    return sum(K * l ** n for n, K in zip(ns, Ks))
                l = solve_l(c, Df, M_T)
                s += (y - math.log10(max(Df(l), 1e-300))) ** 2
            return s
        r = fit(obj, [1.0] * NV, [(-4, 6)] * NV, NV,
                'P0 多状态 n=%s（共享n）' % ns)
        if r:
            results.append(r)

    # ---------- P2：共享 D_max（原 DEC-1230 做法）----------
    for n in (2, 3):
        def obj(p, n=n):
            s = 0.0
            for (d, c, y) in obs:
                i = EFF.index(d)
                K, Dmax = 10 ** p[i], 10 ** p[NV]

                def Df(l, K=K, Dmax=Dmax):
                    x = (K * l) ** n
                    return Dmax * x / (1.0 + x)
                l = solve_l(c, Df, M_T)
                s += (y - math.log10(max(Df(l), 1e-300))) ** 2
            return s
        r = fit(obj, [1.0] * NV + [3.0], [(-4, 6)] * NV + [(0, 5)], NV + 1,
                'P2 Langmuir n=%d（共享Dmax）' % n)
        if r:
            results.append(r)

    # ---------- P2-free：每稀释剂 own D_max ----------
    for n in (2, 3):
        def obj(p, n=n):
            s = 0.0
            for (d, c, y) in obs:
                i = EFF.index(d)
                K, Dmax = 10 ** p[i], 10 ** p[NV + i]

                def Df(l, K=K, Dmax=Dmax):
                    x = (K * l) ** n
                    return Dmax * x / (1.0 + x)
                l = solve_l(c, Df, M_T)
                s += (y - math.log10(max(Df(l), 1e-300))) ** 2
            return s
        r = fit(obj, [1.0] * NV + [2.9] * NV,
                [(-4, 6)] * NV + [(0, 5)] * NV, 2 * NV,
                '**P2-free Langmuir n=%d（逐稀释剂Dmax，%d参数）**' % (n, 2 * NV))
        if r:
            results.append(r)

    # ---------- P0-free：每稀释剂 own logK + own n（最自由对照）----------
    def obj_p0free(p):
        s = 0.0
        for (d, c, y) in obs:
            i = EFF.index(d)
            K, n = 10 ** p[i], p[NV + i]

            def Df(l, K=K, n=n):
                return K * l ** n
            l = solve_l(c, Df, M_T)
            s += (y - math.log10(max(Df(l), 1e-300))) ** 2
        return s
    r = fit(obj_p0free, [1.0] * NV + [2.0] * NV,
            [(-4, 6)] * NV + [(0.3, 6)] * NV, 2 * NV,
            '**P0-free 单状态 n 自由（逐稀释剂K与n，%d参数）**' % (2 * NV))
    if r:
        results.append(r)

    # ---------- 排名 ----------
    results.sort(key=lambda z: z['aicc'])
    best = results[0]['aicc']
    print("\n" + "=" * 100)
    print("★ 排名")
    print("=" * 100)
    print("\n  %-46s %3s %8s %10s %9s" % ("模型", "k", "RMSE", "AICc", "ΔAICc"))
    for r in results:
        print("  %-46s %3d %8.4f %10.1f %9.1f"
              % (r['name'], r['k'], r['rmse'], r['aicc'], r['aicc'] - best))

    # ---------- 判决 ----------
    print("\n" + "=" * 100)
    print("★ 判决")
    print("=" * 100)

    def get(sub):
        return [r for r in results if sub in r['name']]

    p2_shared = [r for r in results if '共享Dmax' in r['name']]
    p2_free = [r for r in results if 'P2-free' in r['name']]
    p0 = [r for r in results if r['name'].startswith('P0 多状态')]
    p0free = [r for r in results if 'P0-free' in r['name']]

    for tag, grp in (('P0（共享n）', p0), ('P2（共享Dmax）', p2_shared),
                     ('P2-free（逐Dmax）', p2_free), ('P0-free（最自由）', p0free)):
        if grp:
            b = min(grp, key=lambda z: z['aicc'])
            print("  %-22s 最优 k=%d  AICc=%8.1f  Δ=%7.1f"
                  % (tag, b['k'], b['aicc'], b['aicc'] - best))

    print("""
  **★★ 关键对比**：
  · **若 P2-free（逐 Dmax，10 参数）仍显著优于 P0（共享 n，5 参数）**
    ⇒ **「有平台」的结论稳健**（不依赖我加的共享约束）；
  · **若 P2-free 掉到与 P0 不可区分**
    ⇒ **DEC-1230 的 P2 优势来自我加的「共享 D_max」约束，不是物理事实。**
""")
    b_p2f = min(p2_free, key=lambda z: z['aicc']) if p2_free else None
    b_p0 = min(p0, key=lambda z: z['aicc']) if p0 else None
    if b_p2f and b_p0:
        d = b_p0['aicc'] - b_p2f['aicc']
        print("  ⇒ **P2-free 相对 P0 的 ΔAICc = %+.1f**（正数 = P2-free 更优）" % d)
        if d > 10:
            print("  ⇒ **P2-free 显著更优 ⇒ 「有平台」结论稳健**")
        elif d > 2:
            print("  ⇒ **P2-free 略优（2 < Δ < 10）⇒ 有支持但非决定性**")
        else:
            print("  ⇒ **不可区分 ⇒ DEC-1230 的 P2 优势主要来自共享约束，不能作为平台存在的证据**")

    # 输出
    fp = os.path.join(OUT, 'p2_free_dmax_test.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('model,k,rmse,aicc,delta_aicc\n')
        for r in results:
            f.write('%s,%d,%.4f,%.2f,%.1f\n'
                    % (r['name'].replace(',', ';'), r['k'], r['rmse'],
                       r['aicc'], r['aicc'] - best))
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())