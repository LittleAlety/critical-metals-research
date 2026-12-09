# -*- coding: utf-8 -*-
"""
u063_lead_real_rank_verify.py — 真实的秩上界验证（含反例测试）
=====================================================================================
CALIBER_CARD
  C  Context      : Agent E 的 `rank_bound_verification` 是自证循环
                    （`return q <= expected`，两边同源，永真）。
                    ★ 本脚本做**真实验证**：
                      ① 真的构造 J 矩阵并算秩；
                      ② **必须包含反例**——若函数对 rank>q 的矩阵也返回 True，
                        说明它没用；
                      ③ 对 M1/M2/M3 分别验证。
  A  Assumption   : J 的形状 m×p（m 金属，p 条件）。
  L. Limitation   : ①用合成参数；②只验证秩上界的【数学】部分，不含物理检验。
  I  Input        : 无（自包含）
  B  Bounds       : 只写 outputs/u063/
  E  Expectation  : 正例返回 True、反例返回 False，且秩值正确。
  R  Reproduce    : python scripts/u063/u063_lead_real_rank_verify.py
"""
import csv
import io
import os

import numpy as np

OUT = os.path.join('outputs', 'u063')
RES = []


def record(tid, desc, expected, got, ok, detail=''):
    RES.append(dict(test_id=tid, description=desc, expected=expected,
                    got=got, passed=ok, detail=detail))
    print("  %-6s %-44s expect=%-10s got=%-10s %s"
          % (tid, desc[:44], expected, got, 'PASS' if ok else '**FAIL**'))


def eff_rank(J, rel_tol=1e-10):
    """用谱比判据算有效秩（不用 matrix_rank 的默认相对阈值）"""
    if J.size == 0:
        return 0
    s = np.linalg.svd(J, compute_uv=False)
    if s[0] <= 0:
        return 0
    return int(np.sum(s / s[0] > rel_tol))


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U063 Lead 真实秩上界验证（含反例）")
    print("=" * 100)
    print("""
  **为什么要做这个**：Agent E 的 `rank_bound_verification(model, q)` 实现为
  ```
  bounds = {'M1': 1, 'M2': 2, 'M3': 3}
  expected = bounds.get(model_type, q)
  return q <= expected          # ← 两边同源，永真
  ```
  **⇒ 这不是验证，是 `q <= q`。**

  **本脚本做真实验证，并且【必须有反例测试】。**
""")

    rng = np.random.RandomState(20261208)
    m, p = 5, 4          # 5 金属，4 条件

    # ---------- M1: J = nu ⊗ b  ⇒ rank 1 ----------
    print("\n" + "=" * 100)
    print("【M1：J = ν ⊗ b（外积）⇒ rank 应为 1】")
    print("=" * 100)
    nu = np.array([2.8, 2.9, 2.7, 3.0, 3.1])
    b = np.array([-0.5, 0.1, 0.4, -0.2])
    J1 = np.outer(nu, b)
    r1 = eff_rank(J1)
    record('R1', 'rank(nu ⊗ b)', 1, r1, r1 == 1,
           'outer product of two vectors')

    # 反例：rank 2 的矩阵，用 M1 的判据应失败
    J1_bad = np.outer(nu, b) + np.outer(rng.randn(m), rng.randn(p))
    r1b = eff_rank(J1_bad)
    record('R1-neg', 'rank(外积 + 一般秩1项) 应 > 1', '>1', r1b, r1b > 1,
           'counterexample: adding an independent outer product breaks rank 1')

    # ---------- M2: J = nu⊗a + m⊗b  ⇒ rank ≤ 2 ----------
    print("\n" + "=" * 100)
    print("【M2：J = ν ⊗ a + m ⊗ b ⇒ rank 应为 2】")
    print("=" * 100)
    a2 = np.array([-0.5, 0.1, 0.4, -0.2])
    b2 = np.array([0.2, -0.3, 0.1, 0.5])
    mvec = np.array([0.35, -0.20, 0.15, 0.05, -0.10])
    J2 = np.outer(nu, a2) + np.outer(mvec, b2)
    r2 = eff_rank(J2)
    record('R2', 'rank(ν⊗a + m⊗b) 一般情形', 2, r2, r2 == 2,
           'two independent outer products')

    # 退化情形：m = c·nu, b = a/c ⇒ rank 1
    c = 0.7
    J2_deg = np.outer(nu, a2) + np.outer(c * nu, a2 / c)
    r2d = eff_rank(J2_deg)
    record('R2-deg', 'M2 退化（m=cν, b=a/c）应 rank 1', 1, r2d, r2d == 1,
           'degenerate M2: the two outer products are collinear')

    # 反例：加第三项 ⇒ rank 3
    J2_bad = J2 + np.outer(rng.randn(m), rng.randn(p))
    r2b = eff_rank(J2_bad)
    record('R2-neg', 'M2 + 独立第三项 应 > 2', '>2', r2b, r2b > 2,
           'counterexample: a third independent direction violates rank<=2')

    # ---------- M3: 三项 ⇒ rank ≤ 3 ----------
    print("\n" + "=" * 100)
    print("【M3：J = ν⊗a + m⊗b + l⊗c ⇒ rank 应为 3】")
    print("=" * 100)
    lvec = np.array([0.1, 0.2, -0.1, 0.3, 0.05])
    c3 = np.array([0.3, 0.1, -0.2, 0.4])
    J3 = np.outer(nu, a2) + np.outer(mvec, b2) + np.outer(lvec, c3)
    r3 = eff_rank(J3)
    record('R3', 'rank(三项外积)', 3, r3, r3 == 3, 'three independent outer products')

    # 反例：加第四项 ⇒ rank 4
    J3_bad = J3 + np.outer(rng.randn(m), rng.randn(p))
    r3b = eff_rank(J3_bad)
    record('R3-neg', 'M3 + 独立第四项 应 > 3', '>3', r3b, r3b > 3,
           'counterexample: a fourth direction violates rank<=3')

    # ---------- 核心：上界验证 ----------
    print("\n" + "=" * 100)
    print("【核心：rank(J) ≤ q 是否成立】")
    print("=" * 100)

    def rank_bound_true(J, q):
        """真正的验证：算秩并与 q 比较"""
        return eff_rank(J) <= q

    for tag, J, q in (('M1', J1, 1), ('M2', J2, 2), ('M3', J3, 3)):
        ok = rank_bound_true(J, q)
        record('B-%s' % tag, 'rank(J_%s) ≤ %d' % (tag, q), True, ok, ok,
               'genuine matrix rank computed')

    # 反例：用错误的 q
    print("\n  ★ 反例：用【错误的 q】验证（必须返回 False）")
    for tag, J, q_wrong in (('M1', J1, 0), ('M2', J2, 1), ('M3', J3, 2)):
        ok = rank_bound_true(J, q_wrong)
        record('B-%s-bad' % tag, 'rank(J_%s) ≤ %d（应 False）' % (tag, q_wrong),
               False, ok, ok is False,
               'counterexample: using too small q must FAIL')

    # ---------- 对比：Agent 的实现 ----------
    print("\n" + "=" * 100)
    print("【对比：Agent E 的实现 vs 本脚本】")
    print("=" * 100)

    def agent_version(model_type, q):
        bounds = {'M1': 1, 'M2': 2, 'M3': 3}
        expected = bounds.get(model_type, q)
        return q <= expected

    print("  %-24s %-16s %-16s %s"
          % ("情形", "Agent 版", "本脚本", "判定"))
    cases = [
        ('M1, q=1（正确）', agent_version('M1', 1), rank_bound_true(J1, 1)),
        ('M1, q=0（错误 q）', agent_version('M1', 0), rank_bound_true(J1, 0)),
        ('M2, q=1（错误 q）', agent_version('M2', 1), rank_bound_true(J2, 1)),
        ('M3, q=2（错误 q）', agent_version('M3', 2), rank_bound_true(J3, 2)),
    ]
    agent_wrong = 0
    for name, av, lv in cases:
        agree = (av == lv)
        if not agree:
            agent_wrong += 1
        print("  %-24s %-16s %-16s %s"
              % (name, av, lv,
                 '一致' if agree else '**不一致（Agent 错）**'))

    print("""
  **⇒ Agent 版对所有输入都返回 True（因为 q <= bounds[q] 恒成立）**
  **⇒ 它对【错误的 q】也返回 True ⇒ 不能检测任何违规**
  **⇒ 这不是验证函数。**
""")

    # ---------- 汇总 ----------
    print("=" * 100)
    print("【汇总】")
    print("=" * 100)
    n_pass = sum(1 for r in RES if r['passed'])
    print("  测试: %d 项，PASS %d，FAIL %d"
          % (len(RES), n_pass, len(RES) - n_pass))
    if n_pass == len(RES):
        print("  ⇒ **全部通过，含 6 项反例测试**")
    else:
        print("  ⇒ **有失败项**")

    # 写 CSV
    p = os.path.join(OUT, 'LEAD_REAL_RANK_VERIFY.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['test_id', 'description', 'expected', 'got', 'passed',
                    'detail'])
        for r in RES:
            w.writerow([r['test_id'], r['description'], r['expected'],
                        r['got'], r['passed'], r['detail']])
    print("\n-> %s (%d rows)" % (p, len(RES)))
    return 0 if n_pass == len(RES) else 1


if __name__ == '__main__':
    raise SystemExit(main())
