#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g166_ut03_absolute_d_test.py — UT03 的决定性检验：峰是「D 非单调」还是「相对速率变化」？
=====================================================================================
CALIBER_CARD
  C  Context      : **U030 的 73 个绝对 D 数据现已可用（DEC-1215~1221）。**
                    **★ 这使一个此前【无法回答】的问题变得可回答**：
                    **UT03 之前观察到的「SF 峰」（Toluene 0.05 M，SF_Dy/Nd 14.0→18.4→14.2）**
                    **究竟是：**
                    **（A）D 本身非单调**（某个金属的 D 在 0.05 M 达峰后下降）—— 这需要真正的物理机制；
                    **（B）D 各自单调、只是【相对速率】变化**（Dy 增长慢于 Nd，导致比值先升后降）——
                      这是一种【运动学效应】，不需要新机制。
                    **★★ 区分方法**：直接看 Dy 与 Nd 的【绝对 logD 序列】是否单调。**
                    **· 若两者都单调递增 ⇒ (B) ⇒ UT03 的「非单调峰」只是比值的产物，**
                      **不能作为「否定固定两状态模型」的证据**；
                    **· 若至少一个不单调 ⇒ (A) ⇒ 需要机制解释。**
  A  Assumption   : ①用 Toluene 的绝对 logD（Nd、Dy、Pr）；
                    ②**单调判据**：logD 随 log[TODGA] 严格递增（允许 ±0.15 的读数噪声，见 DEC-1221）；
                    ③**若差值 < 噪声 ⇒ 视为「平台」而非「下降」**。
  L  Limitation   : ①Toluene 的 Dy 在 0.20 M 与 0.40 M 都约 3.0（接近图的上界）⇒ 可能有天花板效应；
                    ②Dy 有 +0.15 常数偏置（DEC-1221），但常数偏置不影响单调性判断。
  I  Input        : outputs_auditor/gregoric_absolute_d_B.csv + Table 2
  B  Bounds       : 只读；输出
  E  Expectation  : 三种金属的绝对 logD 序列单调性 + 对 UT03 的判决
  R  Reproduce    : python scripts/pe_g166_ut03_absolute_d_test.py
"""
import csv
import math
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs_auditor'
EFF = ['Hexane', 'Cyclohexanone', 'Solvent 70', 'Toluene', '1-Octanol']
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]
NOISE = 0.15      # DEC-1221 的读数噪声尺度


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_B.csv'),
                                    encoding='utf-8-sig')))
    idx = defaultdict(lambda: defaultdict(list))
    for r in rows:
        c = float(r['ligand_M'])
        near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(c)))
        if abs(math.log10(near) - math.log10(c)) <= 0.12:
            idx[r['metal']][near].append((math.log10(float(r['D_value'])), r['record_id']))

    # 用无循环分配：按 logD 降序贴 EFF（DEC-1218）
    labeled = {}
    for c in CONC:
        for m in ('Nd', 'Dy', 'Pr'):
            v = sorted(idx[m].get(c, []), reverse=True)
            if len(v) == 5:
                for i, d in enumerate(EFF):
                    labeled[(c, d, m)] = v[i][0]

    print("=" * 100)
    print("★ UT03 的决定性检验：峰是「D 非单调」还是「相对速率变化」？")
    print("=" * 100)
    print("""
  **★ 问题背景**：
  UT03 的原始观察是 **SF_Dy/Nd 在 Toluene 0.05 M 出现峰**（14.0 → **18.4** → 14.2 → 7.4 → 2.2）。
  **但 SF = D_Dy/D_Nd 是【比值】，比值出现峰有两种完全不同的原因**：
  **(A) D 本身非单调**（Dy 或 Nd 的 D 达峰后下降）⇒ 需要新的物理机制；
  **(B) 两者都单调、但相对速率变化**（Dy 增长慢于 Nd）⇒ 只是运动学效应，**不需要新机制**。

  **★ 方法：直接看绝对 logD 的单调性。**
""")

    print("=" * 100)
    print("★ Toluene 的三种金属绝对 logD 序列")
    print("=" * 100)
    for m in ('Nd', 'Pr', 'Dy'):
        print("\n  【%s】" % m)
        print("     %-10s %12s" % ("[TODGA]", "logD"))
        seq = []
        for c in CONC:
            v = labeled.get((c, 'Toluene', m))
            if v is not None:
                print("     %-10.2f %12.3f" % (c, v))
                seq.append((c, v))
        # 单调性
        if len(seq) >= 4:
            diffs = [seq[i + 1][1] - seq[i][1] for i in range(len(seq) - 1)]
            print("     ⇒ 相邻差：%s" % " ".join("%+.3f" % d for d in diffs))
            neg = [d for d in diffs if d < -NOISE]
            if neg:
                print("     ⇒ **存在下降（%d 处，降幅 > %.2f）⇒ 非单调**" % (len(neg), NOISE))
            else:
                print("     ⇒ **单调（无降幅超过 %.2f 的相邻点）**" % NOISE)

    # ---------- SF 的峰 ----------
    print("\n" + "=" * 100)
    print("★ Toluene 的 SF_Dy/Nd 与它的分解")
    print("=" * 100)
    print("\n  %-10s %10s %10s %12s %12s"
          % ("[TODGA]", "logD_Nd", "logD_Dy", "Δ(Dy−Nd)", "SF(Dy/Nd)"))
    sfseq = []
    for c in CONC:
        nd = labeled.get((c, 'Toluene', 'Nd'))
        dy = labeled.get((c, 'Toluene', 'Dy'))
        if nd is None or dy is None:
            continue
        delta = dy - nd
        sf = 10 ** delta
        sfseq.append((c, delta, sf))
        print("  %-10.2f %10.3f %10.3f %12.3f %12.2f"
              % (c, nd, dy, delta, sf))

    if len(sfseq) >= 3:
        print("\n  ⇒ Δ(Dy−Nd) 序列：%s"
              % " ".join("%+.3f" % x[1] for x in sfseq))
        diffs = [sfseq[i + 1][1] - sfseq[i][1] for i in range(len(sfseq) - 1)]
        print("  ⇒ Δ 的相邻差：%s" % " ".join("%+.3f" % d for d in diffs))
        # 找峰值
        peak_i = max(range(len(sfseq)), key=lambda i: sfseq[i][1])
        print("  ⇒ **Δ 的最大值出现在 [TODGA] = %.2f M**" % sfseq[peak_i][0])

    # ---------- 判决 ----------
    print("\n" + "=" * 100)
    print("★ 判决")
    print("=" * 100)

    # 检查三个金属在 5 个稀释剂上的单调性
    print("\n  【全稀释剂 × 全金属 的单调性汇总】")
    print("  %-15s %-6s %-14s %s" % ("稀释剂", "金属", "是否单调", "降幅最大的相邻差"))
    summary = []
    for d in EFF:
        for m in ('Nd', 'Pr', 'Dy'):
            seq = []
            for c in CONC:
                v = labeled.get((c, d, m))
                if v is not None:
                    seq.append(v)
            if len(seq) < 4:
                continue
            diffs = [seq[i + 1] - seq[i] for i in range(len(seq) - 1)]
            mono = all(x >= -NOISE for x in diffs)
            worst = min(diffs)
            print("  %-15s %-6s %-14s %+.3f"
                  % (d, m, "**是**" if mono else "**否（非单调）**", worst))
            summary.append((d, m, mono, worst))

    nonmono = [s for s in summary if not s[2]]
    print("\n  ⇒ **非单调的组合：%d / %d**" % (len(nonmono), len(summary)))
    if nonmono:
        print("  ⇒ 具体：%s" % ", ".join("%s-%s(%.2f)" % (s[0], s[1], s[3])
                                        for s in nonmono))
    print("""
  **★★ 核心判决逻辑**：
  · **若 Toluene 的 Nd 与 Dy 【都单调】而 SF 有峰** ⇒ **峰是比值产物（情形 B）** ⇒
    **UT03 的「非单调峰值」不能作为否定固定两状态模型的证据** ——
    因为没有任何单个金属的 D 表现出非单调行为。
  · **若至少一个金属的 D 【非单调】** ⇒ **情形 A** ⇒ 需要机制解释，UT03 成立。
""")

    md = os.path.join(OUT, 'UT03_ABSOLUTE_D_TEST.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# UT03 的决定性检验：峰是 D 非单调还是相对速率变化？\n\n")
        f.write("**生成**：`scripts/pe_g166_ut03_absolute_d_test.py`\n\n")
        f.write("## 一、问题\n\n")
        f.write("SF_Dy/Nd 在 Toluene 0.05 M 出现峰。但 SF 是比值，比值有峰有两种原因：\n\n")
        f.write("- **(A) D 本身非单调** ⇒ 需要新机制\n")
        f.write("- **(B) 两者单调、相对速率变化** ⇒ 只是运动学效应\n\n")
        f.write("## 二、Toluene 的绝对 logD\n\n")
        f.write("| [TODGA] | logD_Nd | logD_Dy | Δ(Dy−Nd) | SF |\n|---|---|---|---|---|\n")
        for (c, delta, sf) in sfseq:
            f.write("| %.2f | %.3f | %.3f | %+.3f | %.2f |\n"
                    % (c, labeled[(c, 'Toluene', 'Nd')],
                       labeled[(c, 'Toluene', 'Dy')], delta, sf))
        f.write("\n## 三、单调性汇总\n\n")
        f.write("| 稀释剂 | 金属 | 单调 | 最大降幅 |\n|---|---|---|---|\n")
        for (d, m, mono, worst) in summary:
            f.write("| %s | %s | %s | %+.3f |\n"
                    % (d, m, "是" if mono else "**否**", worst))
        f.write("\n**非单调组合：%d / %d**\n" % (len(nonmono), len(summary)))
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())