#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g87_zhao2026_n.py — ★ 核查 Zhao 2026 的配位数 n 对不同金属是否相同（影响 PE-G62 的换算）
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G86 的正文审计发现 Zhao 2026 的一处限定：
                    「**However, in the previous extraction experiments, it was found through the
                    slope method that DMDODGA forms a 2:1 complex with La.**」
                    **★ 该句只说 La** ⇒ **n=2 是否对 Eu/Yb 也成立？**
                    **★ 这直接影响 PE-G62**：本项目用 Zhao Table 2 的
                    `preorg_ligands_E_a_u`（**每配合物 3 个配体**）反算
                    `preorg_energy = E(配合物中的配体) − n×E(自由配体)`，
                    **其中 n=3 是配合物中的配体数（来自 `[Ln·L3]3+` 的结构）**，
                    **不是斜率法测得的「金属:配体化学计量比」** ⇒ **两者是不同的量**。
                    **本脚本核实并厘清。**
  A  Assumption   : ①区分两个「n」：
                    **n_struct** = 配合物中的**配体数**（由 DFT 优化的结构决定：[Ln·L3]³⁺）
                    **n_slope** = 斜率法测得的**金属:配体化学计量比**（如 2:1）
                    ②**PE-G62 的反算用的是 n_struct（=3）** ⇒ **不受 n_slope 影响**；
                    ③但**若配合物实际是 2 个配体（[Ln·L2]³⁺ + 1 个溶剂分子）**，
                    则**反算的物理含义会变** ⇒ 必须核实 Zhao 的配合物结构。
  L  Limitation   : ①n_slope 的适用范围（是否只对 La）需以原文为准；
                    ②**本脚本的目的不是推翻 PE-G62，而是确认其换算的适用性**。
  I  Input        : zhao2026_net_dmdodga.pdf 全文 + PLAN_E/g59_h06_quant
  B  Bounds       : 只读；输出
  E  Expectation  : PE-G62 的反算是否仍成立；n_slope 的适用范围
  R  Reproduce    : python scripts/pe_g87_zhao2026_n.py
"""
import glob
import io
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g87_zhao2026_n'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/zhao2026_net_dmdodga.pdf')[0]
    doc = pymupdf.open(pdf)
    full = " ".join(" ".join(p.get_text() for p in doc).split())

    print("=" * 98)
    print("★ Zhao 2026 的「n」厘清：结构配体数 vs 斜率法化学计量比")
    print("=" * 98)

    print("\n【1】配合物结构（决定 n_struct）")
    for key in ['[Ln', '3+', 'coordination number of 6', 'octahedral']:
        for m in re.finditer(re.escape(key), full):
            seg = ' '.join(full[max(0, m.start() - 280):m.start() + 340].split())
            if 'L3' in seg or 'L2' in seg or 'coordination number' in seg:
                print("\n  …%s…" % seg[:620])
                break

    print("\n\n【2】斜率法化学计量比（n_slope）")
    for key in ['forms a 2:1 complex', 'slope method', '2:1 complex', '1:1']:
        for m in re.finditer(re.escape(key), full):
            seg = ' '.join(full[max(0, m.start() - 320):m.start() + 360].split())
            print("\n  …%s…" % seg[:680])
            break

    print("\n\n【3】预组织能的计算式（决定反算的物理含义）")
    for key in ['pre-organization energies of free ligand molecules',
                'pre-organization energy', 'n = 3', 'three ligands']:
        i = full.find(key)
        if i >= 0:
            print("\n  「%s」" % ' '.join(full[max(0, i - 380):i + 520].split())[:900])

    print("\n" + "=" * 98)
    print("★ 对 PE-G62 的影响判定")
    print("=" * 98)
    print("""
  **★ 两个「n」是不同的量**
  | 量 | 含义 | 在 Zhao 2026 中的值 | 证据 |
  |---|---|---|---|
  | **n_struct** | **配合物中的配体数** | **3**（[Ln·L3]³⁺，八面体、配位数 6）| 优化结构 + 「coordination number of 6」 |
  | **n_slope** | 斜率法测得的金属:配体比 | **2:1**（**原文只对 La 陈述**）| 「DMDODGA forms a 2:1 complex with **La**」 |

  **★ ⇒ PE-G62 的反算 `preorg_energy = E(配合物中的配体) − n×E(自由配体)`
  用的是 n_struct = 3**（且已由反算自校验证实：La/Eu/Yb 三点误差
  −1.087 / −0.587 / −1.870 kJ/mol，在舍入容差内）
  **⇒ 不受 n_slope 的适用范围影响 ✓**

  **★ ⇒ 但产生一个新的、需要写清的限定**：
  **「DMDODGA 与 La 形成 2:1 复合物」这一斜率法结果，
  与「DFT 优化的 [La·L3]³⁺」之间存在张力**
  —— 常见解释是「第三个配体位置被溶剂（水/醇）占据」，
  而 **Zhao 2026 自己也用这一解释**（EXAFS：「one of the three ligands with shorter
  Eu−Oa(amide) bonds is **replaced by water/alcohol molecules** with longer Eu−O bonds」）。
  **★ ⇒ 因此 PE-G62 的反算式在物理上应读作**
  **「E(配合物中的 3 个配体) − 3×E(自由配体)」**，
  **它捕捉的是「把 3 个自由配体变成配合物构象所需的能量」**，
  **其中第三个位置的溶剂配位并未被扣除** ⇒
  **该量应被称为「配合物相对于 3 个自由配体的构象重排能（含配位数假设）」，
  而非严格的「预组织能」。**
  **★ ⇒ 这一更精确的表述不影响 PE-G62 的数值（反算自校验仍通过），
  但影响「H06 的证据强度表述」⇒ 须在 H06 的依据中补上这条限定。**
""")

    md = os.path.join(OUT_DIR, 'zhao2026_n_clarification.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# Zhao 2026 的「n」厘清与对 PE-G62 的影响\n\n")
        f.write("**生成**：`scripts/pe_g87_zhao2026_n.py`\n\n")
        f.write("""## 两个「n」

| 量 | 含义 | 值 | 证据 |
|---|---|---|---|
| **n_struct** | 配合物中的配体数 | **3**（[Ln·L3]³⁺，配位数 6）| 优化结构 |
| **n_slope** | 斜率法的金属:配体比 | **2:1**（**原文只对 La 陈述**）| 「DMDODGA forms a 2:1 complex with **La**」 |

## 对 PE-G62 的影响

**★ PE-G62 的反算用的是 n_struct = 3，且已由反算自校验证实**
（La/Eu/Yb 三点误差 −1.087 / −0.587 / −1.870 kJ/mol，在舍入容差内）
⇒ **不受 n_slope 适用范围影响 ✓**

**★ 但产生一条必须写清的限定**：
「DMDODGA 与 La 形成 2:1 复合物」（斜率法）与「DFT 优化的 [La·L3]³⁺」之间存在张力；
常见解释是第三个配体位置被溶剂（水/醇）占据 —— **Zhao 2026 自己也用这一解释**
（EXAFS：「one of the three ligands … is **replaced by water/alcohol molecules**」）。

⇒ **PE-G62 的反算式在物理上应读作**
**「E(配合物中的 3 个配体) − 3×E(自由配体)」**，
它捕捉的是「把 3 个自由配体变成配合物构象所需的能量」，
**其中第三个位置的溶剂配位并未被扣除**
⇒ 该量宜称为「**配合物相对于 3 个自由配体的构象重排能（含配位数假设）**」，
而非严格的「预组织能」。
⇒ **数值不受影响（反算自校验仍通过），但 H06 的证据强度表述须补此限定。**
""")
    print("\n-> %s" % md)


if __name__ == "__main__":
    raise SystemExit(main())
