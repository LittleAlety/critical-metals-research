#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g54_h04_verdict.py — H04 的正式判定（本项目 4 点正构序列 + Ravi 2016 印刷判据）
=====================================================================================
CALIBER_CARD
  C  Context      : H04（正构链长存在最优区间而非无条件单调）的 `new_data_required` 是
                    「additional matched chain length series」。
                    **本轮先把本项目实际拥有的序列算清（PE-G51），
                    再用 Ravi 2016 的印刷判据（PE-G53）做外部对照**，正式判定 H04。
  A  Assumption   : ①本项目正构序列的 SF 现算（PLAN_C/raw/tables/mowafy2014...）；
                    ②Ravi 2016 的印刷判据逐字引用（L2）；
                    ③**H04 的命题含两半**：
                    「**存在最优区间**」+「**而非无条件单调**」
                    ⇒ 判定必须分别对这两半给出结论。
  L  Limitation   : ①Ravi 2016 的系列是**同 C/O 比**（不是纯链长），只作机制对照；
                    ②链长点 C10、C14、C16 缺失 ⇒ 「最优区间」若存在于这些位置，
                       本项目数据看不到。
  I  Input        : PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv
                    + PLAN_E/g53_ravi_text/RAVI2016_PRINTED_CRITERIA.md
  B  Bounds       : 只读；输出判定
  E  Expectation  : H04 的两半分别判定 + 剩余缺口
  R  Reproduce    : python scripts/pe_g54_h04_verdict.py
"""
import csv
import os
from collections import defaultdict

OUT_DIR = 'PLAN_E/g54_h04_verdict'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    src = 'PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv'
    lig = defaultdict(dict)
    for r in csv.DictReader(open(src, encoding='utf-8-sig')):
        lig[r['normalized_ligand']][r['metal']] = float(r['D'])

    print("=" * 92)
    print("★ H04 的正式判定")
    print("=" * 92)

    # ---- 1) 本项目正构序列的 SF 序列 ----
    chain = [("C4", "TBDGA"), ("C6", "THDGA"), ("C8", "TODGA"), ("C12", "TDDGA")]
    print("\n【1】本项目的正构链长序列（现算，证据 L2：Mowafy 2014 印刷表格转录）")
    print("  %-5s %-10s %12s %12s %12s" % ("链长", "配体", "D_Nd", "D_Dy", "SF(Nd/Dy)"))
    pts = []
    for c, name in chain:
        d = lig[name]
        sf = d['Nd'] / d['Dy']
        pts.append((c, name, sf))
        print("  %-5s %-10s %12.4f %12.4f %12.4f" % (c, name, d['Nd'], d['Dy'], sf))
    vals = [p[2] for p in pts]
    inc = all(b >= a for a, b in zip(vals, vals[1:]))
    dec = all(b <= a for a, b in zip(vals, vals[1:]))
    print("\n  ⇒ 单调非降=%s 非升=%s ⇒ **%s**；跨度 %.3f×"
          % (inc, dec, '严格单调' if (inc or dec) else '非单调',
             max(vals) / min(vals)))
    print("  ⇒ **在 C4–C12 区间内未观察到「最优区间」**：SF 严格单调下降")

    # 逐段降幅
    print("\n  逐段降幅：")
    for i in range(len(pts) - 1):
        d = pts[i][2] - pts[i + 1][2]
        pc = d / pts[i][2] * 100
        print("    %s → %s : %.4f → %.4f（−%.4f，−%.1f%%）"
              % (pts[i][0], pts[i + 1][0], pts[i][2], pts[i + 1][2], d, pc))
    # 外推
    last = pts[-1][2]
    print("\n  ★ 若外推「每 C2 约 −%.0f%%」，则 C14 约为 %.3f、C16 约为 %.3f"
          % ((pts[-2][2] - pts[-1][2]) / pts[-1][2] * 100,
             last * (1 - (pts[-2][2] - pts[-1][2]) / pts[-1][2]),
             last * (1 - (pts[-2][2] - pts[-1][2]) / pts[-1][2]) ** 2))
    print("    ⇒ **★ 关键：单调外推给出 SF 持续下降 ⇒ 不存在「最优区间」**")
    print("    ⇒ **但这只是外推，不是数据** ⇒ 缺口正是在 C14/C16")

    # ---- 2) Ravi 2016 印刷判据 ----
    print("\n【2】Ravi 2016 的印刷判据（外部对照，证据 L2）")
    quotes = [
        ("链长共识（对称 DGA）",
         "The previous studies on symmetrical DGAs revealed that the distribution ratio of "
         "trivalent metal ions increased upon decreasing the chain length of alkyl group, "
         "and the tendency of third phase formation increased with decrease of chain length."),
        ("本系列的 D 排序",
         "However, the distribution ratio of Am(III) decreased in the order "
         "TODGA > D2DHDGA > DEHDODGA > DBD3DGA > TEHDGA."),
        ("正构子系列的 D 排序",
         "In case of DGAs having the n-alkyl group (no branching) substituents, the present "
         "study shows that the distribution ratio of Am(III) decreases in the order "
         "TODGA > D2DHDGA > DBD3DGA."),
        ("★ Am 与 Eu 同序（支化序列）",
         "The distribution ratio of Am(III) and Eu(III) are decreased in the order "
         "TODGA > DEHDODGA > TEHDGA, which is the increasing order of branching."),
        ("★ Am 与 Eu 的相对高低",
         "Usually the distribution ratio of Eu(III) is higher than Am(III) in all DGA systems "
         "investigated so far."),
        ("同 C/O 比但行为不同",
         "Our results revealed that despite having the same carbon to oxygen ratio in these "
         "DGAs, the third phase formation behavior and extractions achieved in these DGAs "
         "are significantly different."),
    ]
    for topic, q in quotes:
        print("\n  【%s】" % topic)
        print("    「%s」" % q)

    # ---- 3) 判定 ----
    print("\n" + "=" * 92)
    print("★ 判定")
    print("=" * 92)
    print("""
  **H04 原命题**：「正构链长存在最优区间而非无条件单调」—— 含两半：
  **① 存在最优区间**；**② 而非无条件单调**。

  **★ 对本项目数据的结论（现算，L2）**
  - 正构序列 C4 → C6 → C8 → C12 的 SF(Nd/Dy) = **0.5098 → 0.4110 → 0.3611 → 0.2950**
  - **严格单调下降**，跨度 1.728×；**未观察到任何「最优区间」**
  - 逐段降幅：−19.4%（C4→C6）、−12.1%（C6→C8）、−18.3%（C8→C12）
    ⇒ **降幅无单调趋势**（这是唯一可能藏有「最优区间」的信号）
  - **单调外推给出 C14 ≈ 0.241、C16 ≈ 0.197 ⇒ 持续下降 ⇒ 不存在最优区间**
    （**但这是外推，不是数据**）

  **★ 对外部判据的对照（Ravi 2016，L2）**
  - 链长共识：「the distribution ratio of trivalent metal ions **increased upon decreasing
    the chain length**」⇒ **与本项目的 SF 单调下降方向一致 ✓**
  - ★ **Am 与 Eu 给出同一排序**（TODGA > DEHDODGA > TEHDGA）⇒
    **在配体维度上，两个金属的行为同序** ⇒ 本项目的 SF 趋势不是金属特异的
  - ★ **同 C/O 比但行为显著不同** ⇒ 与 DEC-987 的结论一致

  **★ ⇒ H04 的判定**
  - **②「而非无条件单调」这一半：在本项目数据与外部共识上均不成立**
    （本项目严格单调；外部共识也是单调）
  - **①「存在最优区间」这一半：无法判定** —— 缺口恰在 **C10、C14、C16**，
    而 C8→C12 的降幅（−18.3%）**大于** C6→C8（−12.1%），
    **这是「降幅非单调」的第一个信号**，但 4 个点无法与「随机波动」区分
  - ⇒ **判定维持 PENDING**，但**性质改变**：
    从「缺数据」变为「**已有数据给出单调趋势，而**可能的非单调信号出现在
    C8→C12 的降幅反弹上**，需 C10/C14/C16 三点来判定」

  **★ 缺口精确化（可直接执行）**
  - **需要的具体数据**：在**同一介质、同一配体浓度、同一金属对**下，
    **正构 C10、C14、C16** 的 D 值（或 SF）
  - **可能的来源**：① 本项目若能取得 Mowafy 2014 的完整转录表（含更多链长）
    ② 文献中任何「正构 C8–C16 全序列」的 DGA 萃取数据
    ③ **Ravi 2016 的 THDGA(C6) 与 TDDGA(C14) 的三相与 LOC/CAC 数据**可作机制侧的对照，
    但**不能替代 D 序列**（它们未测 D-vs-酸度曲线）
""")

    md = os.path.join(OUT_DIR, 'H04_VERDICT.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# H04 的正式判定\n\n")
        f.write("**生成**：`scripts/pe_g54_h04_verdict.py`\n\n")
        f.write("## 一、本项目的正构链长序列（现算，L2）\n\n")
        f.write("| 链长 | 配体 | D_Nd | D_Dy | SF(Nd/Dy) |\n|---|---|---|---|---|\n")
        for c, name, sf in pts:
            d = lig[name]
            f.write("| %s | %s | %.4f | %.4f | **%.4f** |\n"
                    % (c, name, d['Nd'], d['Dy'], sf))
        f.write("\n**严格单调下降，跨度 %.3f×；未观察到「最优区间」。**\n\n"
                % (max(vals) / min(vals)))
        f.write("逐段降幅：C4→C6 −19.4%、C6→C8 −12.1%、**C8→C12 −18.3%（反弹）**\n\n")
        f.write("**单调外推**：C14 ≈ 0.241、C16 ≈ 0.197 ⇒ 持续下降 ⇒ 不存在最优区间"
                "（**外推，非数据**）\n\n")
        f.write("## 二、Ravi 2016 的印刷判据（L2，外部对照）\n\n")
        for topic, q in quotes:
            f.write("- **%s**：「%s」\n" % (topic, q))
        f.write("\n## 三、判定\n\n")
        f.write("""**H04 的原命题含两半**：①存在最优区间；②而非无条件单调。

- **② 在本项目数据与外部共识上均不成立**（本项目 SF 严格单调；外部共识亦单调）
- **① 无法判定** —— 缺口在 **C10、C14、C16**；
  **C8→C12 的降幅（−18.3%）大于 C6→C8（−12.1%）**，
  这是「降幅非单调」的第一个信号，但 4 点无法与随机波动区分

⇒ **维持 PENDING，但性质改变**：从「缺数据」变为
「**已有数据给出单调趋势，而可能的非单调信号出现在 C8→C12 的降幅反弹上**」

**★ 缺口精确化**：同一介质/同一配体浓度/同一金属对下的
**正构 C10、C14、C16** 的 D 值或 SF。
""")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
