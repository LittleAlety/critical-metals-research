#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g84_caption_deep.py — ★ 深挖三条高价值图注限定
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G83 的筛查产出三条高价值限定，本轮逐条深挖其**完整上下文**与**对本项目的影响**：
                    **① Stamberga Figure 3 图注**：「Data points above the red dotted line
                    represent **greater than 97% extraction**」
                    ⇒ **像素提取时可能把「>97% 萃取」的下界点当作实测值**；
                    **② Swami 2018 Figure 6 图注**：「Since **THDGA forms the third phase
                    with 2 M nitric acid**, its aggregation behavior is not shown in the plot」
                    ⇒ **本项目使用的 THDGA 聚集数据可能来自有三相的条件**；
                    **③ Ellis 2020 Figure 2 图注**：「**assuming coordination numbers of nine**」
                    ⇒ **Ellis 的选择性曲线基于 CN=9 假设，而 La 的常见配位数是 8**。
  A  Assumption   : ①逐条提取完整图注与相关正文；
                    ②逐条评估对本项目哪些结论有影响；
                    ③**不预设影响方向**，由数据与文本决定。
  L  Limitation   : ①Stamberga Figure 3/4 中的「红线」需在图上定位才能应用；
                    ②Swami 的 THDGA 问题需核对本项目转录的具体数据点。
  I  Input        : stamberga2020_sar.pdf / swami2018_nd.pdf / strain2020 PDF
  B  Bounds       : 只读；输出
  E  Expectation  : 三条限定各自的影响判定
  R  Reproduce    : python scripts/pe_g84_caption_deep.py
"""
import glob
import io
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g84_caption_deep'


def grab(pdf, keys, width=700):
    doc = pymupdf.open(pdf)
    full = " ".join(" ".join(p.get_text() for p in doc).split())
    out = []
    for k in keys:
        i = full.find(k)
        if i >= 0:
            out.append((k, full[max(0, i - 120):i + width]))
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("=" * 100)
    print("★ 三条高价值图注限定的深挖")
    print("=" * 100)

    # ---------- ① Stamberga Figure 3 的「红线」 ----------
    print("\n" + "=" * 100)
    print("【①】Stamberga 2020 Figure 3：「> 97% extraction」的下界标记")
    print("=" * 100)
    pdf = glob.glob('F:/偷偷做点东西/scihub/stamberga2020_sar.pdf')[0]
    for k, s in grab(pdf, ['Figure 3. Variation of log D',
                           'greater than 97% extraction',
                           '97%']):
        print("\n  「%s」" % ' '.join(s.split())[:640])

    # 本项目对该图的转录
    print("\n  ★ 本项目是否转录了 Figure 3（1/2/3 号配体）？")
    for f in glob.glob('PLAN_E/**/stamberga2020_fig3*.csv', recursive=True):
        print("     %s" % f)
        import csv
        rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
        print("       %d 行，列：%s" % (len(rows),
                                       list(rows[0].keys()) if rows else '—'))
        for r in rows[:8]:
            print("       %s" % {k: v for k, v in list(r.items())[:6]})
    for f in glob.glob('PLAN_E/g12_stammerga2020/*.csv'):
        print("     %s" % os.path.basename(f))

    # ---------- ② Swami 2018 Figure 6 ----------
    print("\n" + "=" * 100)
    print("【②】Swami 2018 Figure 6：THDGA 因三相未显示")
    print("=" * 100)
    pdf2 = glob.glob('F:/偷偷做点东西/scihub/swami2018_nd.pdf')[0]
    for k, s in grab(pdf2, ['Figure 6 shows that the aggregation behavior',
                             'forms the third phase with 2 M nitric acid',
                             'not shown in the plot']):
        print("\n  「%s」" % ' '.join(s.split())[:700])

    print("\n  ★ 本项目使用的 Swami 2018 聚集数据（检查是否含 THDGA）")
    for f in glob.glob('PLAN_E/**/swami2018*.csv'):
        import csv
        rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
        print("\n     --- %s（%d 行）" % (os.path.basename(f), len(rows)))
        print("         列：%s" % (list(rows[0].keys()) if rows else '—'))
        for r in rows[:10]:
            line = "         "
            for k2, v in list(r.items())[:5]:
                line += "%s=%s  " % (k2, str(v)[:46])
            print(line)

    # ---------- ③ Ellis 2020 CN=9 ----------
    print("\n" + "=" * 100)
    print("【③】Ellis 2020 Figure 2：配位数 = 9 的假设")
    print("=" * 100)
    pdf3 = glob.glob('F:/偷偷做点东西/scihub/strain2020_lanthanide_contraction.pdf')[0]
    for k, s in grab(pdf3, ['assuming coordination numbers of nine',
                             'coordination number',
                             'Figure 2. (a) The distribution']):
        print("\n  「%s」" % ' '.join(s.split())[:760])

    md = os.path.join(OUT_DIR, 'caption_limits_deep.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 三条高价值图注限定（深挖）\n\n")
        f.write("**生成**：`scripts/pe_g84_caption_deep.py`\n\n")
        f.write("""## ① Stamberga 2020 Figure 3 —— 「> 97% extraction」的下界标记

**图注（印刷）**：「Data points above the red dotted line represent **greater than 97%
extraction**」

**★ 影响**：像素提取若未识别这条红线，**可能把「>97% 萃取」的下界点当作实测值**
⇒ 那些点的 log D 实际是**下界**，不是点值 ⇒ 与本项目「DL 使 D 低估」的论证方向一致，
但**本项目若使用了这类点，必须标注其为下界**。

## ② Swami 2018 Figure 6 —— THDGA 因三相未显示

**图注（印刷）**：「Since **THDGA forms the third phase with 2 M nitric acid**,
its aggregation behavior is **not shown in the plot**」

**★ 影响**：若本项目引用了 THDGA 的聚集数据，须核对其条件是否正是
「2 M HNO₃ 下的三相条件」⇒ **若是，该数据不能用于「聚集 vs 性能」的对照**。

## ③ Ellis 2020 Figure 2 —— 配位数 = 9 的假设

**图注（印刷）**：「... as a function of ionic radii **assuming coordination numbers of
nine**」

**★ 影响**：Ellis 的 ΔΔG_aq(La/Ln) 对 1/r 曲线建立在「**全部镧系按 CN=9 取半径**」的
约定上。而 La 的常见配位数为 8（Shannon）⇒ **曲线的最左端（La）带有约定成分**。
**★ 但注意**：本项目使用的是 **Zhao 2026 的 DFT 数据 + 本项目的实验 logD**，
**不依赖 Ellis 的曲线本身** ⇒ 该限定对 H06 的影响有限；
且 Shannon 半径的 CN 约定已在 PE-G62 中显式标注为「外部常数」。
""")
    print("\n-> %s" % md)


if __name__ == "__main__":
    raise SystemExit(main())
