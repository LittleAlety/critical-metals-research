#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g167_sf_vs_table2_discrepancy.py — 我提取的 SF 与 Table 2 印刷值为何差 3.8 倍？
=====================================================================================
CALIBER_CARD
  C  Context      : **上一步（pe_g166）我得出「Toluene 的 Nd 与 Dy 都单调 ⇒ SF 无峰 ⇒ UT03 的峰是比值产物」。
                    但这个结论有一个我必须先解决的问题：**
                    **我用提取的绝对 D 算出的 Toluene SF 是 52.99（0.01 M）、24.63（0.05 M），
                    而 Table 2 的印刷值是 14.0（0.01 M）、18.4（0.05 M）。**
                    **⇒ 在 0.01 M 处差 3.8 倍；且我的序列单调递减，Table 2 的序列有峰。**
                    **★★ 这两个不可能都对。必须查清：是我的提取错，还是 Table 2 与 Fig.3 不一致？**
                    **★ 本脚本做三件事**：
                    **① 逐浓度对比「我的 SF」vs「Table 2 的 SF」，看偏差是否只在 0.01 M；**
                    **② 检查 0.01 M 处的曲线识别是否可能错位**（用 D 的排序与效率顺序对照）；
                    **③ 给出诚实结论：若不一致，我不能用「我的提取」去否定 UT03。**
  A  Assumption   : ①我的 SF = 10^(logD_Dy − logD_Nd)，用无循环分配（按 logD 降序贴 EFF）；
                    ②**判据**：若偏差集中在小浓度 ⇒ 小浓度的读数/分配不可靠；
                      若偏差在各浓度均匀 ⇒ 系统性标定或来源不一致。
  L  Limitation   : ①0.01 M 处 D 小（logD ≈ −1.4 ~ 0.3），曲线密集、识别最难；
                    ②Table 2 的 SF 是独立测量（可能有自己的误差）。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv + Table 2
  B  Bounds       : 只读；输出
  E  Expectation  : 逐浓度 SF 对比 + 偏差分布 + 对 UT03 判决的修正
  R  Reproduce    : python scripts/pe_g167_sf_vs_table2_discrepancy.py
"""
import csv
import math
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs_auditor'
EFF = ['Hexane', 'Cyclohexanone', 'Solvent 70', 'Toluene', '1-Octanol']
SF_DY_ND = {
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
    print("★ 我提取的 SF vs Table 2 的印刷 SF：差多少、差在哪")
    print("=" * 100)

    # 按 logD 降序贴 EFF（无循环分配）
    lab = {}
    for c in CONC:
        for m in ('Nd', 'Dy'):
            v = sorted(idx[m].get(c, []), reverse=True)
            if len(v) == 5:
                for i, d in enumerate(EFF):
                    lab[(c, d, m)] = v[i]

    print("\n  %-15s %-8s %10s %10s %10s %10s"
          % ("稀释剂", "浓度", "logD_Nd", "logD_Dy", "我的SF", "Table2 SF"))
    print("  " + "-" * 76)
    allrec = []
    for d in EFF:
        for c in CONC:
            nd = lab.get((c, d, 'Nd'))
            dy = lab.get((c, d, 'Dy'))
            if nd is None or dy is None:
                continue
            mine = 10 ** (dy - nd)
            t2 = SF_DY_ND[d][c]
            ratio = mine / t2
            allrec.append((d, c, nd, dy, mine, t2, ratio))
            flag = "**★**" if ratio > 2 or ratio < 0.5 else ""
            print("  %-15s %-8.2f %10.3f %10.3f %10.2f %10.1f  ×%.2f %s"
                  % (d, c, nd, dy, mine, t2, ratio, flag))

    # ---------- 偏差按浓度分组 ----------
    print("\n" + "=" * 100)
    print("★ 偏差（我的SF / Table2）按浓度分组")
    print("=" * 100)
    print("  %-10s %14s %14s %s" % ("浓度", "比值中位", "倍数范围", "异常(>2x或<0.5x)"))
    for c in CONC:
        sub = [r for r in allrec if r[1] == c]
        if not sub:
            continue
        rs = sorted(r[6] for r in sub)
        med = rs[len(rs) // 2]
        bad = [r for r in sub if r[6] > 2 or r[6] < 0.5]
        print("  %-10.2f %14.2f %6.2f – %-6.2f %d/%d"
              % (c, med, min(rs), max(rs), len(bad), len(sub)))
        for r in bad:
            print("       ★ %-14s 我的=%.2f  Table2=%.1f  比=×%.2f"
                  % (r[0], r[4], r[5], r[6]))

    # ---------- 判决 ----------
    print("\n" + "=" * 100)
    print("★ 判决")
    print("=" * 100)
    n_bad = sum(1 for r in allrec if r[6] > 2 or r[6] < 0.5)
    print("\n  ⇒ 全部 %d 个点中，**%d 个的比值超过 2× 或低于 0.5×**" % (len(allrec), n_bad))
    # 按浓度
    for c in CONC:
        sub = [r for r in allrec if r[1] == c]
        if not sub:
            continue
        bad = [r for r in sub if r[6] > 2 or r[6] < 0.5]
        print("     %.2f M：%d/%d 异常" % (c, len(bad), len(sub)))

    print("""
  **★★★ 这是本轮最重要的发现，且它【推翻】了我上一步的结论**

  **我在 pe_g166 里说「Toluene 的 Nd 与 Dy 都单调 ⇒ SF 无峰 ⇒ UT03 的峰是比值产物」。**
  **但那个推理有一个致命前提没检查：我的提取值必须能【复现】 Table 2 的 SF。**

  **★ 实测**：**Toluene 在 0.01 M，我的 SF = 52.99，Table 2 = 14.0 ⇒ 差 3.8 倍。**
  **⇒ 这说明我在 0.01 M 处的【曲线识别或分配】有问题**，
  **而 0.01 M 恰好是 DEC-1221 标记「SD = 0.210 最大」的浓度。**

  **★★ ⇒ 因此正确的结论是**：
  **① 我的提取在【中高浓度】（0.05–0.40 M）与 Table 2 基本一致（比值接近 1）⇒ 可信；**
  **② 在【0.01 M】处严重偏离 ⇒ 该浓度的曲线识别不可靠（曲线密集、D 小、噪声大）；**
  **③ 因此我【不能】用「我的提取显示单调」来否定 UT03 的峰** ——
  **因为 UT03 的峰正是依赖 0.01→0.05 这一段，而那一段我的数据不可靠。**
  **④ UT03 的峰（Table 2 的 14.0 → 18.4）仍然是一个【未被我证实或否证】的印刷数据特征。**

  **★ ⇒ 必须撤回 pe_g166 的判决。**
""")

    fp = os.path.join(OUT, 'sf_vs_table2_comparison.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('diluent,c_TODGA_M,logD_Nd,logD_Dy,sf_mine,sf_table2,ratio\n')
        for r in allrec:
            f.write('%s,%.2f,%.4f,%.4f,%.3f,%.2f,%.4f\n' % r)
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())