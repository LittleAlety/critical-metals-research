#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g165_bias_is_scale_or_offset.py — +0.15 偏置是「零点错」还是「尺度错」？
=====================================================================================
CALIBER_CARD
  C  Context      : DEC-1218/1220 已把 +0.15 log 的偏置定位到 **Dy panel**（DEC-1220 三角定位：
                    偏差1(Dy/Nd)=+0.176、偏差2(Dy/Pr)=+0.103，差仅 −0.073 ⇒ Nd 与 Pr 一致 ⇒ Dy 是主源）。
                    **★ 现在要判定偏置的【性质】，因为它决定能否修正、怎么修**：
                    **① 若【零点错】（offset）** ⇒ 偏差与 logD 大小【无关】⇒ 用一个常数平移即可修正；
                    **② 若【尺度错】（scale）** ⇒ 偏差随 logD【线性变化】⇒ 需重标定斜率；
                    **③ 若【压缩】（saturation/ceiling）** ⇒ 偏差在 logD 大处【急剧增大**（Dy 高浓平台）。
                    **★ 本脚本：把「偏差」对「logD_Dy」回归，看斜率。**
                    **斜率 ≈ 0 ⇒ 零点错；斜率 ≈ 常数 ≠ 0 ⇒ 尺度错；斜率随 logD 增大 ⇒ 压缩。**
  A  Assumption   : ①偏差 = 实测 logSF − Table2 logSF（等价于 δ_Dy − δ_Nd，δ_Nd≈0）；
                    ②用 Dy 的实测 logD 作为横轴（因为偏差主要来自 Dy）；
                    ③**判据**：斜率 |a| < 0.05 且截距显著 ⇒ 零点错；|a| > 0.1 ⇒ 尺度错。
  L  Limitation   : ①Dy 在高浓处接近平台（logD≈3.0），样本集中在该区 ⇒ 回归杠杆不足；
                    ②只有 25 个点。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv + Table 2
  B  Bounds       : 只读；输出
  E  Expectation  : 偏差 vs logD 的斜率 + 偏置性质判定 + 修正建议
  R  Reproduce    : python scripts/pe_g165_bias_is_scale_or_offset.py
"""
import csv
import math
import os
from collections import defaultdict

import numpy as np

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
    print("★ +0.15 偏置的性质：零点错（offset）还是尺度错（scale）？")
    print("=" * 100)

    pts = []      # (logD_Dy, deviation)
    for c in CONC:
        nd = sorted(idx['Nd'].get(c, []), reverse=True)
        dy = sorted(idx['Dy'].get(c, []), reverse=True)
        if len(nd) != 5 or len(dy) != 5:
            continue
        for i, d in enumerate(EFF):
            dev = (dy[i] - nd[i]) - math.log10(SF_DY_ND[d][c])
            pts.append((dy[i], dev, c, d))

    print("\n  全部 %d 个点（logD_Dy, 偏差）：" % len(pts))
    print("  %-12s %-8s %10s %10s %10s" % ("稀释剂", "浓度", "logD_Dy", "偏差", "logD_Nd"))
    for c in CONC:
        for d in EFF:
            for (ld, dv, cc, dd) in pts:
                if cc == c and dd == d:
                    print("  %-12s %-8.2f %10.3f %+10.3f"
                          % (d, c, ld, dv))

    xs = np.array([p[0] for p in pts])
    ys = np.array([p[1] for p in pts])
    a, b = np.polyfit(xs, ys, 1)
    pred = a * xs + b
    rms = float(np.sqrt(np.mean((pred - ys) ** 2)))
    r = float(np.corrcoef(xs, ys)[0, 1])

    print("\n" + "=" * 100)
    print("★ 回归：偏差 = a · logD_Dy + b")
    print("=" * 100)
    print("""
  **a = %.4f ；b = %+.4f ；相关系数 r = %+.4f ；RMS = %.4f**（n=%d）
""" % (a, b, r, rms, len(pts)))

    print("  **判读表**：")
    print("  | 情形 | 特征 | 修正方式 |")
    print("  |---|---|---|")
    print("  | **零点错** | a ≈ 0，b ≠ 0 | **常数平移（减去 b）** |")
    print("  | **尺度错** | a ≠ 0 显著 | **重标定斜率** |")
    print("  | **压缩** | 偏差在 logD 大处急剧增大 | **不能用线性修正** |")

    print("\n  ⇒ **本轮实测：a = %.4f、b = %+.4f**" % (a, b))
    if abs(a) < 0.05:
        verdict = "**零点错（a ≈ 0）⇒ 可用常数平移 −%.3f 修正**" % b
    elif abs(a) < 0.15:
        verdict = "**弱尺度错（a = %.3f）⇒ 偏差随 logD 缓慢变化，部分为零点、部分为尺度**" % a
    else:
        verdict = "**强尺度错（a = %.3f）⇒ 需重标定斜率**" % a
    print("  ⇒ %s" % verdict)

    # ---------- 分浓度看偏差 ----------
    print("\n" + "=" * 100)
    print("★ 按浓度分组看偏差（若偏差随浓度变化 ⇒ 不是单纯的零点错）")
    print("=" * 100)
    print("  %-10s %14s %14s %s" % ("浓度", "平均 logD_Dy", "平均偏差", "偏差 SD"))
    for c in CONC:
        sub = [p for p in pts if p[2] == c]
        if not sub:
            continue
        lds = np.mean([p[0] for p in sub])
        dvs = np.array([p[1] for p in sub])
        print("  %-10.2f %14.3f %+14.3f %.3f"
              % (c, lds, dvs.mean(), dvs.std()))

    print("""
  **★ 若偏差随浓度系统性变化（而非随机）⇒ 说明不是单纯标定问题，
  可能还包含【曲线识别】或【平台区读数】的误差。**
""")

    # ---------- 输出 ----------
    fp = os.path.join(OUT, 'u030_bias_diagnosis.csv')
    with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('diluent,c_TODGA_M,logD_Dy,deviation\n')
        for (ld, dv, c, d) in pts:
            f.write('%s,%.2f,%.4f,%+.4f\n' % (d, c, ld, dv))
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'U030_BIAS_DIAGNOSIS.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# U030 的 +0.15 log 偏置诊断\n\n")
        f.write("**生成**：`scripts/pe_g165_bias_is_scale_or_offset.py`\n\n")
        f.write("## 一、三角定位（DEC-1220）\n\n")
        f.write("- 偏差(Dy/Nd) 均值 **+0.176**（SD 0.157，n=15）\n")
        f.write("- 偏差(Dy/Pr) 均值 **+0.103**（SD 0.125，n=25）\n")
        f.write("- 差 = δ_Nd − δ_Pr = **−0.073** ⇒ **Nd 与 Pr 相对偏置一致 ⇒ 主源是 Dy panel**\n\n")
        f.write("## 二、偏置性质\n\n")
        f.write("**偏差 = %.4f · logD_Dy %+.4f**（r = %+.4f，RMS = %.4f）\n\n"
                % (a, b, r, rms))
        f.write("**⇒ %s**\n\n" % verdict)
        f.write("## 三、按浓度的偏差\n\n")
        f.write("| 浓度 | 平均 logD_Dy | 平均偏差 | SD |\n|---|---|---|---|\n")
        for c in CONC:
            sub = [p for p in pts if p[2] == c]
            if sub:
                f.write("| %.2f | %.3f | %+.3f | %.3f |\n"
                        % (c, np.mean([p[0] for p in sub]),
                           np.mean([p[1] for p in sub]),
                           np.std([p[1] for p in sub])))
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())