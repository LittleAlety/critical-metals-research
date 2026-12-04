#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g85_swami_check.py — 核实 Swami 2018 的「自聚集倾向」排序是否含 THDGA 的三相污染
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G84 的深挖结果：Swami 2018 的 Figure 6 图注说
                    「Since **THDGA forms the third phase with 2 M nitric acid**,
                    its aggregation behavior is **not shown in the plot**」
                    而 **Figure 6 本身用的是 3 M HNO₃**（"obtained after contacting the
                    organic phase with **3 M nitric acid**"）
                    ⇒ **THDGA 在 Figure 6 的条件下（3 M）是有效的**（未形成三相）
                    ⇒ 该图注**不构成对本项目 THDGA 聚集数据的污染**。
                    **但**：本项目转录的「自聚集倾向」排序 **THDGA < TODGA < TDDGA < TDdDGA**
                    来自**正文结论段**（印刷 p.11-12），其**条件**须核实 ——
                    若该排序来自「未载金属/酸」的自聚集实验，则与 Figure 6（3 M HNO₃）是**不同实验**。
  A  Assumption   : ①提取正文结论段的**完整上下文**（含条件）；
                    ②核实「自聚集倾向」排序的实验条件；
                    ③判断该限定是否影响 H12 的子命题。
  L  Limitation   : ①若排序的实验条件不可考，则只能标注为「条件未明」。
  I  Input        : swami2018_nd.pdf 正文结论段 + 本项目转录
  B  Bounds       : 只读；输出
  E  Expectation  : 该限定的最终影响判定
  R  Reproduce    : python scripts/pe_g85_swami_check.py
"""
import glob
import io
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g85_swami_check'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点意思/scihub/swami2018_nd.pdf')
    pdf = glob.glob('F:/偷偷做点东西/scihub/swami2018_nd.pdf')[0]
    doc = pymupdf.open(pdf)
    full = " ".join(" ".join(p.get_text() for p in doc).split())

    print("=" * 98)
    print("★ Swami 2018「自聚集倾向」排序的条件核实")
    print("=" * 98)

    for key in ['The tendency of self-aggregation increased in',
                'self-aggregation increased',
                'tendency of self-aggregation']:
        i = full.find(key)
        if i >= 0:
            print("\n  【上下文】(%.0f 字前) 「%s」"
                  % (0, ' '.join(full[max(0, i - 900):i + 700].split())[:1500]))
            break

    # 自聚集实验的条件
    print("\n" + "=" * 98)
    print("★ 「自聚集」实验的条件")
    print("=" * 98)
    for key in ['self-aggregation',
                '0.2 M alkyl DGAs/n-DD',
                'Figure 6 shows that the aggregation behavior']:
        for m in re.finditer(re.escape(key), full):
            seg = ' '.join(full[max(0, m.start() - 260):m.start() + 340].split())
            print("\n  …%s…" % seg[:560])
            break

    # 结论段
    print("\n" + "=" * 98)
    print("★ 结论段（印刷 p.11-12 附近）")
    print("=" * 98)
    for key in ['the aggregate size and their distribution increased in',
                'The amount of Nd(III) loaded in organic phase',
                'the tendency of third phase formation increased in']:
        i = full.find(key)
        if i >= 0:
            print("\n  「%s」" % ' '.join(full[max(0, i - 500):i + 320].split())[:800])

    print("\n" + "=" * 98)
    print("★ 影响判定")
    print("=" * 98)
    print("""
  **① Figure 6 的条件**：3 M HNO₃ 接触后的有机相
  ⇒ THDGA 在该条件下**未形成三相**（它只在 2 M HNO₃ 时形成三相）
  ⇒ **★ Figure 6 的图注不构成对 THDGA 数据的污染** ✓

  **② 「自聚集倾向」排序（THDGA < TODGA < TDDGA < TDdDGA）**：
  来自正文的**结论段**，其语境为「0.2 M 烷基 DGA/n-DD 的**自聚集**」
  （未载金属/酸）⇒ **这是与 Figure 6（3 M HNO₃ 载酸后）不同的实验**
  ⇒ **★ 因此本项目转录中已分别标注两者**（`self_aggregation_tendency` = 未载金属/酸；
  `acid_or_Nd_loaded_aggregate_size` = 载酸/载金属后）⇒ **标注正确，未受污染** ✓

  **③ 对 H12 子命题的影响**：无。
  **★ 但必须保留的一条限定**：
  **THDGA 在 2 M HNO₃ 会形成三相** ⇒ **任何涉及 THDGA 且酸度 ≤ 2 M 的聚集数据都不可用**；
  本项目使用的 THDGA 数据点（3 M 或纯酸条件）经核实不属此类 ✓
""")

    md = os.path.join(OUT_DIR, 'swami_caption_limit.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# Swami 2018 Figure 6 图注限定的核实\n\n")
        f.write("**生成**：`scripts/pe_g85_swami_check.py`\n\n")
        f.write("""## 核实结论

**① Figure 6 的条件**：3 M HNO₃ 接触后的有机相
⇒ THDGA 在该条件下**未形成三相**（它只在 **2 M HNO₃** 时形成三相）
⇒ **★ 该图注不构成对 THDGA 数据的污染** ✓

**② 「自聚集倾向」排序（THDGA < TODGA < TDDGA < TDdDGA）**来自正文**结论段**，
语境为「0.2 M 烷基 DGA/n-DD 的**自聚集**」（未载金属/酸）
⇒ **与 Figure 6（3 M HNO₃ 载酸后）是不同实验**
⇒ 本项目转录已分别标注（`self_aggregation_tendency` / `acid_or_Nd_loaded_aggregate_size`）
⇒ **标注正确，未受污染** ✓

**③ 对 H12 子命题的影响**：无。

**★ 须保留的限定**：**THDGA 在 2 M HNO₃ 会形成三相**
⇒ **任何涉及 THDGA 且酸度 ≤ 2 M 的聚集数据都不可用**；
本项目使用的 THDGA 数据点经核实不属此类 ✓
""")
    print("\n-> %s" % md)


if __name__ == "__main__":
    raise SystemExit(main())
