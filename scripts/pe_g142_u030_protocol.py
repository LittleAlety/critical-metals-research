#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g142_u030_protocol.py — 按包内 U030 协议重做（并接受两条对我此前结论的纠正）
=====================================================================================
CALIBER_CARD
  C  Context      : 用户提供 `PLAN_U_December_Sprint_Package.zip`（65 条目，47 源文件
                    sha256 全部一致，8/8 测试通过）。包内三条规则**直接针对我上一轮的论证**：
                    **① README：`「ICP-OES (ppm scale)」不是正式 LOD/LOQ`；**
                    **② dvances 07：`「ppm scale」只说明分析量级，不等于正式 LOD/LOQ；
                       不得直接设 1 ppm 硬截断。未知检测性能时做情景敏感性，
                       不伪造删失似然。`**
                    **③ dvances 04/U030 验收：`反算值不冒充原始读数`、`无过度 LOD/LOQ 结论`。**
                    **★ ⇒ 我在 DEC-1164/1166 中把「1 ppm」当作阈值，违反了②。**
                    **★ 本脚本做四件事**：
                    **(a) 用 Table 1 的质量分数复核进料代理（此前是报告给的，未核）；
                    (b) 算出真实基体浓度（Fe 等），这是②所说的「分析量级」的真正来源；
                    (c) ★ 检查包内 07 要求的「两条 SF 路径重建 Dy」是否【真的独立】；
                    (d) 按包内 06 的 A/B/C/D/X 定义做逐点分类（不用 1 ppm 硬截断）。
  A  Assumption   : ①进料 = 4000 mg/L 完全溶解的粉末（原文逐字）；
                    ②质量分数取 Table 1；③原子量标准值；
                    ④**「分析量级」判据改为【相对的基体/分析物比】而非绝对 1 ppm 阈值**
                    —— 这是本脚本对规则②的合规实现。
  L  Limitation   : ①A/B/C/D/X 的 A/B 边界需仪器方法细节，包内未给 ⇒ 只能给保守下界；
                    ②Fe 的 D 未逐点数字化 ⇒ 只能用原文「Fe D 不超 0.4」的定性陈述。
  I  Input        : PLAN_U/december_sprint/（包）+ chalmers520335 PDF + 已有 SF 矩阵
  B  Bounds       : 只读；输出
  E  Expectation  : 进料复核 + 基体 + 两路径独立性 + 逐点分级 + X 比例
  R  Reproduce    : python scripts/pe_g142_u030_protocol.py
"""
import csv
import glob
import os
from collections import Counter

import numpy as np

OUT = 'PLAN_U/december_sprint/outputs'
AW = {'Al': 26.982, 'B': 10.81, 'Co': 58.933, 'Cu': 63.546, 'Dy': 162.500,
      'Fe': 55.845, 'Mn': 54.938, 'Nd': 144.242, 'Ni': 58.693, 'Pr': 140.908,
      'Si': 28.086}
# 原文 Table 1（质量 %，含 ± ）
MASS_PCT = {'Al': (0.95, 0.16), 'B': (1.00, 0.02), 'Co': (1.42, 0.07),
            'Cu': (0.22, 0.05), 'Dy': (1.08, 0.27), 'Fe': (61.09, 1.04),
            'Mn': (0.15, 0.01), 'Nd': (25.38, 0.66), 'Ni': (2.03, 0.23),
            'Pr': (2.62, 0.17), 'Si': (0.02, 0.02)}
POWDER_MG_L = 4000.0
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]


def main():
    os.makedirs(OUT, exist_ok=True)

    # ---------- (a) 进料代理复核 ----------
    print("=" * 100)
    print("★ (a) 进料代理复核：用 Table 1 质量分数算，而不是接受报告的给定值")
    print("=" * 100)
    print("\n  前提（原文逐字）：「The filtered leachate … diluted with 3 M HNO₃ to achieve "
          "**4000 mgL⁻¹ of the totally dissolved powder**」")
    print("  原文 Table 1（质量 %，含 ±）：")
    for e, (p, s) in MASS_PCT.items():
        print("     %-3s %6.2f ± %.2f %%" % (e, p, s))
    print("\n  %-4s %14s %14s %14s %s"
          % ("元素", "mg/L", "mmol/L", "报告用的 mM", "是否一致"))
    feed = {}
    report_feed = {'Nd': 7.038, 'Pr': 0.744, 'Dy': 0.266}
    for e in ('Nd', 'Pr', 'Dy'):
        p = MASS_PCT[e][0]
        mgl = POWDER_MG_L * p / 100.0
        mm = mgl / AW[e]
        feed[e] = mm / 1000.0
        ref = report_feed.get(e)
        same = ref is not None and abs(mm - ref) < 0.01
        print("  %-4s %14.1f %14.4f %14s %s"
              % (e, mgl, mm, ref, "**一致 ✓**" if same else "不同"))
    print("\n  ⇒ **报告的进料代理值经复核正确**（Nd 7.038、Pr 0.744、Dy 0.266 mM）"
          "—— 但此前只是「接受给定值」，本轮补上了它的来源（Table 1 × 4000 mg/L）。")

    # ---------- (b) 基体浓度 ----------
    print("\n" + "=" * 100)
    print("★ (b) 真实的「分析量级」来源：基体浓度（这是规则②所指的东西）")
    print("=" * 100)
    print("\n  %-4s %12s %14s %s" % ("元素", "mg/L", "mmol/L", "备注"))
    matrix = {}
    for e, (p, s) in sorted(MASS_PCT.items(), key=lambda kv: -kv[1][0]):
        mgl = POWDER_MG_L * p / 100.0
        mm = mgl / AW[e]
        matrix[e] = (mgl, mm)
        note = ""
        if e == 'Fe':
            note = "**主基体（ppm 级，光谱干扰/基体抑制的主因）**"
        elif e in ('Nd',):
            note = "分析物，但浓度也高"
        elif e in ('Pr', 'Dy'):
            note = "**分析物，绝对量低**"
        print("  %-4s %12.1f %14.4f %s" % (e, mgl, mm, note))
    fe_ppm = matrix['Fe'][0]
    print("\n  ★★ **Fe = %.0f mg/L = %.0f ppm** ⇒ " % (fe_ppm, fe_ppm))
    print("     **这正是「ppm scale」的真实含义：基体 Fe 在 ppm ~ 千 ppm 级；**")
    print("     **而 Dy 的 C_aq 若为 35 ppb，则 Fe/Dy ≈ %.0f 倍。**"
          % (fe_ppm / (35 / 1000.0)))
    print("""  **★ 因此「ppm scale」是【对基体与分析量级】的合理描述，
     而不是「LOD = 1 ppm」** —— 包内规则② 的纠正成立。
     **我此前把 1 ppm 当硬阈值，是错的。**

     **★ 但注意：这不等于「无风险」。** 正确的表述是：
     **在一个 Fe 约 2440 ppm 的基体中测量 35 ppb 的 Dy，
     分析物/干扰物比约 1:70,000 ⇒ 风险【很高但未被定量】。**
     这与「证明了失效」是两件事。""")

    # ---------- (c) 两路径独立性 ----------
    print("=" * 100)
    print("★ (c) ★ 包内 07 要求的「两条 SF 路径重建 Dy」是否真的独立？")
    print("=" * 100)
    print("""
  **包内 07 原文**：
  `D_Dy^(Nd) = SF_Dy/Nd · D_Nd`，`D_Dy^(Pr) = SF_Dy/Pr · D_Pr`
  「两条路径比较时需考虑共享数据和协方差」。

  **★ 检查：若 D_Pr 也必须从 Dy 反推，则两条路径是否恒等？**
""")
    src = glob.glob('PLAN_E/**/gergoric_full_matrix.csv', recursive=True)[0]
    tab = {}
    for r in csv.DictReader(open(src, encoding='utf-8-sig')):
        tab[(r['diluent'].strip(), float(r['c_TODGA_M']))] = (
            float(r['SF_Dy_Nd']), float(r['SF_Dy_Pr']))
    # 以甲苯为例：只有 D_Nd 是图读的绝对 D
    ND_LOG = [(-1.225, .01), (.225, .05), (1.15, .10), (2.225, .20), (2.75, .40)]
    print("  %8s %14s %14s %14s %14s" %
          ("[TODGA]", "D_Dy^(Nd)", "D_Pr^(反推)", "D_Dy^(Pr)", "相对差"))
    for lg, c in ND_LOG:
        D_Nd = 10 ** lg
        s1, s2 = tab[('Toluene', c)]
        D_Dy_1 = s1 * D_Nd                 # 路径一
        D_Pr = D_Dy_1 / s2                 # 用路径一的 Dy 反推 Pr（唯一可行方式）
        D_Dy_2 = s2 * D_Pr                 # 路径二
        rel = abs(D_Dy_2 - D_Dy_1) / D_Dy_1
        print("  %8.2f %14.4g %14.4g %14.4g %13.2e" % (c, D_Dy_1, D_Pr, D_Dy_2, rel))
    print("""
  **★★★ 结论：两条路径【恒等】，相对差为机器精度（≈0）** ——
  因为 `D_Pr` 本身只能由 `D_Dy^(Nd)/SF_Dy/Pr` 反推，
  于是 `D_Dy^(Pr) = SF_Dy/Pr × (D_Dy^(Nd)/SF_Dy/Pr) ≡ D_Dy^(Nd)`。

  **⇒ 这是本项目第八次「零自由度检查」**：
  **包内 07 的「两路径比较」只有在 `D_Nd` 与 `D_Pr` 都是【独立测量】时才有判别力；
  当只有一个是独立测量时，该比较是【代数恒等式】，一致是必然的，不构成证据。**

  **★ 这是对包内验证协议的一条具体修正建议**：
  **U030 的验收标准应改为「D_Nd 与 D_Pr 均为独立录入的绝对 D 时，才执行两路径比较；
  否则应备案为『不可执行』而不是『一致通过』」。**
""")

    # ---------- (d) A/B/C/D/X 逐点分类 ----------
    print("=" * 100)
    print("★ (d) 按包内 06 的 A/B/C/D/X 定义逐点分类（取代 1 ppm 硬截断）")
    print("=" * 100)
    print("""
  **包内 06 定义（逐字）**：
  **A**：原始测量、分析范围/校准和误差足够明确；
  **B**：原始测量和误差可追溯，但 **LOD/LOQ 或部分方法细节不完整**；
  **C**：**图读**或由 D/SF 推导，探索性使用；
  **D**：明确删失、**低于经验证 LOQ** 或不可定量；
  **X**：来源、单位或对应关系不清。

  **★ 本项目的可用信息**：原文**未给 LOD/LOQ**（只有「ppm scale」）
  ⇒ **无法判 D**（D 要求「经验证 LOQ」）⇒ **D 不可用**。
  **★ 因此分类只能落在 B / C / X**：
""")
    rows = []
    for d in ('Toluene',):
        for c in CONC:
            s1, s2 = tab[(d, c)]
            # SF 是原始测量（原文 Table 2，含 ±1σ）⇒ 不是图读
            # 但「分析物在 ppm 量级基体中、绝对值低」⇒ 方法细节不完整 ⇒ B
            # 而 D 是图读 ⇒ C
            notes = []
            rows.append((d, c, 'SF_Dy/Nd', s1, 'B',
                         '原文 Table 2 印刷值含 ±1σ；但 LOD/LOQ 未报告、基体 Fe≈2440 ppm'))
            rows.append((d, c, 'SF_Dy/Pr', s2, 'B',
                         '同上'))
    # 图读的绝对 D
    for lg, c in ND_LOG:
        rows.append(('Toluene', c, 'D_Nd(图读)', 10 ** lg, 'C',
                     'Fig.3a 图读（报告自注 visual estimate）；非原始数值'))
    # 反算的
    for lg, c in ND_LOG:
        D_Nd = 10 ** lg
        D_Dy = tab[('Toluene', c)][0] * D_Nd
        caq = feed['Dy'] / (1 + D_Dy)
        rows.append(('Toluene', c, 'C_aq(Dy)反算', caq, 'C',
                     'derived：由图读 D_Nd × 印刷 SF 反推；不可当原始读数'))

    print("  %-10s %8s %-16s %14s %4s %s"
          % ("稀释剂", "[TODGA]", "量", "值", "级", "理由"))
    for d, c, q, v, g, note in rows:
        print("  %-10s %8.2f %-16s %14.4g %4s %s" % (d, c, q, v, g, note[:52]))

    cnt = Counter(r[4] for r in rows)
    print("\n  ⇒ 分级统计：%s" % dict(cnt))
    print("  ⇒ **X = 0（来源、单位、对应关系都清楚）；D = 0（但这是因为无法判，不是「没有」）；**")
    print("     **B = %d（印刷 SF，方法细节不完整）；C = %d（图读与反算）**"
          % (cnt.get('B', 0), cnt.get('C', 0)))
    print("""
  **★★ 两个关键点**
  **① 「D = 0」是【误导性的】** —— 包内 06 把 D 定义为「明确删失或低于经验证 LOQ」，
     而本项目**没有经验证 LOQ** ⇒ **无法判 D** ⇒
     **D = 0 的正确读法是「无法判定」，不是「没有删失」。**
     **⇒ 建议包内补一个类别 `D?`（不可判的删失），否则 D=0 会被误读为「数据干净」。**
  **② 本表的 B 级份额（印刷 SF）看似占比高，但它的 B 级理由是
     「LOD/LOQ 与部分方法细节不完整」—— 而正是这一条决定了
     所有下游的 D 与 C_aq 只能是 C 级。**
""")

    # ---------- 输出 CSV ----------
    fp = os.path.join(OUT, 'pointwise_data_quality.csv')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['diluent', 'ligand_M', 'quantity', 'value', 'grade', 'reason'])
        for r in rows:
            w.writerow(r)
    print("-> %s" % fp)

    fp2 = os.path.join(OUT, 'matrix_composition.csv')
    with open(fp2, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['element', 'mass_pct', 'mass_pct_sd', 'mg_per_L', 'mmol_per_L'])
        for e, (p, s) in sorted(MASS_PCT.items(), key=lambda kv: -kv[1][0]):
            mgl, mm = matrix[e]
            w.writerow([e, p, s, '%.1f' % mgl, '%.4f' % mm])
    print("-> %s" % fp2)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())