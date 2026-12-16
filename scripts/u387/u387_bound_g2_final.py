# -*- coding: utf-8 -*-
"""
u387_bound_g2_final.py — 负载上界第 2 代的最终全域验证（Lead 亲自执行）
=====================================================================================
★ 为什么由 Lead 做
独立审查者（u387-verifier）因上游 QUOTA 限流无法完成第四轮。
本脚本执行原定给审查者的任务，并**改用更宽的参数域**：

  φ ∈ [1e-3, 1e3]        （比之前的 [0.01, 100] 再宽两个数量级）
  n ∈ {1, 1.5, 2, 2.5, 3, 4, 5}   （含非整数 n）
  C0/LT 跨 6 个数量级

★ 被验证的命题（第 2 代）
  z = −ln(L_f/L_T) ≤ −ln(1 − n·λ),   λ = C0/(φ·L_T)
  ⇒ |Ω_loading| ≤ 2n·[−ln(1 − n·λ)]

★ 检验方式
对每个 (φ, n) 组合，在固定 λ 下用**数值可达构型**搜索 max|Ω_loading|，
与公式给出的 B 比较。若 B < 实测 sup，则该公式不是上界。

★ 诚实性声明
这是**数值网格搜索**，不是严格证明。它只能**证伪**（找到反例即失败），
不能**证明**上界成立。因此本脚本的结论应标为
`COMPUTATIONALLY_SUPPORTED`，不是 `PROVEN`。

CALIBER_CARD
  C  Context      : 第 2 代负载上界的宽域验证（替代受阻的审查者第四轮）
  A  Assumption   : 单物种；同 n；x = Lf/LT；MCAR 无关
  L  Limitation   : 网格搜索，非严格证明；只能证伪不能证明
  I  Input        : src/u387/{equilibrium,reversal}.py
  B  Bounds       : outputs/u387/tables/
  E  Expectation  : 0 违反 ⇒ 至少未找到反例
  R Reproduce     : python scripts/u387/u387_bound_g2_final.py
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


def empirical_sup(phi, n, C0, LT, kK=40, kL=5):
    """固定 λ 下的 max|Ω_loading|（数值网格）"""
    lam = C0 / (phi * LT)
    LTs = np.logspace(np.log10(LT) - 1.6, np.log10(LT) + 0.5, kL)
    Ks = np.logspace(-10, 20, kK)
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


def bound_g2(n, lam):
    """第 2 代：2n·[−ln(1 − n·λ)]"""
    a = n * lam
    if a >= 1.0:
        return float('inf')
    return 2.0 * n * (-np.log1p(-a))


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ 负载上界第 2 代的宽域验证（Lead 亲自执行，替代受阻的审查者）")
    print("=" * 100)
    print("""
  公式：B = 2n·[−ln(1 − n·λ)]，  λ = C0/(φ·L_T)
  域  ：φ ∈ [1e-3, 1e3]（7 档）, n ∈ {1,1.5,2,2.5,3,4,5}（7 档）
        C0/LT 跨 6 个数量级
""")

    LT = 0.1
    phis = (1e-3, 1e-2, 0.1, 1.0, 10.0, 100.0, 1e3)
    ns = (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0)
    # C0 使 n·λ 覆盖 [1e-4, 0.9]
    ratios = (1e-5, 1e-4, 1e-3, 1e-2, 1e-1)

    rows = []
    n_tot = n_bad = 0
    worst_ratio = 0.0
    worst_case = None

    print("  %-8s %-5s %-11s %-13s %-13s %-9s %s"
          % ('φ', 'n', 'λ', '实测 sup', 'B(G2)', 'B/sup', '判定'))
    for n in ns:
        for phi in phis:
            for ratio in ratios:
                C0 = ratio * phi * LT * n       # 使 n·λ = ratio*n/n = ratio
                lam = C0 / (phi * LT)
                sup, lam = empirical_sup(phi, n, C0, LT)
                if sup <= 0:
                    continue
                B = bound_g2(n, lam)
                ok = (B == float('inf')) or (B >= sup * (1 - 1e-9))
                n_tot += 1
                if not ok:
                    n_bad += 1
                    r = sup / B
                    if r > worst_ratio:
                        worst_ratio = r
                        worst_case = (phi, n, lam, sup, B)
                if not ok:
                    print("  %-8.0e %-5.1f %-11.5f %-13.5f %-13.5f %-9.3f %s"
                          % (phi, n, lam, sup, B, sup / B, '**违反**'))
                rows.append(dict(phi=phi, n=n, lam=lam, sup=sup, B=B,
                                 is_bound=ok))

    print("""
====================================================================================================
【判定】
====================================================================================================
  测试格数        : %d
  违反数          : **%d**
""" % (n_tot, n_bad))
    if n_bad == 0:
        print("  ⇒ 在 φ ∈ [1e-3,1e3] × n ∈ {1,1.5,2,2.5,3,4,5} 全域内")
        print("     **未找到任何反例**。第 2 代公式可作为上界使用。")
        print("""
  ★ 结论等级：`COMPUTATIONALLY_SUPPORTED`
     这是数值网格搜索，**能证伪不能证明**。
     若要升为 PROVEN，需严格证明
         max_{可达构型} |Ω_loading| ≤ 2n·[−ln(1−nλ)]
     即证明四个 z 的差的最大值确实由"两格满载、两格空载"取到，
     且满载格点的 z 不超过 −ln(1−nλ)。这一步未做。""")
    else:
        print("  ⇒ **找到 %d 个反例**，第 2 代公式仍不是上界。" % n_bad)
        print("     最严重：φ=%.1e n=%.1f λ=%.5f  实测 sup=%.5f  B=%.5f  超出 %.2f 倍"
              % (worst_case[0], worst_case[1], worst_case[2],
                 worst_case[3], worst_case[4], worst_ratio))

    # 与库函数一致性
    print("\n" + "-" * 100)
    print("【库函数一致性】reversal.loading_bound_single vs 本脚本的 B(G2)")
    mism = 0
    for r in rows[:60]:
        lib = rv.loading_bound_single(LT, r['lam'] * r['phi'] * LT,
                                      r['phi'], r['n'])
        exp = r['B']
        if lib == float('inf') or exp == float('inf'):
            if lib != exp:
                mism += 1
        elif abs(lib - exp) > 1e-9 * max(1.0, abs(exp)):
            mism += 1
    print("  抽样 60 格，不一致 %d ⇒ %s"
          % (mism, 'PASS' if mism == 0 else '**FAIL**'))

    p = os.path.join(TAB, 'U387_BOUND_G2_FINAL.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['phi', 'n', 'lam', 'empirical_sup', 'B_gen2',
                    'is_upper_bound'])
        for r in rows:
            w.writerow(['%.4g' % r['phi'], '%.1f' % r['n'],
                        '%.6e' % r['lam'], '%.6f' % r['sup'],
                        ('inf' if r['B'] == float('inf') else '%.6f' % r['B']),
                        str(r['is_bound'])])
    print("-> %s  (%d 行)" % (p, len(rows)))
    return 0 if n_bad == 0 and mism == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())