#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g99_osti_dga.py — OSTI 1831687 的审计与 DMDODGA 镧系序列提取（H16 / H01 相关）
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 文献检索命中开放获取全文**（OSTI 1831687）：
                    「The Coordination Chemistry and Stoichiometry of Extracted
                    Diglycolamide Complexes of Lanthanides in Extraction Chromatography
                    Materials」（Flores, Momen et al., *Solv. Extr. Ion Exch.* 2022, 40(1/4), 6–27）。
                    摘要称「**The affinity of DGAs across the lanthanide (Ln) series was
                    evaluated for both hydrochloric acid and nitric acid media**」，
                    且含 **DMDODGA（= 本项目 Lᴵ）** 与 TODGA。
                    **★ 对本项目的价值**：①DMDODGA 的**全镧系序列**（HCl 与 HNO₃ 两种介质）；
                    ②若给出交叉位置 ⇒ **可直接检验本项目的「Ce–Pr 交叉」是否可复现**；
                    ③**介质对照**（HCl vs HNO₃）⇒ 检验「交叉位置是否随介质移动」。
                    **本脚本先做图注/正文审计（DEC-1079/1084 纪律）并定位数据结构。**
  A  Assumption   : ①**先审计再提取**（本项目纪律）；②该文是「萃取色谱树脂」体系
                    （DGA 负载在树脂上）⇒ **与传统液-液萃取口径不同**，
                    按 DEC-921 必须逐项核对后再决定可比性。
  L  Limitation   : ①树脂体系 ≠ 液-液体系 ⇒ 可能只能作「方向/形状」参照；
                    ②若数值不可比，**该文的价值退为「介质依赖的方向证据」**。
  I  Input        : scihub 缓存的 osti1831687 PDF
  B  Bounds       : 只读；输出
  E  Expectation  : ①该文的体系口径；②DMDODGA 数据是否存在、是否可用
  R  Reproduce    : python scripts/pe_g99_osti_dga.py
"""
import glob
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g99_osti_dga'

LIMIT = [
    r'assum(?:e|es|ed|ing|ption)', r'\bonly\b', r'\bexcept\b',
    r'\bnot\s+(?:observed|detected|reported|shown|determined|possible)\b',
    r'\bhowever\b', r'\bwhereas\b', r'\bcould not\b', r'\bunable to\b',
    r'\bneglect(?:ed|ing)?\b', r'\bapproximately\b', r'\broughly\b',
    r'detection limit', r'\bthird phase\b', r'\bqualif', r'\bcaveat',
    r'\bnormaliz', r'\brelative to\b', r'\bnot\s+(?:directly\s+)?comparable\b',
    r'\bdiffers?\b', r'\bunlike\b',
]
RELEVANT = [
    r'DMDODGA', r'TODGA', r'diglycolamide', r'lanthanide', r'Ln\s*\(III\)',
    r'hydrochloric', r'nitric', r'HCl', r'HNO3', r'crossover', r'cross',
    r'selectivity', r'separation factor', r'\bSF\b', r'distribution ratio',
    r'\bD\b', r'resin', r'chromatograph', r'La', r'Lu', r'Ce', r'Pr',
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/osti1831687*.pdf')[0]
    doc = pymupdf.open(pdf)
    print("=" * 98)
    print("★ OSTI 1831687 审计：%d 页" % doc.page_count)
    print("=" * 98)

    full = " ".join(" ".join(p.get_text() for p in doc).split())
    print("\n【标题/作者】%s" % full[:520])
    print("\n【摘要】%s" % full[520:1700] if len(full) > 1700 else "")

    # ---------- 1) 体系口径（最关键）----------
    print("\n" + "=" * 98)
    print("【1】体系口径：树脂 vs 液-液（决定可比性）")
    print("=" * 98)
    for key in ['extraction chromatography', 'resin', 'impregnat',
                'liquid-liquid', 'solvent extraction', 'batch']:
        idxs = [m.start() for m in re.finditer(re.escape(key), full, re.I)]
        for i in idxs[:1]:
            seg = ' '.join(full[max(0, i - 260):i + 340].split())
            print("\n  【%s】…%s…" % (key, seg[:560]))

    # ---------- 2) DMDODGA 出现处 ----------
    print("\n" + "=" * 98)
    print("【2】DMDODGA 的所有出现（本项目 Lᴵ）")
    print("=" * 98)
    n = 0
    for m in re.finditer(r'DMDODGA', full):
        seg = ' '.join(full[max(0, m.start() - 200):m.start() + 300].split())
        print("\n  • %s" % seg[:470])
        n += 1
        if n >= 8:
            break
    print("\n  DMDODGA 总出现次数：%d" % len(re.findall('DMDODGA', full)))

    # ---------- 3) 交叉/crossover ----------
    print("\n" + "=" * 98)
    print("【3】交叉（crossover）相关表述")
    print("=" * 98)
    for key in ['crossover', 'cross over', 'intersect', 'change in the trend',
                'revers', 'order']:
        idxs = [m.start() for m in re.finditer(re.escape(key), full, re.I)]
        for i in idxs[:2]:
            seg = ' '.join(full[max(0, i - 250):i + 300].split())
            print("\n  【%s】…%s…" % (key, seg[:520]))

    # ---------- 4) 图注审计 ----------
    print("\n" + "=" * 98)
    print("【4】图注/表注审计（含限定语）")
    print("=" * 98)
    caps = 0
    for pi in range(doc.page_count):
        lines = doc[pi].get_text().split('\n')
        for j, ln in enumerate(lines):
            s = ln.strip()
            if re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d|FIG)', s, re.I):
                buf = [s]
                k = j + 1
                while k < len(lines) and len(buf) < 12:
                    nxt = lines[k].strip()
                    if not nxt or re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d|FIG)',
                                           nxt, re.I):
                        break
                    buf.append(nxt)
                    k += 1
                c = ' '.join(buf)
                caps += 1
                hq = [x for x in LIMIT if re.search(x, c, re.I)]
                rq = [x for x in RELEVANT if re.search(x, c, re.I)]
                flag = "★" if (hq and rq) else " "
                print("\n  %s p%-3d %s" % (flag, pi + 1, c[:400]))
                if hq and rq:
                    print("       限定：%s" % ', '.join(hq[:5]))
    print("\n  图注总数：%d" % caps)

    # ---------- 5) 表格定位 ----------
    print("\n" + "=" * 98)
    print("【5】表格清单")
    print("=" * 98)
    for pi in range(doc.page_count):
        t = doc[pi].get_text()
        for m in re.finditer(r'Table\s*\d[^\n]{0,150}', t):
            print("  p%-3d %s" % (pi + 1, ' '.join(m.group(0).split())[:170]))


if __name__ == "__main__":
    raise SystemExit(main())