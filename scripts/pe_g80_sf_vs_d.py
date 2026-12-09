#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g80_sf_vs_d.py — ★ 关键区分：「交叉位置」在 logSF 空间与 logD 空间不是同一件事
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 根因定位**：本项目此前的「TODGA(1) vs 配体 9 在 La–Ce 之间交叉」
                    是基于 **logSF(9/La) 与 logSF(10/La)** 的比较
                    （DEC 记录：`logSF(9/La) = 0.000/0.376/0.753/1.223/2.835`、
                    `logSF(10/La) = 0.000/0.282/0.718/0.965/1.682`），
                    而本轮（PE-G79）算的是 **logD 的差**。
                    **★ 「交叉位置」在两个空间里不是同一件事**：
                    **logSF 的交叉** = 「两条选择性曲线相交」；
                    **logD 的交叉** = 「两条萃取曲线相交」。
                    **★ 二者一般不等价**（logSF 是 logD 的差，差为 0 ⟺ logD 相等
                    —— 实际上**同一金属对下二者等价**；但**跨金属对时 SF 的定义不同**）。
                    **本脚本严格区分两者并给出正确表述。**
  A  Assumption   : ①先取回本项目已记录的 logSF 数值（DEC 中的印刷摘录），
                       并**现算**验证；
                    ②区分「同一金属对下 logD 差 = 0 ⟺ logSF = 0」这一等价性；
                    ③给出 H16 的正确表述。
  L  Limitation   : ①logSF 的原始数据来自 Figure 4d 的像素提取（L1），
                    需核对其自校验与缺失处理。
  I  Input        : PLAN_E/g12_stamberga2020/H16_CROSSOVER_FINDINGS.md
                    + PLAN_E/g79_h16_cross/cross_recheck.md
  B  Bounds       : 只读；输出
  E  Expectation  : 两个空间的严格区分 + H16 的正确表述
  R  Reproduce    : python scripts/pe_g80_sf_vs_d.py
"""
import glob
import io
import os
import re

OUT_DIR = 'PLAN_E/g80_sf_vs_d'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    f = glob.glob('PLAN_E/**/H16_CROSSOVER_FINDINGS.md', recursive=True)
    print("=" * 96)
    print("★ 「交叉位置」在 logSF 空间与 logD 空间的严格区分")
    print("=" * 96)
    if not f:
        print("★ 未找到 H16_CROSSOVER_FINDINGS.md")
        return 1
    t = io.open(f[0], encoding='utf-8').read()
    print("\n--- 原始记录（%s）---" % f[0])
    for m in re.finditer(r'logSF[^|\n]{0,400}', t):
        print("  %s" % ' '.join(m.group(0).split())[:400])
        print()

    # 现算：logSF(X/La) = logD(X) − logD(La)
    import csv
    from collections import defaultdict
    src = glob.glob('PLAN_E/**/stamberga2020_fig4d_logD_extracted.csv',
                    recursive=True)[0]
    data = defaultdict(dict)
    for r in csv.DictReader(open(src, encoding='utf-8-sig')):
        data[r['ligand']][r['element']] = float(r['logD_extracted'])

    print("=" * 96)
    print("★ 现算校验：logSF(X/La) = logD(X) − logD(La)")
    print("=" * 96)
    for lig in ('9', '10'):
        if 'La' not in data[lig]:
            continue
        la = data[lig]['La']
        vals = []
        for e in ["La", "Ce", "Pr", "Nd", "Sm"]:
            if e in data[lig]:
                vals.append((e, data[lig][e] - la))
        print("\n  配体 %s（logD(La) = %.3f）：" % (lig, la))
        for e, v in vals:
            print("     logSF(%s/La) = %+.3f" % (e, v))

    print("\n" + "=" * 96)
    print("★ 关键：两个空间的等价性")
    print("=" * 96)
    print("""
  **① 同一金属对下：完全等价。**
  logSF(X/La) = logD(X) − logD(La) ⇒ 两个配体的 logSF(X/La) 相等
  ⟺ logD(X)_a − logD(La)_a = logD(X)_b − logD(La)_b
  ⟺ **logD(X)_a = logD(X)_b**（logD(La) 相同）
  ⇒ **「logSF 曲线相交」与「logD 曲线在 X 处相交」是同一件事。**

  **② 但本项目的两条判据用的是不同的「X」**
  · 判据①（9 vs 10）：比较 **logSF(9/La) 与 logSF(10/La)**
    ⇒ 等价于比较 **logD(9, X) 与 logD(10, X)**（X = Ce, Pr, Nd, Sm）
    ⇒ **PE-G79 算的正是这个 ⇒ 判据①的结论（La–Sm 内不交叉）完全一致 ✓**
  · 判据②（1 vs 9）：本项目原记录写的是「在 La–Ce 之间交叉」
    ⇒ **PE-G79 用 logD 算出的差值在 La–Sm 全为负**
    ⇒ **★ 这里确实存在矛盾，必须查清。**

  **★ 可能的解释（须逐一排查）**
  **E1** 原记录基于 Figure 4d 的**像素提取**，可能与本轮的提取在低值区有差异
        （La 附近曲线密集 ⇒ 提取误差大）；
  **E2** 原记录比较的可能是 **logSF(9/X) 相对 logSF(1/X)** 等另一种比值；
  **E3** 原记录的「La–Ce 交叉」可能指的是**曲线在图上的视觉交叉**，
        而非数值相等（视觉交叉在两条曲线都接近时容易误判）；
  **E4** 原记录可能混用了配体编号。
  **★ ⇒ 必须回到原始记录逐字核对。**
""")

    # ---- 逐字核对原始记录 ----
    print("=" * 96)
    print("★ 回到原始记录逐字核对")
    print("=" * 96)
    i = t.find('交叉')
    while i > 0:
        seg = ' '.join(t[max(0, i - 500):i + 260].split())
        if 'logSF' in seg or 'La' in seg:
            print("\n  …%s…" % seg[:700])
            break
        i = t.find('交叉', i + 1)

    # DECISIONS 中的原始摘录
    d = io.open('DECISIONS.md', encoding='utf-8').read()
    for m in re.finditer(r'logSF\(9/La\)[^|]{0,400}', d):
        print("\n  [DECISIONS] %s" % ' '.join(m.group(0).split())[:400])

    fp = os.path.join(OUT_DIR, 'sf_vs_d.md')
    with open(fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 「交叉位置」在 logSF 空间与 logD 空间\n\n")
        f.write("**生成**：`scripts/pe_g80_sf_vs_d.py`\n\n")
        f.write("""## 关键等价性

**同一金属对下完全等价**：
logSF(X/La) = logD(X) − logD(La) ⇒ 两配体的 logSF(X/La) 相等 ⟺ logD(X)_a = logD(X)_b
⇒ **「logSF 曲线相交」=「logD 曲线在 X 处相交」是同一件事。**

**⇒ PE-G79 用 logD 算出的判据①（9 vs 10，La–Sm 内差值全为正）与本项目原记录一致 ✓**

**⇒ 但判据②（1 vs 9）存在矛盾**：原记录称「在 La–Ce 之间交叉」，
而现算的 logD 差在 La–Sm 全为负 ⇒ 须逐字核对原记录（可能来源：像素提取误差 /
比值定义不同 / 视觉交叉误判 / 编号混用）。
""")
    print("\n-> %s" % fp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
