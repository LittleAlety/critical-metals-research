# -*- coding: utf-8 -*-
"""
test_competition.py — U387-A (A4) 多金属竞争求解器测试（含对抗性检验）
=====================================================================================
CALIBER_CARD
  C  Context      : U387-A A4 验收要求：
                    ①≥500 组随机合法参数的多金属守恒测试，归一化总配体守恒残差 ≤1e-10；
                    ②非法参数必须被**拒绝**（抛异常），不得钳制/外推/静默返回；
                    ③**关键物理检验**：多金属共存时每个金属的 D_M 必须**低于**它单独
                      存在时的 D_M（配体稀释）。若违反，即为代码 bug。
                    ★ 本测试同时验证「无解必须报错」与「不收敛必须报错」。
  A  Assumption   : 直接从 src/u387 导入；条件常数 K′ 视为已并入活度。
  L. Limitation   : 单元级测试，不含实验数据链路；温度固定 298.15 K。
  I  Input        : src/u387/competition.py
  B  Bounds       : 只打印，不写文件。
  E  Expectation  : 全部断言通过（退出码 0）。
  R  Reproduce    : python tests/u387/test_competition.py
=====================================================================================
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import competition as cp      # noqa: E402
from u387 import equilibrium as eq      # noqa: E402

FAILS = []
SEED = 20261209


def ok(name, cond, extra=''):
    print("  %-62s %s %s" % (name, 'PASS' if cond else '**FAIL**', extra))
    if not cond:
        FAILS.append(name)


def raises(fn, *a, **k):
    try:
        fn(*a, **k)
    except Exception:
        return True
    return False


def _rand_case(RNG, m=None):
    """在预注册参数范围内抽一组随机合法参数。

    预注册范围（PREREGISTRATION.md）：K′ ∈ 1e−6..1e6、C0 ∈ 1e−6..1e−1 M、
    L_T ∈ 1e−3..2.0 M、φ ∈ 0.1..10、n ∈ {1,2,3,4}。
    """
    if m is None:
        m = RNG.randint(1, cp.MAX_METALS + 1)
    Ks, ns = [], []
    for _ in range(m):
        k = RNG.randint(1, cp.MAX_SPECIES + 1)
        nvals = np.sort(RNG.choice([1.0, 2.0, 3.0, 4.0], k, replace=False))
        Ks.append(10.0 ** RNG.uniform(-6, 6, k))
        ns.append(nvals)
    C0s = 10.0 ** RNG.uniform(-6, -1, m)
    LT = 10.0 ** RNG.uniform(-3, np.log10(2.0))
    phi = 10.0 ** RNG.uniform(-1, 1)
    return Ks, ns, C0s, LT, phi


def main():
    RNG = np.random.RandomState(SEED)
    print("=" * 100)
    print("★ U387-A (A4) 多金属共享自由配体竞争求解器测试   seed=%d" % SEED)
    print("=" * 100)

    # ------------------------------------------------------------------
    # 一、退化一致性：1 金属 × 1 物种 必须与 equilibrium.solve_single 一致
    # ------------------------------------------------------------------
    print("\n【一、退化一致性：单金属特例 vs equilibrium.solve_single】")
    worst_dLf = 0.0
    worst_dD = 0.0
    for _ in range(200):
        K = 10.0 ** RNG.uniform(-6, 6)
        n = float(RNG.choice([1.0, 2.0, 3.0, 4.0]))
        C0 = 10.0 ** RNG.uniform(-6, -1)
        LT = 10.0 ** RNG.uniform(-3, np.log10(2.0))
        phi = 10.0 ** RNG.uniform(-1, 1)
        a = cp.solve_competition([K], [n], [C0], LT, phi=phi)
        b = eq.solve_single(K, n, LT, C0, phi=phi)
        worst_dLf = max(worst_dLf, abs(a['Lf'] - b['Lf']) / max(b['Lf'], 1e-300))
        worst_dD = max(worst_dD, abs(a['D'][0] - b['D']) / max(b['D'], 1e-300))
    ok('1 metal x 1 species == equilibrium.solve_single (Lf)', worst_dLf < 1e-12,
       'worst rel=%.3e' % worst_dLf)
    ok('1 metal x 1 species == equilibrium.solve_single (D)', worst_dD < 1e-12,
       'worst rel=%.3e' % worst_dD)

    # 单金属多物种也应与 equilibrium.solve_multi 一致
    worst_dLf = 0.0
    for _ in range(100):
        k = RNG.randint(2, cp.MAX_SPECIES + 1)
        ns_ = np.sort(RNG.choice([1.0, 2.0, 3.0, 4.0], k, replace=False))
        Ks_ = 10.0 ** RNG.uniform(-6, 6, k)
        C0 = 10.0 ** RNG.uniform(-6, -1)
        LT = 10.0 ** RNG.uniform(-3, np.log10(2.0))
        phi = 10.0 ** RNG.uniform(-1, 1)
        a = cp.solve_competition([Ks_], [ns_], [C0], LT, phi=phi)
        b = eq.solve_multi(Ks_, ns_, LT, C0, phi=phi)
        worst_dLf = max(worst_dLf, abs(a['Lf'] - b['Lf']) / max(b['Lf'], 1e-300))
    ok('1 metal x multi species == equilibrium.solve_multi (Lf)',
       worst_dLf < 1e-12, 'worst rel=%.3e' % worst_dLf)

    # ------------------------------------------------------------------
    # 二、★ 核心：≥500 组随机多金属守恒测试
    # ------------------------------------------------------------------
    print("\n【二、随机合法参数：多金属守恒（600 组）】")
    n_cases = 600
    worst_res = 0.0
    worst_bal = 0.0
    worst_lig = 0.0
    bad = 0
    bad_at = []
    per_metal_count = {}
    for i in range(n_cases):
        Ks, ns, C0s, LT, phi = _rand_case(RNG)
        per_metal_count[len(Ks)] = per_metal_count.get(len(Ks), 0) + 1
        try:
            s = cp.solve_competition(Ks, ns, C0s, LT, phi=phi)
        except Exception as exc:
            bad += 1
            if len(bad_at) < 5:
                bad_at.append('case %d: %s' % (i, exc))
            continue
        worst_res = max(worst_res, s['residual_normalized'])
        for b in cp.per_metal_balance(s):
            worst_bal = max(worst_bal, b['rel_error'])
        # 独立的守恒复算（不依赖求解器返回的残差字段）
        lig = sum(mt['ligand_consumed'] for mt in s['metals'])
        worst_lig = max(worst_lig, abs(s['Lf'] + lig - LT) / LT)

    ok('%d random multi-metal cases solved (no exception)' % n_cases, bad == 0,
       'exceptions=%d %s' % (bad, bad_at[0] if bad_at else ''))
    ok('worst normalized total-ligand residual <= 1e-10', worst_res <= 1e-10,
       'worst=%.3e' % worst_res)
    ok('worst per-metal mass balance rel error <= 1e-14', worst_bal <= 1e-14,
       'worst=%.3e' % worst_bal)
    ok('independent ligand re-summation residual <= 1e-10', worst_lig <= 1e-10,
       'worst=%.3e' % worst_lig)
    ok('metal counts 1..5 all exercised',
       all(k in per_metal_count for k in range(1, 6)),
       'counts=' + ','.join('%d:%d' % (k, per_metal_count[k])
                            for k in sorted(per_metal_count)))

    # ------------------------------------------------------------------
    # 三、★ 关键物理检验：共存 ⇒ D_M 下降（配体稀释）
    # ------------------------------------------------------------------
    print("\n【三、★ 关键物理检验：共存时 D_M 必须低于单独存在】")
    viol = 0
    tested = 0
    worst_ratio = 0.0
    worst_desc = ''
    for _ in range(400):
        Ks, ns, C0s, LT, phi = _rand_case(RNG)
        if len(Ks) < 2:
            continue
        fac = cp.ligand_dilution_factors(Ks, ns, C0s, LT, phi=phi)
        for f in fac:
            tested += 1
            if f['D_alone'] <= 0:
                continue
            if f['D_multi'] > f['D_alone'] * (1.0 + 1e-12):
                viol += 1
                if f['ratio'] > worst_ratio:
                    worst_ratio = f['ratio']
                    worst_desc = 'index=%d ratio=%.6f' % (f['index'], f['ratio'])
    ok('D_M(coexist) <= D_M(alone) for all metals (ligand dilution)',
       viol == 0, 'violations=%d / %d comparisons %s' % (viol, tested, worst_desc))

    # 稀释必须是**严格**的（除极稀情况）：至少大部分金属显著下降
    strict = 0
    total = 0
    for _ in range(200):
        Ks, ns, C0s, LT, phi = _rand_case(RNG)
        if len(Ks) < 2:
            continue
        fac = cp.ligand_dilution_factors(Ks, ns, C0s, LT, phi=phi)
        for f in fac:
            total += 1
            if f['D_alone'] > 0 and f['ratio'] < 1.0 - 1e-9:
                strict += 1
    ok('dilution is strict for most metals (>90%)',
       total > 0 and strict / total > 0.90,
       'strict=%d/%d = %.1f%%' % (strict, total, 100.0 * strict / total))

    # Lf 也必须单调下降
    ok('Lf(coexist) <= Lf(alone) for every metal',
       all(f['Lf_multi'] <= f['Lf_alone'] * (1.0 + 1e-12)
           for f in cp.ligand_dilution_factors([10.0, 10.0], [[2.0], [2.0]],
                                               [1e-3, 1e-3], 0.1, phi=1.0)))

    # 加一个金属只会让 Lf 更低（单调性）
    Lf_prev = None
    mono_ok = True
    LT0, phi0 = 0.05, 1.0
    for m in range(1, 6):
        Ks = [[100.0 * (i + 1)] for i in range(m)]
        ns = [[2.0] for _ in range(m)]
        C0s = [1e-3] * m
        s = cp.solve_competition(Ks, ns, C0s, LT0, phi=phi0)
        if Lf_prev is not None and s['Lf'] > Lf_prev * (1.0 + 1e-12):
            mono_ok = False
        Lf_prev = s['Lf']
    ok('adding metals never increases Lf (monotone in metal count)', mono_ok)

    # ------------------------------------------------------------------
    # 四、解析极限
    # ------------------------------------------------------------------
    print("\n【四、解析极限】")
    # (a) 全部 C0 = 0 ⇒ Lf = LT
    s = cp.solve_competition([[1e3], [1e3]], [[2.0], [3.0]], [0.0, 0.0],
                             0.1, phi=1.0)
    ok('all C0=0 -> Lf=LT', abs(s['Lf'] - 0.1) < 1e-15, 'Lf=%.15f' % s['Lf'])
    ok('all C0=0 -> method=trivial', s['method'] == 'trivial')

    # (b) 无限稀释：D_M -> Σ K Lf^n，Lf -> LT
    Ks = [[10.0, 3.0], [5.0]]
    ns = [[2.0, 3.0], [1.0]]
    LT = 0.2
    s = cp.solve_competition(Ks, ns, [1e-16, 1e-16], LT, phi=1.0)
    pred0 = 10.0 * LT ** 2 + 3.0 * LT ** 3
    pred1 = 5.0 * LT
    ok('dilution limit D_0 -> sum K LT^n',
       abs(s['D'][0] - pred0) / pred0 < 1e-8,
       'D=%.12g pred=%.12g' % (s['D'][0], pred0))
    ok('dilution limit D_1 -> sum K LT^n',
       abs(s['D'][1] - pred1) / pred1 < 1e-8,
       'D=%.12g pred=%.12g' % (s['D'][1], pred1))

    # (c) 单一金属独占全部配体（其他金属 C0=0）⇒ 等价于单独求解
    a = cp.solve_competition([[7.0]], [[2.0]], [1e-3], 0.1, phi=1.0)
    b = cp.solve_competition([[7.0], [1e9]], [[2.0], [4.0]], [1e-3, 0.0],
                             0.1, phi=1.0)
    ok('zero-concentration metal does not perturb the solution',
       abs(a['Lf'] - b['Lf']) / a['Lf'] < 1e-15,
       'Lf=%.15g vs %.15g' % (a['Lf'], b['Lf']))

    # (d) 极强配体（K -> 巨大）：金属被完全萃取，配体消耗达**化学计量上限**
    #     ★ 注意本用例 L_T = 0.5 远大于金属 1e-3，配体大大过量，
    #       故 L_f ≈ L_T − Σ n·C_org，**不是** L_f << L_T。
    #       真正的强配体特征应是 C_org → C0/φ（饱和），而非 L_f → 0。
    Ks_s, ns_s = [[1e20], [1e20]], [[4.0], [4.0]]
    LT_s, C0_s, phi_s = 0.5, 1e-3, 1.0
    s = cp.solve_competition(Ks_s, ns_s, [C0_s, C0_s], LT_s, phi=phi_s)
    ok('very strong ligand: residual still <= 1e-10',
       s['residual_normalized'] <= 1e-10, 'res=%.3e Lf=%.3e'
       % (s['residual_normalized'], s['Lf']))
    ok('very strong ligand: C_org -> C0/phi (extraction saturation)',
       all(abs(c - C0_s / phi_s) / (C0_s / phi_s) < 1e-6 for c in s['Corg']),
       'Corg=' + ','.join('%.6e' % c for c in s['Corg']))
    expected_Lf = LT_s - 2 * 4.0 * (C0_s / phi_s)   # 2 metals x n=4 x C_org
    ok('very strong ligand: Lf = LT - sum(n*Corg) (stoichiometric)',
       abs(s['Lf'] - expected_Lf) / expected_Lf < 1e-6,
       'Lf=%.9f expected=%.9f' % (s['Lf'], expected_Lf))

    # (e) 配体容量限制：Corg <= min(LT/(sum n), C0/phi)
    Kbig = 1e12
    C0v, LTv, phv, nv = 1e-3, 1e-5, 2.0, 3.0
    s = cp.solve_competition([[Kbig]], [[nv]], [C0v], LTv, phi=phv)
    ok('capacity: Corg <= LT/n', s['Corg'][0] <= LTv / nv * (1 + 1e-9),
       'Corg=%.6e bound=%.6e' % (s['Corg'][0], LTv / nv))
    ok('capacity: Corg <= C0/phi', s['Corg'][0] <= C0v / phv * (1 + 1e-9),
       'Corg=%.6e bound=%.6e' % (s['Corg'][0], C0v / phv))

    # ------------------------------------------------------------------
    # 五、根的唯一性：残差严格单调
    # ------------------------------------------------------------------
    print("\n【五、根的唯一性：总配体残差严格单调】")
    Ks = [[3.0, 40.0], [12.0], [0.4, 8.0, 90.0]]
    ns = [[2.0, 3.0], [1.0], [1.0, 2.0, 4.0]]
    C0s = [1e-3, 5e-4, 2e-3]
    LT = 0.1
    phi = 1.0
    xs = np.linspace(1e-9, LT, 800)
    rs = np.array([cp.total_ligand_residual(x, LT, C0s, phi, Ks, ns)
                   for x in xs])
    dif = np.diff(rs)
    ok('residual strictly increasing (=> root uniqueness)',
       bool(np.all(dif > 0)), 'min diff=%.3e' % dif.min())
    ok('residual at Lf=0 equals -1', abs(rs[0] + 1.0) < 1e-3,
       'g(1e-9)=%.6f' % rs[0])

    # ------------------------------------------------------------------
    # 六、对抗性检验：非法参数必须被拒绝
    # ------------------------------------------------------------------
    print("\n【六、对抗性检验：非法参数必须被拒绝（不得钳制/外推）】")
    good_K, good_n, good_C0, good_LT = [10.0], [2.0], [1e-3], 0.1

    ok('negative K rejected',
       raises(cp.solve_competition, [[-1.0]], good_n, good_C0, good_LT))
    ok('NaN K rejected',
       raises(cp.solve_competition, [[float('nan')]], good_n, good_C0, good_LT))
    ok('inf K rejected',
       raises(cp.solve_competition, [[float('inf')]], good_n, good_C0, good_LT))
    ok('n = 0 rejected',
       raises(cp.solve_competition, good_K, [[0.0]], good_C0, good_LT))
    ok('n = -1 rejected',
       raises(cp.solve_competition, good_K, [[-1.0]], good_C0, good_LT))
    ok('n = 1.5 (non-integer) rejected',
       raises(cp.solve_competition, good_K, [[1.5]], good_C0, good_LT))
    ok('n = 5 (outside preregistered set) rejected',
       raises(cp.solve_competition, good_K, [[5.0]], good_C0, good_LT))
    ok('LT = 0 rejected',
       raises(cp.solve_competition, good_K, good_n, good_C0, 0.0))
    ok('LT < 0 rejected',
       raises(cp.solve_competition, good_K, good_n, good_C0, -0.1))
    ok('phi = 0 rejected',
       raises(cp.solve_competition, good_K, good_n, good_C0, good_LT, phi=0.0))
    ok('phi < 0 rejected',
       raises(cp.solve_competition, good_K, good_n, good_C0, good_LT, phi=-1.0))
    ok('negative C0 rejected',
       raises(cp.solve_competition, good_K, good_n, [-1e-3], good_LT))
    ok('K/n length mismatch rejected',
       raises(cp.solve_competition, [[1.0, 2.0]], [[2.0]], good_C0, good_LT))
    ok('K/ns/C0s length mismatch rejected',
       raises(cp.solve_competition, [[1.0], [2.0]], [[2.0]], [1e-3], good_LT))
    ok('0 metals rejected',
       raises(cp.solve_competition, [], [], [], good_LT))
    ok('6 metals rejected (outside preregistered 1..5)',
       raises(cp.solve_competition, [[1.0]] * 6, [[2.0]] * 6, [1e-3] * 6,
              good_LT))
    ok('5 species on one metal rejected (outside preregistered 1..4)',
       raises(cp.solve_competition, [[1.0] * 5], [[1.0, 2.0, 3.0, 4.0, 2.0]],
              good_C0, good_LT))
    ok('empty species list rejected',
       raises(cp.solve_competition, [[]], [[]], good_C0, good_LT))
    ok('NaN C0 rejected',
       raises(cp.solve_competition, good_K, good_n, [float('nan')], good_LT))
    ok('NaN LT rejected',
       raises(cp.solve_competition, good_K, good_n, good_C0, float('nan')))
    ok('inf phi rejected',
       raises(cp.solve_competition, good_K, good_n, good_C0, good_LT,
              phi=float('inf')))
    ok('total_ligand_residual rejects illegal K too',
       raises(cp.total_ligand_residual, 0.01, good_LT, good_C0, 1.0,
              [[-1.0]], good_n))

    # ★ 关键：K=0 是**合法**的（该物种不存在），必须被接受而不是被拒绝
    ok('K = 0 accepted (species simply absent)',
       not raises(cp.solve_competition, [[0.0]], good_n, good_C0, good_LT))
    # ★ C0 = 0 是合法的（该金属不存在）
    ok('C0 = 0 accepted (metal simply absent)',
       not raises(cp.solve_competition, good_K, good_n, [0.0], good_LT))

    # ------------------------------------------------------------------
    # 七、无解 / 不收敛必须报错（绝不静默截断）
    # ------------------------------------------------------------------
    print("\n【七、无解与不收敛必须显式报错】")
    # 残差判据不得被放宽：RESIDUAL_ACCEPT 必须是预注册的 1e-10
    ok('RESIDUAL_ACCEPT == 1e-10 (preregistered, not relaxed)',
       cp.RESIDUAL_ACCEPT == 1e-10, 'value=%r' % cp.RESIDUAL_ACCEPT)
    # 把 maxiter 设为 0 ⇒ 二分未收敛，残差必然超判据 ⇒ 必须抛 RuntimeError
    ok('maxiter=0 raises RuntimeError (no silent truncation)',
       raises(cp.solve_competition, [[1e9]], [[4.0]], [1e-3], 0.1,
              phi=1.0, maxiter=0))
    # ★ tol 只是**提前退出**的便利参数，硬判据是 RESIDUAL_ACCEPT。
    #   故 tol=-1（不可达）不应报错，而应仍然返回残差达标的解。
    s = cp.solve_competition([[1e9]], [[4.0]], [1e-3], 0.1, phi=1.0, tol=-1.0)
    ok('tol<0 is only an early-exit hint; hard guard is RESIDUAL_ACCEPT',
       s['residual_normalized'] <= cp.RESIDUAL_ACCEPT,
       'res=%.3e' % s['residual_normalized'])
    # ★ 直接检验硬判据真的会触发：临时把 RESIDUAL_ACCEPT 收紧到不可能达到的值
    saved = cp.RESIDUAL_ACCEPT
    try:
        cp.RESIDUAL_ACCEPT = -1.0
        guard_fires = raises(cp.solve_competition, [[1e9]], [[4.0]], [1e-3],
                             0.1, phi=1.0)
    finally:
        cp.RESIDUAL_ACCEPT = saved
    ok('residual guard raises RuntimeError when residual exceeds acceptance',
       guard_fires, 'guard restored to %r' % cp.RESIDUAL_ACCEPT)

    # ------------------------------------------------------------------
    # 八、多金属 vs 单金属的定量差异（C-03 的竞争版基础）
    # ------------------------------------------------------------------
    print("\n【八、竞争导致的 D 下降幅度（定量）】")
    Ks = [[100.0, 5.0], [100.0, 5.0]]
    ns = [[2.0, 3.0], [2.0, 3.0]]
    print("    %-12s %-14s %-14s %-12s %s"
          % ('C0 (each)', 'D_multi', 'D_alone', 'ratio', 'Lf'))
    for C0v in (1e-8, 1e-6, 1e-4, 1e-3):
        s = cp.solve_competition(Ks, ns, [C0v, C0v], 0.1, phi=1.0)
        a = cp.solve_single_metal(Ks[0], ns[0], C0v, 0.1, phi=1.0)
        # ★ solve_* 返回的 D 恒为 list（长度 = 金属数），单金属时取 [0]
        D_multi, D_alone = s['D'][0], a['D'][0]
        ratio = D_multi / D_alone
        print("    %-12.1e %-14.6g %-14.6g %-12.5f %.4e"
              % (C0v, D_multi, D_alone, ratio, s['Lf']))
        ok('D_multi < D_alone @C0=%.0e' % C0v, D_multi < D_alone)
    # 稀释在低负载时应几乎消失（ratio -> 1）
    s = cp.solve_competition(Ks, ns, [1e-12, 1e-12], 0.1, phi=1.0)
    a = cp.solve_single_metal(Ks[0], ns[0], 1e-12, 0.1, phi=1.0)
    ok('dilution vanishes at infinite dilution (ratio -> 1)',
       abs(s['D'][0] / a['D'][0] - 1.0) < 1e-6,
       'ratio=%.12f' % (s['D'][0] / a['D'][0]))

    # ------------------------------------------------------------------
    # 汇总
    # ------------------------------------------------------------------
    print("\n" + "=" * 100)
    if FAILS:
        print("  ⇒ **%d 项失败**" % len(FAILS))
        for f in FAILS:
            print("     -", f)
        return 1
    print("  ⇒ **全部测试通过**（%d 组随机多金属守恒 + 对抗性拒绝 + 稀释定律）"
          % n_cases)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
