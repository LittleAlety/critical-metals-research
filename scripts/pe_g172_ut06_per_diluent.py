#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g172_ut06_per_diluent.py — UT06 逐稀释剂下界检验（5 个稀释剂全部）
=====================================================================================
CALIBER_CARD
  C  Context      : **UT06 此前只有甲苯一个稀释剂**（因为 U030 之前只有甲苯的绝对 D 被图读过）。
                    **★ 现在 U030 给出 5 个稀释剂在 0.05–0.40 M 的绝对 logD（DEC-1226），
                    因此可以做【逐稀释剂】的下界检验。**
                    **★ 下界公式**（PLAN U 的 UT06，DEC-1197/1198 已澄清）：
                    `Δlog10 D ≥ n_min · log10[(L2 − n_max·M_sum/θ) / (L1 − n_min·M_sum/θ)]`
                    **其中 M_sum = 进料总金属浓度（mol/L），L1/L2 = 两个配体浓度。**
                    **★★ 但 DEC-1198 已证明一个重要事实**：
                    **当 `L2/L1 = n_max/n_min`（本例 0.4/0.2 = 2 且 4/2 = 2）时，下界退化为
                    `n_min·log10(L2/L1)`，【与 M 和稀释剂完全无关】** ⇒
                    **逐稀释剂检验在这个参数组合下【没有意义】**（所有稀释剂得到同一个下界）。
                    **⇒ 因此必须用【非退化】组合，如 (n_min,n_max) = (2,3) 或 (3,4)。**
  A  Assumption   : ①**数据**：U030 的 5 稀释剂 × 3 金属在 0.20 与 0.40 M 的绝对 logD；
                    ②**检验量**：`ΔlogD = logD(0.40) − logD(0.20)`（逐稀释剂逐金属）；
                    ③**下界**：用 (2,3) 与 (3,4) 两个【非退化】组合（退化组合仍列出以作对照）；
                    ④**判据**：`实测 ΔlogD < 下界` ⇒ 违反。
  L  Limitation   : ①0.20 与 0.40 M 处 Dy 已接近平台（logD≈3.0），Δ 很小；
                    ②Dy 有 +0.15 常数偏置，但常数偏置在【差值】中抵消 ⇒ 不影响 ΔlogD；
                    ③M_sum 用 Table 1 的进料（Nd+Pr+Dy 总量）。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv + Table 1 进料
  B  Bounds       : 只读；输出
  E  Expectation  : 逐稀释剂逐金属的 ΔlogD vs 三种参数组合的下界
  R  Reproduce    : python scripts/pe_g172_ut06_per_diluent.py
"""
import csv
import math
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs_auditor'
EFF = ['Hexane', 'Cyclohexanone', 'Solvent 70', 'Toluene', '1-Octanol']
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]
# Table 1 进料（4000 mg/L 粉末 × 质量分数 / 原子量）
AW = {'Nd': 144.242, 'Pr': 140.90766, 'Dy': 162.5}
MPCT = {'Nd': 25.38, 'Pr': 2.62, 'Dy': 1.08}
M_SUM = sum(4000 * MPCT[e] / 100.0 / AW[e] / 1000.0 for e in AW)


def bound(nmin, nmax, L1, L2, theta=1.0, msum=None):
    msum = M_SUM if msum is None else msum
    num = L2 - nmax * msum / theta
    den = L1 - nmin * msum / theta
    if num <= 0 or den <= 0:
        return float('nan')
    return nmin * math.log10(num / den)


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    idx = defaultdict(lambda: defaultdict(list))
    for r in rows:
        c = float(r['ligand_M'])
        near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(c)))
        if abs(math.log10(near) - math.log10(c)) <= 0.12:
            idx[r['metal']][near].append(math.log10(float(r['D_value'])))

    # 无循环分配：按 logD 降序贴 EFF（DEC-1218）
    lab = defaultdict(dict)
    for c in CONC:
        for m in ('Nd', 'Pr', 'Dy'):
            v = sorted(idx[m].get(c, []), reverse=True)
            if len(v) == 5:
                for i, d in enumerate(EFF):
                    lab[(c, m)][d] = v[i]

    print("=" * 100)
    print("★ UT06 逐稀释剂下界检验（5 个稀释剂，用非退化参数组合）")
    print("=" * 100)
    print("\n  进料 M_sum = %.6f mM" % (M_SUM * 1000))
    print("  L1 = 0.20 M，L2 = 0.40 M")

    # ---------- 三种参数组合的下界 ----------
    print("\n" + "=" * 100)
    print("★ 三种参数组合的下界")
    print("=" * 100)
    combos = [(2, 4), (2, 3), (3, 4)]
    print("\n  %-14s %14s %s" % ("组合", "下界(log)", "是否退化"))
    bs = {}
    for (a, b) in combos:
        v = bound(a, b, 0.20, 0.40)
        bs[(a, b)] = v
        degen = (a, b) == (2, 4)
        print("  (%d,%d)          %14.4f %s"
              % (a, b, v, "**退化（与 M/稀释剂无关）**" if degen else "非退化"))
    # 验证退化
    for (a, b) in combos:
        v1 = bound(a, b, 0.20, 0.40, msum=M_SUM)
        v2 = bound(a, b, 0.20, 0.40, msum=M_SUM * 3)
        if abs(v1 - v2) < 1e-9:
            print("\n  ★ 组合 (%d,%d)：M 变成 3 倍后下界【不变】（%.6f → %.6f）⇒ 确认退化"
                  % (a, b, v1, v2))
        else:
            print("\n  ★ 组合 (%d,%d)：M 变成 3 倍后下界变化（%.6f → %.6f）⇒ 非退化"
                  % (a, b, v1, v2))

    # ---------- 逐稀释剂检验 ----------
    print("\n" + "=" * 100)
    print("★ 逐稀释剂逐金属：实测 ΔlogD(0.20→0.40) vs 下界")
    print("=" * 100)
    print("\n  %-15s %-5s %10s %10s %12s %s"
          % ("稀释剂", "金属", "logD@0.20", "logD@0.40", "ΔlogD", "违反(2,4)/(2,3)/(3,4)"))
    viol = defaultdict(int)
    tot = 0
    rec = []
    for d in EFF:
        for m in ('Nd', 'Pr', 'Dy'):
            v20 = lab.get((0.20, m), {}).get(d)
            v40 = lab.get((0.40, m), {}).get(d)
            if v20 is None or v40 is None:
                continue
            delta = v40 - v20
            flags = []
            for (a, b) in combos:
                v = bs[(a, b)]
                bad = delta < v
                if bad:
                    viol[(a, b)] += 1
                flags.append("**违反**" if bad else "满足")
            tot += 1
            print("  %-15s %-5s %10.3f %10.3f %12.3f %s"
                  % (d, m, v20, v40, delta, " / ".join(flags)))
            rec.append((d, m, v20, v40, delta))

    print("\n" + "=" * 100)
    print("★ 汇总")
    print("=" * 100)
    print("\n  检验点数：%d" % tot)
    for (a, b) in combos:
        print("  组合 (%d,%d)：下界 %.4f ⇒ **违反 %d / %d**%s"
              % (a, b, bs[(a, b)], viol[(a, b)], tot,
                 "（退化，无区分力）" if (a, b) == (2, 4) else ""))

    # 按金属看
    print("\n  按金属（组合 (2,3)）：")
    for m in ('Nd', 'Pr', 'Dy'):
        sub = [r for r in rec if r[1] == m]
        if not sub:
            continue
        deltas = [r[4] for r in sub]
        nv = sum(1 for x in deltas if x < bs[(2, 3)])
        print("     %-3s：ΔlogD = %s ⇒ 违反 %d/%d"
              % (m, " ".join("%.2f" % x for x in deltas), nv, len(deltas)))

    print("""
  **★★★ 关键判读**

  **① 组合 (2,4) 是【退化】的**：下界 %.4f 与 M 和稀释剂都无关（DEC-1198），
     所以「逐稀释剂违反」在这个组合下【没有任何区分能力】—— 所有稀释剂得到同一个下界。
     **⇒ 之前报告的「Dy 违反下界 0.6015」只依赖「L 翻倍」这个实验设计，不依赖任何数据。**

  **② 组合 (2,3) 与 (3,4) 是【非退化】的**，它们才真正使用了金属负载信息。
     **⇒ 本轮结果：**
     · **(2,3) 下界 %.4f ⇒ 违反 %d/%d**
     · **(3,4) 下界 %.4f ⇒ 违反 %d/%d**

  **③ ★ 但必须注意一个方法学问题**：
     **下界公式的推导假设「D 随 L 单调增长」，而 L2/L1 = 2 只给 1 个 decade 的跨度。**
     **在本数据里，0.20 → 0.40 M 的 ΔlogD 在 0.2–0.8 之间，而 (2,3) 的下界是 %.3f。**
     **⇒ 若多数点【满足】下界，说明在中高浓度段 D 确实还在增长；
     若多数【违反】，则该段已进入饱和/平台，不能用「固定正状态」模型描述。**
""" % (bs[(2, 4)], bs[(2, 3)], viol[(2, 3)], tot,
       bs[(3, 4)], viol[(3, 4)], tot, bs[(2, 3)]))

    # ---------- 输出 ----------
    fp = os.path.join(OUT, 'ut06_per_diluent.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('diluent,metal,logD_020,logD_040,delta_logD,'
                'bound_24,bound_23,bound_34,violate_24,violate_23,violate_34\n')
        for (d, m, v20, v40, delta) in rec:
            f.write('%s,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%s,%s,%s\n'
                    % (d, m, v20, v40, delta, bs[(2, 4)], bs[(2, 3)], bs[(3, 4)],
                       'yes' if delta < bs[(2, 4)] else 'no',
                       'yes' if delta < bs[(2, 3)] else 'no',
                       'yes' if delta < bs[(3, 4)] else 'no'))
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'UT06_PER_DILUENT.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# UT06 逐稀释剂下界检验\n\n")
        f.write("**生成**：`scripts/pe_g172_ut06_per_diluent.py`\n\n")
        f.write("**进料** M_sum = %.6f mM；L1 = 0.20，L2 = 0.40 M\n\n" % (M_SUM * 1000))
        f.write("## 三种参数组合\n\n")
        f.write("| 组合 | 下界(log) | 退化？ |\n|---|---|---|\n")
        for (a, b) in combos:
            f.write("| (%d,%d) | %.4f | %s |\n"
                    % (a, b, bs[(a, b)], "**是（与 M/稀释剂无关）**"
                       if (a, b) == (2, 4) else "否"))
        f.write("\n## 逐稀释剂结果\n\n")
        f.write("| 稀释剂 | 金属 | logD@0.20 | logD@0.40 | ΔlogD |\n|---|---|---|---|---|\n")
        for (d, m, v20, v40, delta) in rec:
            f.write("| %s | %s | %.3f | %.3f | %.3f |\n" % (d, m, v20, v40, delta))
        f.write("\n## 违反统计\n\n")
        for (a, b) in combos:
            f.write("- (%d,%d) 下界 %.4f ⇒ **违反 %d/%d**%s\n"
                    % (a, b, bs[(a, b)], viol[(a, b)], tot,
                       "（退化，无区分力）" if (a, b) == (2, 4) else ""))
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())