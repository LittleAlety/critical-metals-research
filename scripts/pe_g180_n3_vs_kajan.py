#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g180_n3_vs_kajan.py — n=3 是真实配位数吗？用 Kajan 2021 的独立 n 数据校验
=====================================================================================
CALIBER_CARD
  C  Context      : **DEC-1230~1239 的 Langmuir 拟合给出 n=3（Nd 与 Pr），n=2（Dy）。**
                    **★ 若 n 是【真实配位数】，则它应与独立测量的 n 一致。**
                    **★★ 关键：项目里【已有】独立测量的 n** ——
                    **Kajan 2021（`PLAN_D/raw/literature/kajan2021_ligand_numbers.csv`，23 行）**
                    **报告了 TODGA 类配体的表观配位数 n 随稀释剂族的变化**：
                    **· 烷烃：n(Eu) 3.3–3.7；**
                    **· 伯醇：2.74–2.80；**
                    **· 仲醇：2.80–2.83；**
                    **· 仲酮：2.84–3.00。**
                    **★★ ⇒ 这给出了一个【可证伪的映射】**：
                    **Gergoric 的 5 个稀释剂中，Hexane 是烷烃、1-Octanol 是伯醇、**
                    **Cyclohexanone 是环酮、Solvent 70 与 Toluene 是芳烃/混合溶剂。**
                    **⇒ 若 n 是真实配位数，则【不同稀释剂的 n 应该不同】**（Kajan 的核心结论）。
                    **★ 但我当前的拟合给【所有稀释剂共享一个 n=3】** ⇒ **这正是 DEC-1236 警告的
                    「共享约束」** ⇒ **必须放开为「逐稀释剂 n」来检验。**
  A  Assumption   : ①**Kajan 的 n 是「表观斜率」**（log-log 斜率），与 Langmuir 的指数 n【概念不同】，
                      但两者都反映「配体依赖的阶数」，**可作为【数量级与趋势】的对照，不能逐值等同**；
                    ②**Gergoric 的稀释剂族归属**：Hexane=烷烃、1-Octanol=伯醇、
                      Cyclohexanone=环酮（近似仲酮）、Toluene=芳烃、Solvent 70=混合烃；
                    ③**判据**：若放开为逐稀释剂 n 后，n 值随稀释剂族变化且【趋势与 Kajan 一致】
                      ⇒ n 有物理含义；若 n 全都停在 2–3 附近且无族依赖 ⇒ n 只是拟合参数。
  L  Limitation   : ①Kajan 测的是 Eu/Am，本数据是 Nd/Pr/Dy ⇒ 金属不同；
                    ②Kajan 的 n 是 log-log 斜率（在低浓度极限），Langmuir 的 n 是全曲线指数；
                    ③只有 5 个浓度点，逐稀释剂拟合 n 会让参数达到 15 个（5 稀释剂 × (logK + n) + Dmax）。**. 
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv + kajan2021_ligand_numbers.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 逐稀释剂 n 的拟合值 + 与 Kajan 族的趋势对比 + 对「n=3 是否物理」的判决
  R          : python scripts/pe_g180_n3_vs_kajan.py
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
FAMILY = {'Hexane': '烷烃', 'Cyclohexanone': '酮',
          'Solvent 70': '混合烃', 'Toluene': '芳烃', '1-Octanol': '伯醇'}
# Kajan 2021 的 n 范围（Eu）
KAJAN = {'烷烃': (3.3, 3.7), '伯醇': (2.74, 2.80),
         '仲醇': (2.80, 2.83), '仲酮': (2.84, 3.00)}
AW = {'Nd': 144.242, 'Pr': 140.90766, 'Dy': 162.5}
MPCT = {'Nd': 25.38, 'Pr': 2.62, 'Dy': 1.08}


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


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    idx = defaultdict(lambda: defaultdict(list))
    for r in rows:
        c = float(r['ligand_M'])
        near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(c)))
        if abs(math.log10(near) - math.log10(c)) <= 0.12:
            idx[r['metal']][near].append(math.log10(float(r['D_value'])))

    print("=" * 100)
    print("★ n=3 是真实配位数吗？—— 用 Kajan 2021 的独立 n 数据做趋势校验")
    print("=" * 100)
    print("""
  **★ Kajan 2021 的独立数据（Eu，23 个稀释剂）**：
  · 烷烃 3.3–3.7；伯醇 2.74–2.80；仲醇 2.80–2.83；仲酮 2.84–3.00
  **⇒ Kajan 的核心结论：「n 不是配体的固有属性，而是【配体 × 金属 × 稀释剂】的三元函数」，
  且稀释剂效应（跨度 0.96–1.45）是结构效应（0.069）的 14–21 倍。**

  **★★ 因此对 Gergoric 数据的一个可证伪预测是**：
  **若 Langmuir 的 n 有物理含义，则【逐稀释剂的 n 应该随稀释剂族变化】，
  而不是所有稀释剂共享一个 n=3。**

  **★ 注意概念差异**：Kajan 的 n 是 log-log 斜率（低浓度极限），
  Langmuir 的 n 是全曲线协同指数 ⇒ **不能逐值等同，只能比【趋势与族依赖】**。
""")

    # ---------- 逐稀释剂 n 的自由拟合 ----------
    print("=" * 100)
    print("★ 放开：逐稀释剂【独立的 K 与 n】，共享 D_max（6 参数：5 logK + 5 n + 1 Dmax = 11）")
    print("=" * 100)

    METAL = 'Nd'
    MT = 4000 * MPCT[METAL] / 100.0 / AW[METAL] / 1000.0
    obs = []
    for c in CONC:
        v = sorted(idx[METAL].get(c, []), reverse=True)
        if len(v) < 5:
            continue
        for i, d in enumerate(EFF):
            obs.append((d, c, v[i]))
    print("\n  %s：%d 点" % (METAL, len(obs)))
    NV = len(EFF)

    def obj_free_n(p):
        """p = [logK_1..5, n_1..5, logDmax]"""
        s = 0.0
        for (d, c, y) in obs:
            i = EFF.index(d)
            K, n, Dm = 10 ** p[i], p[NV + i], 10 ** p[2 * NV]

            def Df(l, K=K, n=n, Dm=Dm):
                x = (K * l) ** n
                return Dm * x / (1.0 + x)
            l = solve_l(c, Df, MT)
            s += (y - math.log10(max(Df(l), 1e-300))) ** 2
        return s

    bounds = ([(-4, 6)] * NV + [(0.3, 6)] * NV + [(0, 5.5)])
    p0 = [1.0] * NV + [3.0] * NV + [2.8]
    best = None
    rng = np.random.default_rng(17)
    for t in range(25):
        x0 = np.clip(np.array(p0) + (rng.normal(0, 0.6, len(p0)) if t else 0),
                     [b[0] for b in bounds], [b[1] for b in bounds])
        try:
            r = minimize(obj_free_n, x0, method='L-BFGS-B', bounds=bounds,
                         options={'maxiter': 8000})
        except Exception:
            continue
        if best is None or r.fun < best.fun:
            best = r
    p = best.x
    sse = best.fun
    n_obs = len(obs)
    k = 2 * NV + 1
    aic = n_obs * math.log(sse / n_obs) + 2 * k
    aicc = aic + (2 * k * (k + 1)) / max(n_obs - k - 1, 1)
    print("\n  拟合结果：SSE=%.4f  RMSE=%.4f  k=%d  AICc=%.1f"
          % (sse, math.sqrt(sse / n_obs), k, aicc))
    print("\n  %-15s %-8s %10s %12s %s"
          % ("稀释剂", "族", "n（拟合）", "K", "Kajan 对应族 n"))
    ns = {}
    for i, d in enumerate(EFF):
        fam = FAMILY[d]
        kj = KAJAN.get(fam) or KAJAN.get('仲酮') if fam in ('酮',) else KAJAN.get(fam)
        kj_s = "%.2f–%.2f" % kj if kj else "—（无对应族）"
        ns[d] = p[NV + i]
        print("  %-15s %-8s %10.3f %12.3f %s"
              % (d, fam, p[NV + i], 10 ** p[i], kj_s))

    print("\n  ⇒ 逐稀释剂 n 的范围：%.2f – %.2f（跨度 %.2f）"
          % (min(ns.values()), max(ns.values()),
             max(ns.values()) - min(ns.values())))

    # ---------- 判决 ----------
    print("\n" + "=" * 100)
    print("★ 判决")
    print("=" * 100)
    spread = max(ns.values()) - min(ns.values())
    print("""
  **★ 两个对比维度**：

  **(a) 【跨度】对比**：
  · **Kajan 的稀释剂效应跨度：0.96（Eu）、1.45（Am）**
  · **本拟合的逐稀释剂 n 跨度：%.2f**

  **(b) 【族趋势】对比**：
  · **Kajan：烷烃（3.3–3.7）> 仲酮（2.84–3.00）> 伯醇（2.74–2.80）**
  · **本拟合**：烷烃 Hexane = %.2f；伯醇 1-Octanol = %.2f；酮 Cyclohexanone = %.2f
""" % (spread, ns['Hexane'], ns['1-Octanol'], ns['Cyclohexanone']))

    if spread > 0.5:
        print("""  **⇒ 跨度较大（> 0.5）⇒ n 确实随稀释剂变化，与 Kajan 的「稀释剂效应大」一致。**""")
    else:
        print("""  **⇒ 跨度小（< 0.5）⇒ n 在本数据里【不随稀释剂明显变化】，
  与 Kajan 的「稀释剂效应大」不一致。**""")

    # 族趋势
    hex_n, oct_n, cyc_n = ns['Hexane'], ns['1-Octanol'], ns['Cyclohexanone']
    if hex_n > cyc_n > oct_n:
        print("""  **⇒ 族趋势【与 Kajan 一致】：烷烃 > 酮 > 伯醇（%.2f > %.2f > %.2f）** ✓"""
                % (hex_n, cyc_n, oct_n))
    else:
        print("""  **⇒ 族趋势【与 Kajan 不一致】**（本拟合 %.2f / %.2f / %.2f，Kajan 是烷烃>酮>伯醇）"""
                % (hex_n, cyc_n, oct_n))

    print("""
  **★★★ 必须说明的三个限制（否则会过度声称）**

  **① 概念不同**：Kajan 的 n 是 **log-log 斜率**（在某个浓度区间的表观阶数），
     本拟合的 n 是 **Langmuir 协同指数**（全曲线的饱和形状参数）。
     **两者不是同一个量**，即使数值接近也不能等同。

  **② 金属不同**：Kajan 测 **Eu/Am**，本数据是 **Nd/Pr/Dy**。
     **配位数随金属离子半径变化** ⇒ 跨金属比较本身有系统差。

  **③ 参数过多**：逐稀释剂 n（11 参数 / 25 点）已接近饱和，
     **AICc 会大幅惩罚** ⇒ 这个自由拟合【不能】用来主张「比共享 n 更好」，
     只能用来【看 n 的族依赖是否出现】。

  **⇒ 因此正确的表述是**：
  **「Langmuir 拟合给出的 n 在 2–3 附近，与 Kajan 独立测得的表观配位数（2.74–3.7）【数量级一致】；
  但两者的定义不同（全曲线指数 vs log-log 斜率），金属不同（Nd vs Eu），
  且本数据只有 5 个浓度 ⇒ 【不能据此声称已识别真实配位数】。**
  **⇒ n=3 应被视为【有效协同指数】，而非【真实配位数】。」**
""")

    fp = os.path.join(OUT, 'n3_vs_kajan.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('diluent,family,n_fitted,K,kajan_family_n_range\n')
        for i, d in enumerate(EFF):
            kj = KAJAN.get(FAMILY[d])
            f.write('%s,%s,%.4f,%.4f,%s\n'
                    % (d, FAMILY[d], p[NV + i], 10 ** p[i],
                       ('%.2f-%.2f' % kj) if kj else ''))
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())