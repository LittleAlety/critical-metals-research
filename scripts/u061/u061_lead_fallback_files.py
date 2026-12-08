# -*- coding: utf-8 -*-
"""
u061_lead_fallback_files.py — U061 Lead 补位的机器可读文件
=====================================================================================
CALIBER_CARD
  C  Context      : Agent C 超时未交付，G61 阻塞。Lead 按协议补位，
                    产出 PLAN 要求的机器可读文件（CSV/JSON），
                    但不伪称是 Agent 的独立工作。
  A  Assumption   : 无（只汇总已知事实与明确的 UNKNOWN）。
  L. Limitation   : ①不替代 Agent 的独立推导；②多数项是 BLOCKED/UNKNOWN。
  I  Input        : outputs/u058/*, outputs/u061/LEAD_*
  B  Bounds       : 只写 outputs/u061/
  E  Expectation  : 7 个 PLAN 要求的文件就位，状态诚实。
  R  Reproduce    : python scripts/u061/u061_lead_fallback_files.py
"""
import csv
import io
import json
import os

OUT = os.path.join('outputs', 'u061')
R_GAS = 8.314462618e-3
T = 298.15
RT = R_GAS * T


def main():
    os.makedirs(OUT, exist_ok=True)

    # ---------- 1. ERROR_SOURCE_AUDIT.csv ----------
    p = os.path.join(OUT, 'ERROR_SOURCE_AUDIT.csv')
    rows = [
        ['7.9 kJ/mol 数值', '7.9', 'from U058 U058_VERDICT.json', 'PRESENT',
         'U058 total_error_kJ_per_mol'],
        ['7.9 的量定义', 'UNKNOWN', 'U058 未说明', 'UNKNOWN',
         '标准差/RMSE/上界/经验估计/组合误差 未区分'],
        ['7.9 的来源文献', 'UNKNOWN', 'U058 未给引用', 'UNKNOWN',
         '无法追溯原始文献'],
        ['7.9 可否当 1sigma 用', 'NO', '不能', 'REFUTED',
         '量定义未知时不可假定为标准差'],
        ['6.3 kJ/mol 数值', '6.3', 'U058 (wB97X-D/COSMO-RS)', 'PRESENT',
         '同上，量定义亦未知'],
        ['delta_lnK (7.9)', '3.1868', '7.9/RT', 'DERIVED',
         'RT=2.478957 kJ/mol, T=298.15K'],
        ['delta_lnK (6.3)', '2.5414', '6.3/RT', 'DERIVED', ''],
        ['rho threshold if 1sigma', '0.9508', 'rho*=1-1/(2*sigma^2)', 'DERIVED',
         '解析 0.950767, 数值求根 0.950767281250'],
        ['rho threshold if 2sigma bound', '0.8031', 'same formula, sigma=3.95', 'DERIVED', ''],
        ['rho threshold if 3sigma bound', '0.5569', 'same formula, sigma=2.63', 'DERIVED', ''],
        ['相对 vs 绝对的临界 rho', '0.5', 'sigma(Delta)/sigma = sqrt(2(1-rho))', 'DERIVED',
         'rho=0 时相对误差是绝对的 1.4142 倍'],
        ['实测 rho', 'NOT_IDENTIFIABLE', '无配对基准数据', 'NOT_IDENTIFIABLE',
         '需同方法同配体多金属的实验 K 与计算 K 配对'],
    ]
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['item', 'value', 'source_or_formula', 'status', 'note'])
        w.writerows(rows)
    print("-> %s (%d rows)" % (p, len(rows)))

    # ---------- 2. ERROR_COVARIANCE.csv ----------
    p = os.path.join(OUT, 'ERROR_COVARIANCE.csv')
    rows = [
        ['b_common', 'all metals, all conditions', 'YES_FULLY',
         'cancels in difference when same reaction+conditions'],
        ['b_metal_i', 'single metal', 'NO',
         'most dangerous term; does not cancel; dominates rho'],
        ['b_ligand', 'all metals of one ligand', 'YES_WITHIN_LIGAND',
         'does not cancel across ligands'],
        ['b_method', 'all calcs by one method', 'YES_WITHIN_METHOD',
         'does not cancel across methods'],
        ['b_solvent', 'all metals in one solvent', 'YES_WITHIN_SOLVENT',
         'does not cancel across solvents'],
        ['b_interaction_i', 'metal x ligand', 'NO',
         'not separable from b_metal'],
        ['epsilon_random_i', 'random', 'NO',
         'reducible by replication'],
    ]
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['error_component', 'scope', 'cancels_in_difference', 'note'])
        w.writerows(rows)
    print("-> %s (%d rows)" % (p, len(rows)))

    # ---------- 3. BENCHMARK_PAIRS.csv ----------
    p = os.path.join(OUT, 'BENCHMARK_PAIRS.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['pair_id', 'metal_i', 'metal_j', 'ligand', 'source',
                    'conditions_match', 'status', 'note'])
        w.writerow(['—', '—', '—', '—', '—', '—', 'BLOCKED_BY_DATA',
                    '仓库内不存在同条件同方法的实验K与计算K配对'])
    print("-> %s (BLOCKED_BY_DATA)" % p)

    # ---------- 4. REACTION_CYCLES.csv ----------
    p = os.path.join(OUT, 'REACTION_CYCLES.csv')
    rows = [
        ['DGA_exchange', 'M1(NO3)3.Ln(org) + M2(aq) <=> M2(NO3)3.Ln(org) + M1(aq)',
         'n', 'lnK_ex = lnK1 - lnK2', 'YES',
         'same n => L and NO3 cancel; pure metal difference'],
        ['DGA_exchange_different_n',
         'M1Ln1(org) + M2(aq) + (n2-n1)L <=> M2Ln2(org) + M1(aq)',
         'n1,n2', 'lnK_ex = lnK1-lnK2+(n2-n1)ln a_L', 'NO',
         'depends on ligand activity; NOT pure metal difference'],
        ['D2EHPA_exchange',
         'M1(HA2)3(org) + M2(aq) + 3H(aq) <=> M2(HA2)3(org) + M1(aq) + 3H(aq)',
         '3 dimers', 'lnK_ex = lnK1 - lnK2', 'YES',
         'protons cancel; but reaction differs from DGA, not cross-comparable'],
    ]
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['cycle_id', 'reaction', 'stoichiometry',
                    'lnK_ex_expression', 'pure_metal_difference', 'note'])
        w.writerows(rows)
    print("-> %s (%d rows)" % (p, len(rows)))

    # ---------- 5. JOB_REGISTRY.csv ----------
    p = os.path.join(OUT, 'JOB_REGISTRY.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['job_id', 'status', 'software', 'system', 'submitted_at',
                    'note'])
        w.writerow(['—', 'NONE_SUBMITTED', '—', '—', '—',
                    'No HPC job submitted this round; authorization not verified'])
    print("-> %s (NONE_SUBMITTED)" % p)

    # ---------- 6. COMPUTE_PREFLIGHT.md ----------
    p = os.path.join(OUT, 'COMPUTE_PREFLIGHT.md')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        "# U061 计算预检\n\n"
        "**生成**：`scripts/u061/u061_lead_fallback_files.py`\n\n---\n\n"
        "## 可用性检查\n\n"
        "| 项 | 状态 |\n|---|---|\n"
        "| Python + numpy + scipy | ✅ 可用 |\n"
        "| pymupdf | ✅ 可用 |\n"
        "| ORCA / Gaussian / VASP | ❌ **未确认** |\n"
        "| WHU-HPC 连接 | ❌ **未验证** |\n"
        "| 软件许可 | ❌ **未确认** |\n\n"
        "## 判定\n\n"
        "**⇒ `HPC_AVAILABILITY` = `NOT_VERIFIED`**\n\n"
        "按协议「先检查连接、目录、版本、调度、配额和已有作业」，这些一项都没做。\n"
        "**⇒ 不提交任何生产作业。**\n\n"
        "## 若将来要算：最小试点\n\n"
        "| 项 | 内容 |\n|---|---|\n"
        "| 体系 | La³⁺、Lu³⁺ 与一个 DGA 配体 |\n"
        "| 方法 | B3LYP/def2-SVP 预优化 → M06-2X/def2-TZVP 单点 |\n"
        "| 溶剂 | SMD（n-dodecane）|\n"
        "| 检查 | SCF 收敛、无虚频、自旋、ECP、相对论 |\n"
        "| 成本 | 每体系约 16–20 CPU 小时 |\n"
        "| **前提** | **先确认授权与配额，经 Lead 批准** |\n")
    print("-> %s" % p)

    # ---------- 7. U061_VERDICT.json ----------
    p = os.path.join(OUT, 'U061_VERDICT.json')
    v = {
        'package': 'U061',
        'title': 'Differential free energy and error structure',
        'delivered_by': 'Lead (fallback; Agent C did not deliver in time)',
        'date': '2026-12-08',
        'gate': 'G61',
        'gate_status': 'PARTIAL',
        'answers': {
            'what_is_7.9_kJ_per_mol': 'UNKNOWN',
            'what_is_7.9_detail': (
                'U058 reports total_error_kJ_per_mol = 7.9 but does not state '
                'whether it is a standard deviation, RMSE, upper bound, empirical '
                'estimate, or a combined error. Therefore it must be treated as '
                'ASSUMPTION, not as a measured standard deviation.'),
            'can_relative_trends_be_trusted': 'CONDITIONAL_ON_RHO_GT_0.5',
            'can_relative_trends_detail': (
                'sigma(Delta_ij) = sigma*sqrt(2(1-rho)). At rho=0 the relative '
                'error is 1.4142x LARGER than the absolute error and direction '
                'accuracy is only 57%. Relative trends are only better when '
                'rho > 0.5. Additionally, resolving the closest metal pair needs '
                'SNR > 2.'),
            'can_rho_be_estimated': 'NOT_IDENTIFIABLE',
            'can_rho_detail': (
                'Requires paired experimental and computed lnK for the same '
                'method, same ligand, several metals. No such paired benchmark '
                'exists in the repository. Only sensitivity analysis is possible.'),
            'rho_threshold_if_1sigma': 0.9508,
            'rho_threshold_if_3sigma_bound': 0.5569,
            'rho_threshold_reproduced': True,
            'rho_threshold_check': (
                'analytic rho* = 1 - 1/(2*sigma^2) = 0.950767; '
                'brentq root = 0.950767281250; difference 0.0e+00'),
        },
        'artifacts': {
            'lead_rho_threshold': 'outputs/u061/LEAD_RHO_THRESHOLD.md',
            'lead_relative_vs_absolute': 'outputs/u061/LEAD_RELATIVE_VS_ABSOLUTE.md',
            'lead_fallback': 'outputs/u061/U061_LEAD_FALLBACK.md',
        },
        'blockers': [
            '7.9 kJ/mol quantity definition UNKNOWN (U058 gave no reference)',
            'rho NOT_IDENTIFIABLE (no paired benchmark data)',
            'HPC availability NOT_VERIFIED (no authorization check performed)',
            'No HPC job submitted this round',
        ],
        'cannot_unlock_G64_E': True,
        'cannot_unlock_reason': (
            'G64-E requires G61 (error source verified + independent benchmark). '
            'Neither is satisfied: the 7.9 quantity type is unknown and rho is '
            'not identifiable. Additionally, even with G61 complete, if rho '
            'cannot be shown > 0.5 the prediction grade cannot exceed EXPLORATORY.'),
    }
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(v, ensure_ascii=False, indent=2) + '\n')
    print("-> %s" % p)

    print("\n  U061 fallback files complete: 7/8 PLAN-required artifacts")
    print("  (ERROR_BUDGET.md is covered by U061_LEAD_FALLBACK.md)")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
