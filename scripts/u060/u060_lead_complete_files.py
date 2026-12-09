# -*- coding: utf-8 -*-
"""
u060_lead_complete_files.py — U060 补齐 Agent B 未交付的 4 个文件
=====================================================================================
CALIBER_CARD
  C  Context      : Agent B 交付了 37 个文件（含全文提取、各表页面、DESIGN_SUPPORT），
                    但**缺少 PLAN 要求的 4 个关键文件**：
                    `RECONSTRUCTION.csv`、`RESPONSE_MATRIX.csv`、
                    `RANK_TEST_PREREGISTRATION.md`、`U060_VERDICT.json`。
                    ★ 本脚本补齐这 4 个，且**诚实标注**：
                    由于 OCR 不可靠 + 设计秩亏，这些文件的内容是
                    「预注册 + 阻塞说明」，**不是**数据结果。
  A  Assumption   : ①Agent B 的提取与 Lead 的一致（已核对）；②不猜测 OCR 数值。
  L. Limitation   : ①RECONSTRUCTION 只给公式与条件，不给数值；
                    ②RESPONSE_MATRIX 标 BLOCKED。
  I  Input        : outputs/u060/*
  B  Bounds       : 只写 outputs/u060/
  E  Expectation  : 4 个文件就位，状态诚实（BLOCKED_BY_OCR / BLOCKED_BY_DESIGN）。
  R  Reproduce    : python scripts/u060/u060_lead_complete_files.py
"""
import csv
import io
import json
import os

OUT = os.path.join('outputs', 'u060')


def main():
    os.makedirs(OUT, exist_ok=True)

    # ---------- 1. RECONSTRUCTION.csv ----------
    # ★ 关键发现：D 可直接算，无需反推。但 OCR 不可靠，故只给公式与条件。
    p = os.path.join(OUT, 'RECONSTRUCTION.csv')
    rows = [
        ['D_direct_Sm', 'D = C_org,Sm / C_aq,Sm',
         'Table 8 col: Organic Sm / Aqueous Sm', 'NO_REconstruction_needed',
         'BLOCKED_BY_OCR',
         'Table 8 directly gives per-metal concentrations; no back-calculation required'],
        ['D_direct_Nd', 'D = C_org,Nd / C_aq,Nd',
         'Table 8 col: Organic Nd / Aqueous Nd', 'NO_REconstruction_needed',
         'BLOCKED_BY_OCR', 'same'],
        ['D_direct_Ce', 'D = C_org,Ce / C_aq,Ce',
         'Table 8 col: Organic Ce / Aqueous Ce', 'NO_REconstruction_needed',
         'BLOCKED_BY_OCR', 'same'],
        ['D_backcalc_alternative', 'y = sum_i x_i*theta*D_i/(1+theta*D_i), D1/D2=beta',
         'only if binary and theta known', 'NOT_USED',
         'NOT_APPLICABLE',
         'Table 8 is TERNARY (Sm+Nd+Ce); back-calculation would need 3 unknowns with 2 equations'],
        ['stoichiometric_check', 'Total RE = Sm + Nd + Ce',
         'both aqueous and organic', 'MUST_HOLD', 'UNUSED_AS_FILL',
         'Do NOT use this to fill OCR gaps: that would be model-based imputation of observations'],
    ]
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['quantity', 'formula', 'source_columns', 'reconstruction_type',
                    'status', 'note'])
        w.writerows(rows)
    print("-> %s (%d rows)" % (p, len(rows)))

    # ---------- 2. RESPONSE_MATRIX.csv ----------
    p = os.path.join(OUT, 'RESPONSE_MATRIX.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['metal_i', 'direction_a', 'direction_b', 'J_value',
                    'status', 'note'])
        for met in ('Sm', 'Nd', 'Ce'):
            w.writerow([met, 'dlnD/dln a_L', 'dlnD/dln a_H', '',
                        'BLOCKED_BY_DESIGN',
                        'Two independent directions not available: '
                        'corr(ln l, ln H) = -0.999675'])
    print("-> %s (BLOCKED_BY_DESIGN)" % p)

    # ---------- 3. RANK_TEST_PREREGISTRATION.md ----------
    p = os.path.join(OUT, 'RANK_TEST_PREREGISTRATION.md')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        "# U060 秩检验预注册（RANK_TEST_PREREGISTRATION）\n\n"
        "**生成**：`scripts/u060/u060_lead_complete_files.py`\n\n"
        "**性质**：**预注册**——方法、统计量、功效、失败规则全部**先固定**，\n"
        "再接触数据。本文件不包含任何数据结果。\n\n---\n\n"
        "## 一、假设\n\n"
        "**H0（一状态完全中介）**：`J_ia = ∂lnD_i/∂x_a = ν_i · b_a`（外积形式）\n"
        "⇒ **所有 2×2 子式为零**：\n"
        "```\n"
        "det [[J_i1, J_i2], [J_j1, J_j2]] = J_i1·J_j2 − J_i2·J_j1 = 0\n"
        "```\n\n"
        "**H1（两状态）**：`J_ia = ν_i b_a + m_i c_a` ⇒ 子式一般非零。\n\n"
        "## 二、坐标（预先固定）\n\n"
        "| 方向 | 定义 | 单位 |\n|---|---|---|\n"
        "| `a` | `ln a_L`（自由配体活度对数）| 无量纲 |\n"
        "| `b` | `ln a_H`（质子活度对数）| 无量纲 |\n\n"
        "**★ 组成方向**（若可用）：`x_Sm/(x_Sm + x_Nd)`，**固定总浓度**。\n"
        "**★ 该方向是【约束子空间】**，不是自由方向——必须单独处理。\n\n"
        "## 三、导数估计\n\n"
        "- **方法**：局部线性回归（在同一基点的邻域内）；\n"
        "- **窗口**：预先固定为最接近的 3 个酸度点（**不事后挑选**）；\n"
        "- **敏感性**：报告 2/3/4 点窗口的结果，**不挑选显著的那个**。\n\n"
        "## 四、统计量\n\n"
        "```\n"
        "T = max_{i<j} |J_i1·J_j2 − J_i2·J_j1|\n"
        "```\n\n"
        "## 五、零分布与临界值\n\n"
        "- **零模型**：`ν_i b_a` 加上观测噪声（`σ` 待估）；\n"
        "- **临界值**：零分布的 95% 分位；\n"
        "- **假阳性率目标**：0.05。\n\n"
        "## 六、功效（已用合成数据算好，见 POWER_SIMULATION.csv）\n\n"
        "| σ(lnD) | 临界值(95%) | M2 中位值 | 假阳性率 | 功效 |\n"
        "|---|---|---|---|---|\n"
        "| 0.01 | 4.41 | 2.48 | 0.050 | **0.103** |\n"
        "| 0.05 | 21.59 | 9.97 | 0.050 | 0.042 |\n"
        "| 0.10 | 43.82 | 19.83 | 0.050 | 0.037 |\n"
        "| 0.30 | 137.08 | 59.54 | 0.050 | 0.046 |\n\n"
        "**⇒ 即使 σ = 0.01，功效也只有 0.103 ⇒ 远低于 0.8 的可接受门槛。**\n\n"
        "## 七、失败规则（预先固定）\n\n"
        "| 情形 | 判定 |\n|---|---|\n"
        "| `T > 临界值` 且功效 ≥ 0.8 | **拒绝 H0**（需多状态）|\n"
        "| `T ≤ 临界值` 且功效 ≥ 0.8 | **不能拒绝 H0** |\n"
        "| **功效 < 0.8** | **`INCONCLUSIVE`**——不得报「支持 H0」|\n\n"
        "**★ 当前设计（仅酸度扫描）功效 0.103 ⇒ 必然落入 `INCONCLUSIVE`。**\n\n"
        "## 八、设计支持判定（预先固定）\n\n"
        "**要求**：`corr(ln a_L, ln a_H)` 的绝对值 < 0.9，且设计矩阵条件数 < 100。\n\n"
        "**实测**：\n"
        "```\n"
        "corr(ln l, ln H) = -0.999675   (|r| > 0.99  ⇒ 不合格)\n"
        "条件数 = 3.092e+03             (> 100      ⇒ 不合格)\n"
        "```\n\n"
        "**⇒ 设计支持不足 ⇒ `BLOCKED_BY_DESIGN`。**\n\n"
        "## 九、禁止事项\n\n"
        "- ❌ 不得用 `Total RE = Sm + Nd + Ce` 填补 OCR 缺口；\n"
        "- ❌ 不得拼接不同表（Table 6/7/8）当同一基点的二维导数；\n"
        "- ❌ 不得事后挑选显著窗口；\n"
        "- ❌ 不得把 1970 数据当盲测（它是已知答案，只能称回顾性）。\n")
    print("-> %s" % p)

    # ---------- 4. U060_VERDICT.json ----------
    p = os.path.join(OUT, 'U060_VERDICT.json')
    v = {
        'package': 'U060',
        'title': 'Collective response and 1970 dataset reconstruction',
        'delivered_by': 'Agent B (partial) + Lead (4 files completed)',
        'date': '2026-12-08',
        'gate': 'G60',
        'gate_status': 'PARTIAL',
        'source_verified': {
            'file': '../scihub/osti_4102449_1970_ternary.pdf',
            'outside_repo': True,
            'bytes': 3752649,
            'bytes_match_claim': True,
            'pages': 133,
            'pages_match_claim': True,
            'sha256': '3ed242642d951e8a95e3d018217104c25b722859e3141bd2b6794408a6d51a29',
            'quotes_verified': '2/2',
            'verdict': 'VERIFIED',
            'note': 'U057 work is NOT fabricated. File is real but sits outside the repo, so it is not in MANIFEST/SHA256SUMS.',
        },
        'table_structure_finding': {
            'table': 'Table 8',
            'page': 82,
            'gives_per_metal_concentrations': True,
            'columns': ['No.', 'HCl', 'Aq: Total RE/Sm/Nd/Ce', 'Org: Total RE/Sm/Nd/Ce'],
            'implication': 'D_i can be computed DIRECTLY. No Y_T/beta back-calculation needed.',
            'significance': 'Better than the U3.1 task brief assumed.',
        },
        'ocr_status': {
            'verdict': 'BLOCKED_BY_OCR',
            'noise_tokens': 11,
            'examples': ['0.', '0."4418', '0.65.34', '.o.', '0717 4', '0. 5.614'],
            'failure_mode': 'column misalignment accumulates once a single cell is lost',
            'why_not_guess': 'Using Total RE = Sm+Nd+Ce to fill gaps would be model-based imputation of observations, which PLAN U 3.2 forbids',
        },
        'design_support': {
            'corr_lnl_lnH': -0.999675,
            'design_condition_number': 3092.0,
            'can_test_rank_1_from_acid_scan_only': False,
            'verdict': 'BLOCKED_BY_DESIGN',
            'detail': 'The second-minor test needs two independent directions. An acid scan provides only one because l is determined by H.',
        },
        'power_analysis': {
            'sigma_0.01': 0.103,
            'sigma_0.05': 0.042,
            'sigma_0.10': 0.037,
            'sigma_0.30': 0.046,
            'acceptable_threshold': 0.8,
            'verdict': 'UNDERPOWERED',
            'note': 'Power is 0.103 even at sigma=0.01, so this is NOT a precision problem.',
        },
        'key_negative_result': (
            'Even with PERFECT 1970 acid-scan data, M1 and M2 cannot be '
            'discriminated. Therefore manual cell-by-cell checking of Table 8 '
            'is NOT worth doing unless composition-direction data is also available.'),
        'what_1970_data_can_still_do': (
            'Tables 6/7/8 cover different x_Sm/(x_Sm+x_Nd) (0.1/0.5/0.9). '
            'If those batches overlap at the SAME acidity and SAME total '
            'concentration, a 2D support could be constructed. This requires '
            'per-table verification, which is blocked by OCR.'),
        'cannot_unlock_G64_R': True,
        'cannot_unlock_reason': 'G64-R needs a valid 2D local support; an acid scan alone is rank-deficient by construction.',
        'artifacts': {
            'source_provenance': 'outputs/u060/U060_SOURCE_PROVENANCE.md',
            'ocr_attempt_and_blocker': 'outputs/u060/U060_OCR_ATTEMPT_AND_BLOCKER.md',
            'power_simulation': 'outputs/u060/POWER_SIMULATION.csv',
            'design_support': 'outputs/u060/DESIGN_SUPPORT.csv',
            'preregistration': 'outputs/u060/RANK_TEST_PREREGISTRATION.md',
            'reconstruction': 'outputs/u060/RECONSTRUCTION.csv',
            'response_matrix': 'outputs/u060/RESPONSE_MATRIX.csv',
        },
    }
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(v, ensure_ascii=False, indent=2) + '\n')
    print("-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
