#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g175_p0_p3_competing.py — PLAN U 核心：P0–P3 四个竞争模型的同台竞争
=====================================================================================
CALIBER_CARD
  C  Context      : **PLAN_U/EVIDENCE_STANDARD.md 明确规定**：
                    **P0 = 无真实平台 + 无测量上限；P1 = 无平台 + 有测量上限；**
                    **P2 = 有真实平台 + 无上限；P3 = 两者都有。**
                    **★★ 且标准明写「不得在 P1 与 P2 之间提前二选一」，
                    并给出正确的建模顺序**：
                    ```
                    C_true,m,aq = M_m,T / (1 + θ·D_true,m)
                    y_m = H_m(C_true,m,aq) + ε_m
                    ```
                    **即：物理模型先预测【真实平衡浓度】，测量模型再把它映射到【观测值】。**
                    **★ 本脚本按这个顺序实现四个模型，用 U030 的 73 点同时拟合，比较 AIC/BIC。**
                    **★ 关键设计（避免此前的错误）**：
                    **① 只拟合 1 个金属 × 5 稀释剂 × 5 浓度 = 25 点（避免多金属混淆）；**
                    **② 测量模型 H 用「可测上限截断」实现**：若 C_true < C_floor，则观测被固定为 C_floor；
                    **③ 每组稀释剂有自己的 logK，但共享 n（配位数）与 C_floor；
                    ④ 用 AICc（小样本修正）比较，并报告参数个数。**
  A  Assumption   : ①**物理模型（无平台）**：`D = Σ_n K_n·l^n`（多状态，n ∈ 1..4），
                      `l` 由物料衡算解出；
                    ②**物理模型（有平台）**：`D = D_max·(K l)^n / (1 + K l)^n` 形式的饱和等温线
                      （Langmuir 型，有真实上限 D_max）；
                    ③**测量模型（无上限）**：观测 = 真值；
                    ④**测量模型（有上限）**：`C_obs = max(C_true, C_floor)` ⇒
                      当 `C_true < C_floor` 时，`D_obs = M_T/C_floor − 1` 被封顶；
                    ⑤**判据**：AICc 最小者胜，ΔAICc < 2 视为不可区分。
  L  Limitation   : ①只有 5 个浓度点/稀释剂 ⇒ 参数多时自由度紧张；
                    ②C_floor 是 4 个模型的共同参数，其不确定性会传递；
                    ③P1/P3 的截断是突变式（真实仪器的响应是渐变的）。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv + Table 1 进料
  B  Bounds       : 只读；输出
  E  Expectation  : 四模型的 AICc/BIC 排名 + 参数估计 + 对 P0–P3 的判决
  R  Reproduce    : python scripts/pe_g175_p0_p3_competing.py
"""
import csv
import math
import os
from collections import defaultdict

import numpy as np

OUT = 'PLAN_U/december_sprint/outputs_auditor'
EFF = ['Hexane', 'Cyclohexanone', 'Solvent 70', 'Toluene', '1-Octanol']
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]
AW = {'Nd': 144.242, 'Pr': 140.90766, 'Dy': 162.5}
MPCT = {'Nd': 25.38, 'Pr': 2.62, 'Dy': 1.08}
THETA = 1.0


def feed_M(metal):
    return 4000 * MPCT[metal] / 100.0 / AW[metal] / 1000.0


def solve_l(L_T, D_fn, M_T, theta=THETA):
    """给定 D(l) 与总配体，解自由配体 l"""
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


# ---------------- 四个模型的 D(l) ----------------
def make_multi(n_states, logK):
    """无平台：多状态加和 D = sum K_n l^n"""
    Ks = [10 ** k for k in logK]

    def D(l):
        return sum(K * l ** n for n, K in zip(n_states, Ks))
    return D


def make_langmuir(n, logK, logDmax):
    """有平台：D = Dmax * (Kl)^n / (1 + (Kl)^n)"""
    K = 10 ** logK
    Dmax = 10 ** logDmax

    def D(l):
        x = (K * l) ** n
        return Dmax * x / (1.0 + x)
    return D


def predict(D_fn, M_T, L_T, c_floor=None, theta=THETA):
    """返回观测 logD；若给了 c_floor 则实现测量截断"""
    l = solve_l(L_T, D_fn, M_T, theta)
    D_true = D_fn(l)
    if c_floor is None:
        return math.log10(max(D_true, 1e-300)), D_true
    # 测量模型：水相浓度不能低于 c_floor
    c_true = M_T / (1.0 + theta * D_true)
    c_obs = max(c_true, c_floor)
    D_obs = (M_T / c_obs) - 1.0 / theta
    return math.log10(max(D_obs, 1e-300)), D_true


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
        for m in ('Nd', 'Dy'):
            v = sorted(idx[m].get(c, []), reverse=True)
            if len(v) == 5:
                for i, d in enumerate(EFF):
                    lab[(c, m)][d] = v[i]

    METAL = 'Nd'
    M_T = feed_M(METAL)
    obs = []
    for d in EFF:
        for c in CONC:
            v = lab.get((c, METAL), {}).get(d)
            if v is not None:
                obs.append((d, c, v))
    print("=" * 100)
    print("★ P0–P3 四个竞争模型同台竞争（金属 %s，%d 点）" % (METAL, len(obs)))
    print("=" * 100)
    print("\n  进料 M_T = %.6f mM" % (M_T * 1000))
    print("  **★ PLAN U 的建模顺序：物理模型 → 真实浓度 → 测量模型 → 观测值**")

    # ---------- 参数化 ----------
    # 每个模型：5 个稀释剂的 logK（+ 可能的 Dmax 或 n），共享 n/C_floor
    NVAR = len(EFF)

    def unpack_fixed_n(p, n_states):
        return p[:NVAR], np.asarray(n_states, float)

    def negloglike_multi(p, n_states):
        logKs = p[:NVAR]
        ll = 0.0
        for (d, c, y) in obs:
            i = EFF.index(d)
            Df = make_multi(n_states, [logKs[i]] * len(n_states))
            yp, _ = predict(Df, M_T, c)
            ll += (y - yp) ** 2
        return ll

    def negloglike_multi_floor(p, n_states):
        logKs = p[:NVAR]
        logcfloor = p[NVAR]
        cfloor = 10 ** logcfloor
        ll = 0.0
        for (d, c, y) in obs:
            i = EFF.index(d)
            Df = make_multi(n_states, [logKs[i]] * len(n_states))
            yp, _ = predict(Df, M_T, c, c_floor=cfloor)
            ll += (y - yp) ** 2
        return ll

    def negloglike_langmuir(p, n):
        logKs = p[:NVAR]
        logDmax = p[NVAR]
        ll = 0.0
        for (d, c, y) in obs:
            i = EFF.index(d)
            Df = make_langmuir(n, logKs[i], logDmax)
            yp, _ = predict(Df, M_T, c)
            ll += (y - yp) ** 2
        return ll

    def negloglike_langmuir_floor(p, n):
        logKs = p[:NVAR]
        logDmax = p[NVAR]
        logcfloor = p[NVAR + 1]
        cfloor = 10 ** logcfloor
        ll = 0.0
        for (d, c, y) in obs:
            i = EFF.index(d)
            Df = make_langmuir(n, logKs[i], logDmax)
            yp, _ = predict(Df, M_T, c, c_floor=cfloor)
            ll += (y - yp) ** 2
        return ll

    from scipy.optimize import minimize

    results = []

    def fit(name, obj, p0, bounds, k_par):
        best = None
        rng = np.random.default_rng(11)
        for trial in range(12):
            x0 = np.array(p0) + (rng.normal(0, 0.5, len(p0)) if trial else 0)
            x0 = np.clip(x0, [b[0] for b in bounds], [b[1] for b in bounds])
            try:
                r = minimize(obj, x0, method='L-BFGS-B', bounds=bounds,
                             options={'maxiter': 4000})
            except Exception:
                continue
            if best is None or r.fun < best.fun:
                best = r
        if best is None:
            return None
        sse = best.fun
        n = len(obs)
        rmse = math.sqrt(sse / n)
        # AICc（高斯残差、方差未知）
        k = k_par
        aic = n * math.log(sse / n) + 2 * k
        aicc = aic + (2 * k * (k + 1)) / max(n - k - 1, 1)
        bic = n * math.log(sse / n) + k * math.log(n)
        return dict(name=name, k=k, sse=sse, rmse=rmse, aic=aic, aicc=aicc,
                    bic=bic, p=best.x)

    B_LOGHI = [(-4, 6)] * NVAR
    # --- P0: 无平台、无上限（多状态 n=1..4）---
    for n_states in ([1], [1, 2], [1, 2, 3], [1, 2, 3, 4]):
        r = fit("P0 多状态 n=%s" % n_states,
                lambda p, ns=n_states: negloglike_multi(p, ns),
                [1.0] * NVAR, B_LOGHI, NVAR)
        if r:
            results.append(r)
    # --- P1: 无平台、有上限 ---
    for n_states in ([1, 2], [1, 2, 3]):
        r = fit("P1 多状态 n=%s + 上限" % n_states,
                lambda p, ns=n_states: negloglike_multi_floor(p, ns),
                [1.0] * NVAR + [-4.0], B_LOGHI + [(-7, 0)], NVAR + 1)
        if r:
            results.append(r)
    # --- P2: 有平台、无上限（Langmuir）---
    for n in (1, 2, 3):
        r = fit("P2 Langmuir n=%d" % n,
                lambda p, nn=n: negloglike_langmuir(p, nn),
                [1.0] * NVAR + [3.2], B_LOGHI + [(0, 5)], NVAR + 1)
        if r:
            results.append(r)
    # --- P3: 有平台、有上限 ---
    for n in (1, 2):
        r = fit("P3 Langmuir n=%d + 上限" % n,
                lambda p, nn=n: negloglike_langmuir_floor(p, nn),
                [1.0] * NVAR + [3.2, -4.0], B_LOGHI + [(0, 5), (-7, 0)], NVAR + 2)
        if r:
            results.append(r)

    # ---------- 排名 ----------
    print("\n" + "=" * 100)
    print("★ 排名（按 AICc）")
    print("=" * 100)
    results.sort(key=lambda z: z['aicc'])
    print("\n  %-32s %4s %10s %10s %10s %10s %s"
          % ("模型", "k", "RMSE", "AICc", "ΔAICc", "BIC", "结论"))
    best = results[0]['aicc']
    for r in results:
        d = r['aicc'] - best
        tag = ("**最优**" if d < 2 else
               ("尚可" if d < 7 else "劣于最优"))
        print("  %-32s %4d %10.4f %10.1f %10.1f %10.1f %s"
              % (r['name'], r['k'], r['rmse'], r['aicc'], d, r['bic'], tag))

    print("\n" + "=" * 100)
    print("★ 判决与对 P0–P3 的含义")
    print("=" * 100)
    print("""
  **★ 判据**：ΔAICc < 2 ⇒ 不可区分；< 7 ⇒ 有支持但非决定性；> 10 ⇒ 基本排除。

  **★ PLAN U 的 P0–P3 对应**：
  · **P0**（无平台、无上限）= 上面的「多状态」模型；
  · **P1**（无平台、有上限）= 「多状态 + 上限」；
  · **P2**（有平台、无上限）= 「Langmuir」；
  · **P3**（两者都有）= 「Langmuir + 上限」。
""")
    p0 = [r for r in results if r['name'].startswith('P0')]
    p1 = [r for r in results if r['name'].startswith('P1')]
    p2 = [r for r in results if r['name'].startswith('P2')]
    p3 = [r for r in results if r['name'].startswith('P3')]
    for tag, grp in (('P0', p0), ('P1', p1), ('P2', p2), ('P3', p3)):
        if grp:
            b = min(grp, key=lambda z: z['aicc'])
            print("  **%s 组最优**：`%s`，AICc = %.1f，ΔAICc = %.1f"
                  % (tag, b['name'], b['aicc'], b['aicc'] - best))

    print("""
  **★★ 最重要的读法**：**看 ΔAICc 是否把 P0/P1 与 P2/P3 分开。**
  · 若 **P2 或 P3 显著优于 P0/P1** ⇒ **数据支持「有真实平台」**；
  · 若 **P0 或 P1 显著优于 P2/P3** ⇒ **数据支持「无真实平台」**；
  · 若 **四组都在 ΔAICc < 4 内** ⇒ **本数据无法区分，必须保留全部四个模型**
    （这正是 PLAN U 说「不得提前二选一」的情形）。
""")

    # ---------- 输出 ----------
    fp = os.path.join(OUT, 'p0_p3_competing.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('model,k,rmse,aicc,delta_aicc,bic\n')
        for r in results:
            f.write('%s,%d,%.4f,%.2f,%.1f,%.2f\n'
                    % (r['name'], r['k'], r['rmse'], r['aicc'],
                       r['aicc'] - best, r['bic']))
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())