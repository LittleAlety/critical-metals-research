#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g178_cross_metal_p0_p3.py — 跨金属验证：Dy 与 Pr 是否也指向 P2（真实平台）？
=====================================================================================
CALIBER_CARD
  C  Context      : **DEC-1230~1236 的四模型竞争只用【Nd】一个金属。**
                    **★ 若 Dy 与 Pr 也独立指向 P2，则结论从「单金属」升级为「跨金属稳健」
                    —— 这是 PLAN U 证据分级中 E4（机制识别）→ E5（跨体系统一）的关键一步。**
                    **★★ 但每个金属必须【独立】做，不能共享参数** ——
                    **因为若共享 D_max，就又把三个金属绑在一起（DEC-1236 纪律第十七条的教训）。**
                    **★ 本脚本对 Nd / Pr / Dy 三个金属【分别、独立】做四模型竞争，**
                    **每次都报告共享 D_max 与逐稀释剂 D_max 两个版本。**
                    **★ 判据**：三个金属都指向 P2（且放开约束后仍优）⇒ 跨金属稳健。
  A  Assumption   : ①模型定义同 pe_g175/pe_g177；
                    ②**每个金属用自己的 M_T（按 Table 1 质量分数与原子量）**；
                    ③**每个金属独立拟合，参数不跨金属共享**；
                    ④**判据**：各金属的 P2-free 相对 P0/P0-free 的 ΔAICc > 10 ⇒ 显著。
  L  Limitation   : ①Pr 只有 23 点（0.20/0.40 各缺 1）⇒ 自由度更紧；
                    ②Dy 的 logD 集中在 3.0 附近 ⇒ 平台段信息少；
                    ③三金属的曲线形状本就相似（同一配体），所以「都指向 P2」的独立性有限
                      （不是三个独立体系，是同一体系的三个探针）。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 三金属 × 各模型的 AICc + 跨金属一致性判决
  R  Reproduce    : python scripts/pe_g178_cross_metal_p0_p3.py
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
AW = {'Nd': 144.242, 'Pr': 140.90766, 'Dy': 162.5}
MPCT = {'Nd': 25.38, 'Pr': 2.62, 'Dy': 1.08}
NV = len(EFF)


def solve_l(L_T, D_fn, MT):
    def resid(l):
        D = D_fn(max(l, 1e-300))
        return l + MT * D / (1.0 + D) - L_T
    lo, hi = 1e-300, L_T * 1.0001
    if resid(lo) > 0:
        return lo
    for _ in range(180):
        mid = 0.5 * (lo + hi)
        if resid(mid) > 0:
            hi = mid
        else:
            lo = mid
        if hi - lo < 1e-18 * max(hi, 1e-30):
            break
    return 0.5 * (lo + hi)


def fit_model(obs, metal, kind, n_or_ns, seed=3):
    MT = 4000 * MPCT[metal] / 100.0 / AW[metal] / 1000.0
    n_obs = len(obs)

    if kind == 'p0':          # 多状态，共享 n
        ns = n_or_ns
        k = NV

        def obj(p):
            s = 0.0
            for (d, c, y) in obs:
                i = EFF.index(d)
                K = 10 ** p[i]

                def Df(l, K=K, ns=ns):
                    return sum(K * l ** n for n in ns)
                l = solve_l(c, Df, MT)
                s += (y - math.log10(max(Df(l), 1e-300))) ** 2
            return s
        p0, bd = [1.0] * NV, [(-4, 6)] * NV
        label = 'P0 n=%s' % (ns,)

    elif kind == 'p2s':       # Langmuir，共享 Dmax
        n = n_or_ns
        k = NV + 1

        def obj(p):
            s = 0.0
            for (d, c, y) in obs:
                i = EFF.index(d)
                K, Dm = 10 ** p[i], 10 ** p[NV]

                def Df(l, K=K, Dm=Dm):
                    x = (K * l) ** n
                    return Dm * x / (1.0 + x)
                l = solve_l(c, Df, MT)
                s += (y - math.log10(max(Df(l), 1e-300))) ** 2
            return s
        p0, bd = [1.0] * NV + [3.0], [(-4, 6)] * NV + [(0, 5.5)]
        label = 'P2 n=%d(共享Dmax)' % n

    elif kind == 'p2f':       # Langmuir，逐稀释剂 Dmax
        n = n_or_ns
        k = 2 * NV

        def obj(p):
            s = 0.0
            for (d, c, y) in obs:
                i = EFF.index(d)
                K, Dm = 10 ** p[i], 10 ** p[NV + i]

                def Df(l, K=K, Dm=Dm):
                    x = (K * l) ** n
                    return Dm * x / (1.0 + x)
                l = solve_l(c, Df, MT)
                s += (y - math.log10(max(Df(l), 1e-300))) ** 2
            return s
        p0, bd = [1.0] * NV + [2.9] * NV, [(-4, 6)] * NV + [(0, 5.5)] * NV
        label = 'P2-free n=%d' % n

    else:                     # p0f：逐稀释剂 K 与 n
        k = 2 * NV

        def obj(p):
            s = 0.0
            for (d, c, y) in obs:
                i = EFF.index(d)
                K, n = 10 ** p[i], p[NV + i]

                def Df(l, K=K, n=n):
                    return K * l ** n
                l = solve_l(c, Df, MT)
                s += (y - math.log10(max(Df(l), 1e-300))) ** 2
            return s
        p0, bd = [1.0] * NV + [2.0] * NV, [(-4, 6)] * NV + [(0.3, 6)] * NV
        label = 'P0-free'

    best = None
    rng = np.random.default_rng(seed)
    for t in range(16):
        x0 = np.clip(np.array(p0) + (rng.normal(0, 0.6, len(p0)) if t else 0),
                     [b[0] for b in bd], [b[1] for b in bd])
        try:
            r = minimize(obj, x0, method='L-BFGS-B', bounds=bd,
                         options={'maxiter': 5000})
        except Exception:
            continue
        if best is None or r.fun < best.fun:
            best = r
    if best is None:
        return None
    sse = best.fun
    aic = n_obs * math.log(sse / n_obs) + 2 * k
    aicc = aic + (2 * k * (k + 1)) / max(n_obs - k - 1, 1)
    return dict(metal=metal, label=label, k=k, sse=sse,
                rmse=math.sqrt(sse / n_obs), aicc=aicc, p=best.x)


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    idx = defaultdict(lambda: defaultdict(list))
    for r in rows:
        c = float(r['ligand_M'])
        near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(c)))
        if abs(math.log10(near) - math.log10(c)) <= 0.12:
            idx[r['metal']][near].append(math.log10(float(r['D_value'])))

    def make_obs(metal):
        lab = {}
        for c in CONC:
            v = sorted(idx[metal].get(c, []), reverse=True)
            if len(v) == 5:
                for i, d in enumerate(EFF):
                    lab[(c, d)] = v[i]
        return [(d, c, lab[(c, d)]) for d in EFF for c in CONC if (c, d) in lab]

    print("=" * 100)
    print("★ 跨金属验证：Nd / Pr / Dy 是否都指向 P2（真实平台）？")
    print("=" * 100)

    allres = {}
    for metal in ('Nd', 'Pr', 'Dy'):
        obs = make_obs(metal)
        print("\n" + "=" * 100)
        print("【%s】%d 点（M_T = %.4f mM）"
              % (metal, len(obs),
                 4000 * MPCT[metal] / 100.0 / AW[metal]))
        print("=" * 100)
        cands = []
        for ns in ([1, 2], [1, 2, 3]):
            r = fit_model(obs, metal, 'p0', ns)
            if r:
                cands.append(r)
        for n in (2, 3):
            r = fit_model(obs, metal, 'p2s', n)
            if r:
                cands.append(r)
        for n in (2, 3):
            r = fit_model(obs, metal, 'p2f', n)
            if r:
                cands.append(r)
        r = fit_model(obs, metal, 'p0f', None)
        if r:
            cands.append(r)
        cands.sort(key=lambda z: z['aicc'])
        b = cands[0]['aicc']
        print("\n  %-24s %3s %8s %10s %9s"
              % ("模型", "k", "RMSE", "AICc", "ΔAICc"))
        for r in cands:
            print("  %-24s %3d %8.4f %10.1f %9.1f %s"
                  % (r['label'], r['k'], r['rmse'], r['aicc'],
                     r['aicc'] - b, "**最优**" if r['aicc'] - b < 2 else ""))
        allres[metal] = cands

    # ---------- 跨金属判决 ----------
    print("\n" + "=" * 100)
    print("★ 跨金属一致性判决")
    print("=" * 100)
    print("\n  %-6s %-22s %10s %14s %s"
          % ("金属", "最优模型", "AICc", "P2-family?", "P2-free vs P0-free Δ"))

    consistent = 0
    for metal in ('Nd', 'Pr', 'Dy'):
        c = allres[metal]
        top = c[0]
        is_p2 = 'P2' in top['label']
        p2f = [r for r in c if 'P2-free' in r['label']]
        p0f = [r for r in c if 'P0-free' in r['label']]
        delta = None
        if p2f and p0f:
            delta = min(p0f, key=lambda z: z['aicc'])['aicc'] - min(
                p2f, key=lambda z: z['aicc'])['aicc']
        consistent += 1 if is_p2 and delta and delta > 10 else 0
        print("  %-6s %-22s %10.1f %14s %s"
              % (metal, top['label'], top['aicc'],
                 "是" if is_p2 else "**否**",
                 "%.1f（正=P2更优）" % delta if delta is not None else "—"))

    print("\n  ⇒ **%d / 3 个金属**的最优模型属于 P2 家族，且放开约束后仍显著优于 P0" % consistent)

    print("""
  **★★★ 判读**

  **★ 若 3/3 一致** ⇒ **「存在真实平台」跨三种金属稳健**，
  **这是 E5 级别的证据**（跨体系统一）：
  **· 三个金属的化学性质不同（离子半径、配位偏好）；**
  **· 但它们都表现出「有平台」优于「无平台」；**
  **· 且各自的参数独立拟合，没有共享。**

  **★ 但必须诚实指出这个「跨金属」的独立性【有限】**：
  **· 这不是三个独立实验体系，而是【同一配体同一批实验】的三个探针；**
  **· 三个金属的浓度序列、稀释剂、温度完全相同 ⇒ 任何系统性因素（如温度、酸度、测量方法）
    都会同时影响三者 ⇒ 三者一致【不能】排除共同的系统误差；**
  **· 真正独立的验证需要【不同配体、不同实验室】的数据。**

  **⇒ 所以正确表述是**：
  **「在 Gergoric 2017 的单一数据集内，三种金属一致支持『存在真实平台』，
  这排除了『单个金属的偶然性』，但不排除『该数据集的共同系统误差』。」**
""")

    # ---------- 输出 ----------
    fp = os.path.join(OUT, 'cross_metal_p0_p3.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('metal,model,k,rmse,aicc,delta_aicc\n')
        for metal in ('Nd', 'Pr', 'Dy'):
            c = allres[metal]
            b = c[0]['aicc']
            for r in c:
                f.write('%s,%s,%d,%.4f,%.2f,%.1f\n'
                        % (metal, r['label'], r['k'], r['rmse'],
                           r['aicc'], r['aicc'] - b))
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())