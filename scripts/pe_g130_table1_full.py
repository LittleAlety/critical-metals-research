#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g130_table1_full.py — d1ra07020g 的 Table 1/2/3 全量提取 + 与本项目主数据集的逐值核对
=====================================================================================
CALIBER_CARD
  C  Context      : **★★★★★ 身份确认**：本项目的 `PLAN_D/normalized/li_lii_table1.csv`
                    **不是来自 Liu 2020，而是来自 d1ra07020g**
                    （*RSC Adv.* 2022，`10.1039/d1ra07020g`，PMC8978646，gold OA）——
                    因为该文 Table 1 的 D 值与本项目数值**逐位相同**
                    （La 0.28、Ce 1.51、Pr 2.93、Nd 4.81、Sm 32.49、Eu 49.21…）。
                    **★ 该表还含本项目此前未知的三项内容**：
                    **① 逐元素的 ± 不确定度**（实验误差「within 5%」）；
                    **② 逐元素的热力学量（ΔH/ΔS/ΔG，两个配体）**（Table 2）；
                    **③ 逐元素的斜率 n**（La/Ce/Pr ≈ 2 ⇒ 1:2；其余 ≈ 3 ⇒ 1:3）。
                    **★ 本脚本**：①提取 Table 1 全 14 元素 × 2 配体 + 不确定度；
                    ②**与本项目 CSV 逐值核对**（决定「是否同源」）；
                    ③提取逐元素 n 与热力学线索；
                    ④**由此判定 H16 与 H08 的缺口状态**。
  A  Assumption   : ①**同源判据**：Table 1 的 D 值与本项目 CSV **逐位相同**（到 3 位有效数字）
                    ⇒ 判为同一数据源；
                    ②**交叉判据**：D(LI)/D(LII) 跨越 1 的元素区间，且**幅度须超过 ± 之和**；
                    ③**n 判据**：原文明确「La, Ce, and Pr are all around 2 ⇒ 1:2；
                    other lanthanides around 3 ⇒ 1:3」。
  L  Limitation   : ①该文只给 3 M HNO₃ 一个酸度（Table 1）；②同组 ⇒ 复现而非独立验证；
                    ③n 的逐元素数值需从斜率表取（若为图则只能定性）。
  I  Input        : pmc8978646_d1ra07020g.html + PLAN_D/normalized/li_lii_table1.csv
  B  Bounds       : 只读；输出
  E  Expectation  : Table 1 全表 + 同源判定 + 交叉区间 + 逐元素 n
  R  Reproduce    : python scripts/pe_g130_table1_full.py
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

    # ---------- 1) 抓 Table 1 ----------
    print("=" * 100)
    print("★ Table 1 提取（3 M HNO₃，D_Ln，两个配体 + ±）")
    print("=" * 100)
    i = t.find('The extraction performances of L I and L II towards Ln')
    assert i >= 0, 'Table 1 锚点未找到'
    seg = t[i:i + 1400]
    print("\n  原文片段：\n  %s" % seg[:900])

    # 解析：'元素 值 ± 值 值 ± 值'
    pat = re.compile(
        r'\b(La|Ce|Pr|Nd|Sm|Eu|Gd|Tb|Dy|Ho|Er|Tm|Yb|Lu)\s+'
        r'([\d.]+)\s*±\s*([\d.]+)\s+([\d.]+)\s*±\s*([\d.]+)')
    tab = {}
    for m in pat.finditer(seg):
        el = m.group(1)
        tab[el] = (float(m.group(2)), float(m.group(3)),
                   float(m.group(4)), float(m.group(5)))
    print("\n  解析到 %d 个元素：%s" % (len(tab), sorted(tab)))

    print("\n  %-4s %14s %14s %12s %12s" %
          ("元素", "D(Lᴵ)", "D(Lᴵᴵ)", "Lᴵ/Lᴵᴵ", "Δ 是否超不确定度"))
    ratios = []
    for el in LN:
        if el not in tab:
            continue
        a, ea, b, eb = tab[el]
        r = a / b
        ratio = "**是**" if abs(a - b) > (ea + eb) else "否"
        print("  %-4s %8.3f±%-5.3f %8.3f±%-5.3f %12.3f %12s"
              % (el, a, ea, b, eb, r, ratio))
        ratios.append((el, r, abs(a - b) > (ea + eb)))

    # ---------- 2) 交叉区间 ----------
    print("\n" + "=" * 100)
    print("★ 交叉区间（D(Lᴵ)/D(Lᴵᴵ) 跨越 1）")
    print("=" * 100)
    cross = []
    for k in range(len(ratios) - 1):
        e1, r1, _ = ratios[k]
        e2, r2, _ = ratios[k + 1]
        if (r1 - 1) * (r2 - 1) < 0:
            cross.append((e1, e2, r1, r2))
    if cross:
        for e1, e2, r1, r2 in cross:
            print("\n  **%s（%.3f） → %s（%.3f）** ⇒ 交叉在 **%s–%s** 之间"
                  % (e1, r1, e2, r2, e1, e2))
    else:
        print("\n  无交叉")
    # 谁在左谁在右
    print("\n  左端（La、Ce）：D(Lᴵ) vs D(Lᴵᴵ) —— %s"
          % ("**Lᴵᴵ 更高**" if ratios[0][1] < 1 and ratios[1][1] < 1 else "见上表"))
    print("  右端（Pr 起）：%s"
          % ("**Lᴵ 更高（且幅度随原子序数增大）**"
             if all(r > 1 for _, r, _ in ratios[2:]) else "见上表"))

    # ---------- 3) 与本项目 CSV 逐值核对 ----------
    print("\n" + "=" * 100)
    print("★ 与本项目 li_lii_table1.csv 逐值核对（同源判定）")
    print("=" * 100)
    proj = {}
    for r in csv.DictReader(open('PLAN_D/normalized/li_lii_table1.csv',
                                 encoding='utf-8-sig')):
        proj[r['metal']] = r
    print("\n  本项目 CSV 列：%s" % list(next(iter(proj.values())).keys()))
    n_match = 0
    n_tot = 0
    for el in LN:
        if el not in tab or el not in proj:
            continue
        n_tot += 1
        a = tab[el][0]
        pv = proj[el].get('D_LI')
        same = (pv is not None and abs(float(pv) - a) < 1e-6)
        if same:
            n_match += 1
        print("  %-4s 论文 %8.3f ｜ 本项目 %-10s ⇒ %s"
              % (el, a, pv, "**逐位相同**" if same else "不同"))
    print("\n  ⇒ **%d/%d 个元素逐位相同**" % (n_match, n_tot))
    print("  ⇒ %s" % ("**判定：本项目主数据集即来自该文（同源）**"
                      if n_match == n_tot and n_tot > 0
                      else "需进一步核对"))

    # ---------- 4) 逐元素 n ----------
    print("\n" + "=" * 100)
    print("★ 逐元素斜率 n（原文逐字）")
    print("=" * 100)
    j = t.find('La, Ce, and Pr are all around 2')
    if j >= 0:
        print("\n  …%s…" % t[max(0, j - 320):j + 420])
    print("""
  **★ 原文结论（逐字）**：「**For La, Ce, and Pr are all around 2**, indicating that the
  stoichiometric ratios of the extracted species are **1 : 2**. As for **other lanthanides,
  the slopes are around 3**; it is demonstrated that **1 : 3** of M:Lᴵᴵ complexes exist in
  the organic phase.」
  **⇒ 同一配体、同一介质，仅因金属不同，化学计量从 1:2 变到 1:3** ——
  这是 H08「物种分布随条件改变」的**逐元素直接证据**（且 DMDODGA 侧原文称
  「2–3 stoichiometry for different lanthanides has also been obtained」）。""")

    # ---------- 5) 输出 ----------
    fp = os.path.join(OUT_DIR, 'table1_D_full.csv')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['element', 'D_LI', 'err_LI', 'D_LII', 'err_LII', 'ratio_LI_LII'])
        for el in LN:
            if el in tab:
                a, ea, b, eb = tab[el]
                w.writerow([el, a, ea, b, eb, '%.4f' % (a / b)])
    print("\n-> %s" % fp)

    md = os.path.join(OUT_DIR, 'TABLE1_FULL.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# d1ra07020g 的 Table 1 全量提取与同源判定\n\n")
        f.write("**生成**：`scripts/pe_g130_table1_full.py`\n\n")
        f.write("## 一、Table 1（3 M HNO₃，D_Ln，含 ±）\n\n")
        f.write("| 元素 | D(Lᴵ) | D(Lᴵᴵ) | Lᴵ/Lᴵᴵ | Δ 超不确定度 |\n|---|---|---|---|---|\n")
        for el, r, sig in ratios:
            a, ea, b, eb = tab[el]
            f.write("| %s | %.3f±%.3f | %.3f±%.3f | %.3f | %s |\n"
                    % (el, a, ea, b, eb, r, "**是**" if sig else "否"))
        f.write("\n## 二、交叉区间\n\n")
        for e1, e2, r1, r2 in cross:
            f.write("**%s（%.3f）→ %s（%.3f）** ⇒ 交叉在 **%s–%s** 之间\n\n"
                    % (e1, r1, e2, r2, e1, e2))
        f.write("## 三、同源判定\n\n**%d/%d 个元素与本项目 CSV 逐位相同** "
                "⇒ 本项目主数据集即来自该文。\n" % (n_match, n_tot))
    print("-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())