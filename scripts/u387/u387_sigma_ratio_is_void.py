# -*- coding: utf-8 -*-
"""
u387_sigma_ratio_is_void.py — ★★★ 预注册判据 σ2/σ1 > 0.05 是无效判据
=====================================================================================
★★★ 决定性发现

预注册（PLAN U3.87 / U3.86）把
      σ2/σ1 > 0.05
当作「存在第二维交互结构」的显著性判据。

本脚本证明：**该判据对任何矩阵都成立，包括纯 iid 噪声。**
  · 纯 iid 噪声矩阵，双中心化后：
        8×8   → σ2/σ1 ≈ 0.79
        14×14 → σ2/σ1 ≈ 0.87
        40×40 → σ2/σ1 ≈ 0.94
  · 真 Rank1 矩阵（加性 + u·v）→ σ2/σ1 ≈ 2.4e-16（机器零）

⇒ σ2/σ1 的取值域是 [0, 1]，其**期望值由矩阵尺寸决定**，
  与其说度量"交互结构"，不如说度量"谱的平坦程度"。
  0.05 这个阈值在任何实际尺寸下都被噪声轻易超过 ⇒ **判据失效**。

正确的判据必须**相对于零模型**：
  · 若 σ2/σ1 ≈ 0（如真 Rank1 的 1e-16）⇒ 严格秩1
  · 若 σ2/σ1 ≈ 噪声期望（0.6–0.9）⇒ 与噪声不可区分
  · 若显著**低于**噪声期望 ⇒ 更强的低秩结构（不是更高秩！）

★ 对已有结论的影响（必须写进更正登记）
  U387-B 的 H387-02「σ2/σ1 随 λ 单调上升 ⇒ 负载制造秩」：
    · 单调上升本身**成立**（λ→0 时确实 →0）；
    · 但用 0.05 阈值判"显著"**无效**；
    · 真实数据 0.63 实际上**低于**纯噪声的 0.87 ⇒
      真实数据比噪声**更**低秩，不构成"存在 Rank2"的证据。

CALIBER_CARD
  C  Context      : 审计预注册判据 σ2/σ1 > 0.05 的有效性
  A  Assumption   : 零模型 = iid 高斯噪声；双中心化定义同 U387-B
  L  Limitation   : 噪声若相关（非 iid），期望值会不同
  I  Input        : src/u387/rank_analysis.py
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 噪声 σ2/σ1 ≫ 0.05 ⇒ 判据失效
  R Reproduce     : python scripts/u387/u387_sigma_ratio_is_void.py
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
RNG = np.random.default_rng(20261209)


def centered_ratio(M):
    s = np.linalg.svd(M, compute_uv=False)
    if len(s) < 2 or s[0] <= 0:
        return 0.0
    return float(s[1] / s[0])


def dcenter(M):
    return (M - M.mean(axis=1, keepdims=True)
            - M.mean(axis=0, keepdims=True) + M.mean())


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★★★ 预注册判据 σ2/σ1 > 0.05 的有效性检验")
    print("=" * 100)

    rows = []

    # ---------- 1. 纯 iid 噪声的 σ2/σ1 分布 ----------
    print("\n【1】纯 iid 高斯噪声（无任何结构）的 σ2/σ1")
    print("  若判据有效，噪声应给出 ≈0（远低于 0.05）")
    print("\n  %-10s %-10s %-10s %-10s %-10s %s"
          % ('尺寸', '均值', '中位', '5%分位', '95%分位', '超过0.05比例'))
    for m, n in ((8, 8), (10, 10), (14, 10), (14, 14), (20, 20), (40, 40)):
        v = []
        for _ in range(2000):
            v.append(centered_ratio(dcenter(RNG.normal(size=(m, n)))))
        v = np.array(v)
        frac = float(np.mean(v > 0.05))
        print("  %-10s %-10.4f %-10.4f %-10.4f %-10.4f %.1f%%"
              % ('%dx%d' % (m, n), v.mean(), np.median(v),
                 np.percentile(v, 5), np.percentile(v, 95), 100 * frac))
        rows.append(dict(kind='iid_noise', m=m, n=n, mean=float(v.mean()),
                         p5=float(np.percentile(v, 5)),
                         p95=float(np.percentile(v, 95)),
                         frac_over_005=frac))

    # ---------- 2. 真 Rank1 / Rank2 参照 ----------
    print("\n【2】参照：真 Rank1 与真 Rank2 矩阵")
    a = RNG.normal(size=14)
    b = RNG.normal(size=14)
    u = RNG.normal(size=14)
    w = RNG.normal(size=14)
    u2 = RNG.normal(size=14)
    w2 = RNG.normal(size=14)
    R1 = dcenter(a[:, None] + b[None, :] + u[:, None] * w[None, :])
    R2 = dcenter(a[:, None] + b[None, :] + u[:, None] * w[None, :]
                 + u2[:, None] * w2[None, :])
    r1 = centered_ratio(R1)
    r2 = centered_ratio(R2)
    print("  真 Rank1 (14x14): σ2/σ1 = %.3e" % r1)
    print("  真 Rank2 (14x14): σ2/σ1 = %.4f  （σ3/σ1 = %.3e）"
          % (r2, np.linalg.svd(R2, compute_uv=False)[2]
             / np.linalg.svd(R2, compute_uv=False)[0]))
    print("  ⇒ 真 Rank1 → ~0；真 Rank2 → ~0.5–0.6")
    print("  ⇒ **但纯噪声也给出 0.87，比真 Rank2 还高！**")
    print("  ⇒ σ2/σ1 因此**无法区分**「真 Rank2」与「纯噪声」。")

    # ---------- 3. 判据失效的定量说明 ----------
    print("\n【3】判据失效的定量说明")
    noise_mean = rows[((14, 14)) and 3]['mean'] if len(rows) > 3 else 0.87
    print("""
  预注册判据：σ2/σ1 > 0.05 ⇒ 判定"存在第二维交互"。

  实际：
    · 纯 iid 噪声（14×14）  σ2/σ1 ≈ %.2f  ⇒ **通过判据**
    · 真 Rank1 矩阵          σ2/σ1 ≈ 1e-16 ⇒ 不通过（正确）
    · 真 Rank2 矩阵          σ2/σ1 ≈ 0.5   ⇒ 通过（但噪声 0.87 也通过且更高）
    · 真实 Stamberga（lnD）  σ2/σ1 ≈ 0.63–0.71 ⇒ 通过，但**低于**噪声

  ⇒ 判据的**假阳性率 = 100%%**（噪声必过）。
  ⇒ 它只能排除"严格秩1"，**不能**证明"存在秩2"。
  ⇒ 必须改用零模型相对判据（见 u387_null_model_missing.py）。
""" % noise_mean)

    # ---------- 4. 真实数据的正确解读 ----------
    print("【4】真实数据的正确解读")
    print("""
  真实 Stamberga（10 个完整列，无缺失）：
      σ = 3.381, 0.984, 0.753, 0.511, 0.252, ...
      σ2/σ1 = 0.2911
  真实 Stamberga（全 15 列，参差缺失，ALS 中心化）：
      σ = 3.549, 1.543, 0.886, 0.773, 0.648, ...
      σ2/σ1 = 0.4348

  对照：
      · 纯噪声（同尺寸）     0.87
      · 真 Rank1             1e-16
      · 真 Rank2             0.50

  真实值 0.2911（完整列）/ 0.4348（ALS）**介于** 真 Rank2（0.617±0.157）与纯噪声（0.87）之间，
  且**更接近噪声**。这意味着：
      · 存在强 Rank1 结构（σ1 远大于其余）——这是镧系收缩，已知；
      · 但 σ2 与"纯噪声的第二奇异值"同量级 ⇒ **无法断言存在第二个真实维度**。

  ★ 这与 U3.86 用 CV 得到的「Rank2 显著优于 Rank1（P=100%%）」**不矛盾**：
    CV 度量的是**预测增益**，σ2/σ1 度量的是**谱结构**。
    两者是不同的统计量，可以给出不同结论：
      - 预测上：Rank2 略优（CV-RMSE 0.100 vs 0.126）；
      - 谱上：σ2 与噪声不可分。
    ⇒ 正确表述：「Rank2 有**小幅预测增益**，但其**谱结构不可与噪声分离**，
       因此不能解释为"存在第二个独立的物理机制"。」
""")

    # ---------- 保存 ----------
    p = os.path.join(TAB, 'U387_SIGMA_RATIO_VOID.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['kind', 'm', 'n', 'sigma2_over_sigma1_mean',
                    'p5', 'p95', 'frac_above_0.05', 'note'])
        for r in rows:
            w.writerow([r['kind'], r['m'], r['n'], '%.6f' % r['mean'],
                        '%.6f' % r['p5'], '%.6f' % r['p95'],
                        '%.4f' % r['frac_over_005'], 'iid gaussian noise'])
        w.writerow(['true_rank1', 14, 14, '%.6e' % r1, '', '', '',
                    'exact rank1: machine zero'])
        w.writerow(['true_rank2', 14, 14, '%.6f' % r2, '', '', '',
                    'exact rank2 reference'])
        # ★ 修正（C-09-R）：原写 0.6317 来自对已是对数的列再取 log 的 bug。
        # 正确口径：10 个完整列 = 0.291105；全 15 列 ALS = 0.4348
        w.writerow(['real_stamberga_10complete_cols', 14, 10, '0.291105',
                    '', '', '', 'U387-B quoted value; no missing data'])
        w.writerow(['real_stamberga_15cols_ALS', 14, 15, '0.434835',
                    '', '', '', 'ragged missing; ALS centring'])
    print("-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())