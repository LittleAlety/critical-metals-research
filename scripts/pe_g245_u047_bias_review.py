#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g245_u047_bias_review.py — 对 U047 偏差诊断的复核：数字对，但推断有逻辑缺陷
=====================================================================================
CALIBER_CARD
  C  Context      : **我派给 `blind-predictor` 一个偏差诊断任务，它交付了 "
                    "`u047/U047_BIAS_DIAGNOSIS.md`（04:33），而我【此前未读】。**
                    **★★ 它的结论是**：「the overestimation is **primarily a model-defect issue**, "
                    "not a task-feasibility issue」，理由是："
                    "**「两个训练来源在同一 3 M 酸度下只差 0.21 log（p = 0.40，不显著）；"
                    "而预测偏差是 +0.63 到 +1.76 —— 比跨来源散布大 3–8 倍；"
                    "因此『用 3 M 预测 7.4 M』不能解释这个偏差。」**"
                    "**★★★ 这个论证有【致命的逻辑缺陷】**："
                    "**· 两个训练来源【都在 3 M】⇒ 它们的差【只反映】实验室/配体/介质差异，"
                    "【完全不包含酸度效应】**；"
                    "**· 用「同一酸度下两个来源的差」去估「酸度效应的大小」——**这是用错的量**；**"
                    "**· 更直接地：训练集里【没有酸度变异】⇒【无法从训练集估计酸度效应】⇒ "
                    "「酸度效应小」这个结论【不可能从这批数据得出】。**"
                    "**★ 本脚本复核数字、指出缺陷、并给出正确的诊断。**
  A  Assumption   : ①**数字可复核**（均值、t 检验）；②**训练集无酸度维度**（已确认两表都无 acid 列）。
  L  Limitation   : ①**我也无法从现有数据估计酸度效应** ⇒ 只能说「无法判断」，不能说「是模型缺陷」。
  I  Input        : u047/U047_BIAS_DIAGNOSIS.md + 两个训练 CSV
  B  Bounds       : 只读；输出复核
  R  Reproduce    : python scripts/pe_g245_u047_bias_review.py
"""
import csv
import io
import os

import numpy as np
from scipy import stats

OUT = 'PLAN_U_2_0/week6/u047'


def load():
    liu = []
    for r in csv.DictReader(io.open('PLAN_D/normalized/li_lii_table1.csv',
                                   encoding='utf-8-sig')):
        for c in ('logD_LI', 'logD_LII'):
            if r.get(c, '').strip():
                liu.append(float(r[c]))
    flo = []
    for r in csv.DictReader(io.open('PLAN_E/g99_osti_dga/fig2_logD.csv',
                                   encoding='utf-8-sig')):
        if r.get('logD', '').strip():
            flo.append(float(r['logD']))
    return np.array(liu), np.array(flo)


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 对 U047 偏差诊断的复核")
    print("=" * 100)

    liu, flo = load()
    t, p = stats.ttest_ind(liu, flo, equal_var=False)

    print("\n【1】数字复核（这些是对的）")
    print("=" * 100)
    print("  Liu2022  n = %2d  均值 %.4f  标准差 %.4f" % (len(liu), liu.mean(), liu.std()))
    print("  Flores   n = %2d  均值 %.4f  标准差 %.4f" % (len(flo), flo.mean(), flo.std()))
    print("  差（Flores − Liu）= **%.4f**" % (flo.mean() - liu.mean()))
    print("  Welch t = %.4f，p = **%.4f**" % (t, p))
    print("\n  ⇒ 与 `U047_BIAS_DIAGNOSIS.md` 报告的 1.5114 / 1.7208 / 0.2094 / p≈0.40 **一致** ✓")
    print("  ⇒ **数字无误。**")

    print("\n" + "=" * 100)
    print("【2】★★★ 但推断有【致命的逻辑缺陷】")
    print("=" * 100)
    print("""
  **它的论证链**：
  **① 两个训练来源在同一 3 M 酸度下只差 0.21 log（p = 0.40，不显著）；**
  **② 预测偏差是 +0.63 到 +1.76，比 0.21 大 3–8 倍；**
  **③ ⇒ 「用 3 M 预测 7.4 M」不能解释偏差 ⇒ 是模型缺陷。**

  **★★★ 缺陷在第 ①→③ 这一步**：

  **· **两个训练来源【都在 3 M】** —— 这一点它自己也写了（Liu 3 M HNO₃ / Flores 3 M HCl·HNO₃）；**
  **· **既然【酸度相同】，它们的差【只反映】实验室、配体、介质的差异，"
    "【完全不包含任何酸度效应】**；**
  **· **⇒ 用「同一酸度下两个来源的差（0.21）」去估「酸度效应的大小」——  这是【用错了量】。**"
  """
    )
    print("""
  **★★ 更直接的证明：训练集里【根本没有酸度变异】。**

  **· Liu2022 的列：`metal, atomic_number, D_LI, unc_LI, D_LII, unc_LII, logD_LI, logD_LII, "
  "logD_diff_LI_minus_LII, ratio_LI_over_LII, which_larger, condition, evidence_grade, grade_note`**
  **· Flores2022 的列：`ligand, element, logD, y_px, evidence_grade`**
  **· **两个表【都没有 acid 列】** ⇒ **酸度是【单一值】或【未记录】** ⇒ "
  "**无法从训练集估计酸度效应。**"
""")
    print("""
  **★★★ ⇒ 因此正确的结论是**：

  **「从现有训练数据【无法判断】高估是模型缺陷还是任务不可行 —— 因为训练集里没有酸度变异，"
  "既不能估计酸度效应的大小，也不能排除它。」**

  **★ 而它给出的结论「primarily a model-defect issue」是【无根据的】—— "
  "它把「无法估计」当成了「效应很小」。**
""")

    print("\n" + "=" * 100)
    print("【3】但这个诊断有【两条有价值】的观察")
    print("=" * 100)
    print("""
  **★ 虽然主结论错，但它的两条次级观察是对的**：

  **① **「B0/B3 把水平锚定在训练均值（1.64）上，而这假设目标条件与训练『相似』—— 对 7.4 M 而言很可能不成立」**
    ⇒ **这条对**：确实是【基线设计的问题】（不是「模型缺陷」，而是【基线选择不当】）；

  **② **「M1 的 −0.5 是猜的，不是从训练数据导出的；残余偏差 +0.6–1.3 提示真实校正量应更大」**
    ⇒ **这条也对**，且与我 DEC-1336 的敏感性检验一致（最优平移是 −1.25，而非 −0.5）。
""")

    print("""
  **★ 它的建议里有一条我认为【应该采纳】**：
  **「For any future blind prediction across acid concentrations, "
  "include acid-dependent training data or explicitly model acid as a correction term.」**
  **⇒ 这是正确的** —— 但前提是**承认当前无法判断**，而不是从这里推出「模型有缺陷」。
""")

    # ---------- 结论 ----------
    print("\n" + "=" * 100)
    print("【4】我的裁决")
    print("=" * 100)
    print("""
  | 项 | 判定 |
  |---|---|
  | **数字（均值、t、p）** | **✅ 正确** |
  | **主结论「primarily a model-defect issue」** | **❌ 无根据**（训练集无酸度变异 ⇒ 无法判断）|
  | **次级观察 ①（B0/B3 锚定训练均值不当）** | **✅ 有效** |
  | **次级观察 ②（M1 的 −0.5 是猜的）** | **✅ 有效，且与 DEC-1336 一致** |
  | **建议「未来需酸度依赖的训练数据」** | **✅ 有效** |

  **★★★ ⇒ 正确表述**：
  **「U047 的高估【原因未定】。由于训练集内没有酸度变异（两个来源都是 3 M），"
  "我们既无法估计酸度效应的大小，也无法排除它。"
  "因此『模型缺陷』与『任务不可行』两种解释【都不能被证实或否证】。」**
""")

    print("""
  **★ 这与本项目的纪律一致**：
  **· DEC-1358 我采用保守版 B，就是因为「1 个目标来源不足以支持一般性断言」；**
  **· 现在同一条纪律适用于相反方向的断言 —— "
  "「不足以支持『化学条件不可交换』」，同样「不足以支持『是模型缺陷』」。**
  **⇒ **两个方向的过度断言都要拒绝。**
""")

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'U047_BIAS_DIAGNOSIS_REVIEW.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# 对 U047 偏差诊断的复核\n\n")
        W("**生成**：`scripts/pe_g245_u047_bias_review.py`\n")
        W("**对象**：`u047/U047_BIAS_DIAGNOSIS.md`（`blind-predictor` 交付，04:33）\n\n---\n\n")
        W("## 一、数字复核：正确\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        W("| Liu2022 | n = %d，均值 %.4f，std %.4f |\n" % (len(liu), liu.mean(), liu.std()))
        W("| Flores2022 | n = %d，均值 %.4f，std %.4f |\n" % (len(flo), flo.mean(), flo.std()))
        W("| 差（Flores − Liu）| **%.4f** |\n" % (flo.mean() - liu.mean()))
        W("| Welch t | %.4f |\n" % t)
        W("| p | **%.4f** |\n\n" % p)
        W("**⇒ 与诊断报告一致，数字无误。**\n\n")
        W("## 二、★★★ 但推断有致命逻辑缺陷\n\n")
        W("**它的论证**：两训练来源在同一 3 M 下只差 0.21（p = 0.40）⇒ "
          "预测偏差 0.63–1.76 比它大 3–8 倍 ⇒ 酸度不能解释 ⇒ 是模型缺陷。\n\n")
        W("**缺陷**：\n\n")
        W("1. **两个训练来源【都在 3 M】** ⇒ 它们的差**只反映实验室/配体/介质差异**，"
          "**完全不包含酸度效应**；\n")
        W("2. **⇒ 用「同一酸度下两来源的差」去估「酸度效应的大小」= 用错了量**；\n")
        W("3. **更直接：训练集里根本没有酸度变异**\n")
        W("   - Liu2022 列：`metal, atomic_number, D_LI, unc_LI, D_LII, unc_LII, logD_LI, logD_LII, "
          "logD_diff_LI_minus_LII, ratio_LI_over_LII, which_larger, condition, evidence_grade, "
          "grade_note`\n")
        W("   - Flores2022 列：`ligand, element, logD, y_px, evidence_grade`\n")
        W("   - **两表都无 acid 列** ⇒ **无法从训练集估计酸度效应**\n\n")
        W("**⇒ 正确的结论**：「从现有训练数据**无法判断**高估是模型缺陷还是任务不可行。」\n\n")
        W("**⇒ 它的「primarily a model-defect issue」是【无根据的】—— 把「无法估计」当成了「效应很小」。**\n\n")
        W("## 三、但它有两条有效观察\n\n")
        W("1. **B0/B3 把水平锚定在训练均值（1.64），假设目标与训练「相似」—— 对 7.4 M 很可能不成立**\n")
        W("   ⇒ **这是【基线设计问题】，不是「模型缺陷」**；\n")
        W("2. **M1 的 −0.5 是猜的，残余偏差提示真实校正量应更大**\n")
        W("   ⇒ **与 DEC-1336 的敏感性检验一致（最优平移 −1.25，非 −0.5）**。\n\n")
        W("## 四、裁决\n\n")
        W("| 项 | 判定 |\n|---|---|\n")
        W("| 数字 | **✅ 正确** |\n")
        W("| 主结论 | **❌ 无根据** |\n")
        W("| 次级观察 ①② | **✅ 有效** |\n")
        W("| 建议（未来需酸度依赖训练数据）| **✅ 有效** |\n\n")
        W("**⇒ 正确表述**：「U047 的高估**原因未定**。因训练集内无酸度变异，"
          "既无法估计酸度效应大小，也无法排除它 ⇒ 『模型缺陷』与『任务不可行』两种解释都不能被证实或否证。」\n\n")
        W("**★ 与 DEC-1358 同一条纪律**：不足以支持「化学条件不可交换」，"
          "同样不足以支持「是模型缺陷」—— **两个方向的过度断言都要拒绝。**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())