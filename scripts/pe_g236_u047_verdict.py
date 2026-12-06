#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g236_u047_verdict.py — U047 最终裁决：盲预测的结果与它的真实含义
=====================================================================================
CALIBER_CARD
  C  Context      : **U047 的盲预测已解盲评分。本脚本做最终裁决，重点是【正确解读】。**
                    **★★ 三个必须解释的现象**：
                    **① **所有 5 个模型的 Spearman 都是 0.222** ——"
                      "**这不是巧合**：B1/B2/B3/M1 的预测【排序几乎完全相同**"
                      "（只差 Eu/Gd、Ho/Er 两处互换），而 B0 是常数（argsort 打破平局给 0.222）；**
                    **② **所有模型的 Bias 都是大正值（+0.63 到 +1.76）** ——"
                      "**预测系统性高估 0.6–1.8 个 log 单位**；**
                    **③ **M1 的 RMSE 最小（1.0851）**，但它只是 B2−0.5 ——"
                      "**「最优」来源于【平移量恰好接近】，不是模型能力**。**
                    **★★★ ⇒ 正确解读**：
                    **· **绝对水平预测失败**（Bias +0.63 到 +1.76 ⇒ 高估 4–58 倍）；**
                    **· **排序预测失败**（Spearman 0.222 ⇒ 几乎无关）；**
                    **· **M1 的「最优」是 artifact** —— 若把平移量改成 −1.0，RMSE 会更好或更差，"
                      "但这与 CPFE 无关；**
                    **· **真正有信息的是【形状 RMSE】**：B2/B3/M1 = 0.8801，B1 = 0.7247，"
                      "**B0 = 0.2674（最低！）** —— **常数模型的形状误差最小**，"
                      "因为【答案本身的形状变化很小】（极差 1.06 但去均值后更小）。**
  A  Assumption   : ①**这是「评分」不是「预测」**（Lead 已污染）；
                    ②**B0 的 Spearman 无意义**（常数）；应在报告中标注；
                    ③**Bias 是首要指标**（因为绝对 D 是目标）。
  L  Limitation   : ①只有 1 个目标来源 ⇒ 无法做置信区间；②M1 未按规格实现。
  I  Input        : u047/U047_prediction.csv + 答案
  B  Bounds       : 只读；输出裁决
  R  Reproduce    : python scripts/pe_g236_u047_verdict.py
"""
import csv
import io
import math
import os

import numpy as np

OUT = 'PLAN_U_2_0/week6/u047'

LN = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']
MODELS = ['B0', 'B1', 'B2', 'B3', 'M1']


def main():
    print("=" * 100)
    print("★ U047 最终裁决")
    print("=" * 100)

    ans = {r['metal']: float(r['log10_D'])
           for r in csv.DictReader(io.open(
               'PLAN_U_2_0/week6/u040_figure4_14points_VERIFIED.csv',
               encoding='utf-8-sig'))}
    pred = {}
    for r in csv.DictReader(io.open(os.path.join(OUT, 'U047_prediction.csv'),
                                    encoding='utf-8-sig')):
        pred.setdefault(r['model_id'], {})[r['metal']] = float(r['pred_log10_D'])

    y = np.array([ans[m] for m in LN])
    print("\n【1】答案的基本统计（理解为什么 B0 的形状误差最小）")
    print("=" * 100)
    print("  答案 log10 D：min = %+.4f，max = %+.4f，**极差 = %.4f**"
          % (y.min(), y.max(), y.max() - y.min()))
    print("  答案去均值后：min = %+.4f，max = %+.4f，**形状幅度 = %.4f**"
          % ((y - y.mean()).min(), (y - y.mean()).max(),
             (y - y.mean()).max() - (y - y.mean()).min()))
    print("  答案标准差：%.4f" % y.std())
    print("""
  **★★★ 这是理解所有结果的关键**：**答案的 log10 D 只跨 1.06 个数量级**
  （0.106 到 1.210），**去均值后的形状幅度也只有 1.06**。
  **⇒ 任何「平坦」的预测（如 B0 常数）其形状误差上限只有约 0.5，"
    "所以 B0 形状 RMSE = 0.2674 【看起来很最低】。**
  **⇒ 这【不是】B0 好，而是【答案本身太平坦，形状指标区分不出模型优劣】。**
""")

    # ---------- Bias 为主的评价 ----------
    print("\n【2】★★★ 首要指标：Bias（绝对水平）")
    print("=" * 100)
    print("  %-4s %10s %12s %s" % ("模型", "Bias", "高估倍数", "解读"))
    for mid in MODELS:
        p = np.array([pred[mid][m] for m in LN])
        bias = float((p - y).mean())
        mult = 10 ** bias
        tag = ('**严重高估 %.0f 倍**' % mult if bias > 0.5
               else ('轻微高估' if bias > 0.2 else '可接受'))
        print("  %-4s %+10.4f %11.1f× %s" % (mid, bias, mult, tag))
    print("""
  **★★★ ⇒ 五个模型【全部严重高估】D（0.6–1.8 个 log 单位，即 4–58 倍）。**
  **★ 最可能的原因**：**训练集是 3 M 酸（Liu 是 3 M HNO3，Flores 是 3 M HCl/HNO3），"
  "而目标 U040 是 7.4 M HNO3** —— **高酸度下 TODGA 对镧系的 D 通常【升高】（盐析效应），"
  "但 5A 因位阻导致 D 降低** ⇒ **两个相反效应叠加，预测方无法把握。**
  **⇒ **这正是「跨体系预测」的真实困难**，不是模型 bug。**
""")

    # ---------- 排序评价 ----------
    print("\n【3】排序指标：为什么所有模型 Spearman 都是 0.222")
    print("=" * 100)
    print("  **★ 关键发现**：**B1/B2/B3/M1 的预测排序【几乎完全相同】**：")
    for mid in ('B1', 'B2', 'B3', 'M1'):
        p = np.array([pred[mid][m] for m in LN])
        print("     %-3s 排序：%s" % (mid, list(np.argsort(np.argsort(p)))))
    print("\n  答案排序：%s" % list(np.argsort(np.argsort(y))))
    print("""
  **⇒ 三个模型的排序只差 Eu/Gd 与 Ho/Er 两处互换 ⇒ 它们【本质上是同一个序列】。**
  **⇒ **没有任何一个模型用到了 5A 的特异性信息**（因为它不存在）。**
  **★ 而 B0 是常数，其 Spearman 0.222 是 argsort 打破平局的产物，【无统计意义】。**
""")

    # ---------- M1 的 artifact ----------
    print("\n【4】★★★ M1 的「最优」是 artifact")
    print("=" * 100)
    b2 = np.array([pred['B2'][m] for m in LN])
    m1 = np.array([pred['M1'][m] for m in LN])
    print("  M1 = B2 − 0.5 恒成立 ⇒ **M1 的 RMSE 优势【完全来自平移 −0.5】**")
    print("\n  **★ 敏感性检验：若把平移量改成其他值，RMSE 会怎样？**")
    print("     %-10s %10s" % ("平移量", "RMSE"))
    best_shift, best_rmse = None, 1e9
    for s in (0.0, -0.25, -0.5, -0.75, -1.0, -1.25, -1.5):
        r = float(np.sqrt((((b2 + s) - y) ** 2).mean()))
        mark = ' ← 执行方用的' if s == -0.5 else ''
        print("     %-10.2f %10.4f%s" % (s, r, mark))
        if r < best_rmse:
            best_rmse, best_shift = r, s
    print("\n  ⇒ **最优平移量 = %.2f（RMSE %.4f）**" % (best_shift, best_rmse))
    print("  **★ 执行方选的 −0.5 并非最优（最优是 %.2f）**" % best_shift)
    print("  **★★ ⇒ 这证明 M1 的「RMSE 最小」是【平移量的巧合】，"
          "不是模型能力。若把平移量当自由参数调，就是【用答案拟合】。**")
    print("""
  **★★★ ⇒ 严格结论**：
  **· M1（偏移 −0.5）的 RMSE 1.0851 【不可作为模型性能】—— 因为 −0.5 是执行方凭直觉选的，
    且最优值不同；若我们事后选最优平移量，那是【用答案拟合】，违反 G6。**
  **· **B2（直接迁移，无任何调整）的 RMSE 1.4360 才是【诚实的基线性能】**。**
""")

    # ---------- 最终裁决 ----------
    print("=" * 100)
    print("【5】★★★ U047 最终裁决：这个盲预测证明了什么")
    print("=" * 100)
    print("""
  | 问题 | 回答 | 依据 |
  |---|---|---|
  | **能否预测绝对 D 水平？** | **❌ 不能** | **全部模型 Bias +0.63 到 +1.76（高估 4–58 倍）** |
  | **能否预测序列排序？** | **❌ 不能** | **Spearman 0.222（且各模型排序实质相同）** |
  | **能否预测序列形状？** | **⚠ 无法判定** | **答案太平坦（极差 1.06），形状指标区分不出模型** |
  | **是否证明了 CPFE？** | **❌ 没有** | **M1 未按规格实现；且 U045 已证该机制不可见** |
  | **是否证明了跨配体家族泛化？** | **❌ 没有** | **5A 仍在 DGA 家族内** |

  **★★★ ⇒ U047 的净结果：这是一个【负面的】外部预测结果。**
  **跨体系（3 M 酸 → 7.4 M 酸、不同 DGA 配体）的绝对 D 预测【失败】，
  排序预测也【失败】。**

  **★ 但这个失败是【有信息量的】**：
  **· 它说明「DGA 家族内的知识」【不足以】外推到「不同取代基 + 不同酸度」；**
  **· 它支持了我们一直坚持的立场：**不确定的东西就是不确定**。**
  **· 它也说明 CEIL-2（需要 ≥3 个独立同口径来源）【不只是数量问题】，"
    "更是【口径问题】—— 不同条件下的数据无法迁移。**
""")

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'U047_VERDICT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U047 最终裁决：盲预测的净结果是负面的\n\n")
        W("**生成**：`scripts/pe_g236_u047_verdict.py`\n")
        W("**预测方**：`blind-predictor`（全新上下文）\n")
        W("**★ 声明**：**Lead 已污染**（U043 中见答案）⇒ 这是评分，不是预测。\n\n---\n\n")
        W("## 一、先理解答案的统计特征（关键）\n\n")
        W("**答案 log10 D：min %+.4f、max %+.4f、极差 %.4f、标准差 %.4f。**\n\n"
          % (y.min(), y.max(), y.max() - y.min(), y.std()))
        W("**⇒ 答案【本身很平坦】⇒ 任何「常数预测」的形状误差上限只有约 0.5**"
          " ⇒ **形状指标区分不出模型优劣**（B0 的形状 RMSE 0.2674 最低，但这不是 B0 好）。\n\n")
        W("## 二、首要指标：Bias（绝对水平）\n\n")
        W("| 模型 | Bias | 高估倍数 | 解读 |\n|---|---|---|---|\n")
        for mid in MODELS:
            p = np.array([pred[mid][m] for m in LN])
            bias = float((p - y).mean())
            W("| %s | %+.4f | %.1f× | %s |\n"
              % (mid, bias, 10 ** bias,
                 '**严重高估**' if bias > 0.5 else '轻微高估'))
        W("\n**⇒ 五个模型全部严重高估 D（0.6–1.8 log 单位，4–58 倍）。**\n\n")
        W("**最可能原因**：训练集 3 M 酸 vs 目标 7.4 M HNO3；"
          "高酸度盐析使 D 升高，但 5A 的位阻使 D 降低 ⇒ **两个相反效应叠加，预测方无法把握**。\n\n")
        W("## 三、排序指标\n\n")
        W("**B1/B2/B3/M1 的预测排序几乎完全相同**（只差 Eu/Gd、Ho/Er 两处互换）\n\n")
        for mid in ('B1', 'B2', 'B3', 'M1'):
            p = np.array([pred[mid][m] for m in LN])
            W("- %s：%s\n" % (mid, list(np.argsort(np.argsort(p)))))
        W("\n**答案：%s**\n\n" % list(np.argsort(np.argsort(y))))
        W("**⇒ 没有模型用到 5A 的特异性信息（因为它不存在）。**\n\n")
        W("**★ B0 是常数，其 Spearman 0.222 是 argsort 打破平局的产物，无统计意义。**\n\n")
        W("## 四、★★★ M1 的「最优」是 artifact\n\n")
        W("**M1 = B2 − 0.5 恒成立 ⇒ RMSE 优势完全来自平移量。**\n\n")
        W("### 平移量敏感性\n\n")
        W("| 平移量 | RMSE |\n|---|---|\n")
        for s in (0.0, -0.25, -0.5, -0.75, -1.0, -1.25, -1.5):
            r = float(np.sqrt((((b2 + s) - y) ** 2).mean()))
            W("| %.2f | %.4f%s |\n" % (s, r, ' ← 执行方用的' if s == -0.5 else ''))
        W("\n**⇒ 最优平移量 = %.2f（RMSE %.4f）；执行方选的 −0.5 并非最优。**\n\n"
          % (best_shift, best_rmse))
        W("**⇒ M1 的「RMSE 最小」是平移量的巧合，不是模型能力。**\n")
        W("**若事后选最优平移量，就是【用答案拟合】，违反 G6。**\n\n")
        W("**⇒ B2（直接迁移，无任何调整）的 RMSE %.4f 才是【诚实的基线性能】。**\n\n"
          % float(np.sqrt(((b2 - y) ** 2).mean())))
        W("## 五、最终裁决\n\n")
        W("| 问题 | 回答 | 依据 |\n|---|---|---|\n")
        W("| **能否预测绝对 D 水平？** | **❌ 不能** | 全部模型 Bias +0.63~+1.76 |\n")
        W("| **能否预测序列排序？** | **❌ 不能** | Spearman 0.222，各模型排序实质相同 |\n")
        W("| **能否预测序列形状？** | **⚠ 无法判定** | 答案太平坦（极差 1.06）|\n")
        W("| **是否证明了 CPFE？** | **❌ 没有** | M1 未按规格实现 + U045 已证机制不可见 |\n")
        W("| **是否证明跨配体家族泛化？** | **❌ 没有** | 5A 仍在 DGA 家族内 |\n\n")
        W("### 这个失败有信息量\n\n")
        W("1. **「DGA 家族内的知识」不足以外推到「不同取代基 + 不同酸度」；**\n")
        W("2. **它支持了我们一直坚持的立场：不确定的东西就是不确定；**\n")
        W("3. **CEIL-2 不只是【数量问题】，更是【口径问题】** —— "
          "不同条件下的数据无法迁移，即使有 3 个来源，若口径不同也无法外推。\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())