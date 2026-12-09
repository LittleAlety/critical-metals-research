#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g154_ut27_audit.py — t27（U030 第4/7轮重做）的审议核验
=====================================================================================
CALIBER_CARD
  C  Context      : table-extractor 提交 t27（U030）新版：75 行、5 稀释剂 × 3 金属 × 5 浓度，
                    自称「实际可读点数 75/75，无不可读曲线」，并用 `method=SF_rank_match` 匹配稀释剂。
                    **★ 三个必须核的点**：
                    **① `ligand_M` 列全部为 0.1（75 行全同）**，而 notes 里的 log[TODGA]
                      有 5 个不同值（−2.0/−1.3/−1.0/−0.7/−0.4）⇒ **字段与 notes 矛盾**；
                    **② 稀释剂是用「SF 排序匹配」定的** ⇒ **必须检查这个匹配是否循环论证**
                      （用 SF 去定稀释剂，再用 D 算 SF，再用 SF 定稀释剂）；
                    **③ D 值标定是否可信** ⇒ 用已知甲苯 Nd 序列做斜率诊断。
  A  Assumption   : ①已知甲苯 Nd logD = −1.225/0.225/1.15/2.225/2.75（本项目图读）；
                    ②**判据**：ligand_M 应与 10^log[TODGA] 一致；
                    斜率诊断：对已知值做 y=a·x+b 拟合，a 应≈1。
  L  Limitation   : ①已知甲苯值本身是图读；②只核甲苯（其他稀释剂无独立参照）。
  I  Input        : PLAN_U/december_sprint/outputs/{gregoric_absolute_d,digitization_replicates}.csv
  B  Bounds       : 只读；输出
  E          : 三项核验结果 + 审议建议
  R  Reproduce    : python scripts/pe_g154_ut27_audit.py
"""
import csv
import math
import os
from collections import Counter, defaultdict

import numpy as np

OUT = 'PLAN_U/december_sprint/outputs'
TOL_ND = {0.01: -1.225, 0.05: 0.225, 0.10: 1.15, 0.20: 2.225, 0.40: 2.75}


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d.csv'),
                                    encoding='utf-8-sig')))
    print("=" * 100)
    print("★ t27（U030）审议核验：%d 行" % len(rows))
    print("=" * 100)

    # ---------- ① ligand_M 字段 ----------
    print("\n【1】ligand_M 字段 vs notes 的 log[TODGA]")
    print("=" * 100)
    lm = Counter(r['ligand_M'] for r in rows)
    print("  ligand_M 取值分布：%s" % dict(lm))
    lgs = sorted(set(round(float(r['notes'].split('log[TODGA]=')[1].split(';')[0]), 2)
                     for r in rows))
    print("  notes 里的 log[TODGA]：%s（%d 个不同值）" % (lgs, len(lgs)))
    bad = 0
    for r in rows:
        v = float(r['ligand_M'])
        lg = float(r['notes'].split('log[TODGA]=')[1].split(';')[0])
        if abs(math.log10(v) - lg) > 0.05:
            bad += 1
    print("\n  ⇒ **与 notes 不一致的行：%d/%d（%.0f%%）**"
          % (bad, len(rows), 100.0 * bad / len(rows)))
    print("""
  **★★ 判定**：**`ligand_M` 列全部填 0.1，而真实浓度是 0.01–0.40 M** ⇒
  **该字段【错误】，且错误率 80%**（只有 log[TODGA]=−1.0 那 15 行恰好对）。
  **⇒ 任何用 `ligand_M` 做分组/排序的下游分析都会出错。**
  **但 `notes` 里的 log[TODGA] 是对的** ⇒ **可修（把 notes 的值回填到 ligand_M）。**
""")

    # ---------- ② SF_rank_match 是否循环论证 ----------
    print("=" * 100)
    print("【2】`method=SF_rank_match` 是否循环论证？")
    print("=" * 100)
    print("""
  **★ 它的匹配方法（从 notes 读出）**：`method=SF_rank_match`
  ⇒ **用 SF 的排序去决定「哪条曲线是哪个稀释剂」。**

  **★ 方法论上的风险**：
  **若 SF 排序来自【同一批 D】（即 SF = D_Dy/D_Nd，而 D_Dy 与 D_Nd 正是待分配的曲线），**
  则「用 SF 定稀释剂 → 用 D 算 SF → 再验证 SF」构成循环。

  **★ 但有一个合法的错法**：**SF 来自原文 Table 2（独立的印刷数值），
  而 D 来自 Fig.3（图读）** ⇒ **用 Table 2 的 SF 去定 Fig.3 的曲线归属，
  不是循环论证，而是【用独立信息做匹配】。**

  **★ ⇒ 关键问题：它用的是哪个 SF？**
""")
    # 检查是否有其他文件记录匹配依据
    for f in ('README.md',):
        p = os.path.join(OUT, f)
        if os.path.exists(p):
            txt = open(p, encoding='utf-8', errors='ignore').read()
            print("  【%s】内容摘要：" % f)
            print("    %s" % ' '.join(txt.split())[:600])

    # ---------- ③ 斜率诊断 ----------
    print("\n" + "=" * 100)
    print("【3】斜率诊断：用已知甲苯 Nd 序列核标定")
    print("=" * 100)
    nd = []
    for r in rows:
        if r['diluent'] == 'Toluene' and r['metal'] == 'Nd':
            lg = float(r['notes'].split('log[TODGA]=')[1].split(';')[0])
            ld = float(r['notes'].split('log_D=')[1].split(';')[0])
            nd.append((lg, ld, float(r['D_value'])))
    nd.sort()
    print("\n  甲苯 Nd（提取值）：")
    print("     %-10s %-10s %-10s" % ("log[TODGA]", "logD", "D"))
    for lg, ld, d in nd:
        print("     %-10.3f %-10.3f %-10.4g" % (lg, ld, d))

    print("\n  已知甲苯 Nd（本项目图读）：")
    xs, ys = [], []
    for c, v in TOL_ND.items():
        t = math.log10(c)
        print("     %-10.3f %-10.3f" % (t, v))
        # 找最近的提取点
        near = min(nd, key=lambda z: abs(z[0] - t))
        if abs(near[0] - t) < 0.2:
            xs.append(v)
            ys.append(near[1])

    if len(xs) >= 3:
        n = len(xs)
        mx, my = sum(xs) / n, sum(ys) / n
        a = (sum((x - mx) * (y - my) for x, y in zip(xs, ys)) /
             sum((x - mx) ** 2 for x in xs))
        b = my - a * mx
        rms = (sum((a * x + b - y) ** 2 for x, y in zip(xs, ys)) / n) ** 0.5
        print("\n  ⇒ 对已知值拟合 y = a·x + b：**a = %.4f，b = %+.4f，RMS = %.4f**（n=%d）"
              % (a, b, rms, n))
        print("""
  **★ 判据**：若标定正确，a 应 ≈ 1.0、b 应 ≈ 0。
  **★ 若 a 显著偏离 1** ⇒ **y 轴标定尺度错**（这正是我上轮对 35 行版诊断出的问题，a=0.754）。
  **★ 若 a ≈ 1 但 b ≠ 0** ⇒ 标定偏置（零点错），也好修。
  **★ 若 a ≈ 1 且 b ≈ 0** ⇒ **标定正确，D 值可信。**
""")
    else:
        print("\n  ⇒ 可匹配的浓度点不足 3 个，无法做斜率诊断。")

    # ---------- 输出 ----------
    md = os.path.join(OUT, 'UT27_AUDIT_BY_LEAD.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# t27（U030）的 Lead 核验\n\n")
        f.write("**生成**：`scripts/pe_g154_ut27_audit.py`\n\n")
        f.write("## 一、确认的进步\n\n")
        f.write("- 75 行齐全，5 稀释剂 **全部有真实名称**（不再是 `Diluent_1..4`）\n")
        f.write("- `ligand_M` 不再是空值\n")
        f.write("- 图 3 确认为**矢量图**（158 drawings / 0 images），用「文本层刻度 + 矢量标记」\n")
        f.write("- 无不可读曲线（自称 75/75）\n\n")
        f.write("## 二、发现的问题\n\n")
        f.write("### 问题 1（硬缺陷）：`ligand_M` 列全为 0.1，与 notes 矛盾 %d/%d 行\n\n" % (bad, len(rows)))
        f.write("真实浓度是 0.01–0.40 M（notes 的 log[TODGA] = −2.0…−0.4），"
                "但 `ligand_M` 全部填 0.1 ⇒ **错误率 %.0f%%**。\n\n"
                % (100.0 * bad / len(rows)))
        f.write("**⇒ 任何用 `ligand_M` 分组/排序的下游分析都会出错。** "
                "但 notes 里的 log[TODGA] 是对的 ⇒ 可修。\n\n")
        f.write("### 问题 2（需澄清）：`SF_rank_match` 是否循环论证\n\n")
        f.write("若 SF 来自原文 Table 2（独立印刷值）⇒ 合法；"
                "若 SF 由同一批 D 算得 ⇒ 循环。**需它说明 SF 的来源。**\n\n")
        f.write("### 问题 3：斜率诊断\n\n")
        if len(xs) >= 3:
            f.write("对已知甲苯 Nd 拟合 **a = %.4f，b = %+.4f，RMS = %.4f**（n=%d）\n\n"
                    % (a, b, rms, n))
            if abs(a - 1.0) > 0.15:
                f.write("**⇒ a 显著偏离 1 ⇒ y 轴标定尺度仍有问题。**\n")
            else:
                f.write("**⇒ a ≈ 1 ⇒ 标定尺度正确。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())