# -*- coding: utf-8 -*-
"""
u387_bound_phi_sweep.py — 负载上界的全 φ 域验证（U387-G 第三轮修正）
=====================================================================================
★ 背景：我先后犯了两代错误

  第 0 代（原始）  B = 2n²·λ·φ，声称 z_max = n·λ·φ
      ⇒ 不是上界（φ=1 时也被超出）

  第 1 代（我的第一次"修正"）
      B = 2n·[−ln(1 − n·λ·φ)]
      ⇒ **仍然错**：判据参数应是 n·λ，不是 n·λ·φ。
        因为 λ ≡ C0/(φ·L_T) 本身已含 φ，再乘 φ 是重复计入。

  第 2 代（当前）
      B = 2n·[−ln(1 − n·λ)]，  λ = C0/(φ·L_T)

★ 本脚本在 **φ ∈ [0.01, 100]** 全域用可达构型实测检验三代公式。

CALIBER_CARD
  C  Context      : 负载上界的三代演进与全 φ 域验证
  A  Assumption   : 单物种；同 n；x = Lf/LT
  L  Limitation   : 网格搜索，非严格最优化；n 只测 1–4
  I  Input        : src/u387/{equilibrium,reversal}.py
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 仅第 2 代在所有 φ 下都是有效上界
  R Reproduce     : python scripts/u387/u387_bound_phi_sweep.py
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


def empirical_sup(phi, n, C0, LT, kK=48, kL=6):
    """固定 λ 下的 |Ω_loading| 可达上确界（数值网格）"""
    lam = C0 / (phi * LT)
    LTs = np.logspace(np.log10(LT) - 1.5, np.log10(LT) + 0.6, kL)
    Ks = np.logspace(-8, 18, kK)
    L = np.full((len(Ks), len(LTs)), np.nan)
    for i, K in enumerate(Ks):
        for j, LTv in enumerate(LTs):
            try:
                s = eq.solve_single(K, n, LTv, lam * phi * LTv, phi=phi)
                if s['D'] > 0:
                    L[i, j] = np.log(s['D'])
            except Exception:
                pass
    best = 0.0
    for i in range(len(Ks)):
        for k in range(len(Ks)):
            q = (L[i, -1], L[i, 0], L[k, -1], L[k, 0])
            if any(np.isnan(x) for x in q):
                continue
            v = abs((q[0] - q[1]) - (q[2] - q[3]))
            if v > best:
                best = v
    return best, lam


def gen0(n, lam, phi):
    """第 0 代：2n²λφ"""
    return 2.0 * n * n * lam * phi


def gen1(n, lam, phi):
    """第 1 代（我的错误修正）：2n·[−ln(1−nλφ)]"""
    a = n * lam * phi
    return float('inf') if a >= 1 else 2.0 * n * (-np.log1p(-a))


def gen2(n, lam, phi):
    """第 2 代（当前，正确）：2n·[−ln(1−nλ)]"""
    a = n * lam
    return float('inf') if a >= 1 else 2.0 * n * (-np.log1p(-a))


def is_bound(B, sup):
    return B >= sup * (1.0 - 1e-9)


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ 负载上界三代公式的全 φ 域验证")
    print("=" * 100)
    print("""
  第 0 代  B = 2n²λφ                     （原始，声称 z_max = nλφ）
  第 1 代  B = 2n·[−ln(1−nλφ)]           （我的第一次修正 —— 仍错，φ 重复计入）
  第 2 代  B = 2n·[−ln(1−nλ)]            （当前，λ = C0/(φL_T) 已含 φ）
""")

    C0, LT = 1e-3, 0.1
    rows = []
    print("  %-8s %-6s %-10s %-12s %-12s %-12s %-12s %s"
          % ('φ', 'n', 'λ', '实测 sup', 'G0', 'G1', 'G2', '有效上界'))
    for n in (1.0, 2.0, 3.0, 4.0):
        for phi in (0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0):
            sup, lam = empirical_sup(phi, n, C0, LT)
            if sup <= 0:
                continue
            B0, B1, B2 = gen0(n, lam, phi), gen1(n, lam, phi), gen2(n, lam, phi)
            ok = []
            for tag, B in (('G0', B0), ('G1', B1), ('G2', B2)):
                if is_bound(B, sup):
                    ok.append(tag)
            print("  %-8.2f %-6.0f %-10.5f %-12.5f %-12s %-12s %-12s %s"
                  % (phi, n, lam, sup,
                     ('%.4f' % B0 if B0 < 1e6 else 'inf'),
                     ('%.4f' % B1 if B1 < 1e6 else 'inf'),
                     ('%.4f' % B2 if B2 < 1e6 else 'inf'),
                     ','.join(ok) if ok else '**NONE**'))
            rows.append(dict(phi=phi, n=n, lam=lam, sup=sup, B0=B0, B1=B1, B2=B2,
                             g0_ok=is_bound(B0, sup),
                             g1_ok=is_bound(B1, sup),
                             g2_ok=is_bound(B2, sup)))

    # ---------- 统计 ----------
    n_tot = len(rows)
    c0 = sum(1 for r in rows if r['g0_ok'])
    c1 = sum(1 for r in rows if r['g1_ok'])
    c2 = sum(1 for r in rows if r['g2_ok'])
    print("""
====================================================================================================
【判定】
====================================================================================================
  有效上界比例（共 %d 格）：
    第 0 代  %3d / %d  (%.0f%%)
    第 1 代  %3d / %d  (%.0f%%)
    第 2 代  %3d / %d  (%.0f%%)
""" % (n_tot, c0, n_tot, 100 * c0 / n_tot, c1, n_tot, 100 * c1 / n_tot,
       c2, n_tot, 100 * c2 / n_tot))

    if c2 == n_tot:
        print("  ⇒ **第 2 代在所有 φ、n 下都是有效上界。修正完成。**")
    else:
        bad = [r for r in rows if not r['g2_ok']]
        print("  ⇒ **第 2 代仍有 %d 格失效**，需继续修正：" % len(bad))
        for r in bad[:8]:
            print("     φ=%.2f n=%.0f λ=%.5f  B2=%.4f  sup=%.4f"
                  % (r['phi'], r['n'], r['lam'],
                     r['B2'] if r['B2'] < 1e6 else float('inf'), r['sup']))

    # ---------- 库函数一致性 ----------
    print("\n" + "-" * 100)
    print("【库函数一致性】reversal.loading_bound_single 是否等于第 2 代")
    mismatch = 0
    for r in rows:
        lib = rv.loading_bound_single(LT, C0, r['phi'], r['n'])
        exp = r['B2']
        if lib == float('inf') or exp == float('inf'):
            if lib != exp:
                mismatch += 1
        elif abs(lib - exp) > 1e-9 * max(1.0, abs(exp)):
            mismatch += 1
    print("  不一致格数：%d / %d ⇒ %s"
          % (mismatch, len(rows), 'PASS' if mismatch == 0 else '**FAIL**'))

    # ---------- 保存 ----------
    p = os.path.join(TAB, 'U387_BOUND_PHI_SWEEP.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['phi', 'n', 'lam', 'empirical_sup', 'B_gen0', 'B_gen1',
                    'B_gen2', 'gen0_is_bound', 'gen1_is_bound',
                    'gen2_is_bound'])
        for r in rows:
            w.writerow(['%.4g' % r['phi'], '%.0f' % r['n'], '%.6f' % r['lam'],
                        '%.6f' % r['sup'],
                        '%.6f' % r['B0'] if r['B0'] < 1e6 else 'inf',
                        '%.6f' % r['B1'] if r['B1'] < 1e6 else 'inf',
                        '%.6f' % r['B2'] if r['B2'] < 1e6 else 'inf',
                        str(r['g0_ok']), str(r['g1_ok']), str(r['g2_ok'])])
    print("-> %s" % p)
    return 0 if c2 == n_tot and mismatch == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())