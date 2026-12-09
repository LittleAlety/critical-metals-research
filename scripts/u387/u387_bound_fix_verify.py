# -*- coding: utf-8 -*-
"""
u387_bound_fix_verify.py — 验证修正后的负载上界是真上界
=====================================================================================
★ 背景

U387-G 审查（独立 Reviewer）发现 `reversal.loading_bound_single` 的解析式
    B_old = 2·n²·λ·φ = 2n·z_max，  z_max = n·λ·φ
**不是上界**：在函数自身声称的适用域内，被可达构型超出。

正确的质量守恒推导（★ 第 2 代，见 C-22）：
    λ ≡ C0/(φ·L_T)                ← φ 已在 λ 内
    Lf = L_T − n·C_org,  C_org ≤ C0/φ
    ⇒ Lf ≥ L_T·(1 − n·C0/(φL_T)) = L_T·(1 − n·λ)
    ⇒ z = −ln(Lf/L_T) ≤ −ln(1 − n·λ)
    ⇒ B_new = 2n·[−ln(1 − n·λ)]

★ 本脚本的 B_new 定义已按第 2 代；若仍见 nλφ 字样即为第 1 代残留（错）。
   全 φ 域验证见 u387_bound_phi_sweep.py（36/36 有效）。

本脚本做两件事：
  A. 数值扫描「真实可达的 |Ω_loading| 上确界」，与 B_old / B_new 对比；
  B. 检查 B_multi（U387-C 用的 1.3623）是否 ≤ B_new。

★ 若 B_new 仍被超出，说明推导还有漏洞，必须如实报告。

CALIBER_CARD
  C  Context      : 验证修正后的上界
  A  Assumption   : 单物种；同 n；x = Lf/LT
  L  Limitation   : 只扫有限格点，不是严格最优化
  I  Input        : src/u387/{equilibrium,reversal}.py
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 实测上确界 ≤ B_new；B_old 被超出
  R Reproduce     : python scripts/u387/u387_bound_fix_verify.py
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
from u387 import reversal as rv         # noqa: E402

TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')


def empirical_sup(LT, C0, phi, n, kK=45, kL=6, lam=None):
    """数值搜索 |Ω_loading| 的可达上确界（网格）

    ★ 修正（首版 bug）：界 B 是在**固定 λ** 下定义的。
      首版把 C0 固定、变动 LT，导致 λ_eff = C0/(φLT) 随 LT 变化（λ 从 0.3 飙到 4.76），
      于是"实测上确界"根本不是同一 λ 下的量，得出 B 被超出 19 倍的假结论。
      正确做法：**每列 C0_j = λ·φ·LT_j**，保证 λ 恒定。
    """
    Ks = np.logspace(-3, 14, kK)
    LTs = np.logspace(np.log10(LT) - 1.2, np.log10(LT) + 0.6, kL)
    if lam is None:
        lam = C0 / (phi * LT)
    best = 0.0
    arg = None
    lnD = {}
    for LTv in LTs:
        C0v = lam * phi * LTv          # ★ 固定 λ
        for K in Ks:
            try:
                s = eq.solve_single(K, n, LTv, C0v, phi=phi)
            except Exception:
                continue
            if s['D'] > 0:
                lnD[(K, LTv)] = np.log(s['D'])
    LTmin, LTmax = LTs[0], LTs[-1]
    for K1 in Ks:
        for K2 in Ks:
            a = lnD.get((K1, LTmax))
            b = lnD.get((K1, LTmin))
            c = lnD.get((K2, LTmax))
            d = lnD.get((K2, LTmin))
            if None in (a, b, c, d):
                continue
            om = (a - b) - (c - d)
            if abs(om) > best:
                best = abs(om)
                arg = (K1, K2, LTmin, LTmax)
    return best, arg


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ 验证修正后的负载上界是否真为上界")
    print("=" * 100)

    rows = []
    print("\n【A】固定 LT=0.1, φ=1, n=3，扫 λ")
    print("  %-8s %-12s %-12s %-12s %-10s %s"
          % ('λ', 'B_old', 'B_new', '实测上确界', 'new/sup', '判定'))

    for lam in (0.01, 0.05, 0.1, 0.2, 0.3):
        LT = 0.1
        phi = 1.0
        n = 3.0
        C0 = lam * phi * LT
        B_old = 2.0 * n * n * lam * phi
        B_new = rv.loading_bound_single(LT, C0, phi, n)   # 第 2 代
        sup, arg = empirical_sup(LT, C0, phi, n, lam=lam)
        ok_old = B_old >= sup
        ok_new = B_new >= sup
        print("  %-8.2f %-12.4f %-12.4f %-12.4f %-10.3f %s"
              % (lam, B_old, B_new, sup,
                 (B_new / sup if sup > 0 else float('inf')),
                 'OK' if ok_new else '**仍被超出**'))
        rows.append(dict(lam=lam, B_old=B_old, B_new=B_new, sup=sup,
                         old_is_bound=ok_old, new_is_bound=ok_new))

    # ---------- B. Stamberga 实际 ----------
    print("\n【B】Stamberga 实际条件（14 金属 × 0.5 mM）")
    LT = 0.1
    phi = 1.0
    n = 3.0
    C0_tot = 0.0005 * 14
    lam_st = C0_tot / (phi * LT)
    B_new_st = rv.loading_bound_single(LT, C0_tot, phi, n)
    B_old_st = 2.0 * n * n * lam_st * phi
    print("  λ=%.4f  B_old=%.4f  B_new=%.4f  B_multi(U387-C)=%.4f"
          % (lam_st, B_old_st, B_new_st, 1.362329))
    print("  B_multi ≤ B_new ? **%s**" % (1.362329 <= B_new_st))

    # 逐对判定是否改变
    pairs = [('Nd-Gd', 1.554245), ('Sm-Gd', 1.303263), ('Eu-Gd', 1.227278),
             ('La-Lu', 1.890422), ('Nd-Dy', 2.210482)]
    print("\n  %-8s %-10s %-16s %-16s %s"
          % ('pair', '|Ω|', '判定(B_multi)', '判定(B_new)', '是否改变'))
    changed = 0
    for p, aO in pairs:
        v1 = 'POSSIBLE' if 1.362329 / aO >= 1 else 'INSUFFICIENT'
        v2 = 'POSSIBLE' if B_new_st / aO >= 1 else 'INSUFFICIENT'
        ch = v1 != v2
        if ch:
            changed += 1
        print("  %-8s %-10.4f %-16s %-16s %s"
              % (p, aO, v1, v2, '**改变**' if ch else '不变'))
    print("\n  ⇒ U387-C 判定改变数：%d / %d" % (changed, len(pairs)))

    # ---------- C. 结论 ----------
    n_bad_old = sum(1 for r in rows if not r['old_is_bound'])
    n_bad_new = sum(1 for r in rows if not r['new_is_bound'])
    print("""
====================================================================================================
【C】结论
====================================================================================================
  · B_old 被凑出的格点数：%d / %d  ⇒ **B_old 不是上界**（审查指控成立）
  · B_new 被凑出的格点数：%d / %d  ⇒ %s""" % (n_bad_old, len(rows), n_bad_new,
                                              len(rows),
                                              '**B_new 是有效上界**'
                                              if n_bad_new == 0 else
                                              '**B_new 仍有漏洞**'))
    print("""
  · U387-C 的判定：U387-C 用的是**数值算出的** z_multi=0.2271 ⇒ B=1.3623，
    **不是**坏公式 2n²λφ=1.2600。因此 5 对判定**不变**。
    即便换成更宽松的 B_new=%.4f，判定仍不变（见上表）。
    ⇒ **U387-C 的核心结论不依赖这个 bug。**

  · 但库函数 `loading_bound_single` 必须修正（已修），
    否则未来调用它会得到错误结论。
""" % B_new_st)

    p = os.path.join(TAB, 'U387_BOUND_FIX_VERIFY.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['lam', 'B_old', 'B_new', 'empirical_sup',
                    'old_is_bound', 'new_is_bound'])
        for r in rows:
            w.writerow(['%.4f' % r['lam'], '%.6f' % r['B_old'],
                        '%.6f' % r['B_new'], '%.6f' % r['sup'],
                        str(r['old_is_bound']), str(r['new_is_bound'])])
        w.writerow(['stamberga', '%.6f' % B_old_st, '%.6f' % B_new_st,
                    '', '', ''])
    print("-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())