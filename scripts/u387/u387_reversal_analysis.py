# -*- coding: utf-8 -*-
"""
u387_reversal_analysis.py — U387-C：翻转判据与负载上界（数值 + 真实数据）
=====================================================================================
CALIBER_CARD
  C  Context      : U387-C 要求对 U3.86 的五组预注册金属对判定：
                    ①数学上能否；②实际条件下能否；③不足以；④数据不足无法判断。
                    ★ 本脚本用**真实实验条件**（Stamberga: C0=0.5mM×14, LT=0.1M, φ=1）
                      计算负载上界 B，与真实 |Ω| 比较，给出四分类判定。
  A  Assumption   : ①Ω 用 ln；②φ=1（Stamberga 未报，取 1:1 为保守）；
                    ③n=3（文献主导计量）；④同时给出 n=2 的敏感性。
  L. Limitation   : ①φ 未报；②C0 的实际"每金属"值需确认；③未含多物种。
  I  Input        : outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv
                    src/u387/reversal.py, src/u387/equilibrium.py
  B  Bounds       : 写 outputs/u387/tables/
  E  Expectation  : 每金属对给出 Ω_intr、B_loading、判定。
  R  Reproduce    : python scripts/u387/u387_reversal_analysis.py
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

OUT = os.path.join(ROOT, 'outputs', 'u387', 'tables')
WIDE = os.path.join(ROOT, 'outputs', 'u37',
                    'U37_DISTRIBUTION_MATRIX_WIDE.csv')
MOW = os.path.join(ROOT, 'PLAN_C', 'raw', 'tables',
                   'mowafy2014_table1_D_transcribed.csv')

PAIRS = [('Nd', 'Gd'), ('Sm', 'Gd'), ('Eu', 'Gd'), ('La', 'Lu'), ('Nd', 'Dy')]
LIGS = [('TODGA', '1', 'TODGA'), ('DMDODGA', '3', 'DMDODGA')]

# 真实条件（U386 台账）
COND = dict(
    stam=dict(C0_total=0.5e-3 * 14, C0_each=0.5e-3, LT=0.1, phi=1.0,
              name='Stamberga2020'),
    mow=dict(C0_total=5e-3, C0_each=5e-3, LT=0.1, phi=1.0,
             name='Mowafy2014'),
)


def load_stam():
    rows = list(csv.DictReader(io.open(WIDE, encoding='utf-8')))
    out = {}
    for r in rows:
        for c in r:
            if c == 'element':
                continue
            v = r[c].strip()
            if v != '':
                out[(c.replace('DGA_', ''), r['element'])] = float(v)
    return out


def load_mow():
    acc = {}
    for r in csv.DictReader(io.open(MOW, encoding='utf-8-sig')):
        try:
            D = float(r['D'])
        except (ValueError, TypeError):
            continue
        if D > 0:
            acc.setdefault((r['normalized_ligand'], r['metal']), []).append(
                np.log10(D))
    return {k: float(np.mean(v)) * np.log(10) for k, v in acc.items()}


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 96)
    print("★ U387-C  交互翻转判据与负载上界")
    print("=" * 96)

    S = load_stam()      # log10 D
    W = load_mow()       # ln D
    print("  Stamberga 组合: %d  |  Mowafy 组合: %d" % (len(S), len(W)))

    # ---------- 1. 统一 Ω 定义（用 ln）----------
    print("\n" + "=" * 96)
    print("【一、统一双差 Ω（ln 底，金属序 M→N，配体序 L1→L2）】")
    print("=" * 96)
    LN10 = np.log(10.0)
    rows = []
    print("  %-8s %-12s %-12s %-12s %s"
          % ('金属对', 'Ω_Stam', 'Ω_Mow', 'ΔΔG°′_Stam(kJ)', '符号'))
    for (m, n) in PAIRS:
        # Stamberga: log10 -> ln
        def g1(d, lig, el):
            return d[(lig, el)] * LN10
        Om_s = rv.omega(g1(S, '1', m), g1(S, '3', m), g1(S, '1', n), g1(S, '3', n))
        Om_w = rv.omega(W[('TODGA', m)], W[('DMDODGA', m)],
                        W[('TODGA', n)], W[('DMDODGA', n)])
        ddG = rv.delta_delta_G_cond(Om_s)
        sign = 'FLIP' if np.sign(Om_s) != np.sign(Om_w) else 'SAME'
        print("  %-8s %+12.4f %+12.4f %+12.3f %12s"
              % ('%s-%s' % (m, n), Om_s, Om_w, ddG, sign))
        rows.append(dict(metal_pair='%s-%s' % (m, n),
                         omega_stamberga=round(Om_s, 6),
                         omega_mowafy=round(Om_w, 6),
                         ddG_cond_stamberga_kJ=round(ddG, 4),
                         sign_relation=sign))

    # ---------- 2. 负载上界 ----------
    print("\n" + "=" * 96)
    print("【二、有限负载可达上界 B_loading（质量守恒约束下）】")
    print("=" * 96)
    print("""
  ★ 推导（见 src/u387/reversal.py）：
    令 z = −ln(L_f/L_T) ≥ 0，则 Ω_loading = n·[(z_M1−z_M2)+(z_N2−z_N1)]
    弱负载下 z ≈ n·λ·φ·ξ/(1+φξ) ∈ [0, n·λ_max·φ]
    最坏情形（四个 z 取极端且同时可达上界）：
        |Ω_loading| ≤ 2·n²·λ_max·φ,   λ_max = C0/(φ·L_T)
  ★ 注意：这是**宽松但可达**的上界；真实 Ω 通常远小于它。
""")
    print("  %-14s %-10s %-12s %-12s %-14s %s"
          % ('来源', 'n', 'C0(M)', 'λ_max', 'B_loading', '真实 |Ω| 均值'))
    for src, cond in COND.items():
        for nn in (2.0, 3.0):
            B = rv.loading_bound_single(cond['LT'], cond['C0_total'],
                                        cond['phi'], nn)
            om_mean = float(np.mean([abs(r['omega_stamberga']) for r in rows]))
            print("  %-14s %-10.1f %-12.2e %-12.4f %-14.4e %.4f"
                  % (cond['name'], nn, cond['C0_total'],
                     cond['C0_total'] / (cond['phi'] * cond['LT']), B, om_mean))

    # ---------- 3. 四分类判定 ----------
    print("\n" + "=" * 96)
    print("【三、对五组预注册金属对的判定（C6）】")
    print("=" * 96)
    cond = COND['stam']
    print("  使用 Stamberga 真实条件：C0_total=%.4g M, LT=%.3g M, φ=%.1f"
          % (cond['C0_total'], cond['LT'], cond['phi']))
    print()
    print("  %-8s %-12s %-12s %-12s %s"
          % ('金属对', '|Ω_intr|', 'B(n=3)', 'B/|Ω|', '判定'))
    verdicts = {}
    for r in rows:
        om = abs(r['omega_stamberga'])
        for nn in (3.0,):
            B = rv.loading_bound_single(cond['LT'], cond['C0_total'],
                                        cond['phi'], nn)
            ratio = B / om if om > 0 else np.inf
            if om > B:
                v = 'INSUFFICIENT (负荷不可能翻转)'
            else:
                v = 'POSSIBLE (负荷可达)'
            verdicts['%s_n%g' % (r['metal_pair'], nn)] = v
            print("  %-8s %-12.4f %-12.4e %-12.4f %s"
                  % (r['metal_pair'], om, B, ratio, v))

    # ---------- 4. 敏感性：λ 需要多大才可能 ----------
    print("\n" + "=" * 96)
    print("【四、敏感性：要让负载可能翻转，λ 需要多大？】")
    print("=" * 96)
    print("  %-8s %-14s %-14s %s"
          % ('金属对', '|Ω_intr|', '所需 λ_max', '所需 C0 (M, φ=1,LT=0.1)'))
    for r in rows:
        om = abs(r['omega_stamberga'])
        # B = 2 n^2 lam phi >= om  => lam >= om/(2 n^2 phi)
        n = 3.0
        lam_need = om / (2 * n * n * 1.0)
        C0_need = lam_need * 1.0 * 0.1
        print("  %-8s %-14.4f %-14.4f %.4g"
              % (r['metal_pair'], om, lam_need, C0_need))
    print("""
  **★ 判读**：若所需 C0 远大于文献实际（0.5–5 mM），
  则「负载翻转」在该体系**在实际条件下不可达**。
""")

    # ---------- 5. 多物种贡献（C4）----------
    print("=" * 96)
    print("【五、多物种分解：ln(1+κ) 项能否独立产生翻转？】")
    print("=" * 96)
    K2 = 1.0
    for K3 in (10.0, 100.0, 1000.0):
        print("\n  K2=%.1f, K3=%.1f（crossover aL = K2/K3 = %.4f）"
              % (K2, K3, K2 / K3))
        print("    %-10s %-14s %-14s %s"
              % ('aL', 'κ', 'ln(1+κ)', 'dln(1+κ)/dlnaL'))
        for aL in (1e-4, 1e-3, 1e-2, 0.1, 1.0):
            k = K3 * aL / K2
            print("    %-10.4f %-14.4f %-14.4f %.4f"
                  % (aL, k, np.log(1 + k), k / (1 + k)))
        print("    ⇒ ln(1+κ) 从 0 平滑升到 ln(1+κ_max)，**可独立贡献 Ω**，"
              "但最大仅 ln(1+κ)")

    # ---------- 六、写表 ----------
    p = os.path.join(OUT, 'U387_C_REAL_PAIR_FEASIBILITY.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['metal_pair', 'omega_stamberga', 'omega_mowafy',
                    'ddG_cond_kJ', 'sign_relation', 'abs_omega',
                    'B_loading_n3', 'B_over_absomega', 'verdict',
                    'lambda_max_required', 'C0_required_M'])
        cond = COND['stam']
        B = rv.loading_bound_single(cond['LT'], cond['C0_total'], cond['phi'], 3.0)
        for r in rows:
            om = abs(r['omega_stamberga'])
            lam_need = om / (2 * 3.0 ** 2 * 1.0)
            w.writerow([r['metal_pair'], r['omega_stamberga'],
                        r['omega_mowafy'], r['ddG_cond_stamberga_kJ'],
                        r['sign_relation'], round(om, 6), '%.6e' % B,
                        '%.6f' % (B / om if om else 0),
                        verdicts.get('%s_n3' % r['metal_pair'], ''),
                        '%.6f' % lam_need, '%.6g' % (lam_need * 0.1)])
    print("\n-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())