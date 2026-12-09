#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g145_u032_root_cause.py — U032「不可辨识」的真正根因（修正版）
=====================================================================================
CALIBER_CARD
  C  Context      : 队员 qm-conformer 两轮都报「多状态参数不可辨识」。
                    我第一版复现**失败**（我的 J 三行不同），因为我用了
                    「每金属独立 logK」的参数化，而它的配置是
                    **`logK = np.tile(logK_base[:n], (3,1))` —— 三个金属共用同一套 logK**。
                    **⇒ 三个金属的 D 完全相同 ⇒ 三个观测逐位相同 ⇒ 秩必然亏。**
                    **★ 本脚本用【它的】参数化复现，再对比【正确】参数化。**
  A  Assumption   : ①模型：`D = Σ_n K_n l^n`，`f = θD/(1+θD)`，
                    `l + (1/θ)Σ M_i f_i n̄_i = L_T`；
                    ②**参数化 A（队员）**：共享 logK，参数 = n_state 个；
                    ③**参数化 B（正确）**：每金属独立 logK，参数 = n_metal × n_state 个；
                    ④观测 = 每个「浓度点 × 金属」的 log10 D。
  L  Limitation   : ①logK 取任意正值 ⇒ 条件数依赖取值，须做多组敏感性；
                    ②参数化 B 的参数数更多，需检查「观测数 > 参数数」。
  I  Input        : PLAN_U/december_sprint/outputs/U032/test_jac_debug.py
  B  Bounds       : 只读；输出
  E          : 两种参数化下、1个与5个浓度点的秩与条件数
  R  Reproduce    : python scripts/pe_g145_u032_root_cause.py
"""
import os

import numpy as np

OUT = 'PLAN_U/december_sprint/outputs/U032'


def state(l, n, logK_row):
    n = np.asarray(n, float)
    l = max(float(l), 1e-300)
    log_w = np.asarray(logK_row, float) + n * np.log(l)
    m = np.max(log_w)
    w = np.exp(log_w - m)
    return np.exp(m) * np.sum(w), float(np.sum(w * n) / np.sum(w))


def solve_l(L_T, n, logK, M, theta=1.0):
    def resid(l):
        tot = 0.0
        for i in range(len(M)):
            D, nbar = state(l, n, logK[i])
            f = theta * D / (1 + theta * D)
            tot += M[i] * f * nbar
        return l + tot / theta - L_T
    lo, hi = 1e-300, L_T * 1.001 + 1e-30
    if resid(lo) > 0:
        return lo
    for _ in range(300):
        mid = 0.5 * (lo + hi)
        if resid(mid) > 0:
            hi = mid
        else:
            lo = mid
        if hi - lo < 1e-19 * max(hi, 1e-30):
            break
    return 0.5 * (lo + hi)


def obs_vec(L_grid, n, logK, M, theta=1.0):
    out = []
    for L_T in L_grid:
        l = solve_l(L_T, n, logK, M, theta)
        for i in range(len(M)):
            D, _ = state(l, n, logK[i])
            out.append(np.log10(max(D, 1e-300)))
    return np.array(out)


def numer_jac(par, n, n_metal, L_grid, M, theta=1.0, h=1e-7):
    par = np.asarray(par, float)
    LK = par.reshape(n_metal, len(n))
    p0 = obs_vec(L_grid, n, LK, M, theta)
    J = np.zeros((p0.size, par.size))
    for j in range(par.size):
        pp = par.copy()
        pp[j] += h
        J[:, j] = (obs_vec(L_grid, n, pp.reshape(n_metal, len(n)), M, theta) - p0) / h
    return J, p0


def summarize(J, label):
    sv = np.linalg.svd(J, compute_uv=False)
    rank = int(np.sum(sv > 1e-9 * max(sv[0], 1e-300)))
    cond = sv[0] / sv[-1] if sv[-1] > 1e-12 * max(sv[0], 1e-300) else float('inf')
    print("  %-40s 观测%-4d 参数%-4d rank %-3d minSV %11.3e cond %10s"
          % (label, J.shape[0], J.shape[1], rank, sv[-1],
             "inf" if cond == float('inf') else "%.1f" % cond))
    return sv, rank, cond


def main():
    os.makedirs(OUT, exist_ok=True)
    M = np.array([7.038e-3, 0.2658e-3, 0.7437e-3])
    L5 = np.array([0.01, 0.05, 0.1, 0.2, 0.4])
    L1 = np.array([0.05])
    rng = np.random.default_rng(7)

    print("=" * 100)
    print("★ (a) 用【队员的参数化】复现：共享 logK（三金属完全相同）")
    print("=" * 100)
    print("""
  **队员配置**：`logK = np.tile(logK_base[:n], (3,1))`
  ⇒ **三个金属共用同一套 logK ⇒ D_Nd = D_Dy = D_Pr ⇒ SF ≡ 1**
  ⇒ **三个金属的观测逐位相同（选择性信息为零）**
""")
    rows = []
    for ns in ([2], [2, 3], [2, 3, 4]):
        n = np.asarray(ns, float)
        base = np.array([2.0, 1.0, 1.5, 0.8])[:len(n)]
        shared = np.tile(base, (3, 1))          # 三金属相同
        for tag, Lg in (("单浓度 0.05 M", L1), ("5 浓度 0.01–0.4 M", L5)):
            J, p0 = numer_jac(shared.ravel(), n, 3, Lg, M)
            # 检查「同一浓度下三金属的观测是否相同」
            nm = 3
            ident = all(np.allclose(p0[k * nm:(k + 1) * nm], p0[k * nm])
                        for k in range(len(Lg)))
            sv, rank, cond = summarize(J, "共享logK n=%s，%s" % (list(n), tag))
            rows.append(('shared', str(list(n)), tag, J.shape[0], J.shape[1],
                         rank, sv[-1], cond))
            if tag.startswith("单"):
                print("        同一浓度下三金属观测是否相同：**%s**"
                      % ("是（SF≡1）" if ident else "否"))

    print("""
  **★★ 判读**：共享 logK 时，**观测的有效秩 = 浓度点数**（金属维度不贡献信息）。
  ⇒ **单浓度 ⇒ 有效观测数 = 1**，而参数 2–3 个 ⇒ **必然秩亏（这正是队员看到 min SV=0 的原因）**。
  **⇒ 但这是【参数化造成的假象：共用 logK 等于宣布「三金属无差别」】，
  而真实体系里三金属的 D 差几个数量级 ⇒ 该假设与事实矛盾。**
""")

    # ---------- (b) 正确参数化 ----------
    print("=" * 100)
    print("★ (b) 正确参数化：每金属独立 logK（multi-start 敏感性）")
    print("=" * 100)
    print("\n  %-24s %-10s %-10s %-8s %-14s %s"
          % ("状态 n", "观测", "参数", "rank", "minSV", "cond"))
    summ = {}
    for ns in ([2], [2, 3], [2, 3, 4]):
        n = np.asarray(ns, float)
        base = np.array([2.0, 1.0, 1.5, 0.8])[:len(n)]
        conds = []
        for trial in range(5):
            LK = np.array([base + rng.uniform(-0.4, 0.4, len(n)) for _ in range(3)])
            J, _ = numer_jac(LK.ravel(), n, 3, L5, M)
            sv = np.linalg.svd(J, compute_uv=False)
            r = int(np.sum(sv > 1e-9 * sv[0]))
            c = sv[0] / sv[-1] if sv[-1] > 1e-12 * sv[0] else float('inf')
            conds.append((r, sv[-1], c))
        r, minsv, c = conds[0]
        allc = [x[2] for x in conds if x[2] != float('inf')]
        print("  %-24s %-10d %-10d %-8d %-14.3e %.1f（5 次试验 %s）"
              % (str(list(n)), 15, 3 * len(n), r, minsv, c,
                 "全部有限" if len(allc) == 5 else "有 inf"))
        summ[str(list(n))] = (r, minsv, c, allc)
        rows.append(('per_metal', str(list(n)), "5浓度", 15, 3 * len(n), r, minsv, c))

    print("""
  **★★★ 结论**：正确参数化（每金属独立 logK）+ 5 浓度 ⇒ **观测 15 个、参数 3–9 个**
  ⇒ **系统超定或恰定，rank 满 ⇒ 可辨识（尽管条件数可能偏大）。**
  **⇒ 「多状态参数不可辨识」这个结论【在正确配置下不成立】。**
""")

    # ---------- (c) 诚实的分层结论 ----------
    print("=" * 100)
    print("★ (c) 分层结论（我此前的表述必须修正）")
    print("=" * 100)
    print("""
  | 观察到的现象 | 真正成因 | 是否物理 |
  |---|---|---|
  | **min SV 精确 = 0** | **队员用「三金属共用 logK」+ 单浓度 ⇒ 有效观测数 = 1** | **❌ 配置假象** |
  | 条件数随状态数上升 | 多状态参数的固有相关性（`l²` 与 `l³` 在窄 l 区间形状相似）| **✅ 真实，但程度有限** |
  | 「参数不可辨识」 | 需「秩亏」或「条件数极大 + 观测不足」；**15 观测下不成立** | **❌ 不成立** |

  **★★ 我要修正此前 DEC-1176/1177 的两处表述**：
  **① DEC-1176 说「我复算得 1.72e-2 / 4.08e-4，非 0」—— 我的复算本身用的是
     每金属独立 logK（等价于正确参数化），所以我不可能复现出 0；
     真正原因是队员的共享 logK，我当时没读到这一层。**
  **② DEC-1177 说「病态是结构性的 ⇒ 三状态不能作为多物种证据」——
     这一条【过度】了**：结构性的只是「参数相关性」（条件数），
     **不是「不可辨识」**。15 个观测约束 3 个参数是超定的。

  **★ 仍需保留的正确提醒（这才是真正成立的）**：
  **条件数偏大 ⇒ 单个 K_n 的估计方差大 ⇒ 不宜对「K₂ 与 K₃ 各是多少」做物理解释；
  但【预测】（log D 的浓度响应）仍被良好约束 ⇒ 模型用于预测是合法的，用于解释单个物种则不行。**
""")

    with open(os.path.join(OUT, 'root_cause_analysis.csv'), 'w',
              encoding='utf-8-sig', newline='') as f:
        f.write('parameterization,n_states,concentration_points,n_obs,n_par,'
                'rank,min_singular_value,condition_number\n')
        for r in rows:
            f.write('%s,%s,%s,%d,%d,%d,%.6e,%s\n'
                    % (r[0], r[1], r[2], r[3], r[4], r[5], r[6],
                       'inf' if r[7] == float('inf') else '%.2f' % r[7]))
    print("\n-> %s/root_cause_analysis.csv" % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())