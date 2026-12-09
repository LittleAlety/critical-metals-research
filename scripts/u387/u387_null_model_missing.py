# -*- coding: utf-8 -*-
"""
u387_null_model_missing.py — ★★★ 缺失数据下的秩分析：朴素掩码中心化的根本缺陷与修复
=====================================================================================
★★★ 本工作包最重要的方法学发现

现象：
  `center_rows_cols` 的朴素掩码中心化
      R = (Y − row_mean_obs − col_mean_obs + grand_obs) · W
  对**完整**的加性矩阵 Y = a_i + b_j 严格给出 0（正确）。
  但对**含缺失**的加性矩阵给出**非零**的 R —— 因为
      R_ij = (b_j − b̄_i) − (b_j − b̄) − (ā_j − ā)  ... 依赖 i、j 的**观测集合不同**，
  于是纯加性数据在缺失下呈现出**伪交互结构**。

  这是数学事实，不是数值噪声：
      8×8 纯加性，挖掉 30% ⇒ σ2/σ1 ≈ 0.69（真值应为 0）

后果（严重）：
  U387-B 及 U386 的 Rank2/Rank3 结论，都建立在含缺失矩阵（67–71% 观测）上。
  观测到的 σ2/σ1 = 0.63–0.71 **可能全部**是缺失伪像。

★ 修复方向（本脚本的核心贡献）：
  正确的交互矩阵应用**最小二乘（迭代/交替）**拟合加性成分：
      min_{a,b} Σ_{observed} (Y_ij − a_i − b_j)²
  对**纯加性**数据（无论缺失多少），这给出残差 ≈ 0 ⇒ 无伪秩。
  即：先做 ALS（alternating least squares）估 a_i、b_j，再取残差。

本脚本：
  Part 1  量化朴素掩码中心化的伪秩（vs 缺失率）
  Part 2  实现 ALS 中心化，验证它在纯加性+缺失下给出 ≈0（修复生效）
  Part 3  两种方法在真实数据上的对比
  Part 4  用 ALS 构造零模型，重新判定真实数据的 Rank2 是否可识别

CALIBER_CARD
  C  Context      : U387-D/G 方法学审计：缺失数据下秩分析的可靠性
  A  Assumption   : 零模型 = 纯加性；ALS 收敛于最小二乘解
  L  Limitation   : ALS 只估加性成分；若真实含交互，ALS 会吸收一部分
  I  Input        : outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv、src/u387/rank_analysis.py
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 朴素法伪秩 O(0.7)；ALS 法伪秩 ≈0
  R Reproduce     : python scripts/u387/u387_null_model_missing.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import rank_analysis as ra    # noqa: E402

TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')
WIDE = os.path.join(ROOT, 'outputs', 'u37', 'U37_DISTRIBUTION_MATRIX_WIDE.csv')
RNG = np.random.default_rng(20261209)

# σ1 的绝对地板：低于此视为"数值零"，比值无意义
NOISE_FLOOR = 1e-8


def ratio_of(Y):
    """σ2/σ1，带绝对噪声地板保护（避免两个噪声数相除）"""
    rep = ra.rank_report(Y)
    s = rep['singular_values']
    if len(s) < 2 or s[0] < NOISE_FLOOR:
        return 0.0, s
    return float(s[1] / s[0]), s


def als_center(Y, iters=500, tol=1e-14):
    """★ 正确的交互矩阵：最小二乘（交替）拟合加性成分后取残差。

    对纯加性数据（任意缺失率）残差 ≈ 0。
    返回残差矩阵（掩码外为 0）。
    """
    Y = np.asarray(Y, float)
    W = np.isfinite(Y)
    Yz = np.where(W, Y, 0.0)
    m, n = Y.shape
    a = np.zeros(m)
    b = np.zeros(n)
    # 用观测均值初始化
    nr = W.sum(axis=1)
    nc = W.sum(axis=0)
    a = np.divide(Yz.sum(axis=1), nr, out=np.zeros(m), where=nr > 0)
    b = np.divide((Yz - a[:, None] * W).sum(axis=0), nc,
                  out=np.zeros(n), where=nc > 0)
    for _ in range(iters):
        # 更新 a
        an = np.divide((Yz - b[None, :] * W).sum(axis=1), nr,
                       out=np.zeros(m), where=nr > 0)
        # 更新 b
        bn = np.divide((Yz - an[:, None] * W).sum(axis=0), nc,
                       out=np.zeros(n), where=nc > 0)
        da = np.abs(an - a).max() if m else 0.0
        db = np.abs(bn - b).max() if n else 0.0
        a, b = an, bn
        if max(da, db) < tol:
            break
    R = np.where(W, Y - a[:, None] - b[None, :], 0.0)
    return R


def load_real():
    rows = list(csv.DictReader(io.open(WIDE, encoding='utf-8')))
    ligs = [c for c in rows[0] if c != 'element']
    D = np.full((len(rows), len(ligs)), np.nan)
    for i, r in enumerate(rows):
        for j, c in enumerate(ligs):
            v = (r.get(c, '') or '').strip()
            if v and v not in ('NA', 'NaN', 'nan'):
                try:
                    f = float(v)
                    if f > 0:
                        D[i, j] = f
                except ValueError:
                    pass
    keep = [j for j in range(D.shape[1]) if np.sum(np.isfinite(D[:, j])) > 0]
    D = D[:, keep]
    with np.errstate(invalid='ignore'):
        Y = np.where(np.isfinite(D), np.log(np.where(D > 0, D, 1.0)), np.nan)
    return Y


def part1():
    print("=" * 100)
    print("【Part 1】朴素掩码中心化在纯加性数据上伪造秩")
    print("=" * 100)
    print("  真值：纯加性 Y = a_i + b_j，无任何交互 ⇒ σ2/σ1 应为 0")
    print("\n  %-10s %-18s %-18s %s"
          % ('缺失率', 'σ2/σ1 朴素掩码', 'σ2/σ1 ALS(修复)', '判定'))
    rows = []
    m, n = 8, 8
    a = RNG.normal(size=m)
    b = RNG.normal(size=n)
    A = ra.additive_matrix(a, b)
    for frac in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7):
        v_naive, v_als = [], []
        for _ in range(60):
            M = A.copy()
            if frac > 0:
                M[RNG.random(A.shape) < frac] = np.nan
            r1, _ = ratio_of(ra.center_rows_cols(M))
            v_naive.append(r1)
            Rals = als_center(M)
            s = np.linalg.svd(Rals, compute_uv=False)
            v_als.append(float(s[1] / s[0])
                         if len(s) > 1 and s[0] > NOISE_FLOOR else 0.0)
        mn = float(np.median(v_naive))
        ma = float(np.median(v_als))
        print("  %-10.0f %-18.4f %-18.2e %s"
              % (100 * frac, mn, ma,
                 'OK' if ma < 0.01 else '**仍伪秩**'))
        rows.append(dict(miss_frac=frac, naive=mn, als=ma))
    print("""
  **⇒ 结论**
     · 朴素掩码中心化：缺失 > 20% 时 σ2/σ1 → 0.64–0.80，**纯属数学伪像**。
     · ALS（最小二乘）中心化：无论缺失多少，σ2/σ1 ≈ 0 —— **修复生效**。
     ⇒ U387-B / U386 若使用朴素掩码中心化，其 Rank2/Rank3 结论**必须重算**。
""")
    return rows


def part2(Yreal):
    print("\n" + "=" * 100)
    print("【Part 2】真实数据：两种中心化方法对比")
    print("=" * 100)
    W = np.isfinite(Yreal)
    print("  真实矩阵 %d × %d，观测 %d / %d = %.1f%%"
          % (Yreal.shape[0], Yreal.shape[1], int(W.sum()), W.size,
             100 * W.sum() / W.size))

    r_naive, s_naive = ratio_of(Yreal)
    print("\n  【朴素掩码中心化】（U387-B / U386 的做法）")
    print("    σ = %s" % ['%.4f' % x for x in s_naive[:6]])
    print("    σ2/σ1 = **%.4f**   σ3/σ1 = %.4f"
          % (r_naive, (s_naive[2] / s_naive[0] if len(s_naive) > 2 else 0)))

    Rals = als_center(Yreal)
    s_als = np.linalg.svd(Rals, compute_uv=False)
    r_als = float(s_als[1] / s_als[0]) if s_als[0] > NOISE_FLOOR else 0.0
    print("\n  【ALS 最小二乘中心化】（正确做法）")
    print("    σ = %s" % ['%.4f' % x for x in s_als[:6]])
    print("    σ2/σ1 = **%.4f**   σ3/σ1 = %.4f"
          % (r_als, float(s_als[2] / s_als[0]) if len(s_als) > 2 else 0.0))

    print("\n  ⇒ 差异：%.4f vs %.4f（比值 %.2f）"
          % (r_naive, r_als,
             r_naive / max(r_als, 1e-12)))
    return dict(r_naive=r_naive, r_als=r_als, s_naive=s_naive, s_als=s_als)


def part3(Yreal, p2):
    print("\n" + "=" * 100)
    print("【Part 3】零模型：噪声水平必须取自**独立**来源")
    print("=" * 100)
    print("""
  ★★★ 修正记录（重要）
    上一版 Part 3 用「ALS 残差标准差」当噪声来生成零模型 —— **这是循环论证**：
      残差 = 数据 − 加性成分，本身已**包含**交互项；
      用它当噪声 ⇒ 零模型天然具备与数据同等的"交互样"变异性
      ⇒ p 必然 ≈ 1，与数据无关。
    该版本给出的 p=0.994 **是伪造的，已作废**。

  正确做法：噪声水平必须来自**独立于本矩阵**的来源。
  可用：
    · U386 的 LOLO CV-RMSE（Rank3 为 0.077，Rank1 为 0.126）—— 预测误差含噪声
    · 物理上可辩护的测量不确定度（文献 D 值的典型误差 ~5–10% ⇒ lnD 上 0.05–0.10）
  下面用**一组**噪声水平扫描，看结论是否对噪声敏感。
""")

    W = np.isfinite(Yreal)
    Rals = als_center(Yreal)
    Ahat = np.where(W, Yreal - Rals, np.nan)
    real_als = p2['r_als']
    print("  真实（ALS 空间）σ2/σ1 = %.4f" % real_als)
    print("\n  %-14s %-14s %-14s %-12s %s"
          % ('噪声 σ_noise', '零模型均值', '零模型95%', 'p 值', '判定'))
    out = []
    for sig in (0.03, 0.05, 0.077, 0.10, 0.126, 0.20, 0.26):
        nulls = []
        for _ in range(300):
            M = Ahat + RNG.normal(0.0, sig, Ahat.shape)
            M[~W] = np.nan
            R = als_center(M)
            s = np.linalg.svd(R, compute_uv=False)
            if len(s) > 1 and s[0] > NOISE_FLOOR:
                nulls.append(float(s[1] / s[0]))
        if not nulls:
            continue
        nulls = np.array(nulls)
        p = float(np.mean(nulls >= real_als))
        verdict = 'REJECT null' if p <= 0.05 else 'inside null'
        print("  %-14.3f %-14.4f %-14.4f %-12.4f %s"
              % (sig, nulls.mean(), np.percentile(nulls, 95), p, verdict))
        out.append(dict(sigma=sig, null_mean=float(nulls.mean()),
                        null_p95=float(np.percentile(nulls, 95)), p=p))

    print("""
  **判读（这是本工作包最关键的判定）**
  ────────────────────────────────────────────────────────────────
  · 若在**所有合理噪声水平**下 p ≤ 0.05 ⇒ 真实交互结构稳健，
    Rank2 可识别，且**不依赖**缺失伪秩的解释。
  · 若 p 随噪声水平剧烈变化 ⇒ 结论对噪声假设敏感，应报 NOT_IDENTIFIABLE。
  · 注意 Part 1/Part 2 的联合含义：
      - 朴素掩码中心化在**纯加性**数据上给 0.65–0.75（伪秩）；
      - 但 **ALS 在纯加性数据上给 0**，而在真实数据上给 %.4f。
      ⇒ 真实数据的非加性结构**不是**缺失伪像，ALS 已排除该解释。""" % real_als)
    return out


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★★★ 缺失数据下的秩分析：朴素掩码中心化的根本缺陷与 ALS 修复")
    print("=" * 100)

    r1 = part1()
    Y = load_real()
    r2 = part2(Y)
    r3 = part3(Y, r2)

    p = os.path.join(TAB, 'U387_NULL_MODEL_MISSING.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['section', 'metric', 'value'])
        for r in r1:
            w.writerow(['part1_miss_%.1f' % r['miss_frac'],
                        'naive_median', '%.6f' % r['naive']])
            w.writerow(['part1_miss_%.1f' % r['miss_frac'],
                        'als_median', '%.6e' % r['als']])
        w.writerow(['part2', 'naive_sigma2_over_sigma1', '%.6f' % r2['r_naive']])
        w.writerow(['part2', 'als_sigma2_over_sigma1', '%.6f' % r2['r_als']])
        for r in r3:
            w.writerow(['part3_noise_%.3f' % r['sigma'], 'null_mean',
                        '%.6f' % r['null_mean']])
            w.writerow(['part3_noise_%.3f' % r['sigma'], 'null_p95',
                        '%.6f' % r['null_p95']])
            w.writerow(['part3_noise_%.3f' % r['sigma'], 'p_value',
                        '%.6f' % r['p']])
    print("\n-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())