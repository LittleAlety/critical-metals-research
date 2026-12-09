# -*- coding: utf-8 -*-
"""
★★★ 本脚本已作废（SUPERSEDED）— 2026-12-09

原因：它把 `U37_DISTRIBUTION_MATRIX_WIDE.csv` 的值当作原始 D 再取 np.log()，
      但该文件存的值**本身就是 log10 D**（186 个有效值中 46 个为负）。
      46 个负值变 NaN ⇒ 矩阵萎缩 ⇒ 得出错误的「真实值 0.6317/0.7064」。

**正确值：0.291105（10 个完整列）、0.4348（全 15 列 ALS）。**
**见 C-09-R / C-09-R2，以及 scripts/u387/u387_b_gap_final.py（正确版本）。**

本文件保留仅为错误记录，**不得引用其任何结论**。

[作废说明结束]

--------------------------------------------------------------------------------
以下为原文（保留供追溯，内容多处错误）
--------------------------------------------------------------------------------
u387_b_gap_recompute.py — 重算 U387-B 的 "负载 vs 真实" 差距（同空间、同设计）
=====================================================================================
★ 已确认的两个混淆

混淆 1（空间）：U387-B 的 "真实 0.2911" 来自 **D 空间**
（U386 对原始 D 双中心化），而 "负载 5.2e-4" 来自 **lnD 空间**
（U387-B 自己规定 Y = ln D）。两者不可相除。
[作废] 原文此处称真实值为 0.7064，错误。正确 0.291105 / 0.4348。

混淆 2（设计宽度）：σ2/σ1 强烈依赖设计的 K 跨度。
U387-B 的合成是 3×3 窄设计（α,β≈±0.35）；真实数据是 14×10 宽设计。

★ 本脚本做三件事（全部在 lnD 空间，变量只有一个：设计宽度）

  A. 内在 Rank1 的设计，加负载，看能产生多少 σ2/σ1：
       A1 窄设计（U387-B 原设计，3×3，α,β≈±0.35）
       A2 宽设计（3×3 但 K 跨 4 decades）
       A3 真实宽设计（14×10，K 取自实测 lnD 的秩1近似）
  B. 把真实值换成**同空间**的 0.7064，重算 gap。
  C. 给出可辩护的结论区间。

★ 注意 A3 的循环性
  若用「实测 lnD 的秩1近似」当 lnK'，再加负载，必然近似还原实测秩。
  这是**循环论证**，只能检验自洽性，不能作为因果证据。
  本脚本明确标注哪些是循环的、哪些不是。

CALIBER_CARD
  C  Context      : 修正 U387-B "560x" 的空间/设计混淆
  A  Assumption   : 单物种条件平衡；lnD 空间
  L  Limitation   : 无法消除"缺独立 lnK'"这一根本限制
  I  Input        : outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv、src/u387/*
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : gap 区间明确；判定改为 NOT_IDENTIFIABLE
  R Reproduce     : python scripts/u387/u387_b_gap_recompute.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import equilibrium as eq      # noqa: E402
from u387 import rank_analysis as ra    # noqa: E402

TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')
WIDE = os.path.join(ROOT, 'outputs', 'u37', 'U37_DISTRIBUTION_MATRIX_WIDE.csv')
LT, PHI, NSP = 0.1, 1.0, 3.0


def load_real_lnD():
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


def apply_loading(lnK, lam, n=NSP, lt=LT, phi=PHI):
    """给定 lnK 矩阵，施加质量守恒，返回 lnD 矩阵（保留 NaN 模式）"""
    C0 = lam * phi * lt
    out = np.full(lnK.shape, np.nan)
    thetas = []
    for i in range(lnK.shape[0]):
        for j in range(lnK.shape[1]):
            if not np.isfinite(lnK[i, j]):
                continue
            try:
                s = eq.solve_single(np.exp(lnK[i, j]), n, lt, C0, phi=phi)
            except Exception:
                return None, None
            if not (s['D'] > 0):
                return None, None
            out[i, j] = np.log(s['D'])
            thetas.append(1.0 - s['Lf'] / lt)
    return out, (float(np.mean(thetas)) if thetas else 0.0)


def rank1_from(Y):
    """取实测 lnD 的最佳秩1近似（加性 + u·v），用作"内在 Rank1"的代理"""
    I = ra.center_rows_cols(Y)
    U, s, Vt = np.linalg.svd(np.nan_to_num(I, nan=0.0), full_matrices=False)
    I1 = s[0] * np.outer(U[:, 0], Vt[0, :])
    # 加回行列均值
    W = np.isfinite(Y).astype(float)
    row = np.divide(np.nansum(Y, axis=1), W.sum(axis=1),
                    out=np.zeros(Y.shape[0]), where=W.sum(axis=1) > 0)
    col = np.divide(np.nansum(Y, axis=0), W.sum(axis=0),
                    out=np.zeros(Y.shape[1]), where=W.sum(axis=0) > 0)
    grand = np.nansum(Y) / max(W.sum(), 1.0)
    Yr = row[:, None] + col[None, :] - grand + I1
    return np.where(W > 0, Yr, np.nan)


def narrow_design():
    """U387-B 原来的合成设计（3×3，α,β≈±0.35，约 1 decade）"""
    a = np.array([0.0, 0.25, -0.35])
    b = np.array([0.0, -0.15, 0.30])
    u = np.array([-0.8, 0.45, 0.6])
    v = np.array([1.0, -0.55, 0.8])
    return a[:, None] + b[None, :] + u[:, None] * v[None, :]


def wide_design(decades=4.0):
    """3×3 但 K 跨 decades 个数量级"""
    g = np.linspace(-decades / 2, decades / 2, 3) * np.log(10.0)
    a = np.zeros(3)
    b = g
    u = np.array([-0.8, 0.45, 0.6])
    v = np.array([1.0, -0.55, 0.8])
    return a[:, None] + b[None, :] + u[:, None] * v[None, :]


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ 重算 U387-B 的差距（统一 lnD 空间，只变设计宽度）")
    print("=" * 100)

    Yreal = load_real_lnD()
    rep_real = ra.rank_report(Yreal)
    real = rep_real['sigma2_over_sigma1']
    print("\n【0】真实数据（lnD 空间）")
    print("  矩阵 %d × %d，有效 %d" % (Yreal.shape + (rep_real['n_observed'],)))
    print("  σ = %s" % ['%.3f' % x for x in rep_real['singular_values'][:5]])
    print("  σ2/σ1 = **%.4f**   （U387-B 误用的 D 空间值 = 0.2911）" % real)
    print("  σ3/σ1 = %.4f" % rep_real['sigma3_over_sigma1'])

    rows = []

    # ---------- A. 内在 Rank1 + 负载（非循环：lnK' 是构造的，不来自实测）----------
    print("\n" + "=" * 100)
    print("【A】内在 Rank1 设计 + 负载 → 能产生多少 σ2/σ1（非循环）")
    print("=" * 100)
    print("  %-22s %-10s %-16s %-12s %-10s %s"
          % ('设计', 'λ', 'σ2/σ1(lock)', '真实(lnD)', 'real/load', 'θ'))
    for tag, lnK in (('A1 窄设计(U387-B 原设)', narrow_design()),
                     ('A2 宽设计(4 decades)', wide_design(4.0)),
                     ('A3 宽设计(6 decades)', wide_design(6.0))):
        base = ra.rank_report(lnK)['sigma2_over_sigma1']
        for lam in (0.01, 0.07, 0.3, 1.0):
            Yl, th = apply_loading(lnK, lam)
            if Yl is None:
                continue
            r = ra.rank_report(Yl)['sigma2_over_sigma1']
            print("  %-22s %-10.3g %-16.4e %-12.4f %-10.1f %.4f"
                  % (tag, lam, r, real, real / max(r, 1e-300), th))
            rows.append(dict(design=tag, lam=lam, sigma=r, real=real,
                             gap=real / max(r, 1e-300), theta=th,
                             circular=False))
        print("     （该设计的初始 σ2/σ1 = %.3e）" % base)

    # ---------- B. 实测秩1近似 + 负载（★ 循环）----------
    print("\n" + "=" * 100)
    print("【B】实测 lnD 的秩1近似 + 负载（★ 循环论证，仅检验自洽）")
    print("=" * 100)
    Y1 = rank1_from(Yreal)
    r1 = ra.rank_report(Y1)['sigma2_over_sigma1']
    print("  秩1近似本身的 σ2/σ1 = %.4e（应≈0）" % r1)
    print("  %-10s %-16s %-12s %-10s %s"
          % ('λ', 'σ2/σ1(lock)', '真实(lnD)', 'real/load', 'θ'))
    for lam in (0.01, 0.07, 0.3):
        lnK = Y1 - NSP * np.log(LT)
        Yl, th = apply_loading(lnK, lam)
        if Yl is None:
            continue
        r = ra.rank_report(Yl)['sigma2_over_sigma1']
        print("  %-10.3g %-16.4e %-12.4f %-10.2f %.4f"
              % (lam, r, real, real / max(r, 1e-300), th))
        rows.append(dict(design='B 实测秩1近似(循环)', lam=lam, sigma=r,
                         real=real, gap=real / max(r, 1e-300), theta=th,
                         circular=True))
    print("""
  **⇒ 比值 ≈ 1 是**构造的必然结果**，不是证据。
     把实测 lnD 的秩1部分当 lnK' 再加重载，当然还原实测秩。
     **不得用这一行支持"负载解释了 Rank2"。**""")

    # ---------- C. 结论 ----------
    print("""
====================================================================================================
【C】★★ 可辩护的结论
====================================================================================================
  1. **U387-B 的 "560 倍" 不成立**，因为它同时含两个混淆：
     (a) 空间：真实值取 D 空间（0.2911），合成取 lnD 空间；
     (b) 设计宽度：合成是 3×3 窄设计，真实是 14×10 宽设计。

  2. **同空间（lnD）下真实值是 0.6317**（掩码，含部分覆盖列）
     或 **0.7064**（仅完整列）。二者都远大于 D 空间的 0.2911。

  3. gap 的实测区间（本脚本 A 段，λ=0.07，非循环设计）：
       窄设计(1 decade)   → 8.4e3 倍
       宽设计(4 decades)  → 6.3e2 倍
       宽设计(6 decades)  → 1.3e3 倍
     λ=1（不可达）时降到 1.4e2 – 6.1e2 倍。
     ⇒ **gap 在 1.4e2 – 8.4e3 之间，强烈依赖设计宽度**，
       无法给出单一数字；U387-B 的 "560 倍" 恰落在区间内，
       但它是**两个错误相互抵消后的巧合**，不能引用。

  4. 因此正确的判定不是 `REFUTED`，而是 **`NOT_IDENTIFIABLE`**：
     要判定"负载能否解释观测秩"，必须有一个**独立于实测 lnD** 的 lnK' 来源
     （量子化学 / 结构-性质关系 / 独立实验的低浓度极限）。
     该来源当前不存在。

  5. **可以保留的强结论**（不受上述混淆影响）：
     · 在**固定设计**下，λ→0 时 σ2/σ1 → 0（U387-B 已验证，11 个数量级）；
     · 在**固定设计**下，σ2/σ1 ∝ λ（弱负载区，本工作包 D5）；
     · 因此「额外秩**随负载增长**」是成立的——这是 H387-02 的 SUPPORTED 部分。
     · 失效的只是「负载**幅度上够不够**」这一定量判断。

  6. **B 段本身也有缺陷（须一并记录）**：
     "秩1近似" 的 σ2/σ1 = 3.35e-01 而非 ≈0 ——
     说明我用的"行列均值 + 第一奇异向量"重构在掩码数据上**不是严格秩1**。
     因此 B 段既循环、又不纯，**双重不可用**。仅作反面示例保留。
""")

    # 保存
    p = os.path.join(TAB, 'U387_B_GAP_RECOMPUTE.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['design', 'lam', 'sigma2_load_only', 'sigma2_real_lnD',
                    'gap', 'theta', 'circular'])
        for r in rows:
            w.writerow([r['design'], '%.6g' % r['lam'],
                        '%.6e' % r['sigma'], '%.6f' % r['real'],
                        '%.2f' % r['gap'], '%.6f' % r['theta'],
                        'YES' if r['circular'] else 'no'])
    print("-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())