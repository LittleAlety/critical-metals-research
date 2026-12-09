#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g163_u030_clean_test.py — 不用 SF 定标签：Nd/Dy 各自按效率顺序排序，SF 成为独立验证
=====================================================================================
CALIBER_CARD
  C  Context      : **前两轮我的方法有循环论证**（DEC-1217）：用 SF 定 Dy 标签，再用 SF 验证。
                    **★ 正确的、无循环的方法**：
                    **原文的效率顺序说的是「diluents 的效率」⇒ 它对 Nd 和 Dy 【都适用】。**
                    **⇒ 对每个浓度列：Nd 降序贴 EFF_ORDER、Dy 降序贴 EFF_ORDER，配对就是 i↔i。**
                    **⇒ 这样【完全不用 SF 做分配】⇒ SF 变成【真正独立的第三方验证】。**
                    **★ 判据**：若该分配正确，则 `logD_Dy − logD_Nd` 应等于 Table 2 的 `logSF`。
                    **若吻合 ⇒ 三方（效率顺序 × Nd 排序 × Dy 排序）自洽 ⇒ 强证据。**
                    **若不吻合 ⇒ 说明「效率顺序对 Dy 不适用」或「曲线分离有错」。**
  A  Assumption   : ①效率顺序对三种金属都适用（原文未限定金属）；
                    ②**配对规则**：Nd 与 Dy 各自按 logD 降序、依同一顺序贴标签 ⇒ i↔i；
                    ③SF 只用于【验证】，不参与分配。
  L  Limitation   : ①若 Dy 在 0.20/0.40 M 处接近平台（logD≈3.0），排序区分度低；
                    ②原文的「效率」可能指萃取率。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv（73 点）
  B  Bounds       : 只读；输出
  E  Expectation  : 无循环分配 + SF 独立验证的残差
  R  Reproduce    : python scripts/pe_g163_u030_clean_test.py
"""
import csv
import math
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs_auditor'
EFF_ORDER = ['Hexane', 'Cyclohexanone', 'Solvent 70', 'Toluene', '1-Octanol']
SF = {
    'Solvent 70': {0.01: 39.0, 0.05: 6.2, 0.10: 4.8, 0.20: 4.4, 0.40: 2.5},
    'Hexane': {0.01: 30.8, 0.05: 9.2, 0.10: 3.6, 0.20: 1.4, 0.40: 1.5},
    'Cyclohexanone': {0.01: 14.4, 0.05: 11.8, 0.10: 12.1, 0.20: 3.8, 0.40: 1.8},
    '1-Octanol': {0.01: 30.0, 0.05: 11.7, 0.10: 4.2, 0.20: 2.5, 0.40: 2.5},
    'Toluene': {0.01: 14.0, 0.05: 18.4, 0.10: 14.2, 0.20: 7.4, 0.40: 2.2},
}
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    idx = defaultdict(lambda: defaultdict(list))
    for r in rows:
        c = float(r['ligand_M'])
        near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(c)))
        if abs(math.log10(near) - math.log10(c)) <= 0.12:
            idx[r['metal']][near].append(math.log10(float(r['D_value'])))

    print("=" * 100)
    print("★ 无循环分配：Nd/Dy 各自按效率顺序排序 ⇒ 配对 i↔i ⇒ SF 变成独立验证")
    print("=" * 100)
    print("""
  **★ 为什么这样没有循环**：
  · 分配只用【效率顺序】这一个来源；
  · **SF 完全不参与分配**，只在事后比较；
  · **若 SF 与分配吻合 ⇒ 两个独立来源（原文顺序 / Table 2 的 SF）互相印证。**
""")

    print("=" * 100)
    print("★ 逐浓度计算")
    print("=" * 100)
    devs_all = []
    rowsout = []
    for c in CONC:
        nd = sorted(idx['Nd'].get(c, []), reverse=True)
        dy = sorted(idx['Dy'].get(c, []), reverse=True)
        if len(nd) != 5 or len(dy) != 5:
            print("\n  [TODGA]=%.2f M：Nd %d / Dy %d，跳过" % (c, len(nd), len(dy)))
            continue
        print("\n  [TODGA] = %.2f M" % c)
        print("     %-15s %9s %9s %9s %10s %9s"
              % ("稀释剂", "logD_Nd", "logD_Dy", "Δ实测", "logSF(Table2)", "偏差"))
        for i, d in enumerate(EFF_ORDER):
            delta = dy[i] - nd[i]
            tgt = math.log10(SF[d][c])
            dev = delta - tgt
            devs_all.append(dev)
            rowsout.append((c, d, nd[i], dy[i], delta, tgt, dev))
            print("     %-15s %9.3f %9.3f %9.3f %10.3f %+9.3f"
                  % (d, nd[i], dy[i], delta, tgt, dev))
        mad = sum(abs(dy[i] - nd[i] - math.log10(SF[EFF_ORDER[i]][c]))
                  for i in range(5)) / 5
        print("     ⇒ 平均|偏差| = **%.3f log**" % mad)

    # ---------- 判决 ----------
    print("\n" + "=" * 100)
    print("★ 判决")
    print("=" * 100)
    if devs_all:
        mean = sum(devs_all) / len(devs_all)
        sd = (sum((x - mean) ** 2 for x in devs_all) / len(devs_all)) ** 0.5
        di = [x for x in devs_all if abs(x - mean) <= 2 * sd]
        print("""
  **全部 %d 个点的偏差（实测Δ − logSF）：**
  **均值 %+.3f ；标准差 %.3f ；|偏差| 中位 %.3f**
  **最大正偏差 %+.3f ；最大负偏差 %+.3f**
""" % (len(devs_all), mean, sd,
       sorted(abs(x) for x in devs_all)[len(devs_all) // 2],
       max(devs_all), min(devs_all)))

        if abs(mean) < 0.2 and sd < 0.3:
            print("""  **★★ ⇒ 无循环分配与 Table 2 的 SF 自洽**（均值接近 0、SD < 0.3）
  ⇒ **两个独立来源互相印证 ⇒ 标签可信。**
""")
        else:
            print("""  **★★ ⇒ 无循环分配与 SF 【不自洽】**（均值 %+.3f、SD %.3f）
  ⇒ **效率顺序与 Table 2 的 SF 至少有一个不适用。**
  **★ 最可能的原因**：**原文的「效率」指的是【萃取率】而非【D】** ——
  在高萃取率区两者单调，但在**低萃取率/高负载区不等价**，
  且**不同金属的萃取率排序可能不同**。
""" % (mean, sd))

    # 输出
    fp = os.path.join(OUT, 'u030_clean_assignment.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('c_TODGA_M,diluent,logD_Nd,logD_Dy,delta_measured,'
                'logSF_table2,deviation\n')
        for r in rowsout:
            f.write('%.2f,%s,%.4f,%.4f,%.4f,%.4f,%.4f\n' % r)
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'U030_CLEAN_ASSIGNMENT.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# U030 无循环的标签分配（Nd/Dy 各按效率顺序，SF 仅作验证）\n\n")
        f.write("**生成**：`scripts/pe_g163_u030_clean_test.py`\n\n")
        f.write("## 方法\n\n")
        f.write("**分配**：对每个浓度列，Nd 与 Dy 各自按 logD 降序贴同一效率顺序"
                "（hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol）⇒ 配对 i↔i。\n\n")
        f.write("**⇒ 完全不使用 SF 做分配 ⇒ SF 成为独立第三方验证。**\n\n")
        f.write("## 验证结果\n\n")
        if devs_all:
            mean = sum(devs_all) / len(devs_all)
            sd = (sum((x - mean) ** 2 for x in devs_all) / len(devs_all)) ** 0.5
            f.write("| 统计量 | 值 |\n|---|---|\n")
            f.write("| 偏差均值 | %+.3f |\n" % mean)
            f.write("| 偏差 SD | %.3f |\n" % sd)
            f.write("| \\|偏差\\| 中位 | %.3f |\n"
                    % sorted(abs(x) for x in devs_all)[len(devs_all) // 2])
        f.write("\n## 结论\n\n")
        if devs_all and abs(mean) < 0.2 and sd < 0.3:
            f.write("**自洽 ⇒ 标签可信。**\n")
        else:
            f.write("**不自洽 ⇒ 效率顺序与 SF 至少一个不适用；"
                    "最可能是「效率」指萃取率而非 D。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())