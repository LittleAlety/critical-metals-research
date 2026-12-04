#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g78_h16_missing.py — H16 核心证据的「缺失值」修正（配体 9 的 Dy–Lu 缺失）
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 新发现的印刷证据（Stamberga 2020 Figure 4 图注，逐字）**：
                    「The log D value for **europium(III) using 3** is missing due to
                    **analytically complete extraction** (i.e., the aqueous-phase Eu³⁺
                    concentration is **below the detection limit** by ICP-OES).
                    The same is true for **dysprosium(III) and erbium(III)−lutetium(III)
                    using 9**」"
                    **★ ⇒ 本项目此前提取的「配体 9 vs 10 差值全程为正 ⇒ 不交叉」"
                    "实际上只覆盖 **La–Sm 段**（因配体 9 的 Dy–Lu 缺失）！"
                    **本脚本核实并修正 H16 的表述。**
  A  Assumption   : ①图注逐字（印刷正文，L2）；
                    ②本项目已转录的 Figure 4d 数据（24 行，L1）；
                    ③**缺失的物理含义 = D 极大（萃取太完全）**，而非 D 极小；
                    ④**因此缺失段不能用于判断「交叉」**，因为该段的真值只知道「> 下限」。
  L  Limitation   : ①「全程为正」这一表述必须限定在有数据的区间；
                    ②缺失段的真值只知道「大于某下限」⇒ **无法断言该段不交叉**。
  I  Input        : stamberga2020_sar.pdf p4 图注 + stamberga2020_fig4d_logD_extracted.csv
  B  Bounds       : 只读；输出
  E  Expectation  : H16 表述的精确修正 + 各配体的数据覆盖区间
  R  Reproduce    : python scripts/pe_g78_h16_missing.py
"""
import csv
import glob
from collections import defaultdict
import json
import os

OUT_DIR = 'PLAN_E/g78_h16_missing'

MISSING = {
    '3': ['Eu'],
    '9': ['Dy', 'Er', 'Tm', 'Yb', 'Lu'],
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    src = glob.glob('PLAN_E/**/stamberga2020_fig4d_logD_extracted.csv',
                    recursive=True)[0]
    rows = list(csv.DictReader(open(src, encoding='utf-8-sig')))

    data = defaultdict(dict)
    for r in rows:
        data[r['ligand']][r['element']] = float(r['logD_extracted'])

    print("=" * 96)
    print("★ H16 核心证据的「缺失值」核查")
    print("=" * 96)
    print("\n  【印刷图注（Stamberga 2020, Figure 4）】")
    print("    「The log D value for europium(III) using 3 is missing due to analytically")
    print("    complete extraction (i.e., the aqueous-phase Eu3+ concentration is below")
    print("    the detection limit by ICP-OES). The same is true for dysprosium(III)")
    print("    and erbium(III)−lutetium(III) using 9.」")

    print("\n  【各配体的实际数据覆盖】")
    for lig in sorted(data):
        els = list(data[lig].keys())
        miss = MISSING.get(lig, [])
        print("\n    配体 %-3s 已转录 %d 个元素：%s"
              % (lig, len(els), " ".join(els)))
        print("           原文声明缺失：%s" % (miss if miss else "（未声明）"))

    # ---- 配体 9 vs 10 的差值：限定区间 ----
    print("\n" + "=" * 96)
    print("★ 配体 9 vs 10（Stamberga 2020 同总组成对）的 log D 差值")
    print("=" * 96)
    common = [e for e in data['9'] if e in data['10']]
    print("\n  共同元素（两配体都有数据）：%s" % " ".join(common))
    print("\n  %-4s %10s %10s %12s" % ("元素", "logD(9)", "logD(10)", "差 (9−10)"))
    diffs = []
    for e in common:
        d = data['9'][e] - data['10'][e]
        diffs.append((e, d))
        print("  %-4s %10.3f %10.3f %12.3f" % (e, data['9'][e], data['10'][e], d))
    if diffs:
        print("\n  ⇒ 差值范围：%+.3f .. %+.3f ；**符号%s**"
              % (min(d for _, d in diffs), max(d for _, d in diffs),
                 "全为正" if all(d > 0 for _, d in diffs) else "不一致"))
        print("  ⇒ **★ 但只在 %s 段成立**（配体 9 的 Dy–Lu 缺失）"
              % ("-".join([common[0], common[-1]])))

    # ---- 配体 1 vs 9 的交叉 ----
    print("\n" + "=" * 96)
    print("★ 配体 1(TODGA) vs 配体 9 的交叉（此前判「在 La–Ce 交叉」）")
    print("=" * 96)
    com2 = [e for e in data['1'] if e in data['9']]
    print("\n  共同元素：%s" % " ".join(com2))
    print("\n  %-4s %10s %10s %12s" % ("元素", "logD(1)", "logD(9)", "差 (1−9)"))
    prev = None
    cross = None
    for e in com2:
        d = data['1'][e] - data['9'][e]
        print("  %-4s %10.3f %10.3f %12.3f" % (e, data['1'][e], data['9'][e], d))
        if prev is not None and prev[1] * d < 0:
            cross = (prev[0], e)
        prev = (e, d)
    print("\n  ⇒ 符号变化位置：%s" % (cross if cross else "共同区间内无变化"))

    # ---- 结论 ----
    print("\n" + "=" * 96)
    print("★ 修正")
    print("=" * 96)
    print("""
  **★ 修正前（本项目的表述）**：「配体 9 vs 10 差值**全程为正 ⇒ 不交叉**」
  **★ 修正后**：「配体 9 vs 10 的 log D 差值在 **La–Sm 段**为正（%+.3f .. %+.3f）
  ⇒ **在该区间不交叉**；**配体 9 的 Dy–Lu 因「分析完全萃取（水相浓度低于 ICP-OES 检测限）」
  而缺失 ⇒ **缺失段不能用于判断交叉**（真值只知道「大于某下限」）。」

  **★ 这一修正对 H16 的影响**
  · H16 的原命题：「配体结构决定镧系选择性曲线的交叉位置」
  · 本项目已有的判据：①同总组成对（9 vs 10）不交叉；②非同总组成对（1 vs 9）交叉；
    ③本项目 LI/LII（同分异构体对）在 Ce–Pr 交叉
  · **★ 修正后，判据①必须加限定**：「**在可观测区间（La–Sm）内**不交叉」
  · ⇒ **H16 的结论方向不变**（交叉位置由具体配体对决定，不由对称性决定），
    **但其证据强度被削弱一档** ⇒ 缺口清单中「≥2 对独立同分异构体」更加必要。

  **★ 附带：对 H14 的正面证据**
  · 该体系**确实出现过「D 缺失」**，且缺失的物理含义是 **D 极大**（萃取太完全）
    ⇒ **缺失 = 高 D 的标志**，与 DEC-1051 的方向性论证一致
    （**DL 伪影使 D 低估，不会造成 D 虚高**）
  · ⇒ **★ 「D 缺失」本身就是 H14 所担心的现象的一种表现形态** ——
    **但它表现为「值缺失」而非「值虚高」** ⇒ 再次确认 H14 的核心担忧方向相反。
""")

    fp = os.path.join(OUT_DIR, 'H16_CORRECTION.md')
    with open(fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# H16 核心证据的「缺失值」修正\n\n")
        f.write("**生成**：`scripts/pe_g78_h16_missing.py`\n\n")
        f.write("## 一、印刷图注（逐字，L2）\n\n")
        f.write("> 「The log D value for **europium(III) using 3** is missing due to "
                "**analytically complete extraction** (i.e., the aqueous-phase Eu³⁺ "
                "concentration is **below the detection limit** by ICP-OES). "
                "The same is true for **dysprosium(III) and erbium(III)−lutetium(III) "
                "using 9**」\n\n")
        f.write("## 二、各配体的数据覆盖\n\n")
        f.write("| 配体 | 已转录元素 | 原文声明缺失 |\n|---|---|---|\n")
        for lig in sorted(data):
            f.write("| %s | %s | %s |\n"
                    % (lig, " ".join(data[lig].keys()),
                       " ".join(MISSING.get(lig, [])) or "—"))
        f.write("\n## 三、配体 9 vs 10 的差值\n\n")
        f.write("| 元素 | logD(9) | logD(10) | 差 (9−10) |\n|---|---|---|---|\n")
        for e, d in diffs:
            f.write("| %s | %.3f | %.3f | %+.3f |\n"
                    % (e, data['9'][e], data['10'][e], d))
        f.write("\n**⇒ 差值在 La–Sm 段为正；配体 9 的 Dy–Lu 缺失 ⇒ 该段不能用于判断交叉。**\n\n")
        f.write("## 四、修正\n\n")
        f.write("""**★ 修正前**：「配体 9 vs 10 差值**全程为正 ⇒ 不交叉**」
**★ 修正后**：「配体 9 vs 10 的 log D 差值在 **La–Sm 段**为正
⇒ **在该区间不交叉**；配体 9 的 Dy–Lu 因「分析完全萃取」缺失，
**缺失段不能用于判断交叉**。」

**★ 对 H16 的影响**：结论方向不变（交叉位置由具体配体对决定，不由对称性决定），
**但判据①须加限定「在可观测区间（La–Sm）内」**，证据强度削弱一档 ⇒
缺口清单中「≥2 对独立同分异构体」更加必要。

**★ 附带：对 H14 的正面证据** ——
该体系**确实出现过「D 缺失」**，且缺失 = **D 极大**（萃取太完全）
⇒ **缺失 = 高 D 的标志**，与 DEC-1051 的方向性论证一致
⇒ **★ H14 所担心的现象确实出现过，但表现为「值缺失」而非「值虚高」**
⇒ 再次确认 H14 的核心担忧方向相反。
""")
    print("\n-> %s" % fp)

    with open(os.path.join(OUT_DIR, 'coverage.json'), 'w', encoding='utf-8') as f:
        json.dump({'data': {k: dict(v) for k, v in data.items()},
                   'missing_declared': MISSING}, f, ensure_ascii=False, indent=2)
    print("-> %s" % os.path.join(OUT_DIR, 'coverage.json'))


if __name__ == "__main__":
    raise SystemExit(main())
