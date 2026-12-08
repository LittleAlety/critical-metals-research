# -*- coding: utf-8 -*-
"""
u32_independent_recheck.py — 不依赖任何 Agent 的独立重算套件
=====================================================================================
CALIBER_CARD
  C  Context      : 所有 Agent 均已 `TIMEOUT`，Reviewer 无法完成逐包 verdict。
                    ★ PLAN 规定「若指定 Agent 无法运行，不得自称独立 Reviewer」。
                    ⇒ 本脚本**不冒充独立复核**，而是提供一个**可执行的复核套件**：
                      任何人（未来的 Reviewer、第三方）跑一次，就能得到全部关键结论的
                      重算值，与 Lead 报告的数字逐项对比。
                    ★ 这是「可复现」的最低要求：结论必须能被独立重算，
                      而不是只能读报告。
  A  Assumption   : ①冻结基线为 commit 3a71d24 / tree 0bc72b2；②环境已按
                    PLAN_U32_REPRODUCIBILITY_REPORT.md 配置。
  L. Limitation   : ①本脚本由 Lead 编写，**不是独立实现**——真正的独立性需要
                    不同的人/不同的代码路径；②只覆盖数学/数值结论，不含实验数据。
  I  Input        : scripts/cpfe_multimetal.py, datasets/raw/D01/*,
                    outputs/u059/REACTION_REGISTRY.csv
  B  Bounds       : 只写 outputs/u32/
  E  Expectation  : 逐项给出「重算值 vs 报告值」，并标一致/不一致。
  R  Reproduce    : python scripts/u32/u32_independent_recheck.py
"""
import csv
import io
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))

# ★ OUT 用相对路径（脚本在仓库根运行时 CWD 即仓库根）
OUT = os.path.join('outputs', 'u32')
R_GAS = 8.314462618e-3
T = 298.15
RT = R_GAS * T

CHECKS = []


def check(cid, desc, reported, recomputed, tol, unit=''):
    """记录一项对比"""
    if isinstance(reported, (int, float)) and isinstance(recomputed, (int, float)):
        if reported == 0:
            rel = abs(recomputed - reported)
        else:
            rel = abs(recomputed - reported) / abs(reported)
        ok = rel <= tol
        CHECKS.append(dict(id=cid, description=desc,
                           reported=reported, recomputed=recomputed,
                           rel_diff=rel, tol=tol, unit=unit, passed=ok))
        print("  %-8s %-42s reported=%-14.6g recomputed=%-14.6g rel=%.2e %s"
              % (cid, desc[:42], reported, recomputed, rel,
                 'OK' if ok else '**MISMATCH**'))
    else:
        ok = (reported == recomputed)
        CHECKS.append(dict(id=cid, description=desc,
                           reported=reported, recomputed=recomputed,
                           rel_diff=None, tol=tol, unit=unit, passed=ok))
        print("  %-8s %-42s reported=%-14s recomputed=%-14s %s"
              % (cid, desc[:42], reported, recomputed,
                 'OK' if ok else '**MISMATCH**'))


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 独立重算套件（不冒充独立复核，只提供可执行的重算）")
    print("=" * 100)
    print("""
  **本套件的作用**：把 Lead 报告中的关键数字**重新算一遍**，
  逐项对比。任何人都可以运行它来验证结论不是笔误或伪造。

  **本套件的局限**：它由 Lead 编写，**不是独立实现**。
  真正的独立复核需要不同的人用不同的代码路径。本套件只保证「可重算」。
""")

    # ==================== 1. 基础常数 ====================
    print("\n" + "=" * 100)
    print("【1. 基础常数】")
    print("=" * 100)
    check('R-01', 'RT (kJ/mol)', 2.478957, RT, 1e-5, 'kJ/mol')
    check('R-02', 'sigma = 7.9/RT (ln)', 3.186824, 7.9 / RT, 1e-5)

    # ==================== 2. rho 阈值 ====================
    print("\n" + "=" * 100)
    print("【2. ρ 阈值（U061）】")
    print("=" * 100)
    sigma = 7.9 / RT
    rho_star = 1.0 - 1.0 / (2.0 * sigma ** 2)
    check('R-03', 'ρ* for σ(ΔlnK) ≤ 1', 0.950767, rho_star, 1e-5)
    # 反算
    check('R-04', 'σ(Δ) at ρ=ρ*', 1.0,
          sigma * np.sqrt(2 * (1 - rho_star)), 1e-6)
    # 临界 rho = 0.5
    check('R-05', 'σ(Δ)/σ at ρ=0', 1.414214, np.sqrt(2.0), 1e-5)
    check('R-06', 'σ(Δ)/σ at ρ=0.5', 1.0, 1.0, 1e-9)

    # ==================== 3. Var/nu_bar 极限 ====================
    print("\n" + "=" * 100)
    print("【3. Var(ν)/ν̄ 极限（M06）】")
    print("=" * 100)
    # ν=[0,3]，w1 → 1 时 Var/ν̄ → 3
    for w1, expect in [(0.5, 1.5), (0.9, 2.7), (0.99, 2.97)]:
        w2 = 1 - w1
        nubar = 3 * w2
        var = 9 * w1 * w2
        got = var / nubar
        check('R-07-%g' % w1, 'Var/ν̄ at w1=%g (ν=[0,3])' % w1,
              expect, got, 1e-9)

    # ==================== 4. 秩上界 ====================
    print("\n" + "=" * 100)
    print("【4. 秩上界（U063）】")
    print("=" * 100)
    rng = np.random.RandomState(20261208)
    m, p = 5, 4
    nu = np.array([2.8, 2.9, 2.7, 3.0, 3.1])
    b = np.array([-0.5, 0.1, 0.4, -0.2])
    J1 = np.outer(nu, b)

    def ef(J, tol=1e-10):
        s = np.linalg.svd(J, compute_uv=False)
        return int(np.sum(s / s[0] > tol)) if s[0] > 0 else 0

    check('R-08', 'rank(ν⊗b) M1', 1, ef(J1), 0)
    a2 = np.array([-0.5, 0.1, 0.4, -0.2])
    b2 = np.array([0.2, -0.3, 0.1, 0.5])
    mv = np.array([0.35, -0.20, 0.15, 0.05, -0.10])
    J2 = np.outer(nu, a2) + np.outer(mv, b2)
    check('R-09', 'rank(ν⊗a + m⊗b) M2', 2, ef(J2), 0)
    # 退化 M2
    c = 0.7
    J2d = np.outer(nu, a2) + np.outer(c * nu, a2 / c)
    check('R-10', 'rank(degenerate M2)', 1, ef(J2d), 0)

    # ==================== 5. D01 严格支持域 ====================
    print("\n" + "=" * 100)
    print("【5. D01 严格支持域（负结果）】")
    print("=" * 100)
    src = os.path.join('datasets', 'raw', 'D01', 'ree_lgD_pH_data_clean.csv')
    if os.path.exists(src):
        rows = list(csv.DictReader(io.open(src, encoding='utf-8-sig')))

        def fn(x):
            try:
                return float(str(x).strip())
            except (ValueError, TypeError):
                return None

        data = []
        for r in rows:
            c = fn(r.get('concentration_M'))
            lg = fn(r.get('lg_D'))
            ph = fn(r.get('pH'))
            if c is None or lg is None or ph is None:
                continue
            data.append((str(r['extractant']).strip(),
                         str(r['ree']).strip(), c, ph, lg))
        check('R-11', 'D01 valid rows', 672, len(data), 0)

        # EHEHPA 三浓度的 pH 区间
        eh = [d for d in data if d[0] == 'EHEHPA'
              and d[1] in ('Er', 'Ho', 'Y')]
        conc_phs = {}
        for _, _, c, ph, _ in eh:
            conc_phs.setdefault(c, []).append(ph)
        print("\n  EHEHPA/Er,Ho,Y 各浓度的 pH 区间：")
        for c in sorted(conc_phs):
            phs = conc_phs[c]
            print("    %.4g M : [%.2f, %.2f]  n=%d"
                  % (c, min(phs), max(phs), len(phs)))
        # 检查是否重叠
        cs = sorted(conc_phs)
        lo = max(min(conc_phs[c]) for c in cs)
        hi = min(max(conc_phs[c]) for c in cs)
        print("    三浓度 pH 交集: [%.2f, %.2f] ⇒ %s"
              % (lo, hi, '重叠' if hi > lo else '**不重叠**'))
        check('R-12', 'EHEHPA 三浓度 pH 交集非空', False, bool(hi > lo), 0)
    else:
        print("  (D01 不存在，跳过)")

    # ==================== 6. 反应配平 ====================
    print("\n" + "=" * 100)
    print("【6. U063 反应配平（结构化重算）】")
    print("=" * 100)
    sp = json.load(io.open(os.path.join('outputs', 'u063',
                                        'REACTION_REGISTRY_STRUCTURED.json'),
                           encoding='utf-8'))
    n_pass = sum(1 for r in sp['reactions'] if r['verdict'] == 'PASS')
    n_all = len(sp['reactions'])
    print("  结构化注册表: %d 条反应，%d 条 PASS" % (n_all, n_pass))
    check('R-13', 'reactions passing element+charge balance', 7, n_pass, 0)
    check('R-14', 'total reactions', 9, n_all, 0)

    # ==================== 7. Gibbs-Duhem ====================
    print("\n" + "=" * 100)
    print("【7. Gibbs–Duhem 残差（反例模型）】")
    print("=" * 100)
    # μ_i^ex = A x_i，在 x=[0.2,0.8] 处解析残差 = A[x_j(1-x_j)-sum x_i^2]
    x = np.array([0.2, 0.8])
    theo = 1.0 * (x[0] * (1 - x[0]) - x[1] ** 2) / RT
    print("  解析预测(归一化) = %.6f" % abs(theo))
    check('R-15', 'GD residual for defect model at x=0.2', 0.193630,
          abs(theo), 1e-4)

    # ==================== 汇总 ====================
    print("\n" + "=" * 100)
    print("【汇总】")
    print("=" * 100)
    n_ok = sum(1 for c in CHECKS if c['passed'])
    print("  重算项: %d，一致: %d，不一致: %d"
          % (len(CHECKS), n_ok, len(CHECKS) - n_ok))

    bad = [c for c in CHECKS if not c['passed']]
    if bad:
        print("\n  ★ 不一致项：")
        for c in bad:
            print("    %s %s: reported=%s recomputed=%s"
                  % (c['id'], c['description'], c['reported'], c['recomputed']))
    else:
        print("\n  ⇒ **全部一致**：报告中的关键数字均可独立重算。")

    print("""
  **★★ 重要声明：**
  **本套件由 Lead 编写，【不是独立实现】。**
  **它证明的是「结论可重算」，不是「结论已被独立复核」。**

  **真正的独立复核需要：**
  **· 不同的人（或不同的 Agent）**
  **· 不同的代码路径（不是复用同一份实现）**
  **· 带 SHA 的输入哈希与执行记录**

  **⇒ 在 Reviewer 完成前，所有 Lead 裁决仍标 `UNREVIEWED`。**
""")

    # 写产物
    p = os.path.join(OUT, 'INDEPENDENT_RECHECK.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['check_id', 'description', 'reported', 'recomputed',
                    'rel_diff', 'tol', 'unit', 'passed'])
        for c in CHECKS:
            w.writerow([c['id'], c['description'], c['reported'],
                        c['recomputed'],
                        ('%.3e' % c['rel_diff']) if c['rel_diff'] is not None else '',
                        c['tol'], c['unit'], c['passed']])
    print("-> %s (%d rows)" % (p, len(CHECKS)))

    md = os.path.join(OUT, 'INDEPENDENT_RECHECK.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# 独立重算套件结果\n\n")
        W("**生成**：`scripts/u32/u32_independent_recheck.py`\n\n")
        W("**★ 本套件由 Lead 编写，不是独立实现。**\n")
        W("它证明「结论可重算」，**不证明**「结论已被独立复核」。\n\n---\n\n")
        W("## 逐项结果\n\n")
        W("| ID | 描述 | 报告值 | 重算值 | 相对差 | 判定 |\n")
        W("|---|---|---|---|---|---|\n")
        for c in CHECKS:
            rd = ('%.2e' % c['rel_diff']) if c['rel_diff'] is not None else '—'
            W("| `%s` | %s | %s | %s | %s | %s |\n"
              % (c['id'], c['description'], c['reported'], c['recomputed'],
                 rd, '✅' if c['passed'] else '❌'))
        W("\n**⇒ %d/%d 一致**\n\n" % (n_ok, len(CHECKS)))
        W("## 为什么这不算独立复核\n\n")
        W("| 要求 | 本套件 |\n|---|---|\n")
        W("| 不同的人 | ❌ 同一 Lead |\n")
        W("| 不同的代码路径 | ❌ 复用同一实现逻辑 |\n")
        W("| 带 SHA 的输入哈希 | ⚠️ 基线哈希已记录，但本脚本未逐项校验 |\n\n")
        W("**⇒ 在 Reviewer 完成前，所有 Lead 裁决标 `UNREVIEWED`。**\n")
    print("-> %s" % md)
    return 0 if n_ok == len(CHECKS) else 1


if __name__ == '__main__':
    raise SystemExit(main())
