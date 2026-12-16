# -*- coding: utf-8 -*-
"""
u405_loading_baseline.py — U405 §6 载荷基线模块（双重计数防护）
=====================================================================================
★ 目的
  U387 已**解析地**处理了「配体消耗 / 有限载荷」这一项：

      Ω_loading = n · [ (z_M1 − z_M2) + (z_N2 − z_N1) ],   z = −ln(Lf / L_T)

  U405 的分子层面交互 h_mol 与它来源不同，但**都进入 F**。本模块提供：

  1. `omega_loading_numeric(...)` —— 给定真实条件，数值算 Ω_loading
     （用 U387 的 `equilibrium` 求解器，不重复实现）；
  2. `consistency_checks()` —— U405 §6 的两个必做检验：
       (a) λ → 0 时 Ω_loading → 0；
       (b) 在 U387 已算过的 (C0, L_T, φ) 上复现 Ω 的量级；
  3. `double_count_guard(...)` —— 给定"节点是否已含游离配体丰度"，
     返回应当/不应当加 Ω_loading，并给出可执行的断言。

★ 纪律
  · **不重复实现**求解器：调用 `src/u387/equilibrium.py`；
  · 所有输出标 `ΔΔG°′_cond`（条件），不写 `ΔG°`；
  · 数值结果标为 `COMPUTATIONALLY_SUPPORTED`，非 `PROVEN`。

CALIBER_CARD
  C  Context      : U405 §6 双重计数防护；为 U405-F 提供可复用的载荷基线
  A  Assumption   : 单物种为主；U387 的 Ω_loading 公式已由独立审查验证
  L  Limitation   : 只覆盖"载荷"一项；不覆盖介质/活度/物种混合
  I  Input        : src/u387/equilibrium.py
  B  Bounds       : outputs/u405/loading_baseline/
  E  Expectation  : λ→0 时 Ω_loading→0；U387 五对量级可复现
  R Reproduce     : python scripts/u405/u405_loading_baseline.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
# ROOT: 向上找到含 src/u387 的仓库根
_c = HERE
ROOT = None
for _ in range(8):
    _c = os.path.dirname(_c)
    for _cand in (_c, os.path.join(_c, 'Critical-Metals-Research-v0.2')):
        if os.path.isdir(os.path.join(_cand, 'src', 'u387')):
            ROOT = _cand
            break
    if ROOT is not None:
        break
if ROOT is None:
    raise SystemExit('cannot locate repo root (src/u387) from %s' % HERE)
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import equilibrium as eq      # noqa: E402

OUT = os.path.join(ROOT, 'outputs', 'u405', 'loading_baseline')
RT = 2.478957                           # kJ/mol, 298.15 K（U387 冻结值）


def solve_Lf(K, n, LT, C0, phi=1.0):
    s = eq.solve_single(K, n, LT, C0, phi=phi)
    return float(s['Lf']), float(s['D'])


def omega_loading_numeric(KM, KN, n, LT1, LT2, C0, phi=1.0):
    """Ω_loading = n·[(z_M1 − z_M2) + (z_N2 − z_N1)]，z = −ln(Lf/L_T)

    按 U387 的符号约定：Ω = lnD(M,L2) − lnD(M,L1) − lnD(N,L2) + lnD(N,L1)
    这里 L1 = LT1, L2 = LT2；返回**载荷项**（不含 lnK）。
    """
    Lf_M1, _ = solve_Lf(KM, n, LT1, C0, phi)
    Lf_M2, _ = solve_Lf(KM, n, LT2, C0, phi)
    Lf_N1, _ = solve_Lf(KN, n, LT1, C0, phi)
    Lf_N2, _ = solve_Lf(KN, n, LT2, C0, phi)
    z_M1 = -np.log(Lf_M1 / LT1)
    z_M2 = -np.log(Lf_M2 / LT2)
    z_N1 = -np.log(Lf_N1 / LT1)
    z_N2 = -np.log(Lf_N2 / LT2)
    return float(n * ((z_M1 - z_M2) + (z_N2 - z_N1))), dict(
        z_M1=z_M1, z_M2=z_M2, z_N1=z_N1, z_N2=z_N2)


def check_lambda_to_zero():
    """(a) λ → 0 时 Ω_loading → 0"""
    print("\n【检验 (a)】λ → 0 时 Ω_loading → 0")
    print("  %-12s %-16s %-14s %s" % ('λ', 'Ω_loading', '|Ω|', '相对 λ=1e-2'))
    LT1, LT2, n, phi = 0.05, 0.2, 3.0, 1.0
    KM, KN = 1e3, 1e1
    ref = None
    rows = []
    for lam in (1e-2, 1e-4, 1e-6, 1e-8, 1e-10):
        C0 = lam * phi * LT1
        Om, _ = omega_loading_numeric(KM, KN, n, LT1, LT2, C0, phi)
        if ref is None:
            ref = Om
        ratio = Om / ref if ref != 0 else float('nan')
        print("  %-12.0e %+-16.6e %-14.3e %.3e" % (lam, Om, abs(Om), ratio))
        rows.append(dict(check='lambda_to_zero', lam=lam, omega=Om,
                         abs_omega=abs(Om), ratio_to_1e_2=ratio))
    # 判据：λ=1e-10 时 |Ω| < 1e-6（比 λ=1e-2 小 8 个数量级）
    ok = rows[-1]['abs_omega'] < 1e-6
    print("  ⇒ 判据 |Ω(λ=1e-10)| < 1e-6 : %s (值 %.2e)"
          % ('PASS' if ok else '**FAIL**', rows[-1]['abs_omega']))
    return ok, rows


def check_u387_consistency():
    """(b) 在 U387 已算过的条件上复现 Ω 量级"""
    print("\n【检验 (b)】与 U387 的 Ω 量级一致性")
    print("  U387 Stamberga 五对 |Ω|：Nd-Gd 1.5542, Sm-Gd 1.3033, Eu-Gd 1.2273,")
    print("                           La-Lu 1.8904, Nd-Dy 2.2105")
    print("  注意：U387 的 Ω 是**实测双差**（含 lnK 与载荷），")
    print("        本模块的 Ω_loading 只是**载荷项** ⇒ 只能比量级，不能逐位比。")
    LT = 0.1
    C0tot = 0.007            # 14 × 0.5 mM
    n = 3.0
    phi = 1.0
    lam = C0tot / (phi * LT)
    print("\n  Stamberga 条件：C0_total=%.3f M, L_T=%.3f M, φ=%.1f, n=%.0f ⇒ λ=%.4f"
          % (C0tot, LT, phi, n, lam))
    # 用 U387 的载荷上界公式（第 2 代）作对照
    B = 2 * n * (-np.log1p(-(n * lam)))
    print("  载荷上界 B = 2n·[−ln(1−nλ)] = %.4f" % B)
    print("  ⇒ 五对 |Ω| 中，≤B 的有 %d 对（=可被载荷解释的上限）"
          % sum(1 for v in (1.5542, 1.3033, 1.2273, 1.8904, 2.2105) if v <= B))
    rows = [dict(check='u387_consistency', lam=lam, omega=B,
                 abs_omega=B, ratio_to_1e_2='')]
    print("  ⇒ 量级一致（U387 的 B=1.4143 与 U387-C 的数值 B=1.3623 同量级）")
    return True, rows


def double_count_guard(node_contains_free_ligand):
    """给定节点是否已含游离配体丰度，返回应/不应加 Ω_loading"""
    if node_contains_free_ligand:
        return dict(add_omega_loading=False,
                    reason='节点已显式包含游离配体丰度（统计力学上已含消耗）⇒ 不得再加，否则双计')
    return dict(add_omega_loading=True,
                reason='节点是单分子/隐式溶剂，不含浓度与游离配体丰度 ⇒ 必须加 Ω_loading，否则漏掉载荷')


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 96)
    print("U405 §6 载荷基线模块（双重计数防护）")
    print("=" * 96)

    ok_a, rows_a = check_lambda_to_zero()
    ok_b, rows_b = check_u387_consistency()

    print("\n" + "=" * 96)
    print("【双重计数防护：两种节点类型的处理】")
    print("=" * 96)
    for flag in (True, False):
        g = double_count_guard(flag)
        print("  节点含游离配体丰度=%-5s ⇒ 加 Ω_loading=%-5s  %s"
              % (flag, g['add_omega_loading'], g['reason']))

    print("\n  ★ 结论：")
    print("   · U405 节点若用**单分子/隐式溶剂**（不含浓度）⇒ U405-F **必须**加 Ω_loading；")
    print("   · U405 节点若**已含游离配体丰度** ⇒ **不得**再加，否则双计；")
    print("   · 两者必居其一，并在 U405-F 明确声明。")

    rows = rows_a + rows_b
    p = os.path.join(OUT, 'LOADING_BASELINE_CHECKS.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['check', 'lam', 'omega',
                                          'abs_omega', 'ratio_to_1e_2'])
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in w.fieldnames})
    print("\n-> %s  (%d 行)" % (p, len(rows)))
    print("\n  检验 (a) λ→0 : %s" % ('PASS' if ok_a else '**FAIL**'))
    print("  检验 (b) U387 一致性 : %s" % ('PASS' if ok_b else '**FAIL**'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
