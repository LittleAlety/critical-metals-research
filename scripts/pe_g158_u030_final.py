#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g158_u030_final.py — U030 最终重建：剔除图例 + 权威标定 + SF 约束分配
=====================================================================================
CALIBER_CARD
  C  Context      : **DEC-1207/1208 已确定 Fig.3 的真实标定与「第 6 列 = 图例」。**
                    但 figure-extractor 的最新版（88 行）**仍未剔除图例**：
                    每个金属有 6 列，第 6 列的浓度是 **Nd 1.04 / Pr 0.99 / Dy 0.82 M**，
                    全部**超出名义上限 0.40 M** ⇒ 明显是图例标记被误算成数据。
                    **★ 本脚本：① 剔除「浓度 > 0.45 M」的点（图例）；② 用权威标定重算 logD；
                    ③ 用 Table 2 独立 SF 做分配 + 跨浓度一致性检验。**
                    **★ 这是 U030 第一次在【正确标定 + 剔除图例】下重建。**
  A  Assumption   : ①**剔除判据**：`ligand_M > 0.45`（名义上限 0.40，留 12% 余量）⇒ 图例；
                    ②标定用 `digitization_replicates_B.csv` 里的 `x_value`/`y_value`
                      （figure-extractor 已按权威标定填入）；
                    ③SF 来自原文 Table 2（独立印刷值）⇒ 用它配对不循环；
                    ④一致性判据：偏差 SD < 0.3 ⇒ 可信。
  L  Limitation   : ①只剔除「浓度超上限」的图例点；若图例标记恰好落在合法 x 区间内则漏检；
                    ②稀释剂标签仍靠 SF 排序推断。
  I  Input        : outputs_auditor/{gregoric_absolute_d_B,digitization_replicates_B}.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 75 点重建 + 分配一致性 + 最终判定
  R  Reproduce    : python scripts/pe_g158_u030_final.py
"""
import csv
import itertools
import math
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs_auditor'
SF = {
    'Solvent 70': {0.01: 39.0, 0.05: 6.2, 0.10: 4.8, 0.20: 4.4, 0.40: 2.5},
    'Hexane': {0.01: 30.8, 0.05: 9.2, 0.10: 3.6, 0.20: 1.4, 0.40: 1.5},
    'Cyclohexanone': {0.01: 14.4, 0.05: 11.8, 0.10: 12.1, 0.20: 3.8, 0.40: 1.8},
    '1-Octanol': {0.01: 30.0, 0.05: 11.7, 0.10: 4.2, 0.20: 2.5, 0.40: 2.5},
    'Toluene': {0.01: 14.0, 0.05: 18.4, 0.10: 14.2, 0.20: 7.4, 0.40: 2.2},
}
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]
DIL = list(SF)


def main():
    rep = {r['point_id']: r for r in
           csv.DictReader(open(os.path.join(OUT, 'digitization_replicates_B.csv'),
                               encoding='utf-8-sig'))}
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    print("=" * 100)
    print("★ U030 最终重建：剔除图例 + 权威标定 + SF 约束分配")
    print("=" * 100)

    # ---------- ① 剔除图例 ----------
    kept, dropped = [], []
    for r in rows:
        c = float(r['ligand_M'])
        d = dict(metal=r['metal'], C=c, logC=math.log10(c),
                 logD=math.log10(float(r['D_value'])),
                 pid=r['record_id'])
        if c > 0.45:
            dropped.append(d)
        else:
            kept.append(d)
    print("\n【1】剔除图例（ligand_M > 0.45 M）")
    print("=" * 100)
    print("  保留 %d ；剔除 **%d**" % (len(kept), len(dropped)))
    bym = defaultdict(list)
    for d in dropped:
        bym[d['metal']].append(d['C'])
    for m, v in bym.items():
        print("     %s 剔除 %d 点，浓度 %.3f–%.3f M" % (m, len(v), min(v), max(v)))
    k = defaultdict(int)
    for d in kept:
        k[d['metal']] += 1
    print("\n  ⇒ 各金属保留：%s ；**合计 %d（理论 75）**"
          % (dict(k), len(kept)))

    # ---------- ② 分列 ----------
    print("\n【2】归入 5 个名义浓度列")
    print("=" * 100)
    cols = {m: defaultdict(list) for m in ('Nd', 'Pr', 'Dy')}
    off = 0
    for d in kept:
        near = min(CONC, key=lambda c: abs(math.log10(c) - d['logC']))
        if abs(math.log10(near) - d['logC']) <= 0.12:
            cols[d['metal']][near].append(d['logD'])
        else:
            off += 1
    for m in ('Nd', 'Pr', 'Dy'):
        print("  %-3s %s" % (m, {c: len(v) for c, v in sorted(cols[m].items())}))
    print("  ⇒ 无法归列：%d" % off)

    # ---------- ③ 分配 ----------
    print("\n【3】用 Table 2 独立 logSF 分配（穷举 5!）")
    print("=" * 100)
    assign = {}
    for c in CONC:
        ndv = sorted(cols['Nd'].get(c, []), reverse=True)
        dyv = sorted(cols['Dy'].get(c, []), reverse=True)
        if len(ndv) != 5 or len(dyv) != 5:
            print("\n  [TODGA]=%.2f M 点数不齐（Nd %d / Dy %d），跳过"
                  % (c, len(ndv), len(dyv)))
            continue
        tgt = {d: math.log10(SF[d][c]) for d in DIL}
        best = None
        for perm in itertools.permutations(range(5)):
            cost = sum(abs((dyv[j] - ndv[i]) - tgt[DIL[i]])
                       for i, j in enumerate(perm))
            if best is None or cost < best[0]:
                best = (cost, perm)
        cost, perm = best
        assign[c] = {DIL[i]: (ndv[i], dyv[perm[i]], dyv[perm[i]] - ndv[i])
                     for i in range(5)}
        mad = sum(abs(assign[c][d][2] - tgt[d]) for d in DIL) / 5
        print("\n  [TODGA]=%.2f M  代价 %.3f  平均|偏差| **%.3f**" % (c, cost, mad))
        for d in DIL:
            _, _, dd = assign[c][d]
            print("     %-15s Δ=%+.3f  logSF=%+.3f  偏=%+.3f"
                  % (d, dd, tgt[d], dd - tgt[d]))

    # ---------- ④ 一致性 ----------
    print("\n【4】跨浓度一致性（真检验）")
    print("=" * 100)
    print("  %-15s %s   %s" % ("稀释剂", "逐浓度偏差", "SD"))
    sds = []
    for d in DIL:
        devs = [assign[c][d][2] - math.log10(SF[d][c])
                for c in CONC if c in assign and d in assign[c]]
        if len(devs) < 3:
            print("  %-15s 数据不全（%d/5）" % (d, len(devs)))
            continue
        m_ = sum(devs) / len(devs)
        sd = (sum((x - m_) ** 2 for x in devs) / len(devs)) ** 0.5
        sds.append(sd)
        print("  %-15s %s   **%.3f**"
              % (d, " ".join("%+.2f" % x for x in devs), sd))

    med = sorted(sds)[len(sds) // 2] if sds else None
    if med is not None:
        print("\n  ⇒ 偏差 SD 中位 = **%.3f log**" % med)
        verdict = ("**分配可信（SD < 0.3）**" if med < 0.3 else
                   ("**边缘（0.3–0.5）**" if med < 0.5 else "**不可信（> 0.5）**"))
        print("  ⇒ %s" % verdict)

    # ---------- ⑤ 输出 ----------
    fp = os.path.join(OUT, 'gregoric_absolute_d_FINAL.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['metal', 'c_TODGA_M', 'log_TODGA', 'logD', 'point_id'])
        for d in sorted(kept, key=lambda z: (z['metal'], -z['logC'])):
            near = min(CONC, key=lambda c: abs(math.log10(c) - d['logC']))
            w.writerow([d['metal'], '%.4f' % d['C'], '%.4f' % d['logC'],
                        '%.4f' % d['logD'], d['pid']])
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'U030_FINAL_REBUILD.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# U030 最终重建：剔除图例 + 权威标定\n\n")
        f.write("**生成**：`scripts/pe_g158_u030_final.py`\n\n")
        f.write("## 一、剔除图例\n\n")
        f.write("figure-extractor 最新版（88 行）**仍未剔除图例**：每金属 6 列，"
                "第 6 列浓度 **Nd 1.04 / Pr 0.99 / Dy 0.82 M**，全部超出名义上限 0.40 M。\n\n")
        f.write("**剔除 **%d** 点，保留 **%d** 点（理论 75）。**\n\n"
                % (len(dropped), len(kept)))
        f.write("## 二、分配一致性\n\n")
        if sds:
            f.write("| 稀释剂 | 偏差 SD |\n|---|---|\n")
            for d in DIL:
                devs = [assign[c][d][2] - math.log10(SF[d][c])
                        for c in CONC if c in assign and d in assign[c]]
                if len(devs) >= 3:
                    m_ = sum(devs) / len(devs)
                    sd = (sum((x - m_) ** 2 for x in devs) / len(devs)) ** 0.5
                    f.write("| %s | **%.3f** |\n" % (d, sd))
            f.write("\n**中位 SD = %.3f**\n" % med)
        f.write("\n## 三、剩余不确定性\n\n")
        f.write("- 稀释剂标签靠 SF 排序推断，非原文直接标注\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())