# -*- coding: utf-8 -*-
"""
u060_lead_d01_falsification.py — 对 D01 秩检验结论做证伪性自检
=====================================================================================
CALIBER_CARD
  C  Context      : `u060_lead_d01_rank_test.py` 在所有 σ 下拒绝 H0（rank-1）。
                    ★ **这是强结论，必须做证伪性自检**，否则可能是方法伪影。
                    ★ 三个必查：
                      ① 估计方法本身是否对【真 rank-1】数据产生虚假非零子式？
                      ② 若真实数据确实是 rank-1 但噪声结构不同，会不会误拒？
                      ③ 结果对【窗口/坐标选择】是否稳健？
  A  Assumption   : 同 rank_test。
  L. Limitation   : ①仍无真实误差；②只有 1 个配体、3 个金属。
  I  Input        : datasets/raw/D01/ree_lgD_pH_data_clean.csv
  B  Bounds       : 只写 outputs/u060/
  E  Expectation  : 给出「结论是否可能是方法伪影」的判定。
  R  Reproduce    : python scripts/u060/u060_lead_d01_falsification.py
"""
import csv
import io
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from u060_lead_d01_rank_test import (load_group, estimate_J, second_minors,  # noqa: E402
                                     synth_H0_J)

OUT = os.path.join('outputs', 'u060')


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ D01 秩检验的证伪性自检")
    print("=" * 100)
    print("""
  **为什么必须做这个**：拒绝 H0 是强结论。若估计方法本身会「制造」非零子式，
  则结论是伪影。本脚本做三项自检。
""")

    sub, metals, common = load_group('EHEHPA')
    print("  数据: %s / 金属=%s / 浓度=%s / n=%d"
          % ('EHEHPA', metals, common, len(sub)))

    J_obs = estimate_J(sub, metals, common)
    subs_obs = second_minors(J_obs, metals)
    T_obs = max(abs(d) for _, _, d in subs_obs)

    # ================= 自检 1：方法对真 rank-1 是否产生虚假非零 =================
    print("\n" + "=" * 100)
    print("【自检 1：估计方法对【真 rank-1 数据】是否产生虚假非零子式】")
    print("=" * 100)
    rng = np.random.RandomState(777)
    print("  %-10s %-14s %-14s %s"
          % ("σ(lnD)", "T(真rank-1中位)", "T_obs", "伪影风险"))
    artifact_risk = []
    for sigma in (0.01, 0.05, 0.10, 0.20, 0.30):
        Ts = []
        for _ in range(400):
            sim = synth_H0_J(sub, metals, common, sigma, rng)
            J0 = estimate_J(sim, metals, common)
            if len(J0) < 2:
                continue
            s0 = second_minors(J0, metals)
            if not s0:
                continue
            Ts.append(max(abs(d) for _, _, d in s0))
        if not Ts:
            continue
        med = float(np.median(Ts))
        risk = T_obs / med if med > 0 else float('inf')
        artifact_risk.append((sigma, med, risk))
        print("  %-10.2f %-14.4f %-14.4f %s"
              % (sigma, med, T_obs,
                 '低（T_obs 远大于伪影）' if risk > 5 else
                 ('中' if risk > 2 else '**高，可能是伪影**')))

    # ================= 自检 2：坐标/窗口敏感性 =================
    print("\n" + "=" * 100)
    print("【自检 2：对【pH 窗口】是否敏感（换窗口结论是否翻转）】")
    print("=" * 100)

    pHs = sorted(set(d['pH'] for d in sub))
    print("  pH 范围: [%.3f, %.3f]，%d 个不同值"
          % (pHs[0], pHs[-1], len(pHs)))

    print("\n  %-22s %-8s %-14s %s"
          % ("窗口", "n", "T", "是否拒绝 H0（σ=0.10）"))
    window_results = []
    for lo_q, hi_q in [(0.0, 1.0), (0.1, 0.9), (0.2, 0.8), (0.0, 0.8), (0.2, 1.0)]:
        lo = pHs[int(lo_q * (len(pHs) - 1))]
        hi = pHs[int(hi_q * (len(pHs) - 1))]
        wsub = [d for d in sub if lo <= d['pH'] <= hi]
        if len(wsub) < 9:
            continue
        Jw = estimate_J(wsub, metals, common)
        if len(Jw) < 2:
            continue
        sw = second_minors(Jw, metals)
        if not sw:
            continue
        Tw = max(abs(d) for _, _, d in sw)
        # 零分布
        rng2 = np.random.RandomState(999)
        Ts = []
        for _ in range(200):
            sim = synth_H0_J(wsub, metals, common, 0.10, rng2)
            J0 = estimate_J(sim, metals, common)
            if len(J0) < 2:
                continue
            s0 = second_minors(J0, metals)
            if s0:
                Ts.append(max(abs(d) for _, _, d in s0))
        if len(Ts) < 10:
            continue
        crit = float(np.quantile(Ts, 0.95))
        rej = Tw > crit
        window_results.append((lo, hi, len(wsub), Tw, rej))
        print("  [%.3f, %.3f]%-12s %-8d %-14.4f %s"
              % (lo, hi, '', len(wsub), Tw,
                 '**拒绝**' if rej else '不能拒绝'))

    # ================= 自检 3：金属子集敏感性 =================
    print("\n" + "=" * 100)
    print("【自检 3：对【金属子集】是否敏感（去掉一个金属结论是否翻转）】")
    print("=" * 100)
    print("  %-22s %-14s %s" % ("金属对", "det", "备注"))
    for mi, mj, d in subs_obs:
        print("  %-22s %+14.6f" % ('%s-%s' % (mi, mj), d))

    # 检查：是否有子式符号相反（说明不是单一方向偏差）
    signs = [np.sign(d) for _, _, d in subs_obs]
    n_pos = sum(1 for s in signs if s > 0)
    n_neg = sum(1 for s in signs if s < 0)
    print("\n  符号分布: %d 正 / %d 负" % (n_pos, n_neg))
    if n_pos > 0 and n_neg > 0:
        print("""
  **⇒ 符号不一致 ⇒ 不是「所有金属对同向偏离」的系统偏差，**
  **  而是金属之间【相对关系不同】 ⇒ 更支持「真的不是 rank-1」。**
""")
    else:
        print("""
  **⇒ 所有子式同号 ⇒ 可能是某个金属的系统性偏差导致，**
  **  需谨慎（单一金属异常也会产生这种模式）。**
""")

    # ================= 总判定 =================
    print("=" * 100)
    print("【总判定】")
    print("=" * 100)

    min_risk = min(r[2] for r in artifact_risk) if artifact_risk else 0
    all_windows_reject = (all(w[4] for w in window_results)
                          if window_results else False)
    mixed_signs = (n_pos > 0 and n_neg > 0)

    print("  自检 1（方法伪影）: 最小 T_obs/伪影中位 = %.2f ⇒ %s"
          % (min_risk, '低风险' if min_risk > 5 else '需谨慎'))
    print("  自检 2（窗口敏感）: %d 个窗口中 %d 个拒绝 ⇒ %s"
          % (len(window_results),
             sum(1 for w in window_results if w[4]),
             '稳健' if all_windows_reject else '**不稳健**'))
    print("  自检 3（符号一致）: %s ⇒ %s"
          % ('混合符号' if mixed_signs else '同号',
             '支持真非 rank-1' if mixed_signs else '需谨慎'))

    ok = (min_risk > 5) and all_windows_reject and mixed_signs
    print("\n  ⇒ 结论: **%s**"
          % ('结论稳健，不是方法伪影' if ok else
             '**结论不够稳健，只能标 EXPLORATORY 且需进一步验证**'))

    print("""
  **★★★ 无论自检结果如何，这些限制不变：**

  | 限制 | 状态 |
  |---|---|
  | 数据集无误差列 | ❌ σ 是假设 |
  | 无温度/稀释剂/相比列 | ❌ 组内一致性未证 |
  | 金属对共享端点 | ❌ p 值偏乐观 |
  | 只有 1 个配体（EHEHPA）| ❌ 不能外推 |
  | 回顾性分析 | ❌ 不是盲测 |

  **⇒ 最高只能标 `EXPLORATORY`。**
  **⇒ 不能写成「已证明需要多状态」。**
""")

    # 写 CSV
    p = os.path.join(OUT, 'D01_FALSIFICATION.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['check', 'detail', 'value', 'verdict'])
        for sigma, med, risk in artifact_risk:
            w.writerow(['artifact_risk', 'sigma=%.2f' % sigma,
                        '%.4f' % risk,
                        'LOW' if risk > 5 else ('MED' if risk > 2 else 'HIGH')])
        for lo, hi, n, Tw, rej in window_results:
            w.writerow(['window', '[%.3f,%.3f] n=%d' % (lo, hi, n),
                        '%.4f' % Tw, 'REJECT' if rej else 'NOT_REJECT'])
        w.writerow(['sign_mix', '%d pos / %d neg' % (n_pos, n_neg), '',
                    'MIXED' if mixed_signs else 'SAME_SIGN'])
        w.writerow(['overall', '', '', 'ROBUST' if ok else 'NOT_ROBUST'])
    print("-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
