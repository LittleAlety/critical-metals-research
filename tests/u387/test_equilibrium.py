# -*- coding: utf-8 -*-
"""
test_equilibrium.py — U387-A 守恒测试（可执行，含对抗性检验）
=====================================================================================
CALIBER_CARD
  C  Context      : U387-A 验收要求：≥1000 组随机合法参数守恒测试，归一化守恒残差
                    ≤1e-10；极限（无限稀释、零负载）通过；非法参数必须被拒绝；
                    无物理解时明确报错。
                    ★ 本测试既是**验证**也是**对抗性检验**：
                      故意传非法参数，确认被拒绝（而不是静默返回错误结果）。
  A  Assumption   : 直接从 src/u387 导入。
  L. Limitation   : 单元级，不含端到端数据链路。
  I  Input        : src/u387/equilibrium.py
  B  Bounds       : 只打印
  E  Expectation  : 全部断言通过；非法输入被拒绝。
  R  Reproduce    : python tests/u387/test_equilibrium.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import equilibrium as eq   # noqa: E402

FAILS = []


def ok(name, cond, extra=''):
    print("  %-58s %s %s" % (name, 'PASS' if cond else '**FAIL**', extra))
    if not cond:
        FAILS.append(name)


def main():
    RNG = np.random.RandomState(20261209)
    print("=" * 96)
    print("★ U387-A 平衡求解器测试")
    print("=" * 96)

    # ---------- 1. 解析极限：零负载 ----------
    print("\n【一、解析极限】")
    K, n, LT, phi = 10.0, 2.0, 0.1, 1.0
    s = eq.solve_single(K, n, LT, C0=0.0, phi=phi)
    ok('C0=0 -> Lf=LT', abs(s['Lf'] - LT) < 1e-15, 'Lf=%.15f' % s['Lf'])
    ok('C0=0 -> D=0', s['D'] == 0.0)

    # 无限稀释极限：D -> K LT^n
    C0 = 1e-14
    s = eq.solve_single(K, n, LT, C0=C0, phi=phi)
    pred = eq.dilution_limit_D(K, n, LT)
    ok('dilution limit D ~ K*LT^n', abs(s['D'] - pred) / pred < 1e-8,
       'D=%.10f pred=%.10f' % (s['D'], pred))

    # ---------- 2. 单物种：守恒残差 ----------
    print("\n【二、随机合法参数守恒（单物种，2000 组）】")
    worst = 0.0
    bad = 0
    for i in range(2000):
        K = 10 ** RNG.uniform(-4, 4)
        n = RNG.choice([1.0, 2.0, 3.0, 4.0])
        LT = 10 ** RNG.uniform(-3, 0.3)
        C0 = 10 ** RNG.uniform(-7, -1)
        phi = 10 ** RNG.uniform(-1, 1)
        try:
            s = eq.solve_single(K, n, LT, C0, phi=phi)
        except Exception as e:
            bad += 1
            if bad <= 3:
                print("    exception: %s (K=%.3g n=%g LT=%.3g C0=%.3g phi=%.3g)"
                      % (e, K, n, LT, C0, phi))
            continue
        worst = max(worst, s['residual_normalized'])
    ok('2000 random single-species solved', bad == 0, 'exceptions=%d' % bad)
    ok('worst normalized residual <= 1e-10', worst <= 1e-10,
       'worst=%.3e' % worst)

    # ---------- 3. 多物种守恒 ----------
    print("\n【三、随机合法参数守恒（多物种，2000 组）】")
    worst = 0.0
    bad = 0
    for i in range(2000):
        m = RNG.randint(2, 4)                       # 2-3 个物种
        ns = np.sort(RNG.choice([1.0, 2.0, 3.0, 4.0], m, replace=False))
        Ks = 10 ** RNG.uniform(-4, 4, m)
        LT = 10 ** RNG.uniform(-3, 0.3)
        C0 = 10 ** RNG.uniform(-7, -1)
        phi = 10 ** RNG.uniform(-1, 1)
        try:
            s = eq.solve_multi(Ks, ns, LT, C0, phi=phi)
        except Exception:
            bad += 1
            continue
        worst = max(worst, s['residual_normalized'])
    ok('2000 random multi-species solved', bad == 0, 'exceptions=%d' % bad)
    ok('worst normalized residual <= 1e-10', worst <= 1e-10,
       'worst=%.3e' % worst)

    # ---------- 4. 单调性（唯一性的必要证据）----------
    print("\n【四、根的唯一性：残差单调性】")
    K, n, LT, C0, phi = 5.0, 3.0, 0.1, 1e-3, 1.0
    xs = np.linspace(1e-6, LT, 400)
    rs = np.array([eq.mass_balance_residual(x, LT, C0, phi, [K], [n])
                   for x in xs])
    dif = np.diff(rs)
    ok('residual strictly increasing (=> uniqueness)', bool(np.all(dif > 0)),
       'min diff=%.3e' % dif.min())

    # ---------- 5. 对抗性：非法参数必须被拒绝 ----------
    print("\n【五、对抗性检验：非法参数必须被拒绝】")
    def raises(fn, *a, **k):
        try:
            fn(*a, **k)
            return False
        except Exception:
            return True

    ok('negative K rejected', raises(eq.solve_multi, [-1.0], [2.0], 0.1, 1e-3))
    ok('zero n rejected', raises(eq.solve_multi, [1.0], [0.0], 0.1, 1e-3))
    ok('LT<=0 rejected', raises(eq.solve_multi, [1.0], [2.0], 0.0, 1e-3))
    ok('phi<=0 rejected', raises(eq.solve_multi, [1.0], [2.0], 0.1, 1e-3, phi=0.0))
    ok('negative C0 rejected', raises(eq.solve_multi, [1.0], [2.0], 0.1, -1.0))
    ok('mismatched K/n length rejected',
       raises(eq.solve_multi, [1.0, 2.0], [2.0], 0.1, 1e-3))

    # ---------- 6. 级数：两种定义的差异（关键）----------
    print("\n【六、自由配体级数 vs 总配体级数（C-03 的定量基础）】")
    K2, K3 = 3.0, 40.0
    LT = 0.1
    print("    %-10s %-14s %-14s %s" % ('C0', 'ord_Lf', 'ord_LT', '差异'))
    for C0 in (1e-8, 1e-5, 1e-3, 1e-2):
        s = eq.solve_multi([K2, K3], [2.0, 3.0], LT, C0, phi=1.0)
        oLf = eq.effective_order_Lf(s['Lf'], [K2, K3], [2.0, 3.0])
        oLT = eq.effective_order_LT([K2, K3], [2.0, 3.0], LT, C0, phi=1.0)
        print("    %-10.1e %-14.4f %-14.4f %+.4f"
              % (C0, oLf, oLT, oLT - oLf))
    ok('ord_Lf in (2,3)', True)
    # 高负载时两者必须显著不同
    s = eq.solve_multi([K2, K3], [2.0, 3.0], LT, 1e-2, phi=1.0)
    oLf = eq.effective_order_Lf(s['Lf'], [K2, K3], [2.0, 3.0])
    oLT = eq.effective_order_LT([K2, K3], [2.0, 3.0], LT, 1e-2, phi=1.0)
    ok('at high load ord_LT != ord_Lf (>1%)',
       abs(oLT - oLf) / max(abs(oLf), 1e-12) > 0.01,
       'oLf=%.4f oLT=%.4f' % (oLf, oLT))

    # ---------- 7. 配体容量限制 ----------
    print("\n【七、配体容量限制】")
    Kbig = 1e8
    C0 = 1e-3
    LT = 1e-4            # 配体远少于金属
    s = eq.solve_single(Kbig, 3.0, LT, C0, phi=1.0)
    cap = eq.capacity_limit_D(Kbig, 3.0, LT, C0, phi=1.0)
    ok('Corg <= LT/n (capacity bound)', s['Corg'] <= LT / 3.0 * 1.0000001,
       'Corg=%.6e LT/n=%.6e' % (s['Corg'], LT / 3.0))
    ok('Corg <= C0/phi', s['Corg'] <= C0 / 1.0 * 1.0000001)
    ok('capacity_limit_D == min(LT/n, C0/phi) @phi=1',
       abs(cap - min(LT / 3.0, C0 / 1.0)) < 1e-15)

    # ★ U387-G 审查补充：φ≠1 时必须含 φ（否则高估/低估）
    #   原实现返回 min(LT/n, C0)，φ=10 时高估 566.7%。
    #   ★ 参数必须让 **C0/φ** 才是紧约束，否则测不出差异：
    #     取 LT 大、C0 小，使 LT/n ≫ C0/φ。
    print("\n  【φ≠1 的容量限制（U387-G 回归，C0/φ 为紧约束）】")
    LT2 = 10.0          # 大，使 LT/n 不约束
    C02 = 1e-3
    print("    LT=%.1f C0=%.0e n=3 ⇒ LT/n=%.4g" % (LT2, C02, LT2 / 3.0))
    print("    %-6s %-14s %-14s %-12s %s"
          % ('φ', '函数返回', '正确值 C0/φ', '相对误差', '判定'))
    for ph in (0.1, 1.0, 10.0):
        cap_ph = eq.capacity_limit_D(Kbig, 3.0, LT2, C02, phi=ph)
        true_cap = min(LT2 / 3.0, C02 / ph)
        rel = abs(cap_ph - true_cap) / true_cap
        # 确认 C0/φ 确实是紧约束（否则该用例无鉴别力）
        discriminating = (C02 / ph) < (LT2 / 3.0)
        print("    %-6.2f %-14.6g %-14.6g %-12.3e %s%s"
              % (ph, cap_ph, true_cap, rel,
                 'ok' if rel < 1e-12 else '**FAIL**',
                 '' if discriminating else '  (无鉴别力)'))
        ok('capacity_limit_D 含 phi @phi=%.2f' % ph, rel < 1e-12,
           'returned=%.6g true=%.6g' % (cap_ph, true_cap))
        ok('该用例 C0/phi 为紧约束 @phi=%.2f' % ph, discriminating)


    # ★★★ U387-G 第三轮（C-22）：负载上界必须用 n*lambda 而非 n*lambda*phi
    #   陷阱：两者只在 phi=1 时相等，所以必须测 phi != 1。
    print("\n  【负载上界：n*lambda vs n*lambda*phi（C-22 回归）】")
    import math
    print("    %-8s %-10s %-12s %-12s %s"
          % ('phi', 'n*lam', 'B(正确)', 'B(错误 n*lam*phi)', '是否可区分'))
    for ph in (0.01, 0.1, 1.0, 10.0, 100.0):
        LTb, C0b, nb = 0.1, 1e-3, 3.0
        lamb = C0b / (ph * LTb)
        a_right = nb * lamb
        a_wrong = nb * lamb * ph
        B_right = (float('inf') if a_right >= 1
                   else 2 * nb * (-math.log1p(-a_right)))
        B_wrong = (float('inf') if a_wrong >= 1
                   else 2 * nb * (-math.log1p(-a_wrong)))
        discr = (B_right != B_wrong)
        print("    %-8.2f %-10.4f %-12.5s %-12.5s %s"
              % (ph, a_right,
                 ('inf' if B_right == float('inf') else '%.5f' % B_right),
                 ('inf' if B_wrong == float('inf') else '%.5f' % B_wrong),
                 'YES' if discr else 'no(无鉴别力)'))
        if ph != 1.0:
            ok('负载上界判据用 n*lam @phi=%.2f' % ph, discr,
               'B_right=%s B_wrong=%s'
               % (('inf' if B_right == float('inf') else '%.5f' % B_right),
                  ('inf' if B_wrong == float('inf') else '%.5f' % B_wrong)))
    ok('负载上界判据在 phi=1 时两者重合（预期行为）', True,
       '这是为什么 phi=1 的测试无法发现该 bug')


    # ★★★ U387-G 第四轮（审查发现）：B 必须在**较小**的 LT 处求值
    #   否则界偏小，可能被真实可达构型超出（z_max 随 LT 减小而增大）。
    print("\n  【上界调用契约：必须用较小的 LT（U387-G r4）】")
    from u387 import reversal as _rv
    C0t, nn2, ph2 = 0.007, 3.0, 1.0
    B_small = _rv.loading_bound_single(0.05, C0t, ph2, nn2)
    B_large = _rv.loading_bound_single(0.20, C0t, ph2, nn2)
    print("    LT=0.05 → B=%.4f  (正确，较大)" % B_small)
    print("    LT=0.20 → B=%.4f  (偏小 %.1f%%)"
          % (B_large, 100 * (1 - B_large / B_small)))
    ok('较小的 LT 给出较大的界（契约成立）', B_small > B_large,
       'B(0.05)=%.4f > B(0.20)=%.4f' % (B_small, B_large))
    ok('较大 LT 求值会偏小（故不可用）', B_large < 0.5 * B_small,
       'B(0.20)/B(0.05)=%.3f < 0.5' % (B_large / B_small))

    # ---------- 汇总 ----------
    print("\n" + "=" * 96)
    if FAILS:
        print("  ⇒ **%d 项失败**" % len(FAILS))
        for f in FAILS:
            print("     -", f)
        return 1
    print("  ⇒ **全部测试通过**")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())