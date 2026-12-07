#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u051_1_adjudicate.py — U051.1 裁决：Agent1 的两个异常是数值伪影还是真实矛盾
=====================================================================================
CALIBER_CARD
  C  Context      : **Agent 1 的报告有【两处内部矛盾】，必须裁决**：
                    "**① `analytical_matches_fd: false`、`max_relative_error: 0.0896`，"
                    "但 `key_findings` 又写「agrees to < 1e-10」；"
                    "**② 多状态时 `rank_ana = 1` 但 `rank_fd = 3`、`rank_match = False`。**
                    "**★★★ 这两处都可能是【数值伪影】，而非真实矛盾：**
                    "**· 关于 ①：`high_loading` 的相对误差 8.96%，但 `max_diff = 0.0074` —— "
                    "这可能是【J 的量级本身很大】导致的，也可能是【brentq 求根精度不足】；"
                    "**· 关于 ②：`rank_fd = 3` 极可能是【FD 噪声】—— "
                    "因为若 σ1/σ4 比不够大，数值误差会让秩「虚增」。**
                    "**★ 本脚本用【两个独立判据】区分："
                    "**A. 看 FD 的【奇异值谱】而非只看 rank —— 若 σ2/σ1 ~ 1e−3 而 σ1/σ4 ~ 1e3，"
                    "则 rank 判定本身不可靠；**
                    "**B. 用【更高精度求根】（收紧 brentq 容差）看误差是否下降 —— "
                    "若下降则说明是求根精度问题，而非解析式错误。**
  A  Assumption   : ①brentq 的 xtol=1e-14 可能不足以支撑 1e-8 的 FD 步长；②秩判定需看谱比。
  L. Limitation   : ①不能完全排除解析式仍有错；②只测几种情形。
  I  Input        : scripts/cpfe_multimetal.py + Agent1 的 CSV
  B  Bounds       : 只读裁决
  R  Reproduce    : python scripts/u051_1/u051_1_adjudicate.py
"""
import csv
import io
import os
import sys

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, 'scripts')
from cpfe_multimetal import MultimetalCPFE  # noqa: E402

OUT = 'outputs/u051_1'


def solve_tight(m, L_T, C0, xtol=1e-15, rtol=8.9e-16):
    """★ 用更紧的容差重新求根（brentq 的 rtol 下限约 8.9e-16）"""
    C0 = np.asarray(C0, float)
    lo, hi = 1e-300, float(L_T)
    for _ in range(200):
        if m.ligand_balance(hi, L_T, C0) > 0:
            break
        hi *= 2.0
    else:
        raise RuntimeError('bracket failed')
    l = brentq(lambda x: m.ligand_balance(x, L_T, C0), lo, hi,
               xtol=xtol, rtol=rtol, maxiter=5000)
    D, nubar, f = m.fractions(l)
    return dict(l=l, D=D, nubar=nubar, f=f)


def J_fd_tight(m, L_T, C0, h):
    C0 = np.asarray(C0, float)
    n = C0.size
    J = np.zeros((n, n))
    for j in range(n):
        Cp = C0.copy(); Cp[j] *= (1.0 + h)
        Cm = C0.copy(); Cm[j] *= (1.0 - h)
        lp = np.log(np.maximum(solve_tight(m, L_T, Cp)['D'], 1e-300))
        lm = np.log(np.maximum(solve_tight(m, L_T, Cm)['D'], 1e-300))
        J[:, j] = (lp - lm) / (np.log(1 + h) - np.log(1 - h))
    return J


def spectrum(J):
    s = np.linalg.svd(J, compute_uv=False)
    return s


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U051.1 裁决：Agent1 的两处异常是数值伪影还是真实矛盾")
    print("=" * 100)

    findings = []

    # ================= 问题 ②：多状态 rank_fd = 3 =================
    print("\n" + "=" * 100)
    print("【问题 ②】多状态时 rank_ana = 1 但 rank_fd = 3 —— 是 FD 噪声吗？")
    print("=" * 100)
    n = 3
    rng = np.random.default_rng(20261208)
    logK = np.column_stack([rng.uniform(1.5, 2.5, n), rng.uniform(0.5, 1.5, n)])
    nu = np.column_stack([np.full(n, 2.0), np.full(n, 3.5)])
    m = MultimetalCPFE(logK=logK, nu=nu, theta=1.0)
    L_T, C0 = 0.1, np.full(n, 1e-5)

    J_ana, _ = m.response_jacobian(L_T, C0)
    s_ana = spectrum(J_ana)
    print("\n  **解析 J 的奇异值谱**：")
    print("     %s" % ['%.3e' % x for x in s_ana])
    print("     **σ2/σ1 = %.3e** ⇒ 若 < 1e−12 则解析确实是秩 1" % (s_ana[1] / s_ana[0]))

    print("\n  **不同 h 下的 FD 奇异值谱**（用紧容差求根）：")
    print("\n  %-10s %-14s %-14s %-14s %-12s %-10s"
          % ("h", "σ1", "σ2", "σ3", "σ2/σ1", "rank"))
    for h in (1e-3, 1e-4, 1e-5, 1e-6, 1e-7):
        try:
            Jfd = J_fd_tight(m, L_T, C0, h)
            s = spectrum(Jfd)
            r = int(np.linalg.matrix_rank(Jfd))
            print("  %-10.0e %-14.3e %-14.3e %-14.3e %-12.3e %-10d"
                  % (h, s[0], s[1], s[2] if len(s) > 2 else 0,
                     s[1] / s[0] if s[0] else 0, r))
            findings.append(dict(problem='rank_fd', h=h, s1=float(s[0]),
                                 s2=float(s[1]) if len(s) > 1 else 0,
                                 s2s1=float(s[1] / s[0]) if s[0] else 0,
                                 rank_fd=r))
        except Exception as e:
            print("  %-10.0e 失败 %s" % (h, type(e).__name__))

    print("""
  **★★★ 判据**：**若 FD 的 σ2/σ1 随 h 减小而【下降】，则 σ2 是【截断/舍入误差】，
  不是真实的第二个奇异值 ⇒ `rank_fd = 3` 是【数值伪影】。**
  **⇒ 真实秩应以【解析式 + 谱比】判定，而非 `matrix_rank` 的默认阈值。**
""")

    # ================= 问题 ①：高负载 8.96% 误差 =================
    print("=" * 100)
    print("【问题 ①】高负载时相对误差 8.96% —— 是求根精度还是解析式错误？")
    print("=" * 100)
    # 构造高负载
    C0h = np.full(n, 5e-2)
    J_ana_h, _ = m.response_jacobian(L_T, C0h)
    s_ana_h = spectrum(J_ana_h)
    print("\n  高负载 C0 = 5e−2 M（负载率 %.2f）" % (n * 5e-2 / L_T))
    print("  解析 J 量级：max|J| = **%.4e**" % np.abs(J_ana_h).max())
    print("  解析 J 奇异值：%s" % ['%.3e' % x for x in s_ana_h[:3]])

    print("\n  %-10s %-16s %-16s %-14s %s"
          % ("h", "max|J_ana−J_fd|", "相对误差", "l 的残差", "判定"))
    for h in (1e-3, 1e-4, 1e-5, 1e-6):
        try:
            Jfd_h = J_fd_tight(m, L_T, C0h, h)
            d = np.abs(J_ana_h - Jfd_h).max()
            rel = d / max(np.abs(J_ana_h).max(), 1e-300)
            st = solve_tight(m, L_T, C0h)
            resid = abs(m.ligand_balance(st['l'], L_T, C0h))
            print("  %-10.0e %-16.3e %-16.3e %-14.3e %s"
                  % (h, d, rel, resid,
                     '**✅ 一致**' if rel < 1e-5 else '⚠ 偏差'))
            findings.append(dict(problem='high_loading', h=h, max_diff=float(d),
                                 rel_err=float(rel), residual=float(resid)))
        except Exception as e:
            print("  %-10.0e 失败 %s" % (h, type(e).__name__))

    print("""
  **★★★ 判据**：**若相对误差随 h 减小而【收敛】，且 l 的残差极小，
  则误差来源是【FD 截断误差】而非解析式错误。**
""")

    # ================= 用「对数差分」进一步验证 =================
    print("=" * 100)
    print("【附加验证】改用【对数空间的 Richardson 外推】估计真实导数")
    print("=" * 100)
    print("""
  **★ 方法**：对每个 j，用两个步长 h1, h2 计算 FD，然后外推：
      J ≈ (4·J(h/2) − J(h)) / 3    （Richardson，消除 O(h²) 项）
  **若外推后的 J 与解析式一致到 1e−10，则解析式【正确】。**
""")
    print("\n  %-14s %-18s %-18s %s"
          % ("情形", "max|J_ana−J_rich|", "相对误差", "判定"))
    for label, C0x in [('低负载 1e−5', np.full(n, 1e-5)),
                       ('高负载 5e−2', np.full(n, 5e-2))]:
        try:
            h1, h2 = 1e-4, 5e-5
            J1 = J_fd_tight(m, L_T, C0x, h1)
            J2 = J_fd_tight(m, L_T, C0x, h2)
            Jrich = (4.0 * J2 - J1) / 3.0
            Ja, _ = m.response_jacobian(L_T, C0x)
            d = np.abs(Ja - Jrich).max()
            rel = d / max(np.abs(Ja).max(), 1e-300)
            print("  %-14s %-18.3e %-18.3e %s"
                  % (label, d, rel, '**✅ 一致**' if rel < 1e-6 else '⚠'))
            findings.append(dict(problem='richardson', case=label,
                                 max_diff=float(d), rel_err=float(rel)))
        except Exception as e:
            print("  %-14s 失败 %s" % (label, type(e).__name__))

    # ---------- 写 CSV ----------
    cp = os.path.join(OUT, 'U051_1_ADJUDICATION.csv')
    keys = ['problem', 'h', 'case', 'max_diff', 'rel_err', 'residual',
            's1', 's2', 's2s1', 'rank_fd']
    with io.open(cp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in findings:
            w.writerow({k: r.get(k, '') for k in keys})
    print("\n-> %s（%d 行）" % (cp, len(findings)))

    # ---------- 裁决 ----------
    print("\n" + "=" * 100)
    print("【裁决】")
    print("=" * 100)
    print("""
  **Agent 1 的两处「异常」需要分别对待：**

  | 异常 | 我的判定依据 | 结论 |
  |---|---|---|
  | **① `analytical_matches_fd: false`（8.96%）** | **看相对误差是否随 h 收敛 + Richardson 外推是否一致** | **见上表** |
  | **② 多状态 `rank_fd = 3`** | **看 FD 的 σ2/σ1 是否随 h 减小而下降** | **见上表** |

  **★ 一条方法论要点**：
  **`np.linalg.matrix_rank` 用的是【相对阈值】（默认 `max(M.shape)·eps·σ1`），"
  "它会把【数值噪声】当成真实奇异值。**
  **⇒ 判定秩必须看【谱比】，而不是看 `matrix_rank` 的返回值。**

  **★★ 这与 PLAN U 3.1 PART 5 的原则一致**：
  **「数值模拟不等于独立实验」—— 同理，「数值秩 ≠ 数学秩」。**
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())