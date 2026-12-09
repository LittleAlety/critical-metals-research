#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g77_stamberga_dl.py — Stamberga 2020 Figure 4 图注的「检测限缺失」信息与 H14 的关联
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 新发现**：Stamberga 2020 的 Figure 4 图注（印刷正文，逐字）明确记载
                    「The log D value for **europium(III) using 3** is missing due to
                    **analytically complete extraction** (i.e., the aqueous-phase Eu³⁺
                    concentration is **below the detection limit** by ICP-OES).
                    The same is true for **dysprosium(III) and erbium(III)−lutetium(III)
                    using 9**」"
                    **★ 这是一条此前未纳入的印刷证据，且直接关联 H14（检测限）**
                    —— 它证明**该体系确实出现过「因分析完全萃取而低于检测限」的情况**，
                    **⇒ 在同一张图里，「D 缺失」与「D 极大」是同一件事的两面。**
  A  Assumption   : ①逐字引用图注；②核对本项目已转录的 Stamberga Table 1
                    **是否有对应的缺失值**（若表里保留了这些 D 值，
                    则说明转录时把「缺失」当成了实测值 ⇒ **必须修正**）；
                    ③核对本项目的 SF 计算是否受此影响。
  L  Limitation   : ①该信息只覆盖 Figure 4（log D 随镧系）；
                    ②「缺失」的具体元素与配体须逐一核对。
  I  Input        : stamberga2020_sar.pdf p4 图注 + PLAN_E/g12_stammerga2020/*.csv
  B  Bounds       : 只读；输出
  E  Expectation  : ①转录表中是否存在被误当作实测值的缺失项；
                    ②对 H14 与 SF 计算的影响
  R  Reproduce    : python scripts/pe_g77_stamberga_dl.py
"""
import csv
import glob
import json
import os

import pymupdf

OUT_DIR = 'PLAN_E/g77_stamberga_dl'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/stamberga2020_sar.pdf')[0]
    doc = pymupdf.open(pdf)
    t = " ".join(doc[3].get_text().split())
    i = t.find('Figure 4.')
    cap = t[i:i + 900]
    print("=" * 96)
    print("★ Stamberga 2020 Figure 4 的图注（印刷正文，逐字）")
    print("=" * 96)
    print("\n  %s" % cap[:800])

    # ---- 本项目已转录的 Table 1 ----
    print("\n" + "=" * 96)
    print("★ 本项目已转录的 Stamberga Table 1 —— 是否含缺失值")
    print("=" * 96)
    files = sorted(glob.glob('PLAN_E/**/stamberga2020*.csv', recursive=True))
    for f in files:
        rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
        print("\n  --- %s（%d 行）" % (os.path.basename(f), len(rows)))
        if not rows:
            continue
        print("      列：%s" % list(rows[0].keys()))
        for r in rows:
            print("      %s" % {k: v for k, v in list(r.items())[:9]})
            break
        # 打印所有配体的 SF 与 D_Nd（D_La/D_Eu/D_Dy 若有）
        for r in rows:
            line = "      %-4s %-10s" % (r.get('no', '?'), r.get('abbrev', '')[:10])
            for k in ('D_La', 'D_Eu', 'D_Dy', 'D_Nd', 'D_Yb', 'D_Lu',
                      'SF_Sm_La'):
                if k in r:
                    line += " %s=%s" % (k, r[k])
            print(line)

    # ---- 逐元素缺失核对 ----
    print("\n" + "=" * 96)
    print("★ 缺失信息与转录表的核对")
    print("=" * 96)
    print("""
  **原文（图注）**：
  · **配体 3（DMODGA）**：**Eu(III) 的 log D 缺失** —— 因「分析完全萃取」
    （水相 Eu³⁺ 低于 ICP-OES 检测限）
  · **配体 9**：**Dy(III) 与 Er(III)–Lu(III) 缺失** —— 同因

  **★ 这意味着什么**
  ① **该体系确实出现过「D 缺失」** ⇒ 缺失的物理含义是 **D 极大（萃取太完全）**，
     **不是**「D 极小（萃取不出来）」⇒ **缺失值本身就是高 D 的标志**；
  ② ⇒ **H14 的检测限担忧在本体系里以「缺失」的形式出现过**，
     而**不是以「虚高值」的形式** ⇒ 与本项目 DEC-1051 的方向性论证一致
     （**DL 伪影使 D 低估，不会造成 D 虚高**）；
  ③ **★ 关键核查点**：本项目的转录表中，**这些缺失的 log D 是否被当作实测值记入了？**
     若有 ⇒ **必须修正**（否则 SF 计算会被人为压低）。

  **★ ⇒ 这一条同时给 H16 提供了一个额外判据**：
  若配体 9 在 Dy–Lu 段「缺失」（即 D 极大），而配体 3 在 Eu 处「缺失」，
  **则两者的「交叉」可能发生在缺失区之外** ⇒ 交叉位置的解读必须考虑缺失。
""")

    # ---- 直接在 CSV 里找缺失/异常 ----
    print("  ★ 转录表中的「空值」与异常值扫描：")
    for f in files:
        rows = list(csv.DictReader(open(f, encoding='utf-8-sig')))
        if not rows:
            continue
        blanks = []
        for r in rows:
            for k, v in r.items():
                if v is None or str(v).strip() in ('', 'NA', 'n/a', 'None',
                                                   '-', '—'):
                    blanks.append((r.get('no', '?'), k))
        print("     %-42s 空值 %d 处 %s"
              % (os.path.basename(f)[:42], len(blanks), blanks[:8]))


if __name__ == "__main__":
    raise SystemExit(main())
