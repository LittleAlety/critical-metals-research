#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
u061_lead_relative_vs_absolute.py — Lead 检验：相对选择性是否真的比绝对 K 更可预测
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U 3.2 的核心科学问题之二：「相对自由能是否能够以比
                    绝对平衡常数更可靠的方式预测分离选择性？」
                    U3.1/U058 只说「绝对 K NOT_COMPUTABLE，相对趋势条件性可行」，
                    **但从未量化过「条件性可行」到底有多可行**。
                    ★ 本脚本给出**定量判据**：在什么 ρ、什么误差水平下，
                    相对选择性（ln SF）比绝对 K 更可靠，以及**改善倍数**。
  A  Assumption   : ①误差模型 e_i = b + ε_i；②SF_ij = D_i/D_j ≈ K_i l^ν_i / (K_j l^ν_j)；
                    ③同一配体、同一条件（否则差分无意义）。
  L. Limitation   : ①未用真实基准校准 ρ；②未含计量数差异带来的额外误差；
                    ③这是敏感性分析，不是证据升级。
  I  Input        : 无（解析 + 蒙特卡洛）
  B  Bounds       : 只读计算
  E  Expectation  : 给出「绝对 lnK」vs「相对 lnSF」的误差对比与临界 ρ。
  R  Reproduce    : python scripts/u061/u061_lead_relative_vs_absolute.py
"""
import io
import os

import numpy as np

OUT = os.path.join('outputs', 'u061')
R_GAS = 8.314462618e-3
T = 298.15
RT = R_GAS * T


def main():
    os.makedirs(OUT, exist_ok=True)
    np.random.seed(20261208)   # 固定种子，保证可复现

    print("=" * 100)
    print("★ U061 Lead 检验：相对选择性 vs 绝对 K 的可预测性")
    print("=" * 100)
    print("""
  **核心问题**：相对自由能是否比绝对 K 更可预测？
  **U3.1 的答案**：「绝对 K NOT_COMPUTABLE，相对趋势条件性可行」——**但没有量化**。
  **本脚本给出定量答案。**
""")

    # ---------- 一、解析框架 ----------
    print("=" * 100)
    print("【一、解析框架】")
    print("=" * 100)
    print("""
  绝对量：lnK_i，误差 e_i，标准差 σ
  相对量：Δ_ij = lnK_i − lnK_j（对应 ln SF_ij，若 ν 相同）
  ⇒ σ(Δ) = σ·sqrt(2(1−ρ))

  ★ 关键：**绝对误差不因取差而减小，除非 ρ > 0。**
     σ(Δ)/σ = sqrt(2(1−ρ))
""")
    print("  %-10s %-18s %s" % ("ρ", "σ(Δ)/σ", "相对量的误差是绝对量的几倍"))
    for rho in (0.0, 0.5, 0.9, 0.95, 0.99):
        ratio = np.sqrt(2 * (1 - rho))
        print("  %-10.2f %-18.4f %.4f 倍" % (rho, ratio, ratio))

    print("""
  **★★ 重要更正**：当 ρ = 0 时，σ(Δ) = σ√2 ≈ 1.414σ ⇒ **相对量的误差【更大】**，
  **不是更小！** 「相对比绝对更好」**只在 ρ > 0.5 时成立**（此时 sqrt(2(1−ρ)) < 1）。

  ⇒ 这是一个 U3.1 未明确的**关键条件**：相对趋势的优势完全依赖于误差相关性。
""")

    # 临界 rho
    rho_crit = 0.5
    print("  **临界点：ρ = 0.5 ⇒ σ(Δ) = σ。ρ > 0.5 时相对量才优于绝对量。**")
    print("  **⇒ 若 DFT 误差主要是【金属专属】（ρ≈0），相对趋势【比绝对更差】。**")

    # ---------- 二、蒙特卡洛：分离选择性 ----------
    print("\n" + "=" * 100)
    print("【二、蒙特卡洛：预测分离选择性（SF）的实际误差】")
    print("=" * 100)
    print("""
  场景：5 个金属（La/Nd/Gd/Dy/Lu），真实 lnK = [1.1, 1.6, 2.1, 2.4, 2.66]。
  误差 e_i = b + ε_i，b~N(0, σ_b)，ε_i~N(0, σ_ε)，σ_b²+σ_ε² = σ_total²。
  评价：
  · 绝对误差：|lnK_pred − lnK_true| 的 RMS
  · 相对误差：所有金属对的 |Δ_pred − Δ_true| 的 RMS
  · 方向准确率：金属对排序方向预测正确的比例
""")
    true_lnK = np.array([1.10, 1.60, 2.10, 2.40, 2.66])
    labels = ['La', 'Nd', 'Gd', 'Dy', 'Lu']
    n = len(true_lnK)
    sigma_total = 7.9 / RT      # ln 单位
    n_mc = 20000

    print("  σ_total = 7.9/RT = %.4f（ln 单位）" % sigma_total)
    print("\n  %-10s %-14s %-16s %-16s %-16s %s"
          % ("ρ", "σ_b/σ_tot", "绝对 RMS", "相对 RMS", "相对/绝对", "方向准确率"))

    results = []
    for rho in (0.0, 0.3, 0.5, 0.8, 0.95, 0.99):
        sigma_b = sigma_total * np.sqrt(rho)
        sigma_e = sigma_total * np.sqrt(1 - rho)
        # 抽样
        b = np.random.normal(0, sigma_b, n_mc)
        eps = np.random.normal(0, sigma_e, (n_mc, n))
        pred = true_lnK[None, :] + b[:, None] + eps

        abs_err = pred - true_lnK[None, :]
        abs_rms = np.sqrt(np.mean(abs_err**2))

        # 所有金属对
        iu, ju = np.triu_indices(n, k=1)
        d_true = true_lnK[iu] - true_lnK[ju]
        d_pred = pred[:, iu] - pred[:, ju]
        rel_rms = np.sqrt(np.mean((d_pred - d_true[None, :])**2))

        # 方向准确率
        sign_ok = np.sign(d_pred) == np.sign(d_true[None, :])
        dir_acc = np.mean(sign_ok)

        ratio = rel_rms / abs_rms
        print("  %-10.2f %-14.4f %-16.4f %-16.4f %-16.4f %.4f"
              % (rho, sigma_b / sigma_total, abs_rms, rel_rms, ratio, dir_acc))
        results.append((rho, abs_rms, rel_rms, ratio, dir_acc))

    print("""
  **★★ 读法**：
  · 「相对/绝对」列 < 1 ⇒ 相对更好；> 1 ⇒ **相对更差**；
  · 方向准确率 0.5 = 随机猜测；1.0 = 完美。
""")

    # ---------- 三、判定 ----------
    print("=" * 100)
    print("【三、判定：相对选择性何时真的更好？】")
    print("=" * 100)
    better = [r for r in results if r[3] < 1.0]
    worse = [r for r in results if r[3] >= 1.0]
    print("  ρ 使相对更好：%s" % [('%.2f' % r[0]) for r in better])
    print("  ρ 使相对更差：%s" % [('%.2f' % r[0]) for r in worse])

    if better:
        r_best = max(better, key=lambda r: r[0])
        print("\n  **最佳情形（ρ=%.2f）：相对 RMS = %.4f，绝对 RMS = %.4f，改善 %.2f 倍**"
              % (r_best[0], r_best[2], r_best[1], r_best[1] / r_best[2]))
        print("  **方向准确率 = %.4f**（%.1f%%）" % (r_best[4], 100 * r_best[4]))

    # 关键：方向准确率在什么 ρ 下可用
    print("\n  **方向准确率何时超过 90%？**")
    for r in results:
        if r[4] > 0.90:
            print("    ρ = %.2f ⇒ %.1f%%  ✅" % (r[0], 100 * r[4]))
    print("  **⇒ 即使 ρ=0（完全无相关），方向准确率仍可能不错——"
          "因为金属间真实差异大（ΔlnK 范围 %.2f）。**"
          % (true_lnK.max() - true_lnK.min()))
    print("""
  **★★★ 这是本脚本最重要的发现：**
  **「相对更可预测」有两种不同的含义，必须分开：**
  **① 数值精度（RMS）**：只有 ρ > 0.5 才更好，否则**更差**；
  **② 排序方向（sign）**：只要真实差异 >> 误差，即使 ρ = 0 也可能准确。

  **⇒ U3.1 说「相对趋势条件性可行」是对的，但「条件」没说清：
    条件不是「同配体」这么简单，而是【误差相关性 ρ】与【真实差异/误差比】。**
""")

    # ---------- 四、真实差异/误差比 ----------
    print("=" * 100)
    print("【四、真正的判据：真实差异 / 误差 比（SNR）】")
    print("=" * 100)
    print("""
  ★ 排序能否正确，取决于 SNR = |ΔlnK_true| / σ(Δ)。
""")
    print("  %-10s %-16s %-16s %-14s %s"
          % ("ρ", "σ(Δ)", "最小真实差异", "SNR_min", "最小差异对能否分辨"))
    iu, ju = np.triu_indices(n, k=1)
    d_true = true_lnK[iu] - true_lnK[ju]
    min_gap = np.min(np.abs(d_true))
    print("  （金属对最小真实 |ΔlnK| = %.4f，对应 %s–%s）"
          % (min_gap, labels[np.argmin(np.abs(d_true)) // (n - 1)],
             labels[np.argmin(np.abs(d_true)) % (n - 1) + 1]
             if np.argmin(np.abs(d_true)) % (n - 1) + 1 < n else '?'))
    for rho in (0.0, 0.5, 0.9, 0.95, 0.99):
        sd = sigma_total * np.sqrt(2 * (1 - rho))
        snr = min_gap / sd
        print("  %-10.2f %-16.4f %-16.4f %-14.4f %s"
              % (rho, sd, min_gap, snr, '✅ 可分辨' if snr > 2 else '❌ 不可分辨'))

    print("""
  **⇒ 要分辨【最接近的一对】金属（本例 ΔlnK=%.3f），需要 SNR > 2，
    即 σ(Δ) < %.3f ⇒ 需 ρ > %.4f。**
""" % (min_gap, min_gap / 2,
       1 - (min_gap / 2)**2 / (2 * sigma_total**2)))

    # 写 CSV
    import csv
    p = os.path.join(OUT, 'LEAD_RELATIVE_VS_ABSOLUTE.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rho', 'sigma_b_over_total', 'abs_rms_lnK',
                    'rel_rms_lnK', 'rel_over_abs', 'direction_accuracy'])
        for r in results:
            w.writerow(['%.2f' % r[0], '%.4f' % np.sqrt(r[0]),
                        '%.6f' % r[1], '%.6f' % r[2], '%.4f' % r[3],
                        '%.4f' % r[4]])
    print("-> %s" % p)

    # 写 Markdown
    md = os.path.join(OUT, 'LEAD_RELATIVE_VS_ABSOLUTE.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U061 Lead 检验：相对选择性 vs 绝对 K\n\n")
        W("**生成**：`scripts/u061/u061_lead_relative_vs_absolute.py`\n\n")
        W("**性质**：**敏感性分析（蒙特卡洛 n=%d）**，不是实验证据。\n\n---\n\n" % n_mc)
        W("## 一、核心更正：相对量【不一定】更准\n\n")
        W("```\n")
        W("σ(Δ) = σ·sqrt(2(1−ρ))\n")
        W("```\n\n")
        W("| ρ | σ(Δ)/σ | 相对量的误差是绝对量的几倍 |\n|---|---|---|\n")
        for rho in (0.0, 0.5, 0.9, 0.95, 0.99):
            ratio = np.sqrt(2 * (1 - rho))
            W("| %.2f | %.4f | %.4f |\n" % (rho, ratio, ratio))
        W("\n**⇒ 当 `ρ = 0` 时 `σ(Δ) = 1.414σ`——相对量误差【更大】。**\n")
        W("**「相对更好」只在 `ρ > 0.5` 时成立。**\n\n")
        W("**这是 U3.1 未明确的临界条件。**\n\n")
        W("## 二、蒙特卡洛结果\n\n")
        W("真实 `lnK = [1.10, 1.60, 2.10, 2.40, 2.66]`（La/Nd/Gd/Dy/Lu），"
          "`σ_total = 7.9/RT = %.4f`。\n\n" % sigma_total)
        W("| ρ | 绝对 RMS | 相对 RMS | 相对/绝对 | 方向准确率 |\n")
        W("|---|---|---|---|---|\n")
        for r in results:
            W("| %.2f | %.4f | %.4f | %.4f | %.4f |\n"
              % (r[0], r[1], r[2], r[3], r[4]))
        W("\n## 三、两种「更可预测」必须分开\n\n")
        W("| 含义 | 判据 | 结论 |\n|---|---|---|\n")
        W("| ① **数值精度**（RMS）| `ρ > 0.5` | 否则相对**更差** |\n")
        W("| ② **排序方向**（sign）| 真实差异 >> 误差 | 即使 `ρ=0` 也可能准确 |\n\n")
        W("**⇒ U3.1 说「相对趋势条件性可行」是对的，但「条件」不是「同配体」这么简单，"
          "而是【误差相关性 ρ】与【真实差异/误差比 SNR】。**\n\n")
        W("## 四、真正的判据：SNR\n\n")
        W("金属对最小真实 `|ΔlnK| = %.4f`。\n\n" % min_gap)
        W("| ρ | σ(Δ) | SNR_min | 最小差异对能否分辨 |\n|---|---|---|---|\n")
        for rho in (0.0, 0.5, 0.9, 0.95, 0.99):
            sd = sigma_total * np.sqrt(2 * (1 - rho))
            snr = min_gap / sd
            W("| %.2f | %.4f | %.4f | %s |\n"
              % (rho, sd, snr, '✅' if snr > 2 else '❌'))
        W("\n**⇒ 要分辨最接近的一对，需 `ρ > %.4f`。**\n"
          % (1 - (min_gap / 2)**2 / (2 * sigma_total**2)))
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
