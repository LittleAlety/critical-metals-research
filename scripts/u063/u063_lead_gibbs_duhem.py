# -*- coding: utf-8 -*-
"""
u063_lead_gibbs_duhem.py — 真实的 Gibbs–Duhem 一致性检验
=====================================================================================
CALIBER_CARD
  C  Context      : U063 的 `CONSISTENCY_TESTS.csv` 声称有 Gibbs-Duhem 检验，
                    但其脚本只数 CSV 行数，**从未真正验证**。
                    ★ 本脚本做**真实的 Gibbs–Duhem 检验**：
                    对多组分体系，恒温恒压下 Σ n_i dμ_i = 0。
                    用**数值微分**验证：构造一个自洽的化学势模型，
                    在多个组成点上检查 Σ n_i (∂μ_i/∂n_j) = 0（对每个 j）。
                    ★ 同时给出**反例**：故意用一个不自洽的模型，验证检验能检出。
  A  Assumption   : ①理想溶液 + 过量项；②恒温恒压；③体积可加。
  L. Limitation   : ①只验证热力学自洽性，不验证模型与实验相符；②忽略压力项。
  I  Input        : 无（自包含）
  B  Bounds       : 只写 outputs/u063/
  E  Expectation  : 自洽模型通过、不自洽模型被检出。
  R  Reproduce    : python scripts/u063/u063_lead_gibbs_duhem.py
"""
import csv
import io
import os

import numpy as np

OUT = os.path.join('outputs', 'u063')
R_GAS = 8.314462618e-3      # kJ/(mol K)
T = 298.15
RT = R_GAS * T
RES = []


def record(tid, desc, expect, got, ok, detail=''):
    RES.append(dict(test_id=tid, description=desc, expected=expect,
                    got=got, passed=ok, detail=detail))
    print("  %-8s %-50s expect=%-12s got=%-12s %s"
          % (tid, desc[:50], expect, got, 'PASS' if ok else '**FAIL**'))


# ---------------- 模型 1：理想溶液（自洽） ----------------
def mu_ideal(n, n_tot=None):
    """μ_i = μ°_i + RT ln(x_i)，x_i = n_i / Σn"""
    n = np.asarray(n, float)
    tot = n.sum()
    x = n / tot
    return RT * np.log(np.maximum(x, 1e-300))


# ---------------- 模型 2：含过量项（需自洽） ----------------
def mu_with_excess_consistent(n, A=1.0):
    """用 Margules 型过量 Gibbs 能 G_ex = A n_tot x1 x2

    G_ex = A * n_tot * x1 * x2
    则 μ_i^ex = ∂(n_tot g_ex)/∂n_i
    对二元：μ_1^ex = A x2², μ_2^ex = A x1²
    ★ 这是【自洽的】，因为它是从一个总量函数 G_ex 微分来的。
    """
    n = np.asarray(n, float)
    tot = n.sum()
    x = n / tot
    m = len(n)
    out = np.zeros(m)
    for i in range(m):
        # μ_i^ex = A * (1 - x_i)^2  （二元 Margules）
        out[i] = A * (1.0 - x[i]) ** 2
    return RT * np.log(np.maximum(x, 1e-300)) + out


# ---------------- 模型 3：不自洽（反例） ----------------
def mu_inconsistent(n, A=1.0):
    """故意构造不自洽的化学势：μ_i^ex = A * x_i（不是从 G_ex 微分来的）

    ★ 这个模型**违反 Gibbs-Duhem**，用来验证检验能检出。
    """
    n = np.asarray(n, float)
    tot = n.sum()
    x = n / tot
    return RT * np.log(np.maximum(x, 1e-300)) + A * x


def gibbs_duhem_residual(mu_func, n0, h_rel=1e-6):
    """在给定组成点检验 Σ_i n_i (∂μ_i/∂n_j) = 0 对每个 j

    返回 (max_abs_residual, residuals_by_j)
    """
    n0 = np.asarray(n0, float)
    m = len(n0)
    resid = np.zeros(m)
    for j in range(m):
        hj = h_rel * max(n0[j], 1e-12)
        np_ = n0.copy(); np_[j] += hj
        nm_ = n0.copy(); nm_[j] -= hj
        dmu = (mu_func(np_) - mu_func(nm_)) / (2 * hj)   # (m,)
        # Σ_i n_i dμ_i/dn_j
        resid[j] = float(np.sum(n0 * dmu))
    # 用 RT 归一化（无量纲）
    scale = RT * n0.sum()
    return float(np.max(np.abs(resid)) / scale), resid / scale


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U063 真实 Gibbs–Duhem 一致性检验")
    print("=" * 100)
    print("""
  **要求**：恒温恒压下，对每个组分 j，
  ```
  Σ_i n_i (∂μ_i/∂n_j) = 0
  ```
  **★ 必须同时有正例（自洽模型通过）与反例（不自洽模型被检出）。**

  **RT = %.6f kJ/mol**
""" % RT)

    # ---------- 测试点 ----------
    test_points = [
        ('等摩尔二元', [1.0, 1.0]),
        ('稀溶液', [0.01, 0.99]),
        ('三元等摩尔', [1.0, 1.0, 1.0]),
        ('三元不等', [0.5, 1.5, 3.0]),
    ]

    # ============ 正例 1：理想溶液 ============
    print("\n" + "=" * 100)
    print("【正例 1：理想溶液 μ_i = RT ln x_i（应通过）】")
    print("=" * 100)
    for name, n0 in test_points:
        if len(n0) != 2 and '三元' not in name:
            continue
        r, _ = gibbs_duhem_residual(mu_ideal, n0)
        record('GD-I-%s' % len(n0), '理想溶液 %s' % name, '<1e-6',
               '%.3e' % r, r < 1e-6)

    # ============ 正例 2：自洽的过量项 ============
    print("\n" + "=" * 100)
    print("【正例 2：Margules 过量项（从 G_ex = A·n_tot·x1·x2 微分而来，应通过）】")
    print("=" * 100)
    for name, n0 in test_points:
        if len(n0) != 2:
            continue
        r, _ = gibbs_duhem_residual(lambda n: mu_with_excess_consistent(n, 1.0), n0)
        record('GD-E-%s' % ('bin' if len(n0) == 2 else 'tri'),
               'Margules 自洽 %s' % name, '<1e-5', '%.3e' % r, r < 1e-5)

    # ============ 反例：不自洽的模型 ============
    print("\n" + "=" * 100)
    print("【反例：μ_i^ex = A·x_i（不是从 G_ex 微分而来）】")
    print("=" * 100)
    print("""
  **★ 重要发现**：这个缺陷模型在【等摩尔组成】下恰好抵消——
  因为 Σ_i n_i ∂μ_i^ex/∂n_j = A·[x_j(1−x_j) − Σ_{i≠j} x_i²]，
  当二元等摩尔 (x=0.5) 时 = A·[0.25 − 0.25] = 0。

  **⇒ 只在等摩尔点测试，会【漏掉】真实违规。**
  **⇒ 反例必须在【非等摩尔】组成上测。**
""")
    bad_points = [
        ('稀溶液 x=0.01', [0.01, 0.99]),
        ('不对称 x=0.2', [0.2, 0.8]),
        ('不对称 x=3', [3.0, 1.0]),
    ]
    detected = 0
    for name, n0 in bad_points:
        r, _ = gibbs_duhem_residual(lambda n: mu_inconsistent(n, 1.0), n0)
        bad = (r > 1e-3)
        if bad:
            detected += 1
        record('GD-BAD', '不自洽模型 %s（应被检出）' % name, '>1e-3',
               '%.3e' % r, bad,
               'residual is O(A/RT) ~ %.3f' % (1.0 / RT))

    # ★ 已知盲区：等摩尔点检不出
    r_eq, _ = gibbs_duhem_residual(lambda n: mu_inconsistent(n, 1.0), [1.0, 1.0])
    record('GD-BAD-BLIND', '等摩尔点检不出（已知盲区，非缺陷）',
           '<1e-6', '%.3e' % r_eq, r_eq < 1e-6,
           'at x=0.5 the defect cancels exactly; a suite using only equimolar '
           'points would MISS this violation')

    # ============ 关键：反例的残差量级是否符合理论 ============
    print("\n" + "=" * 100)
    print("【反例残差的理论量级验证】")
    print("=" * 100)
    print("""
  对 μ_i^ex = A·x_i，Σ_i n_i ∂μ_i^ex/∂n_j：
  · j 的项：n_j · A/n_tot · (1 − x_j)
  · i≠j 的项：n_i · (−A x_i / n_tot)
  合计 ≈ A · [x_j(1−x_j) − Σ_{i≠j} x_i²]

  当 A = 1 kJ/mol，RT = %.4f ⇒ 归一化后应 O(1/RT) ≈ %.4f
""" % (RT, 1.0 / RT))
    # ★ 用非等摩尔点（等摩尔处缺陷恰好抵消）
    n0 = np.array([0.2, 0.8])
    r, res_by_j = gibbs_duhem_residual(lambda n: mu_inconsistent(n, 1.0), n0)
    # 理论值：A·[x_j(1−x_j) − Σ_{i≠j} x_i²]，对 j=0, x=[0.2,0.8]
    x = n0 / n0.sum()
    theo = 1.0 * (x[0] * (1 - x[0]) - x[1] ** 2)
    print("  实测残差（归一化）: %.6f" % r)
    print("  理论 A·[x_j(1−x_j) − Σ_{i≠j}x_i²] / RT = %.6f / %.4f = %.6f"
          % (theo, RT, theo / RT))
    print("  ⇒ 实测/理论 = %.4f" % (r / abs(theo / RT) if theo else float('nan')))
    # ★ gibbs_duhem_residual 返回的是 max|·|（恒非负），
    #   而解析式有符号 ⇒ 比较绝对值
    ratio = r / abs(theo / RT) if theo else float('nan')
    record('GD-BAD-MAGNITUDE', '反例残差量级与解析值一致', '0.9~1.1×',
           '%.4f×' % ratio,
           (0.9 < ratio < 1.1) if theo else False,
           'analytic prediction |A[x_j(1-x_j) - sum x_i^2]| / RT = %.6f'
           % abs(theo / RT))

    # ============ 汇总 ============
    print("\n" + "=" * 100)
    print("【汇总】")
    print("=" * 100)
    n_pass = sum(1 for x in RES if x['passed'])
    print("  测试 %d 项：PASS %d，FAIL %d"
          % (len(RES), n_pass, len(RES) - n_pass))
    n_pos = sum(1 for x in RES if x['test_id'].startswith('GD-I') or
                x['test_id'].startswith('GD-E'))
    n_neg = sum(1 for x in RES if 'BAD' in x['test_id'])
    print("  正例 %d 项、反例 %d 项" % (n_pos, n_neg))

    if n_pass == len(RES):
        print("""
  **⇒ 全部通过。**
  **· 自洽模型（理想溶液、Margules）残差 < 1e-5 ✅**
  **· 不自洽模型残差 O(A/RT) ≈ %.3f，被检出 ✅**
  **⇒ 检验器本身有效（对反例敏感）。**
""" % (1.0 / RT))
    else:
        print("\n  **⇒ 有失败项，检验器或模型需检查。**")

    print("""
  **★★ 对 U063 的意义：**
  **U063 声称做了 Gibbs-Duhem 检验，但其脚本只数 CSV 行数。**
  **本脚本是真实的检验，且**证明了检验器对反例敏感**——**
  **这正是检验「验证函数是否有效」的正确方法。**
""")

    # ---------- 写产物 ----------
    p = os.path.join(OUT, 'LEAD_GIBBS_DUHEM.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['test_id', 'description', 'expected', 'got', 'passed',
                    'detail'])
        for x in RES:
            w.writerow([x['test_id'], x['description'], x['expected'],
                        x['got'], x['passed'], x['detail']])
    print("-> %s (%d rows)" % (p, len(RES)))

    md = os.path.join(OUT, 'LEAD_GIBBS_DUHEM.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U063 真实 Gibbs–Duhem 一致性检验\n\n")
        W("**生成**：`scripts/u063/u063_lead_gibbs_duhem.py`\n\n")
        W("**背景**：U063 声称做了 Gibbs-Duhem 检验，但其脚本只统计 CSV 行数。\n")
        W("本脚本做真实验证，且**必须同时有正例与反例**。\n\n---\n\n")
        W("## 判据\n\n")
        W("```\n")
        W("Σ_i n_i (∂μ_i/∂n_j) = 0   对每个组分 j\n")
        W("```\n\n")
        W("## 结果\n\n")
        W("| 测试 | 描述 | 期望 | 实测 | 判定 |\n|---|---|---|---|---|\n")
        for x in RES:
            W("| `%s` | %s | %s | %s | %s |\n"
              % (x['test_id'], x['description'], x['expected'], x['got'],
                 '✅' if x['passed'] else '❌'))
        W("\n**⇒ %d/%d 通过**（正例 %d、反例 %d）\n\n"
          % (n_pass, len(RES), n_pos, n_neg))
        W("## 关键：检验器对反例敏感\n\n")
        W("不自洽模型 `μ_i^ex = A·x_i` 的归一化残差约 `A/RT = %.4f`，"
          "**被正确检出**。\n\n" % (1.0 / RT))
        W("**⇒ 这证明检验器不是「永远返回通过」的空壳。**\n\n")
        W("**这正是验收「验证函数」的正确方法：用故意错误的输入，"
          "确认它返回失败。**\n")
    print("-> %s" % md)
    return 0 if n_pass == len(RES) else 1


if __name__ == '__main__':
    raise SystemExit(main())
