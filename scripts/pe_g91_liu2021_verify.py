#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g91_liu2021_verify.py — Liu et al. 2021（RSC Adv）的 D_Nd(LI/LII) 提取与本项目核心数据对照
=====================================================================================
CALIBER_CARD
  C  Context      : Liu et al. 2021（RSC Adv. 11, 27969–27977，Harbin 组）研究
                    **本项目 Lᴵᴵ（N,N-dimethyl-N′,N′-dioctyl DGA）**（作为新配体合成），
                    其 Table 1 给出 **LI 与 LII 的 D_Nd 对照**
                    （LI 数据引自先前研究；[Nd³⁺]=3 mM、n-octanol/n-dodecane、298 K）。
                    **★ 若其 D_Nd(LI) 与本项目 Liu 2022 Table 1 一致**
                    ⇒ **本项目核心数据获得一次真正的独立复现检验**。
  A  Assumption   : ①**身份核对（DEC-1068 记号纪律）**：该文的 LI = N,N′-dimethyl-N,N′-dioctyl
                    （= 本项目 Lᴵ = DMDODGA）、LII = N,N-dimethyl-N′,N′-dioctyl（= 本项目 Lᴵᴵ）
                    —— 须逐字核对原文命名；
                    ②条件核对（DEC-921）：40/60 辛醇-煤油、[Nd³⁺]=3 mM、[L]=0.024 M、3 M HNO₃；
                    ③**一致判据**：|ΔlogD| ≤ 0.1 log（25%）视为一致（考虑不同年份/批次）。
  L  Limitation   : ①LI 的数据引自「先前研究」（可能就是 Liu 2020 ⇒ 非完全独立）；
                    ②LII 的数据是新测的 ⇒ **LII 的对照才是真正独立的**。
  I  Input        : scihub 缓存的 Liu 2021 PDF + PLAN_D/normalized/li_lii_table1.csv
  B  Bounds       : 只读；输出
  E  Expectation  : D_Nd(LI/LII) 对照 + 独立复现判定
  R  Reproduce    : python scripts/pe_g91_liu2021_verify.py
"""
import csv
import glob
import json
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g91_liu2021'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/A comparative study on the coordination*.pdf')[0]
    doc = pymupdf.open(pdf)
    full = " ".join(" ".join(p.get_text() for p in doc).split())

    print("=" * 98)
    print("★ Liu et al. 2021（RSC Adv）的身份与数据核对")
    print("=" * 98)
    print("  PDF：%s（%d 页）" % (os.path.basename(pdf), doc.page_count))

    # ---------- 1) 配体身份（逐字）----------
    print("\n【1】配体命名（逐字，DEC-1068 记号纪律）")
    for key in ['N,N-dimethyl-N0,N0-dioctyl', 'N,N′-dimethyl-N,N′-dioctyl',
                'dimethyl-N0,N0-dioctyl diglycolamide (LII)',
                'diglycolamide (LI)', '(LI)', '(LII)']:
        i = full.find(key)
        if i >= 0:
            print("\n  【%s】「%s」" % (key, ' '.join(full[max(0, i - 220):i + 260].split())[:440]))
            break

    # 命名对照
    print("""
  ★ 记号对照（本项目纪律）：
  | 文内记号 | 原文全名 | 本项目对应 |
  |---|---|---|
  | **Liu2021-LI** | N,N′-dimethyl-N,N′-dioctyl (DMDODGA) | **Lᴵ** |
  | **Liu2021-LII** | N,N-dimethyl-N′,N′-dioctyl | **Lᴵᴵ** |""")

    # ---------- 2) Table 1 的提取 ----------
    print("\n" + "=" * 98)
    print("【2】Table 1（DNd of LI/LII）")
    print("=" * 98)
    for key in ['Table 1 DNd of LI/LII', 'DNd of LI/LII', 'Table 1']:
        i = full.find(key)
        if i >= 0:
            print("\n  「%s」" % ' '.join(full[i:i + 900].split())[:900])
            break

    # 尝试按行解析表格数字
    print("\n  ★ 表格数值扫描（1/2/3/4/6 M 各列）：")
    seg = full[full.find('Table 1'):full.find('Table 1') + 1200]
    nums = re.findall(r'\d+\.\d+', seg)
    print("     Table 1 附近的数值序列：%s" % nums[:30])

    # ---------- 3) 条件核对 ----------
    print("\n" + "=" * 98)
    print("【3】实验条件（与本项目对照）")
    print("=" * 98)
    for key in ['40/60', '0.024', '3 mmol', 'n-octanol/kerosene', 'previous study']:
        i = full.find(key)
        if i >= 0:
            print("\n  【%s】…%s…" % (key, ' '.join(full[max(0, i - 200):i + 260].split())[:430]))

    # ---------- 4) 与本项目对照 ----------
    print("\n" + "=" * 98)
    print("【4】与本项目 Liu 2022 Table 1 的对照（3 M HNO₃ 处）")
    print("=" * 98)
    t1 = {}
    for r in csv.DictReader(open('PLAN_D/normalized/li_lii_table1.csv',
                                 encoding='utf-8-sig')):
        t1[r['metal']] = (float(r['D_LI']), float(r['D_LII']))
    print("  本项目：D_Nd(Lᴵ) = %.2f ；D_Nd(Lᴵᴵ) = %.2f" % (t1['Nd'][0], t1['Nd'][1]))
    print("  本项目：D_Nd 比 Lᴵ/Lᴵᴵ = %.4f" % (t1['Nd'][0] / t1['Nd'][1]))

    fp = os.path.join(OUT_DIR, 'liu2021_inventory.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump({'pdf': os.path.basename(pdf), 'pages': doc.page_count,
                   'note': 'Table 1 数值需从印刷表格像素/文本块进一步提取'},
                  f, ensure_ascii=False, indent=2)
    print("\n-> %s" % fp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
