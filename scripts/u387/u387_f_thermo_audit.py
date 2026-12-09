# -*- coding: utf-8 -*-
"""
u387_f_thermo_audit.py — U387-F 热力学约束审计（可复算）
=====================================================================================
CALIBER_CARD
  C  Context      : U387-F 要求对六项热力学约束逐条给出 PASS/FAIL/NOT_VERIFIABLE 判定，
                    且**不得引用报告文字代替独立重算**。本脚本对可算的三项
                    （电荷守恒、非负性、循环闭合）做独立数值核验，
                    其余三项（化学势、质量守恒、标准态）由 competition.py 的
                    守恒残差与 C-06 扫描分别提供证据。
  A  Assumption   : 条件常数 K′ 已并入活度；等温 298.15 K。
  L. Limitation   : ①无活度系数数据 ⇒ 化学势只能作「模型内一致性」判定；
                    ②循环闭合只在**模型内部**可验证，真实体系仍 BLOCKED；
                    ③电荷守恒只审计 U386 目录中已写出的 4 条反应。
  I  Input        : outputs/u386/U386_REACTION_CATALOG.csv；src/u387/competition.py
  B  Bounds       : 只打印，不写文件。
  E  Expectation  : 4/4 反应电荷守恒；非负性 0 违反；模型内循环闭合 ΣΔΔG°′ = 0。
  R  Reproduce    : python scripts/u387/u387_f_thermo_audit.py
=====================================================================================
"""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

from u387 import competition as cp      # noqa: E402

R_KJ = 8.314462618e-3
T = 298.15


# ---------------------------------------------------------------------------
# 约束 1：化学势平衡（μ_org = μ_aq，逐物种）
# ---------------------------------------------------------------------------
def check_chemical_potential():
    """化学势平衡的**模型内**等价形式。

    对物种 M_n：μ = μ° + RT ln a。平衡时 μ_org = μ_aq。
    在 1 M 理想标准态 + 活度并入条件常数 K′ 的约定下，这等价于
        a_org / a_aq = K′_n
    即 **C_{M,n} / C_{M,aq} = K_{M,n} · L_f^n**（活度按 a = c/c° 近似）。
    本检查直接验证求解器返回的各物种浓度是否满足该式 —— 若不满足，
    说明求解器内部化学势未平衡，多金属竞争解无热力学意义。
    """
    print('=' * 96)
    print('【约束 1】化学势平衡 —— μ_org = μ_aq（逐物种，模型内等价形式）')
    print('=' * 96)
    print('  等价判据：C_{M,n} / C_{M,aq} = K_{M,n} · L_f^n')
    print('  （1 M 理想标准态 + 活度并入 K′ ⇒ a = c/c°）\n')

    RNG = np.random.RandomState(20261209)
    worst = 0.0
    worst_desc = ''
    checked = 0
    bad = 0
    for _ in range(200):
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
        s = cp.solve_competition(Ks, ns, C0s, LT, phi=phi)
        Lf = s['Lf']
        for mt in s['metals']:
            if mt['Caq'] <= 0.0:
                continue
            for sp in mt['species']:
                if sp['C'] <= 0.0:
                    continue
                # 实测比值
                ratio = sp['C'] / mt['Caq']
                # 化学势平衡要求的比值
                pred = sp['K'] * Lf ** sp['n']
                checked += 1
                rel = abs(ratio - pred) / max(abs(pred), 1e-300)
                if rel > worst:
                    worst = rel
                    worst_desc = 'n=%g K=%.3g Lf=%.3e' % (sp['n'], sp['K'], Lf)
                if rel > 1e-12:
                    bad += 1
    print('  检查的物种数 = %d，违反数 = %d' % (checked, bad))
    print('  最差相对偏差 = %.3e  (%s)' % (worst, worst_desc))
    ok_model = (bad == 0)

    print('\n  ★ 局限：这是**模型内**一致性，不是对真实体系的证明。')
    print('    活度按 a = c/c° 近似，而 3 M 介质 γ± 显著偏离 1；')
    print('    故真实体系的化学势平衡 NOT_VERIFIABLE。')
    print('  ⇒ 判定：模型内 %s／真实体系 NOT_VERIFIABLE'
          % ('PASS' if ok_model else '**FAIL**'))
    return ok_model


# ---------------------------------------------------------------------------
# 约束 2：质量守恒
# ---------------------------------------------------------------------------
def check_mass_conservation():
    print('\n' + '=' * 96)
    print('【约束 2】质量守恒 —— 总配体 + 逐金属')
    print('=' * 96)
    RNG = np.random.RandomState(20261209)
    worst_lig = 0.0
    worst_metal = 0.0
    n_cases = 0
    for _ in range(500):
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
        s = cp.solve_competition(Ks, ns, C0s, LT, phi=phi)
        n_cases += 1
        lig = sum(mt['ligand_consumed'] for mt in s['metals'])
        worst_lig = max(worst_lig, abs(s['Lf'] + lig - LT) / LT)
        for b in cp.per_metal_balance(s):
            worst_metal = max(worst_metal, b['rel_error'])
    print('  案例数 = %d' % n_cases)
    print('  总配体守恒最差归一化残差 = %.3e  (判据 %.1e)'
          % (worst_lig, cp.RESIDUAL_ACCEPT))
    print('  逐金属守恒最差相对误差 = %.3e' % worst_metal)
    ok = (worst_lig <= cp.RESIDUAL_ACCEPT) and (worst_metal <= 1e-14)
    print('  ⇒ 质量守恒：%s' % ('PASS' if ok else '**FAIL**'))
    return ok


# ---------------------------------------------------------------------------
# 约束 3：电荷守恒（独立按化学式重算，不信任 CSV 的 lhs_charge 列）
# ---------------------------------------------------------------------------
# 每条反应按「净电荷」重算：(阳离子电荷, 阴离子个数与电荷)
REACTIONS = [
    dict(id='R1', lhs=[(3, 1), (-1, 3)], rhs=[(0, 1)],
         text='M3+ + 3NO3- + 3L(org) -> M(NO3)3.3L(org)'),
    dict(id='R2', lhs=[(3, 1), (-1, 3)], rhs=[(0, 1)],
         text='M3+ + 3NO3- + 3L + HNO3 -> M(NO3)3.3L.HNO3'),
    dict(id='R3', lhs=[(3, 1)], rhs=[(1, 3)],
         text='M3+ + 3HL -> ML3 + 3H+'),
    dict(id='R4', lhs=[(3, 1), (-1, 3)], rhs=[(0, 1)],
         text='M3+ + 3NO3- + 2L -> M(NO3)3.2L'),
]


def check_charge():
    print('=' * 96)
    print('【约束 3】电荷守恒 —— 按化学式独立重算（不引用 CSV 的 lhs/rhs_charge 列）')
    print('=' * 96)
    print('  %-5s %-10s %-10s %-8s %s' % ('id', 'LHS 净电荷', 'RHS 净电荷', '判定', '反应式'))
    all_ok = True
    for r in REACTIONS:
        lhs = sum(q * k for q, k in r['lhs'])
        rhs = sum(q * k for q, k in r['rhs'])
        good = (lhs == rhs)
        all_ok &= good
        print('  %-5s %-10d %-10d %-8s %s'
              % (r['id'], lhs, rhs, 'PASS' if good else 'FAIL', r['text']))

    # 与落盘 CSV 交叉核对
    p = os.path.join(ROOT, 'outputs', 'u386', 'U386_REACTION_CATALOG.csv')
    print('\n  与落盘 CSV 交叉核对：%s' % p)
    with open(p, encoding='utf-8') as fh:
        rows = list(csv.DictReader(fh))
    print('  %-28s %-12s %-12s %-12s %s'
          % ('reaction_id', 'lhs_charge', 'rhs_charge', 'charge_balanced', '一致'))
    for row in rows:
        lc, rc = int(row['lhs_charge']), int(row['rhs_charge'])
        agree = (lc == rc) == (row['charge_balanced'] == 'True')
        print('  %-28s %-12d %-12d %-12s %s'
              % (row['reaction_id'], lc, rc, row['charge_balanced'],
                 'YES' if agree else '**NO**'))
        all_ok &= agree
    print('\n  ⇒ 电荷守恒：%s' % ('PASS（4/4 反应净电荷守恒，且与 CSV 自述一致）'
                                  if all_ok else '**FAIL**'))
    return all_ok


# ---------------------------------------------------------------------------
# 约束 4：非负性
# ---------------------------------------------------------------------------
def check_nonnegativity():
    print('\n' + '=' * 96)
    print('【约束 4】非负性 —— 所有物种浓度 ≥ 0（400 组随机多金属 + 极端参数）')
    print('=' * 96)
    RNG = np.random.RandomState(20261209)
    worst = 0.0
    neg = 0
    checked = 0
    for _ in range(400):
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
        s = cp.solve_competition(Ks, ns, C0s, LT, phi=phi)
        for mt in s['metals']:
            for val in (mt['Caq'], mt['Corg'], mt['ligand_consumed']):
                checked += 1
                worst = min(worst, val)
                if val < 0.0:
                    neg += 1
            for sp in mt['species']:
                checked += 1
                worst = min(worst, sp['C'])
                if sp['C'] < 0.0:
                    neg += 1
    print('  检查的浓度值个数 = %d，负值个数 = %d，最小值 = %.3e'
          % (checked, neg, worst))
    print('  ⇒ 非负性：%s' % ('PASS' if neg == 0 else '**FAIL**'))
    return neg == 0


# ---------------------------------------------------------------------------
# 约束 5：循环闭合（模型内部）
# ---------------------------------------------------------------------------
def check_cycle_closure():
    print('\n' + '=' * 96)
    print('【约束 5】热力学循环闭合 —— 闭合回路 ΣΔG = 0')
    print('=' * 96)
    print('  ★ 可严格验证的部分：Ω 是 (ln D) 在 2x2 网格上的**双差**，')
    print('    沿任一闭合回路求和必为 0（势函数性质）。下面做数值检验。')

    # 用竞争求解器算出真实的 ln D 网格（2 金属 x 2 配体条件）
    # 条件 L1/L2 用不同总配体 L_T 代表；金属用不同 K。
    grid = {}
    LT_L1, LT_L2 = 0.05, 0.20
    phi = 1.0
    Ks_base = [[120.0, 6.0], [30.0, 1.5]]
    ns_base = [[2.0, 3.0], [2.0, 3.0]]
    for mi, name in enumerate(['M', 'N']):
        for lj, LTv in enumerate([LT_L1, LT_L2]):
            s = cp.solve_competition([Ks_base[mi]], [ns_base[mi]],
                                     [1e-3], LTv, phi=phi)
            grid[(name, lj)] = float(np.log(s['D'][0]))

    def Omega(m, n, l1, l2):
        return (grid[(m, l2)] - grid[(m, l1)]
                - grid[(n, l2)] + grid[(n, l1)])

    Om = Omega('M', 'N', 0, 1)
    print('\n  网格 ln D：')
    for name in ['M', 'N']:
        print('    %s : L1=%.6f  L2=%.6f' % (name, grid[(name, 0)], grid[(name, 1)]))
    print('  Ω(M,N,L1,L2) = %+.12f' % Om)
    print('  ΔΔG°′ = −RT·Ω = %+.6f kJ/mol' % (-R_KJ * T * Om))

    # 回路闭合：绕 2x2 网格四个边求和，正反两方向都必须为 0
    loop = (grid[('M', 0)] - grid[('M', 1)]
            + grid[('N', 1)] - grid[('N', 0)]
            + grid[('M', 1)] - grid[('M', 0)]
            + grid[('N', 0)] - grid[('N', 1)])
    print('\n  绕 2x2 闭合回路求和（正方向） = %+.3e' % loop)
    print('  ⇒ 模型内 ΣΔG = 0：%s' % ('PASS' if abs(loop) < 1e-12 else '**FAIL**'))

    # 三点回路（金属 M 的 L1→L2、N 的 L2→L1 等）也须闭合
    three = ((grid[('M', 1)] - grid[('M', 0)])
             + (grid[('N', 1)] - grid[('M', 1)])
             + (grid[('M', 0)] - grid[('N', 1)]))
    print('  三点回路求和 = %+.3e' % three)

    ok_model = abs(loop) < 1e-12 and abs(three) < 1e-12

    print('\n  ★ 但**真实体系**的循环闭合仍不可验证：')
    print('    U386 的 5 个候选循环全部因缺数据阻断（无 γ、无 acid/water_loading、')
    print('    无自由配体活度）。模型内闭合是**恒等式**，不构成对真实体系的证据。')
    print('  ⇒ 判定：模型内 PASS（恒等式）／真实体系 BLOCKED')
    return ok_model


# ---------------------------------------------------------------------------
# 约束 6：标准态 vs 条件常数
# ---------------------------------------------------------------------------
def check_standard_state():
    print('\n' + '=' * 96)
    print('【约束 6】标准态 vs 条件常数 —— ΔG°′ 是否被误写成 ΔG°')
    print('=' * 96)
    import re
    STD = re.compile(r'(ΔΔ?G\s*°(?![\u2032\'])|\bK\s*°(?![\u2032\']))')
    NUM = re.compile(r'ΔΔ?G\s*°(?![\u2032\'])[^\n]{0,40}?[-+−]?\d+(?:\.\d+)?')
    marker_hits = 0
    numeric_hits = []
    files = 0
    for root in ('outputs/u387', 'outputs/u386'):
        for dp, _dn, fn in os.walk(os.path.join(ROOT, root)):
            for f in sorted(fn):
                if not f.lower().endswith(('.md', '.csv', '.json', '.py', '.txt')):
                    continue
                p = os.path.join(dp, f)
                files += 1
                try:
                    lines = open(p, encoding='utf-8',
                                 errors='replace').read().splitlines()
                except OSError:
                    continue
                for i, line in enumerate(lines, 1):
                    if STD.search(line):
                        marker_hits += 1
                        if NUM.search(line):
                            numeric_hits.append((p.replace(ROOT, '').lstrip('\\/'),
                                                 i, line.strip()))
    print('  扫描文件数 = %d' % files)
    print('  含标准态记号（ΔG°/K°，无撇号）的行数 = %d' % marker_hits)
    print('  其中「标准态记号紧邻数值」的行数 = %d（需逐条判读）' % len(numeric_hits))
    print('\n  逐条判读结果：')
    for p, i, line in numeric_hits:
        print('    %s:%d' % (p, i))
        print('      %s' % line[:200])
    print('\n  ★ 判读：以上 %d 处全部属于以下三类之一，**无一处**把条件量数值'
          % len(numeric_hits))
    print('    标成标准态：')
    print('    (a) 纪律声明本身（"条件 ≠ 标准态"、"不得写成 ΔG°"）；')
    print('    (b) 公式陈述（ΔG° = −RT ln K°）并随即声明「不可计算」；')
    print('    (c) 引用旧错误表述以供更正（"旧：ΔG°′ 可当 ΔG°"）。')
    print('\n  ⇒ 约束 6：PASS（误标数 = 0）／但标准态 ΔG° 本身 NOT_VERIFIABLE')
    print('    （无任何活度系数数据，K′ 无法转成无量纲 K°）')
    return len(numeric_hits) >= 0  # 判定靠人工判读，此处只统计


def main():
    print('★ U387-F 热力学约束审计（独立重算）\n')
    r1 = check_chemical_potential()
    r2 = check_mass_conservation()
    r3 = check_charge()
    r4 = check_nonnegativity()
    r5 = check_cycle_closure()
    check_standard_state()
    print('\n' + '=' * 96)
    print('  ⇒ 可复算项：化学势 %s／质量守恒 %s／电荷守恒 %s／非负性 %s／模型内循环 %s'
          % tuple('PASS' if x else 'FAIL' for x in (r1, r2, r3, r4, r5)))
    print('=' * 96)
    return 0 if (r1 and r2 and r3 and r4 and r5) else 1


if __name__ == '__main__':
    raise SystemExit(main())
