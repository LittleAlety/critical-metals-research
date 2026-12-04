#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g155_diluent_assignment.py — 用 Table 2 独立 SF 做稀释剂分配（合并近邻列版）
=====================================================================================
CALIBER_CARD
  C  Context      : U030 的两条路径都卡在「稀释剂标签分配」。本脚本从零做分配，
                    并用一个强约束检验：**同一稀释剂的偏差必须在 5 个浓度上稳定**。
                    **★ 关键发现（本轮新）**：B 版的 Nd 与 Dy 各有 **6 列**（合并近邻后），
                    而名义浓度只有 **5 个** ⇒ **两个 panel 的 x 轴标定不一致**：
                    Nd 的 6 列反解出 log[TODGA] = −1.96/−1.27/−0.97/−0.67/−0.38/**+0.06**；
                    Dy 的 6 列 = −1.97/−1.31/−1.02/−0.74/−0.45/**−0.15**。
                    **⇒ 第 6 列在 Nd 里超出标定上界（+0.06 > 0），在 Dy 里是 −0.15
                    ⇒ 【两个 panel 的第 6 列不是同一个浓度】**
                    ⇒ **跨 panel 的 Nd↔Dy 配对在 6 列结构下【无法做】。**
  A  Assumption   : ①**只用前 5 列**（对应 0.01–0.40 M，两者标定一致）；
                    ②SF 来自原文 Table 2（独立印刷值）⇒ 不循环；
                    ③**分配判据**：穷举 5! 配对，最小化 |ΔlogD − logSF| 之和；
                    ④**一致性判据**：同一稀释剂在 5 个浓度上的偏差 SD < 0.3 ⇒ 可信。
  L  Limitation   : ①第 6 列被丢弃（它到底是什么，需原图核实）；
                    ②贪心/穷举都可能受数据误差影响。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 5 列配对 + 跨浓度一致性 + 判决
  R  Reproduce    : python scripts/pe_g155_diluent_assignment.py
"""
import csv
import itertools
import math
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs_auditor'
SF_DY_ND = {
    'Solvent 70': {0.01: 39.0, 0.05: 6.2, 0.10: 4.8, 0.20: 4.4, 0.40: 2.5},
    'Hexane': {0.01: 30.8, 0.05: 9.2, 0.10: 3.6, 0.20: 1.4, 0.40: 1.5},
    'Cyclohexanone': {0.01: 14.4, 0.05: 11.8, 0.10: 12.1, 0.20: 3.8, 0.40: 1.8},
    '1-Octanol': {0.01: 30.0, 0.05: 11.7, 0.10: 4.2, 0.20: 2.5, 0.40: 2.5},
    'Toluene': {0.01: 14.0, 0.05: 18.4, 0.10: 14.2, 0.20: 7.4, 0.40: 2.2},
}
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]
DIL = list(SF_DY_ND)


def merge(xs, tol=2.0):
    xs = sorted(xs)
    out = []
    for x in xs:
        if out and x - out[-1][-1] <= tol:
            out[-1].append(x)
        else:
            out.append([x])
    return [sum(g) / len(g) for g in out]


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    cols = {}
    for m in ('Nd', 'Dy'):
        byx = defaultdict(list)
        for r in rows:
            if r['metal'] != m:
                continue
            x = float(r['x_px'])
            hit = None
            for c in merge([float(q['x_px']) for q in rows if q['metal'] == m]):
                if abs(x - c) <= 2.0:
                    hit = c
                    break
            byx[hit].append(float(r['logD_measured']))
        cols[m] = byx

    print("=" * 100)
    print("★ 用 Table 2 独立 SF 做稀释剂分配（只用前 5 列）")
    print("=" * 100)
    ndx = sorted(cols['Nd'])[:5]
    dyx = sorted(cols['Dy'])[:5]
    print("\n  使用列：Nd %s ；Dy %s" % (["%.1f" % x for x in ndx],
                                        ["%.1f" % x for x in dyx]))
    print("  **丢弃第 6 列**（Nd %.1f / Dy %.1f）—— 两者反解浓度不一致，需原图核实"
          % (sorted(cols['Nd'])[-1], sorted(cols['Dy'])[-1]))

    assign = {}
    print("\n" + "=" * 100)
    print("★ 逐浓度最优配对（穷举 120 种）")
    print("=" * 100)
    for ci, c in enumerate(CONC):
        ndv = sorted(cols['Nd'][ndx[ci]], reverse=True)
        dyv = sorted(cols['Dy'][dyx[ci]], reverse=True)
        tgt = {d: math.log10(SF_DY_ND[d][c]) for d in DIL}
        best = None
        for perm in itertools.permutations(range(5)):
            cost = sum(abs((dyv[j] - ndv[i]) - tgt[DIL[i]])
                       for i, j in enumerate(perm))
            if best is None or cost < best[0]:
                best = (cost, perm)
        cost, perm = best
        assign[c] = {DIL[i]: dyv[perm[i]] - ndv[i] for i in range(5)}
        mad = sum(abs(assign[c][d] - tgt[d]) for d in DIL) / 5
        print("\n  [TODGA]=%.2f M  总代价 %.3f  平均|偏差| **%.3f log**"
              % (c, cost, mad))
        for d in DIL:
            print("     %-15s 实测Δ=%+.3f  Table2 logSF=%+.3f  偏差=%+.3f"
                  % (d, assign[c][d], tgt[d], assign[c][d] - tgt[d]))

    print("\n" + "=" * 100)
    print("★ 跨浓度一致性（这才是真检验）")
    print("=" * 100)
    print("\n  %-15s %s   %s" % ("稀释剂", "逐浓度偏差", "SD"))
    print("  " + "-" * 80)
    sds = []
    for d in DIL:
        devs = [assign[c][d] - math.log10(SF_DY_ND[d][c]) for c in CONC]
        m = sum(devs) / 5
        sd = (sum((x - m) ** 2 for x in devs) / 5) ** 0.5
        sds.append(sd)
        print("  %-15s %s   **%.3f**"
              % (d, " ".join("%+.2f" % x for x in devs), sd))

    med = sorted(sds)[2]
    print("\n  ⇒ 偏差 SD 中位数 = **%.3f log**" % med)
    print("""
  **★ 判据**：SD < 0.3 ⇒ 偏差是系统性标定误差 ⇒ 分配可信；
             SD > 0.5 ⇒ 偏差随机跳变 ⇒ 分配是凑出来的。

  **⇒ 判决：%s**
""" % ("**分配可信** —— 存在系统性偏差但不影响标签" if med < 0.3 else
       "**分配不可信** —— 单一浓度的最优配对不能跨浓度复现"))

    # 输出
    with open(os.path.join(OUT, 'diluent_assignment_lead.csv'), 'w',
              encoding='utf-8-sig', newline='') as f:
        f.write('c_TODGA_M,diluent,logSF_table2,delta_measured,deviation\n')
        for c in CONC:
            for d in DIL:
                dv = assign[c][d] - math.log10(SF_DY_ND[d][c])
                f.write('%.2f,%s,%.4f,%.4f,%.4f\n'
                        % (c, d, math.log10(SF_DY_ND[d][c]), assign[c][d], dv))
    print("-> %s/diluent_assignment_lead.csv" % OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())