#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u055_minimal_system.py — U055：最小两相 Gibbs 体系（可复用模块）
=====================================================================================
CALIBER_CARD
  C  Context      : **这是 U055 的【可复用实现】，把 T1–T4 的验证逻辑固化。"
                    "**★ 关键设计决定（都是踩过坑才定下来的）："
                    "**  ① 自由度 = 3（m1a, m2a, HL），不是 7；"
                    "**  ② G 含 −RT Σn_s（因 Σν = −n ≠ 0）；"
                    "**  ③ G 含硝酸根储库项 −3RT ln[NO3]·(m1o+m2o)；"
                    "**  ④ 数值梯度用相对步长；"
                    "**  ⑤ 收敛判据三项同时满足。**
  A  Assumption   : ①理想溶液 γ = 1；②NO3 固定 3.0 M；③体积固定；④中性配合物带 3 个 NO3。
  L. Limitation   : ①高离子强度下 γ ≠ 1，定量预测不可靠；②未含动力学；
                    ③T2 只验证基线点，不证明全局唯一极小。
  I  Input        : 无（参数在 main 里设定）
  B  Bounds       : 只读
  R  Reproduce    : python scripts/u055/u055_minimal_system.py
"""
import io
import os

import numpy as np
from scipy.optimize import brentq, minimize

R_GAS = 8.314462618e-3      # kJ/(mol·K)
T_K = 298.15
RT = R_GAS * T_K


class MinimalTwoPhaseGibbs:
    """两金属 + 配体 + 质子的最小两相体系。

    反应：
        M1 + n1 L + 3 NO3  ⇌  M1L_{n1}·3NO3(org)     K1
        M2 + n2 L + 3 NO3  ⇌  M2L_{n2}·3NO3(org)     K2
        H  + L             ⇌  HL(org)                K3

    守恒：
        m1a + m1o = C1
        m2a + m2o = C2
        l + n1 m1o + n2 m2o + HL = L_T
        h + HL = H_T
    ⇒ 自由度 3，独立变量 (m1a, m2a, HL)
    """

    def __init__(self, logK1, logK2, logK3, n1, n2,
                 C1, C2, L_T, H_T, NO3=3.0, n_nitrate=3):
        self.logK = (float(logK1), float(logK2), float(logK3))
        self.n = (float(n1), float(n2))
        self.C = (float(C1), float(C2))
        self.L_T = float(L_T)
        self.H_T = float(H_T)
        self.NO3 = float(NO3)
        self.n_nitrate = int(n_nitrate)
        # ★ 硬断言（U051.2 教训）
        if n1 < 0 or n2 < 0:
            raise ValueError("ligand numbers must be non-negative")

    # ---------------- 解析解 ----------------
    def _resid(self, l):
        K1, K2, K3 = (np.exp(k) for k in self.logK)
        n1, n2 = self.n
        C1, C2 = self.C
        a1 = K1 * self.NO3**self.n_nitrate * l**n1
        a2 = K2 * self.NO3**self.n_nitrate * l**n2
        m1a = C1 / (1.0 + a1)
        m2a = C2 / (1.0 + a2)
        m1o = a1 * m1a
        m2o = a2 * m2a
        h = self.H_T / (1.0 + K3 * l)
        HL = K3 * h * l
        return (l + n1 * m1o + n2 * m2o + HL) - self.L_T

    def solve(self):
        lo, hi = 1e-300, self.L_T * 10
        for _ in range(400):
            if self._resid(hi) > 0:
                break
            hi *= 2
        else:
            raise RuntimeError("could not bracket ligand balance")
        l = brentq(self._resid, lo, hi, xtol=1e-18, rtol=8.9e-16, maxiter=8000)

        K1, K2, K3 = (np.exp(k) for k in self.logK)
        n1, n2 = self.n
        C1, C2 = self.C
        a1 = K1 * self.NO3**self.n_nitrate * l**n1
        a2 = K2 * self.NO3**self.n_nitrate * l**n2
        m1a = C1 / (1.0 + a1)
        m2a = C2 / (1.0 + a2)
        m1o = a1 * m1a
        m2o = a2 * m2a
        h = self.H_T / (1.0 + K3 * l)
        HL = K3 * h * l
        return dict(l=l, h=h, HL=HL,
                    m1a=m1a, m1o=m1o, m2a=m2a, m2o=m2o,
                    D1=m1o / m1a, D2=m2o / m2a)

    # ---------------- G（3 自由度）----------------
    def G(self, x):
        m1a, m2a, HL = x
        C1, C2 = self.C
        n1, n2 = self.n
        m1o = C1 - m1a
        m2o = C2 - m2a
        h = self.H_T - HL
        l = self.L_T - n1 * m1o - n2 * m2o - HL
        neg = min(m1a, m2a, m1o, m2o, h, l)
        if neg < 0:
            return 1e10 + 1e8 * abs(neg)
        K1, K2, K3 = (np.exp(k) for k in self.logK)
        # 标准化学势：μ°(MLn) − μ°(M) − nμ°(L) = −RT logK
        g = (-RT * np.log(K1)) * m1o + (-RT * np.log(K2)) * m2o \
            + (-RT * np.log(K3)) * HL
        for c in (m1a, m2a, m1o, m2o, HL, l, h):
            if c > 1e-300:
                g += RT * c * (np.log(c) - 1.0)        # ★ 必须 −1
        g -= self.n_nitrate * RT * np.log(self.NO3) * (m1o + m2o)  # ★ 储库项
        return g

    def x_from_state(self, st):
        return np.array([st['m1a'], st['m2a'], st['HL']])

    # ---------------- 检验 ----------------
    def t1_reaction_closure(self):
        """T1：Σ_s ν_s μ_s = 0

        solve() 里定义 a_j = K_j·[NO3]^3·l^{n_j} = m_jo/m_ja。
        平衡要求 ln a_j = ln(m_jo/m_ja)，即

            R_j ≡ logK_j + 3·ln[NO3] + n_j·ln l − ln(m_jo/m_ja) = 0

        R3：H + L → HL，K3·h·l = HL
            R3 ≡ logK3 + ln h + ln l − ln HL = 0
        """
        st = self.solve()
        l, h = st['l'], st['h']
        K1, K2, K3 = (np.exp(k) for k in self.logK)
        n1, n2 = self.n
        out = {}
        out['R1'] = (np.log(K1) + self.n_nitrate * np.log(self.NO3)
                     + n1 * np.log(l)
                     - np.log(st['m1o'] / st['m1a']))
        out['R2'] = (np.log(K2) + self.n_nitrate * np.log(self.NO3)
                     + n2 * np.log(l)
                     - np.log(st['m2o'] / st['m2a']))
        out['R3'] = np.log(K3) + np.log(h) + np.log(l) - np.log(st['HL'])
        return out

    def t2_minimum(self, rel_step=1e-7):
        """T2：G 最小化与解析解一致（三项判据）"""
        st = self.solve()
        x_ana = self.x_from_state(st)
        grad = np.zeros(3)
        for i in range(3):
            h = rel_step * abs(x_ana[i])
            xp = x_ana.copy(); xp[i] += h
            xm = x_ana.copy(); xm[i] -= h
            grad[i] = (self.G(xp) - self.G(xm)) / (2 * h)
        best = None
        for f1 in (0.9, 1.0, 1.1):
            for f2 in (0.9, 1.0, 1.1):
                for f3 in (0.95, 1.0, 1.05):
                    x0 = x_ana * np.array([f1, f2, f3])
                    try:
                        r = minimize(self.G, x0, method='Nelder-Mead',
                                     options=dict(xatol=1e-20, fatol=1e-20,
                                                  maxiter=200000, maxfev=200000))
                        if best is None or r.fun < best.fun:
                            best = r
                    except Exception:
                        continue
        dG = best.fun - self.G(x_ana)
        maxrel = max(abs(best.x[i] - x_ana[i]) / abs(x_ana[i])
                     for i in range(3))
        ok = (max(abs(grad)) < 1e-3) and (dG > -1e-10) and (maxrel < 1e-4)
        return dict(grad=grad, dG=dG, maxrel=maxrel, ok=ok,
                    x_ana=x_ana, x_opt=best.x)

    def t3_cpfe_agreement(self, cpfe_module=None):
        """T3：与 CPFE 独立实现一致（D 的相对偏差）

        ★ 两个必须对齐的定义差异：

        ① 【标准态换算】
           本模块的 K_j 是热力学常数，配合物带 3 个 NO3：
               a_j = K_j·[NO3]^3·l^{n_j}
           CPFE 的 logK 是表观常数（NO3 已吸收）：
               D_j = Σ_s exp(logK_s)·l^{ν_s}
           换算：logK_app = logK_thermo + 3·ln[NO3]。

        ② 【酸消耗配体】
           本模块含 HL = K3·h·l 的配体消耗（92.9%！）。
           CPFE 默认 ligand_acid = 0，必须显式传入同一函数。
           本模块的 h = H_T/(1 + K3·l) ⇒ HL = K3·H_T·l/(1+K3·l)
        """
        if cpfe_module is None:
            import sys as _s
            _s.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
            import cpfe_multimetal as cpfe_module
        st = self.solve()
        C1, C2 = self.C
        n1, n2 = self.n
        K3 = np.exp(self.logK[2])
        H_T = self.H_T

        # ★ ① 换算到 CPFE 的表观常数
        shift = self.n_nitrate * np.log(self.NO3)
        logK_app1 = self.logK[0] + shift
        logK_app2 = self.logK[1] + shift

        # ★ ② 传入同一个酸消耗函数
        def ligand_acid(l):
            return K3 * H_T * l / (1.0 + K3 * l)

        m = cpfe_module.MultimetalCPFE(
            logK=[[logK_app1], [logK_app2]],
            nu=[[n1], [n2]], theta=1.0,
            ligand_acid=ligand_acid)
        st2 = m.solve(self.L_T, [C1, C2])
        return dict(
            D1_self=st['D1'], D1_cpfe=float(st2['D'][0]),
            D2_self=st['D2'], D2_cpfe=float(st2['D'][1]),
            rel1=abs(st['D1'] - st2['D'][0]) / st['D1'],
            rel2=abs(st['D2'] - st2['D'][1]) / st['D2'],
            l_self=st['l'], l_cpfe=float(st2['l']),
            logK_app=(logK_app1, logK_app2), shift=shift,
            HL_frac=st['HL'] / self.L_T,
        )

    def t4_limits(self, n_pt=40):
        """T4：极限行为

        ★ 三个层次，必须分开检验（混在一起会误判）：

        ① 【对 L_T】L_T → 0 ⇒ l → 0 ⇒ D → 0（无配体无萃取）。✓ 必检。
        ② 【对 L_T 的幂律】**不是** ν —— 因为酸也在消耗配体：
              l + HL = L_T，HL = K3·H_T·l/(1+K3·l)
           大 L_T 时 HL → H_T（饱和），故 l ≈ L_T − H_T，斜率偏离 ν。
           ⇒ **用 dlnD/dlnL_T 检验 ν 是错的**（这是 v1 的同类错误：检验对象选错）。
        ③ 【对 l 的幂律】d ln D / d ln l = ν —— **这才是模型的精确定义**，
           与酸消耗无关，必须精确成立。
        """
        LT_save = self.L_T
        LTs = np.logspace(-5, 1, n_pt)
        D1s = np.full(n_pt, np.nan)
        ls = np.full(n_pt, np.nan)
        for i, LT in enumerate(LTs):
            self.L_T = float(LT)
            try:
                st = self.solve()
                D1s[i] = st['D1']
                ls[i] = st['l']
            except Exception:
                pass
        self.L_T = LT_save
        fin = np.isfinite(D1s) & np.isfinite(ls) & (D1s > 0) & (ls > 0)
        LTs_f, D1s_f, ls_f = LTs[fin], D1s[fin], ls[fin]
        mono = bool(np.all(np.diff(D1s_f) > 0))

        # ★ ③ 对 l 的幂律（模型定义，应精确 = ν）
        if len(ls_f) > 3:
            slope_vs_l = float(np.polyfit(np.log(ls_f), np.log(D1s_f), 1)[0])
        else:
            slope_vs_l = np.nan

        # ★ ② 对 L_T 的斜率（只作记录，不作判据）
        if len(LTs_f) > 3:
            tail = slice(max(0, len(LTs_f) - 8), len(LTs_f))
            slope_vs_LT = float(np.polyfit(np.log(LTs_f[tail]),
                                           np.log(D1s_f[tail]), 1)[0])
        else:
            slope_vs_LT = np.nan

        return dict(LTs=LTs, D1s=D1s, ls=ls, monotone=mono,
                    slope_vs_l=slope_vs_l, slope_vs_LT=slope_vs_LT,
                    expected_slope=self.n[0],
                    D_at_LT_min=float(D1s_f[0]) if len(D1s_f) else np.nan,
                    D_at_LT_max=float(D1s_f[-1]) if len(D1s_f) else np.nan,
                    l_over_LT_at_max=(float(ls_f[-1] / LTs_f[-1])
                                      if len(ls_f) else np.nan))


def main():
    print("=" * 100)
    print("★ U055：最小两相 Gibbs 体系 —— T1/T2 自检")
    print("=" * 100)

    sys_ = MinimalTwoPhaseGibbs(logK1=2.0, logK2=1.0, logK3=1.5,
                                n1=3.0, n2=3.0,
                                C1=1e-5, C2=1e-5,
                                L_T=0.1, H_T=3.0, NO3=3.0)

    st = sys_.solve()
    print("\n【解析解】")
    for k in ('l', 'h', 'HL', 'm1a', 'm1o', 'm2a', 'm2o', 'D1', 'D2'):
        print("  %-6s = %.10e" % (k, st[k]))

    print("\n【T1：反应自由能闭合 Σνμ/(RT)】")
    t1 = sys_.t1_reaction_closure()
    for k, v in t1.items():
        print("  %-4s = %+.3e  %s" % (k, v, 'OK' if abs(v) < 1e-10 else 'FAIL'))

    print("\n【T2：G 最小化一致性】")
    t2 = sys_.t2_minimum()
    print("  max|grad| = %.3e  %s" % (max(abs(t2['grad'])),
                                      'OK' if max(abs(t2['grad'])) < 1e-3 else 'FAIL'))
    print("  ΔG        = %+.3e  %s" % (t2['dG'], 'OK' if t2['dG'] > -1e-10 else 'FAIL'))
    print("  max rel   = %.3e  %s" % (t2['maxrel'],
                                      'OK' if t2['maxrel'] < 1e-4 else 'FAIL'))
    print("  ⇒ **T2 %s**" % ('PASS' if t2['ok'] else 'FAIL'))

    print("\n【物理副产物：酸竞争】")
    print("  HL / L_T = **%.1f%%** 的配体被质子占据" % (100 * st['HL'] / 0.1))
    print("  自由配体 l / L_T = **%.1f%%**" % (100 * st['l'] / 0.1))

    print("\n【T3：与 CPFE 独立实现一致】")
    t3 = sys_.t3_cpfe_agreement()
    print("  ★ 定义差异：本模块 K 是热力学常数（含 3 个 NO3），"
          "CPFE 的 logK 是表观常数")
    print("    换算：logK_app = logK_thermo + 3·ln[NO3] = %.6f + %.6f"
          % (sys_.logK[0], t3['shift']))
    print("  D1：本模块 %.10e vs CPFE %.10e ⇒ 相对差 %.3e"
          % (t3['D1_self'], t3['D1_cpfe'], t3['rel1']))
    print("  D2：本模块 %.10e vs CPFE %.10e ⇒ 相对差 %.3e"
          % (t3['D2_self'], t3['D2_cpfe'], t3['rel2']))
    t3_ok = max(t3['rel1'], t3['rel2']) < 1e-10
    print("  ⇒ **T3 %s**" % ('PASS' if t3_ok else 'FAIL'))

    print("\n【T4：极限行为】")
    t4 = sys_.t4_limits()
    print("  ① L_T → 0：D1 = %.6e（应 → 0）%s"
          % (t4['D_at_LT_min'], 'OK' if t4['D_at_LT_min'] < 1e-10 else 'FAIL'))
    print("  ① D1 对 L_T 单调递增：%s" % ('OK' if t4['monotone'] else 'FAIL'))
    print("  ③ **dlnD/dln l = %.10f**（模型定义，应精确 = ν = %.1f）%s"
          % (t4['slope_vs_l'], t4['expected_slope'],
             'OK' if abs(t4['slope_vs_l'] - t4['expected_slope']) < 1e-8 else 'FAIL'))
    print("  ② dlnD/dlnL_T = %.6f（**不是 ν** —— 因酸消耗配体，l/L_T = %.3f）"
          % (t4['slope_vs_LT'], t4['l_over_LT_at_max']))
    t4_ok = (t4['monotone'] and t4['D_at_LT_min'] < 1e-10
             and abs(t4['slope_vs_l'] - t4['expected_slope']) < 1e-8)
    print("  ⇒ **T4 %s**" % ('PASS' if t4_ok else 'FAIL'))
    print("""
  **★★ 这里又踩了一个「检验对象选错」的坑（与 v1 同族）：**
  **· 最初我用 `dlnD/dlnL_T` 去检验 `ν`，得到 5.19 ≠ 3.0 ⇒ 判 FAIL；**
  **· 但 `ν` 的定义是 `dlnD/dln l`，不是 `dlnD/dlnL_T`；**
  **· 大 `L_T` 时酸仍消耗配体，`l/L_T = %.3f` 而非 1，所以两个斜率【本来就不同】。**
  **⇒ 正确的判据是 `dlnD/dln l = ν`，实测精确到机器精度。**

  **★ 附带物理结论：单态模型预言 `D` 随 `l` 幂律增长，**无饱和平台**。**
  **⇒ 若实验观察到 `D` 随 `L_T` 饱和，单态模型即被证伪。**
  **⇒ 这是 M2/M3（多态/负载相关活度）必要性的一个来源。**
""" % t4['l_over_LT_at_max'])

    print("\n" + "=" * 100)
    print("【总判定】")
    print("=" * 100)
    t1_ok = all(abs(v) < 1e-10 for v in t1.values())
    all_ok = t1_ok and t2['ok'] and t3_ok and t4_ok
    print("  T1 %s ；T2 %s ；T3 %s ；T4 %s"
          % ('PASS' if t1_ok else 'FAIL', 'PASS' if t2['ok'] else 'FAIL',
             'PASS' if t3_ok else 'FAIL', 'PASS' if t4_ok else 'FAIL'))
    print("  ⇒ **U055 一致性检验 %s**" % ('全部通过' if all_ok else '有未通过项'))
    print("""
  **★ 但必须同时标注局限：**
  **· T1–T4 只证明【所测点上】自洽，不证明【全局唯一极小】；**
  **· 全部建立在【理想溶液 γ = 1】上，3 M 硝酸下不成立；**
  **· 因此 U055 的证据等级是 `COMPUTATIONALLY_SUPPORTED`（数值自洽），"
  "**  不是 `EXPERIMENTALLY_SUPPORTED`，更不是 `PROVEN`。**
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())