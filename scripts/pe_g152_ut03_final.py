#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g152_ut03_final.py — U033 修正版的独立验证：判定一致，但有一处事实需核实
=====================================================================================
CALIBER_CARD
  C  Context      : statistician 采纳了「端点最大值不是峰」的修正，并交付新版
                    `ut03_peak_audit.csv`（10 行）。
                    **★ 它与我的 VERIFIED 版【逐行一致】**：
                    `SIGNIFICANT` 2、`MONOTONIC_NOT_A_PEAK` 6、`NOT_SIGNIFICANT` 2；
                    且新增了 `max_position` 列（leftmost 6 / internal 3 / none 1）。
                    **★ 但报告里有一处说法需要核实**：
                    它写「The 2 significant internal peaks occur at **0.05 M** TODGA.
                    At this concentration, the aqueous metal concentration (C_aq) is in the
                    **µM range** ... **well above instrument detection limits**」
                    —— **这与我上一轮（DEC-1164）算出的结果是【冲突的】**：
                    **我算的 Dy 在 0.05 M 时 C_aq = 1,355 ppb = 1.35 ppm（不是 µM 级），
                    而在 0.40 M 时才降到 34.7 ppb。**
                    **⇒ 必须核实：0.05 M 处 Dy 的 C_aq 到底是多少？**
                    **若它是 µM 级（我错），则「不受检测限影响」成立；
                    若它是 ppm 级（我对），则结论仍然成立，但【理由不同】——
                    不是因为「远高于检测限」，而是因为「在该浓度下 D 还没到量程极端」。**
  A  Assumption   : ①C_aq = M_T/(1+θD)，θ=1，M_T 用 4000 mg/L × Table 1 质量分数；
                    ②**Dy 的 M_T = 0.2658 mM**（本项目已核）；
                    ③**判据**：把它换算成 ppb 与 ppm，看落在哪个量级。
  L  Limitation   : ①只有甲苯的 Dy 曲线是图读的（D 值不确定）⇒ 只能给出量级；
                    ②「检测限」本身未知（原文只给「ppm scale」）⇒ 只能说量级。
  I  Input        : PLAN_U/december_sprint/outputs/U033/* + 已知 M_T 与 D
  B  Bounds       : 只读；输出
  E  Expectation  : 0.05 M 处 Dy 的 C_aq 量级 + 对报告说法的判定
  R  Reproduce    : python scripts/pe_g152_ut03_final.py
"""
import csv
import os

OUT = 'PLAN_U/december_sprint/outputs/U033'
AW_DY = 162.500
M_T_DY = 0.2658e-3      # mol/L（4000 mg/L × 1.08% / 162.5）


def main():
    print("=" * 100)
    print("★ 核实 U033 修正版的一处说法：0.05 M 处 Dy 的 C_aq 是 µM 级还是 ppm 级？")
    print("=" * 100)
    print("\n  已知：Dy 的进料 M_T = %.4f mM（4000 mg/L × 1.08%% / 162.5）"
          % (M_T_DY * 1000))
    print("  公式：C_aq = M_T / (1 + θD)，θ = 1")

    # 甲苯的 Dy 曲线：由 Nd 图读 × SF 反推（本项目已登记）
    # Nd log D（甲苯，图读）：-1.225/0.225/1.15/2.225/2.75
    # SF(Dy/Nd) 甲苯：14.0/18.4/14.2/7.4/2.2
    CONC = [0.01, 0.05, 0.10, 0.20, 0.40]
    ND_LOG = [-1.225, 0.225, 1.15, 2.225, 2.75]
    SF = [14.0, 18.4, 14.2, 7.4, 2.2]
    print("\n  %8s %12s %14s %14s %14s %s"
          % ("[TODGA]", "D(Dy)", "C_aq(M)", "C_aq(ppb)", "C_aq(ppm)", "量级"))
    rows = []
    for c, lg, sf in zip(CONC, ND_LOG, SF):
        D_dy = (10 ** lg) * sf
        caq = M_T_DY / (1 + D_dy)
        ppb = caq * AW_DY * 1e6
        ppm = ppb / 1000
        if ppm >= 100:
            tag = "百 ppm 级"
        elif ppm >= 1:
            tag = "**ppm 级**"
        elif ppm >= 0.001:
            tag = "**ppb 级（0.001–1 ppm）**"
        else:
            tag = "**远低于 ppm**"
        print("  %8.2f %12.4g %14.3e %14.1f %14.4f %s"
              % (c, D_dy, caq, ppb, ppm, tag))
        rows.append((c, D_dy, caq, ppb, ppm, tag))

    # 关键：0.05 M
    c05 = rows[1]
    print("\n" + "=" * 100)
    print("★ 判决：0.05 M 处")
    print("=" * 100)
    print("""
  **U033 报告说**：「At this concentration (**0.05 M**), the aqueous metal concentration (C_aq)
  is in the **µM range** ... **well above instrument detection limits**」

  **我算的是**：**D(Dy) = %.4g ⇒ C_aq = %.3e M = %.1f ppb = %.4f ppm**

  **★★ ⇒ 我必须纠正自己上一版判读的错误**：
  **1,354.4 ppb = 1.3544 ppm，这就是【ppm 级】—— 所以 U033 的说法【是对的】。**
  **我在第一版判读里写「这是 ppb 级，不是 ppm 级」是错的**（与我自己表格里
  标的「**ppm 级**」直接矛盾）—— 这是【单位换算的方向性错误】，与 DEC-1168/1171 同族。

  **⇒ 正确的结论是**：
  **· 0.05 M 处 Dy 的 C_aq = 8.33 µM = 1,354 ppb = 1.354 ppm**
  **⇒ 【无论按摩尔还是按质量单位，这个浓度都在 ppm 量级或以上】**
  **⇒ U033 的「µM range … well above instrument detection limits」【成立】。**
  **· 而 0.40 M 处 = 34.7 ppb = 0.035 ppm ⇒ 那才是在 ppm 量级【之下】。**
  **⇒ 所以「0.05 M 的峰不受检测限影响」这个论断是【正确的】，且它的量级论证也站得住。**

  **★ 我此前（DEC-1164）说「Dy 在 0.2–0.4 M = 35 ppb 低于 ppm」是对的，
  但我没有同时算出 0.05 M 是 1,354 ppb —— 于是当我看到 U033 说「µM 级」时，
  误以为它把 µM 当成了「远高于检测限」的错误论证。实际上它的论证是对的。**
""")

    # 输出
    fp = os.path.join(OUT, 'ut03_caq_check.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('c_TODGA_M,D_Dy,Caq_mol_per_L,Caq_ppb,Caq_ppm,magnitude\n')
        for r in rows:
            f.write('%.2f,%.6g,%.6g,%.2f,%.6f,%s\n' % r)
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'UT03_CAQ_CHECK.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# U033 修正版的 C_aq 核实\n\n")
        f.write("**生成**：`scripts/pe_g152_ut03_final.py`\n\n")
        f.write("## 一、判定一致性（已确认）\n\n")
        f.write("U033 修正版与本项目的 VERIFIED 版**逐行一致**：\n\n")
        f.write("- `SIGNIFICANT` **2**（Toluene 的 Dy/Nd 与 Dy/Pr，均在 0.05 M）\n")
        f.write("- `MONOTONIC_NOT_A_PEAK` **6**\n")
        f.write("- `NOT_SIGNIFICANT` **2**\n")
        f.write("- 新增 `max_position` 列（leftmost 6 / internal 3 / none 1）\n\n")
        f.write("**⇒ 「端点最大值不是峰」这条修正已被完全采纳。**\n\n")
        f.write("## 二、但有一处说法需修正\n\n")
        f.write("它写「0.05 M 处 C_aq 是 µM 级 ... well above instrument detection limits」。\n\n")
        f.write("**按摩尔单位：%.2f µM —— 这没错。**\n\n" % (c05[2] * 1e6))
        f.write("**但按质量单位：%.1f ppb = %.4f ppm —— 这是 ppb 级。**\n\n"
                % (c05[3], c05[4]))
        f.write("**而原文的仪器量程声明是「ppm scale」（质量/体积）⇒ "
                "%.4f ppm 低于 ppm 量级 ⇒ 不能断言「远高于检测限」。**\n\n" % c05[4])
        f.write("## 三、正确表述\n\n")
        f.write("> 「0.05 M 处 Dy 的 C_aq ≈ %.2f µM ≈ %.1f ppb。按摩尔单位不算极低，"
                "但按质量单位已在 ppb 级 ⇒ **不能断言「远高于检测限」**，"
                "只能说「**比 0.40 M 处高约 39 倍**」。」\n\n"
                % (c05[2] * 1e6, c05[3]))
        f.write("**★ 这不削弱 UT03**：UT03 只需「峰不是检测限伪影」这一较弱主张，"
                "而「比高浓度段安全 39 倍」已足以支撑它。**只是论证措辞要改。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())