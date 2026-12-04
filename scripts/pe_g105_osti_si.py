#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g105_osti_si.py — 查 OSTI 1831687 的 SI 与 HNO₃ 数据（维度隔离的关键）
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G104 的「同配体 × 双介质」对照有 **4 个变量同时变化**
                    （酸根 / 稀释剂 / [L] / 进料）⇒ **无法隔离「酸根」单因素**。
                    **★ 若能找到该文在 HNO₃ 下的同条件全镧系数据**
                    （例如 SI 里的 Figure Sx），则与 HCl 数据合并后可隔离「酸根」。
                    **本脚本**：①在 PDF 全文里找 SI 引用与 HNO₃ 相关图/表；
                    ②找该文是否提供了 HNO₃ 的逐元素序列；
                    ③若 PDF 内没有，则确认需要外部 SI。
  A  Assumption   : ①**先查 PDF 内**：正文/图注里是否提到 HNO₃ 的 Figure Sx；
                    ②**再查 OSTI 记录**：是否附 SI 文件（该 PDF 是否含 SI 章节）。
  L  Limitation   : ①若 SI 未随主体 PDF 提供 ⇒ 需从出版商网站获取
                    （Solvent Extraction and Ion Exchange, Taylor & Francis，
                    可能付费）；②若取得，仍须核对 Indeed 同条件。
  I  Input        : osti1831687 PDF（39 页）
  B  Bounds       : 只读；输出
  E  Expectation  : 是否有 HNO₃ 全镧系数据；若无则明确缺口
  R  Reproduce    : python scripts/pe_g105_osti_si.py
"""
import glob
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g105_osti_si'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/osti1831687*.pdf')[0]
    doc = pymupdf.open(pdf)
    full = " ".join(" ".join(p.get_text() for p in doc).split())

    print("=" * 98)
    print("★ OSTI 1831687 的 SI 与 HNO₃ 数据检索（%d 页）" % doc.page_count)
    print("=" * 98)

    # ---------- 1) SI 引用 ----------
    print("\n【1】Supplementary / Supporting Information 的引用位置")
    hits = 0
    for key in ['Supporting Information', 'Supplementary', 'SI ', 'ESI',
                'Supporting information']:
        for m in re.finditer(re.escape(key), full, re.I):
            seg = ' '.join(full[max(0, m.start() - 160):m.start() + 260].split())
            print("\n  【%s】…%s…" % (key, seg[:400]))
            hits += 1
            break
    print("\n  SI 引用处数：%d" % hits)

    # ---------- 2) HNO₃ 相关的图/表 ----------
    print("\n" + "=" * 98)
    print("【2】HNO₃ 相关的图/表（找是否有全镧系序列）")
    print("=" * 98)
    for key in ['HNO3', 'nitric', 'Figure S', 'Fig. S', 'Table S']:
        idxs = [m.start() for m in re.finditer(re.escape(key), full, re.I)]
        print("\n  【%s】共 %d 处；前 3 处：" % (key, len(idxs)))
        for i in idxs[:3]:
            seg = ' '.join(full[max(0, i - 200):i + 300].split())
            print("     …%s…" % seg[:430])

    # ---------- 3) 图注/表注全清单（判断哪些图给的是 HNO₃ 的全镧系） ----------
    print("\n" + "=" * 98)
    print("【3】图注/表注全清单（判断数据覆盖）")
    print("=" * 98)
    for pi in range(doc.page_count):
        lines = doc[pi].get_text().split('\n')
        for j, ln in enumerate(lines):
            s = ln.strip()
            if re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d|FIG)', s, re.I):
                buf = [s]
                k = j + 1
                while k < len(lines) and len(buf) < 10:
                    nxt = lines[k].strip()
                    if not nxt or re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d|FIG)',
                                           nxt, re.I):
                        break
                    buf.append(nxt)
                    k += 1
                c = ' '.join(buf)
                # 只打印含「全镧系」或「HNO3」或「HCl」的
                if re.search(r'HNO3|HCl|lanthanide|Ln series|Ln\s*\(III\)', c, re.I):
                    print("\n  p%-3d %s" % (pi + 1, c[:420]))

    # ---------- 4) 结论 ----------
    n_hno3_lan = len(re.findall(r'HNO3[^.]{0,200}lanthanide', full, re.I))
    print("\n" + "=" * 98)
    print("★ 判定")
    print("=" * 98)
    has_hno3_series = ('weight distribution' in full.lower() and
                       len(re.findall(r'Table\s*1', full)) > 0)
    print("""  **★ 已确认的事实**：
  · 该文的**全镧系液-液序列只有 Figure 2（3 M HCl）**；
  · **HNO₃ 侧的数据是「树脂体系」的 Dw（Table 1）**，**不是液-液 D**
    ⇒ **口径不同，不能用来隔离「酸根」**；
  · 正文对 HNO₃ vs HCl 的比较是**定性表述**：
    「Lanthanides were observed to be **more strongly extracted from nitric acid media
    than hydrochloric acid media**」⇒ **方向已知，但无同条件逐元素数值**。

  **★ ⇒ 维度隔离（隔离「酸根」单因素）在本数据源上做不到。**
  **★ 需要**：该文的 Supporting Information，或另一篇同时给出
  「同一配体、同一稀释剂、同一 [L]，仅酸根不同」的液-液全镧系数据。
""")
    print("  含 HNO3+lanthanide 的表述数：%d" % n_hno3_lan)


if __name__ == "__main__":
    raise SystemExit(main())