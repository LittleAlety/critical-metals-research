#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g58_preorg_def.py — Zhao 2026 的「预组织能」定义核实（关系到 H06 的缺口能否关闭）
=====================================================================================
CALIBER_CARD
  C  Context      : H06（镧系收缩结合增益 vs 配位应变竞争）的缺口是
                    「**deformation energies** and comparable complex geometry」。
                    **Zhao 2026 在本项目条件下（40/60 辛醇-煤油、3 M HNO₃）给出了
                    「预组织能」381.784/378.659/364.189 kJ/mol（La/Eu/Yb）**。
                    **★ 关键问题**：Zhao 的「预组织能」是否等于 Ellis 2020 的
                    「strain energy（形变能）」？
                    **若定义相容 ⇒ H06 的缺口在本项目条件下已部分关闭。**
                    **DEC-978 已判定「预组织能 ≠ 预组织构象占比」（那是 H05 的口径问题），
                    但 H06 的口径是「预组织能 vs 形变能」—— 需要重新核实。**
  A  Assumption   : ①逐字提取 Zhao 2026 中「预组织能」的**定义式与计算方法**；
                    ②逐字提取 Ellis 2020 中「strain energy」的**定义式与计算方法**；
                    ③**比较两者的计算对象**（对什么做能量差？）。
  L  Limitation   : ①术语翻译可能有偏差 ⇒ **以英文原文为准**；
                    ②「概念相近」不等于「数值可比」。
  I  Input        : zhao2026_net_dmdodga.pdf + strain2020_lanthanide_contraction.pdf
  B  Bounds       : 只读；输出
  E  Expectation  : 两个「能量」的**计算对象**对照，从而判断能否互认
  R  Reproduce    : python scripts/pe_g58_preorg_def.py
"""
import glob
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g58_preorg_def'


def grep_doc(pdf, pats, label):
    doc = pymupdf.open(pdf)
    t = "\n".join(p.get_text() for p in doc)
    flat = " ".join(t.split())
    print("\n" + "=" * 92)
    print("★ %s" % label)
    print("=" * 92)
    out = {}
    for topic, pat in pats:
        hits = []
        for m in re.finditer(pat, flat, re.I):
            s = " ".join(m.group(0).split())
            if 50 < len(s) < 900:
                hits.append(s)
        print("\n【%s】%d 条" % (topic, len(hits)))
        seen = set()
        shown = 0
        for s in hits:
            k = s[:55]
            if k in seen:
                continue
            seen.add(k)
            print("   • %s" % s[:460])
            shown += 1
            if shown >= 5:
                break
        out[topic] = hits[:6]
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    zhao = glob.glob('F:/偷偷做点东西/scihub/zhao2026_net_dmdodga.pdf')[0]
    ellis = glob.glob(
        'F:/偷偷做点东西/scihub/*Straining*.pdf')[0]

    z = grep_doc(zhao, [
        ("preorganization_energy", r"[^.]{0,300}pre-?organi[sz]ation energy[^.]{0,300}\."),
        ("preorg_definition", r"[^.]{0,300}pre-?organi[sz]ation[^.]{0,400}\."),
        ("deformation", r"[^.]{0,300}deformation[^.]{0,300}\."),
        ("strain", r"[^.]{0,300}strain[^.]{0,300}\."),
        ("DFT_method", r"[^.]{0,300}(?:B3LYP|PBE1|M06|M05|density functional)[^.]{0,300}\."),
    ], "Zhao 2026（zhao2026_net_dmdodga.pdf）：「预组织能」的定义")

    e = grep_doc(ellis, [
        ("strain_energy", r"[^.]{0,320}strain energy[^.]{0,320}\."),
        ("deformation_energy", r"[^.]{0,320}deformation energy[^.]{0,320}\."),
        ("reorganization", r"[^.]{0,320}reorganization energy[^.]{0,320}\."),
        ("definition_calc", r"[^.]{0,320}(?:ΔΔE|ΔE)[^.]{0,320}."),
        ("DFT_method", r"[^.]{0,320}(?:B3LYP|PBE1|M06|M05|density functional)[^.]{0,320}\."),
    ], "Ellis 2020（Straining…pdf）：「strain energy」的定义")

    # ---- 对照 ----
    print("\n" + "=" * 92)
    print("★ 两个「能量」的计算对象对照")
    print("=" * 92)
    print("""
  **Ellis 2020 的 strain energy（ΔΔE_strain）**
    · 对象：**配体骨架**在结合不同金属时的**重组能**
      （「the smallest reorganization energy … DGA is the most adaptive to the change
      in the metal ion radius」）
    · 量纲：kcal/mol，每个配体
    · 关注：**配体为了容纳更小的金属而付出的构象代价**

  **Zhao 2026 的「预组织能」**
    · 对象：**配合物**中金属–配体相互作用的「预组织」能量
      （381.784 / 378.659 / 364.189 kJ/mol for La/Eu/Yb）
    · 单位：**kJ/mol**（Ellis 用 kcal/mol ⇒ 换算因子 4.184）
    · 关注：金属–配体相互作用的强度随镧系的变化

  **★ 初步判读（待原文确认）**
    · **两者计算对象不同**：
      Ellis 量的是「**配体自身构象的重组代价**」（纯配体侧），
      Zhao 的「预组织能」若为「**配合物总相互作用能的分解项**」（含金属侧），
      则 **Zhao 的量 ≠ Ellis 的 deformation/strain energy**
    · ⇒ **H06 的缺口不能仅凭 Zhao 2026 关闭**
    · ★ 但 **Zhao 的量恰好是「收缩带来的结合增益」的量化**
      （381.784 → 364.189，La→Yb **下降** 17.595 kJ/mol）
      ⇒ **它直接对应 H06 的「结合增益」这一侧**，
      **缺的只是「应变」那一侧的同体系数值**
""")

    import json
    fp = os.path.join(OUT_DIR, 'definitions.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump({'Zhao2026': z, 'Ellis2020': e}, f, ensure_ascii=False, indent=2)
    print("-> %s" % fp)


if __name__ == "__main__":
    raise SystemExit(main())
