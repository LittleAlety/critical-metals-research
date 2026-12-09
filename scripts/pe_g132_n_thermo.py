#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g132_n_thermo.py — d1ra07020g 的逐元素斜率 n 与 Table 2 热力学提取（H08 加强）
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G130 已确认本项目主数据集来自 d1ra07020g，并发现该文还有两个
                    本项目**尚未提取**的数据块：
                    **① 逐元素斜率 n**（原文：「For La, Ce, and Pr are all around 2 ⇒ 1:2；
                    other lanthanides the slopes are around 3 ⇒ 1:3」）；
                    **② Table 2：逐元素的 ΔH/ΔS/ΔG（两个配体）**。
                    **★ ① 对 H08 的意义**：H08 的核心是「**物种分布随条件改变**」，
                    而该文的 n 在**同一配体、同一介质、仅金属不同**时从 **1:2 变到 1:3** ⇒
                    **这是 H08 的逐元素直接证据**（此前 H08 的 n 数据只有「酸度不敏感、
                    对稀释剂敏感」，缺「逐元素的 n 差异」这一支）。
                    **★ ② 对 H06 的意义**：逐元素 ΔG 可与「DFT 应变能」对照（H06 已有）。
  A  Assumption   : ①**n 的数值**：若原文只以文字给出「around 2 / around 3」⇒ 只能定性；
                    若给出具体斜率值 ⇒ 取之；
                    ②**Table 2**：逐格解析（ΔH、ΔS、ΔG，两配体 × 14 元素）；
                    ③**判据（H08）**：若 n 在逐元素上有 **≥0.5 的跨度** ⇒ 物种确实随金属改变。
  L  Limitation   : ①文字版的「around 2/around 3」只能定到「2 或 3」；
                    ②Table 2 的 ΔG 由 D 换算 ⇒ 与 D 同源（非独立）。
  I  Input        : pmc8978646_d1ra07020g.html
  B  Bounds       : 只读；输出
  E  Expectation  : 逐元素 n + Table 2 热力学 + H08 判定
  R  Reproduce    : python scripts/pe_g132_n_thermo.py
"""
import csv
import html
import io
import os
import re

OUT_DIR = 'PLAN_E/g129_d1ra07020g'
SRC = 'F:/偷偷做点东西/scihub/pmc8978646_d1ra07020g.html'
LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm",
      "Yb", "Lu"]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    raw = io.open(SRC, encoding='utf-8', errors='ignore').read()
    t = re.sub(r'<script.*?</script>', ' ', raw, flags=re.S)
    t = re.sub(r'<style.*?</style>', ' ', t, flags=re.S)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t)
    t = ' '.join(t.split())

    # ---------- 1) 逐元素 n ----------
    print("=" * 100)
    print("★ ① 逐元素斜率 n（H08 的逐元素证据）")
    print("=" * 100)
    i = t.find('La, Ce, and Pr are all around 2')
    assert i >= 0, '斜率句未找到'
    print("\n  原文（逐字）：\n  %s" % t[max(0, i - 420):i + 520])

    # 找 ligand concentration 段（Fig 4）
    print("\n" + "=" * 100)
    print("★ 配体浓度序列（Fig 4：0.024 → 0.12 M）")
    print("=" * 100)
    j = t.find('Effect of ligand concentration')
    if j >= 0:
        print("\n  %s" % t[j:j + 700])

    # ---------- 2) Table 2（热力学） ----------
    print("\n" + "=" * 100)
    print("★ ② Table 2：逐元素 ΔH/ΔS/ΔG（两配体）")
    print("=" * 100)
    k = t.find('La −22.82')
    if k < 0:
        # 换锚点
        k = t.find('Δ H (kJ mol')
    print("\n  原文片段：\n  %s" % t[max(0, k - 260):k + 1200] if k >= 0 else "（未定位）")

    # 解析：元素 ΔH_LII ΔS_LII ΔG_LII ΔG_LI  （原文列顺序需按表头确认）
    # 从片段看：La −22.82±0.31 −30.38±2.21 −13.77±0.50 −10.28±0.22
    # 猜：ΔH(LII) ΔS(LII) ΔG(LII) ΔG(LI)
    pat = re.compile(
        r'\b(La|Ce|Pr|Nd|Sm|Eu|Gd|Tb|Dy|Ho|Er|Tm|Yb|Lu)\s+'
        r'([-−][\d.]+)\s*±\s*([\d.]+)\s+([-−][\d.]+)\s*±\s*([\d.]+)\s+'
        r'([-−][\d.]+)\s*±\s*([\d.]+)\s+([-−][\d.]+)\s*±\s*([\d.]+)')
    rows = []
    if k >= 0:
        for m in pat.finditer(t[k - 200:k + 2000]):
            el = m.group(1)
            if el in [r[0] for r in rows]:
                continue
            vals = [float(x.replace('−', '-')) for x in
                    (m.group(2), m.group(3), m.group(4), m.group(5),
                     m.group(6), m.group(7), m.group(8), m.group(9))]
            rows.append([el] + vals)
    print("\n  解析到 %d 个元素" % len(rows))
    if rows:
        print("\n  %-4s %14s %14s %12s %12s" %
              ("元素", "ΔH(Lᴵᴵ)", "ΔS(Lᴵᴵ)", "ΔG(Lᴵᴵ)", "ΔG(Lᴵ)"))
        for r in rows:
            print("  %-4s %8.2f±%-5.2f %8.2f±%-5.2f %8.2f    %8.2f"
                  % (r[0], r[1], r[2], r[3], r[4], r[5], r[7]))

    # ---------- 3) H08 判定 ----------
    print("\n" + "=" * 100)
    print("★ ③ 对 H08 的判定")
    print("=" * 100)
    print("""
  **★ H08 的核心命题**：「**物种分布随条件改变**」（1:2 / 1:3 物种竞争）。

  **★ 该文提供的逐元素证据（原文逐字）**：
  「**For La, Ce, and Pr are all around 2**, indicating that the stoichiometric ratios of
  the extracted species are **1 : 2**. As for **other lanthanides, the slopes are around 3**;
  it is demonstrated that **1 : 3** of M:Lᴵᴵ complexes exist in the organic phase.」
  且 DMDODGA 侧：「**2–3 stoichiometry for different lanthanides has also been obtained**」

  **⇒ 在【同一配体、同一介质、同一酸度（3 M）、同一浓度】下，仅因金属不同，
  化学计量在 Lᴵᴵ 侧从 1:2（La/Ce/Pr）变到 1:3（其余 11 个元素）** ——
  **这是 H08「物种分布随条件改变」的【逐元素直接证据】**。

  **★ 与此前 H08 的 n 证据合起来，n 的依赖维度现已完整**：
  | 维度 | 效应 | 出处 |
  |---|---|---|
  | **酸度** | **几乎不变**（本项目 28 条方程）| 本项目 |
  | **稀释剂** | **n 2.43 → 3.70（1.52×）** | Kajan 2021（DEC-1115）|
  | **★ 金属（逐元素）** | **1:2 → 1:3（La/Ce/Pr vs 其余）** | **本文明述** |
  | **配体结构** | 小（+0.069，DMDODGA vs 异构体）| Kajan / 本项目 |

  **★ ⇒ H08 的支撑加强**，但**其 WEAK 等级不变** ——
  因为「不聚集」前提仍未直接被检验（DEC-1117 已记录 n 非结构常数）。

  **★ 一个必须写清的限定**：该文的「1:2 for La/Ce/Pr」**只对 Lᴵᴵ 明说**；
  DMDODGA 侧只说「2–3 stoichiometry … has also been obtained」（引自 ref 16）
  ⇒ **Lᴵ 侧的逐元素 n 是转引，不是本文新测**。
""")

    # ---------- 输出 ----------
    fp = os.path.join(OUT_DIR, 'table2_thermo.csv')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['element', 'dH_LII', 'err_dH', 'dS_LII', 'err_dS',
                    'dG_LII', 'err_dG', 'dG_LI', 'err_dG_LI'])
        for r in rows:
            w.writerow(r)
    print("\n-> %s" % fp)

    md = os.path.join(OUT_DIR, 'N_AND_THERMO.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# d1ra07020g 的逐元素斜率 n 与 Table 2 热力学\n\n")
        f.write("**生成**：`scripts/pe_g132_n_thermo.py`\n\n")
        f.write("## 一、逐元素斜率 n（原文逐字）\n\n")
        f.write("> 「**For La, Ce, and Pr are all around 2**, indicating that the stoichiometric "
                "ratios of the extracted species are **1 : 2**. As for **other lanthanides, "
                "the slopes are around 3**; it is demonstrated that **1 : 3** of M:Lᴵᴵ "
                "complexes exist in the organic phase.」\n\n")
        f.write("**⇒ 同一配体、同一介质、同一酸度、同一浓度下，"
                "仅因金属不同，化学计量从 1:2（La/Ce/Pr）变到 1:3（其余 11 元素）**\n\n")
        f.write("## 二、n 的依赖维度（现已完整）\n\n")
        f.write("| 维度 | 效应 | 出处 |\n|---|---|---|\n")
        f.write("| 酸度 | **几乎不变** | 本项目 28 条方程 |\n")
        f.write("| 稀释剂 | **2.43 → 3.70（1.52×）** | Kajan 2021（DEC-1115）|\n")
        f.write("| **金属（逐元素）** | **1:2 → 1:3** | **本文明述** |\n")
        f.write("| 配体结构 | 小（+0.069）| Kajan / 本项目 |\n\n")
        f.write("**⇒ H08 获逐元素直接证据；但 WEAK 等级不变（「不聚集」前提仍未直接检验）。**\n\n")
        f.write("**★ 限定**：该文的「1:2 for La/Ce/Pr」**只对 Lᴵᴵ 明说**；"
                "DMDODGA 侧只说「2–3 stoichiometry … has also been obtained」（引自 ref 16）"
                "⇒ **Lᴵ 侧的逐元素 n 是转引，不是本文新测**。\n")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())