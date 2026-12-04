#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g160_label_independent_check.py — 用原文效率顺序定标签，用 SF 做交叉验证（修正版）
=====================================================================================
CALIBER_CARD
  C  Context      : **我上一版脚本有一个根本逻辑错误，本版修正。**
                    **★ 错误**：我以为「用 Table 2 的 SF 可以定出稀释剂标签」。**这是错的** ——
                    **SF 只给出 `logD_Dy − logD_Nd` 的差值，它能确定「哪条 Nd 配哪条 Dy」，
                    但【不能】确定「哪条曲线是哪个稀释剂」。**
                    我上一版把 `DIL[i]` 绑定到 `Nd` 降序第 i 个，**这个绑定是任意的**，
                    于是得出的「0/5 列一致」是自己的假设错了，不是数据错。
                    **★★ 正确的信息分工**：
                    **· 原文 p7 直述的效率顺序 → 定【哪个 D 是哪个稀释剂】**
                      （「hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol」）；
                    **· Table 2 的 SF → 定【哪条 Nd 配哪条 Dy】**
                      （`logD_Dy − logD_Nd = logSF`）。
                    **⇒ 两者【互补】，交叉验证的意义是：
                    用效率顺序定的标签 + 用 SF 定的配对，能否【同时】解释全部数据？**
  A  Assumption   : ①效率顺序 = D_Nd 的降序（效率高 ⇒ D 大）；
                    ②SF 配对：对每个浓度列，穷举 Nd↔Dy 配对使 `Σ|ΔlogD − logSF|` 最小，
                      其中 logSF 按【效率顺序定的标签】取；
                    ③**判据**：若这个组合能给出低残差（SD < 0.3）⇒ 两来源自洽。
  L  Limitation   : ①效率顺序说的是「diluents 的效率」，可能指萃取率而非 D；
                    ②若两个稀释剂的 D 极接近，排序不可靠。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv + 原文 p7 直述
  B  Bounds       : 只读；输出
  E  Expectation  : 用效率顺序定标签后的 SF 残差 + 与上一版对比
  R  Reproduce    : python scripts/pe_g160_label_independent_check.py
"""
import csv
import itertools
import math
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs_auditor'
# ★ 原文 p7 直述（高 → 低）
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
    cols = defaultdict(lambda: defaultdict(list))
    for r in rows:
        c = float(r['ligand_M'])
        near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(c)))
        if abs(math.log10(near) - math.log10(c)) <= 0.12:
            cols[r['metal']][near].append(math.log10(float(r['D_value'])))

    print("=" * 100)
    print("★ 修正版：用【原文效率顺序】定标签，用【Table 2 的 SF】做交叉验证")
    print("=" * 100)
    print("""
  **★ 先纠正我上一版的错误**：
  我原以为「Table 2 的 SF 能定出稀释剂标签」—— **这是错的**。
  **SF 只给 `logD_Dy − logD_Nd` 的差值 ⇒ 它只能定「哪条 Nd 配哪条 Dy」，
  不能定「哪条曲线是哪个稀释剂」。** 上一版我把 `DIL[i]` 绑定到 Nd 降序第 i 个，
  **那是任意的假设**，所以「0/5 一致」是我自己的假设错，不是数据错。

  **★ 正确的信息分工**：
  · **原文 p7 直述的效率顺序 → 定标签**（hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol）
  · **Table 2 的 SF → 定配对**（Nd↔Dy）
  · **交叉验证 = 两者能否【同时】解释数据**
""")

    print("=" * 100)
    print("★ 用效率顺序定标签（Nd 的 D 降序 ⇒ EFF_ORDER）")
    print("=" * 100)
    assign = {}
    for c in CONC:
        ndv = sorted(cols['Nd'].get(c, []), reverse=True)
        dyv = sorted(cols['Dy'].get(c, []), reverse=True)
        if len(ndv) != 5 or len(dyv) != 5:
            print("\n  [TODGA]=%.2f M 点数不齐（Nd %d / Dy %d），跳过"
                  % (c, len(ndv), len(dyv)))
            continue
        print("\n  [TODGA]=%.2f M" % c)
        print("     %-15s %10s" % ("稀释剂(按效率顺序)", "logD_Nd"))
        for d, v in zip(EFF_ORDER, ndv):
            print("     %-15s %10.3f" % (d, v))
        # 现在用 SF 找 Nd↔Dy 配对
        tgt = {d: math.log10(SF[d][c]) for d in EFF_ORDER}
        best = None
        for perm in itertools.permutations(range(5)):
            cost = sum(abs((dyv[perm[i]] - ndv[i]) - tgt[EFF_ORDER[i]])
                       for i in range(5))
            if best is None or cost < best[0]:
                best = (cost, perm)
        cost, perm = best
        assign[c] = {EFF_ORDER[i]: (ndv[i], dyv[perm[i]],
                                    dyv[perm[i]] - ndv[i]) for i in range(5)}
        mad = sum(abs(assign[c][d][2] - tgt[d]) for d in EFF_ORDER) / 5
        print("     ⇒ SF 配对总代价 %.3f，平均|偏差| **%.3f log**" % (cost, mad))
        for d in EFF_ORDER:
            nd_, dy_, dd = assign[c][d]
            print("        %-15s logD_Dy=%+.3f Δ=%+.3f logSF=%+.3f 偏=%+.3f"
                  % (d, dy_, dd, tgt[d], dd - tgt[d]))

    # ---------- 一致性 ----------
    print("\n" + "=" * 100)
    print("★ 跨浓度一致性（效率顺序定标签后的 SF 偏差）")
    print("=" * 100)
    print("  %-15s %s   %s" % ("稀释剂", "逐浓度偏差", "SD"))
    sds = []
    for d in EFF_ORDER:
        devs = [assign[c][d][2] - math.log10(SF[d][c])
                for c in CONC if c in assign]
        if len(devs) < 3:
            print("  %-15s 数据不全" % d)
            continue
        m_ = sum(devs) / len(devs)
        sd = (sum((x - m_) ** 2 for x in devs) / len(devs)) ** 0.5
        sds.append(sd)
        print("  %-15s %s   **%.3f**"
              % (d, " ".join("%+.2f" % x for x in devs), sd))

    med = sorted(sds)[len(sds) // 2] if sds else None
    print("\n" + "=" * 100)
    print("★ 判决")
    print("=" * 100)
    if med is not None:
        print("""
  **偏差 SD 中位 = %.3f log**

  **★ 两种可能**：
  **① 若 SD < 0.3** ⇒ **效率顺序 + SF 两个独立来源自洽** ⇒ **标签可信度大幅提升**
     （因为它不再只依赖 SF 一个来源）。
  **② 若 SD > 0.3** ⇒ **两个来源冲突** ⇒ 至少一个有问题：
     · 可能「效率顺序」指的是萃取率而非 D；
     · 或 Table 2 的 SF 有系统误差；
     · 或某条曲线的识别错了。
""" % med)
        print("  ⇒ **本轮结果：%s**"
              % ("**① 自洽（SD < 0.3）** ⇒ 两来源独立确认" if med < 0.3 else
                 "**② 冲突（SD ≥ 0.3）** ⇒ 需进一步查"))

    # 输出
    fp = os.path.join(OUT, 'label_by_efficiency_order.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('c_TODGA_M,diluent,logD_Nd,logD_Dy,delta,logSF_table2,deviation\n')
        for c in CONC:
            if c not in assign:
                continue
            for d in EFF_ORDER:
                nd_, dy_, dd = assign[c][d]
                f.write('%.2f,%s,%.4f,%.4f,%.4f,%.4f,%.4f\n'
                        % (c, d, nd_, dy_, dd, math.log10(SF[d][c]),
                           dd - math.log10(SF[d][c])))
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())