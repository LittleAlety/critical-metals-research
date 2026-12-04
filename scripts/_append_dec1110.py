#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1110.py — 记录 DMDODGA 双介质对照（DEC-1110/1111）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 本项目首次拥有同一配体（DMDODGA）的两套全镧系数据，
                    由此做「同配体 × 双介质」对照，结果对统一结论是量化支撑。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1110.py
"""
import re

DECS = [
    ("DEC-1110",
     "【★★★★★★ ★★★ ★★ 同一配体（DMDODGA = 本项目 Lᴵ）在两种介质中的"
     "**选择性相差 10–42 倍** —— 统一结论的一次强量化支撑】 "
     "**★ 口径核对（DEC-921 逐项）**：**相同** —— 配体（DMDODGA）、酸度（3 M）、温度（25 °C）；"
     "**不同** —— 酸根（**HNO₃ vs HCl**）、稀释剂（**40-60 辛醇/煤油 vs Isopar-L + 30% Exxal-13**）、"
     "配体浓度（**0.024 vs 0.1 M，4×**）、进料（**3 mM vs 0.5 mM each，共 7 mM**）"
     "⇒ **绝对 D 不可比，只比较形状与相对量（SF）。**"
     "**★ SF 对照（DMDODGA，同一配体）**："
     "| 轻重对 | SF（HNO₃，本项目）| SF（HCl，OSTI）| 比 |"
     "|---|---|---|---|"
     "| Yb/La | **3700** | 95.28 | **38.8×** |"
     "| **Lu/La** | **4826** | 167.9 | **28.7×** |"
     "| Er/La | 3376 | 79.98 | **42.2×** |"
     "| Tm/La | 3485 | 82.22 | **42.4×** |"
     "| Dy/La | 795.1 | 74.13 | 10.7× |"
     "| Gd/La | 278.7 | 52.48 | 5.3× |"
     "| Nd/La | 17.18 | 11.61 | 1.5× |"
     "**★ ⇒ 同一个配体、同样 3 M 酸、同样温度，仅因「整套介质/浓度条件」不同，"
     "重端选择性相差 10–42 倍**（Lu/La：**4826 vs 167.9**）。"
     "**★ 注意 NF 的层级**：比值**随轻重对变重而增大**（Nd/La 1.5× → Tb/Tm/Er 40×+）"
     "⇒ **介质效应本身也是「金属对依赖」的**（不是全局缩放）。"
     "**★ 归因边界（必须守着）**：**不能把该差异归因于「酸根」单一因素** —— "
     "同时有稀释剂、配体浓度（4×）、进料量三处差异 ⇒ "
     "**本对照回答的是「换整套条件后选择性变了多少」，不回答「是哪一个因素造成的」。**",
     "PLAN_E/g104_dual_media/DUAL_MEDIA_DMDODGA.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1111",
     "【★★★★★★ ★ 形状对照：两介质的 logD 增量序列**部分相似（ρ=+0.434）**，"
     "但**单调性不同**（HNO₃ 全正、HCl 出现 3 处负增量）】 "
     "**★ 增量序列（每 1 个 Z）**："
     "**HNO₃（本项目）**：La→Ce +0.732、Ce→Pr +0.288、Pr→Nd +0.215、Nd→Sm +0.415、"
     "Sm→Gd +0.190、Gd→Tb +0.319、Tb→Dy +0.136、Dy→Ho +0.413、Ho→Er +0.215、"
     "Er→Tm +0.014、Tm→Yb +0.026、Yb→Lu +0.115 ⇒ **12/12 全为正（严格单调上升）**，"
     "中位 +0.215，总跨度 **3.68 log**。"
     "**HCl（OSTI）**：La→Ce +0.461、Ce→Pr +0.163、Pr→Nd +0.441、Nd→Sm +0.365、"
     "**Sm→Gd −0.038**、Gd→Tb +0.190、**Tb→Dy −0.040**、**Dy→Ho −0.060**、"
     "Ho→Er +0.093、Er→Tm +0.012、Tm→Yb +0.064、Yb→Lu +0.246 "
     "⇒ **3 处负增量（中重段出现平台/回落）**，中位 +0.128，总跨度 **2.23 log**。"
     "**★ Spearman（两增量序列，n=12）= +0.434 ⇒ 形状部分相似**。"
     "**★ ⇒ 结论**：**「同一配体在不同介质中，镧系曲线的形状不同、单调性也不同」** —— "
     "这与本项目的统一结论（结构 → 选择性是多维依赖、不可跨条件外推）**方向一致**；"
     "**但它只是一次「整套条件变化」的实例，仍未做维度隔离**（DEC-1003/1010）。"
     "**★ 与 H16 的关系**：**H16 需要「同分异构体对在同一介质下的逐元素交叉区间」**；"
     "本对照是「**同一配体在不同介质**」⇒ **回答的是不同问题**，"
     "**H16 的缺口不因此闭合**，但**新增了一条「形状随介质改变」的直接证据**。",
     "PLAN_E/g104_dual_media/DUAL_MEDIA_DMDODGA.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C585",
     "★★ **同一配体（DMDODGA）在两种介质中的选择性相差 10–42 倍**："
     "SF(Lu/La) **4826（3 M HNO₃/辛醇-煤油）vs 167.9（3 M HCl/Isopar+Exxal）**；"
     "Yb/La 3700 vs 95.28（38.8×）；Er/La 42.2×；Tm/La 42.4×；"
     "**且比值随轻重对变重而增大（Nd/La 仅 1.5×）⇒ 介质效应本身是金属对依赖的**",
     "OBSERVED（两套独立数据）+ DERIVED（现算 SF）",
     "PLAN_E/g104_dual_media/DUAL_MEDIA_DMDODGA.md; DEC-1110",
     "★★ 四项条件不同 ⇒ 绝对 D 不可比，只比 SF；★ 不可归因于单一「酸根」"),
    ("C586",
     "★ **形状对照**：DMDODGA 的 logD 增量序列 —— HNO₃ **12/12 全正**（严格单调，跨度 3.68 log）"
     "vs HCl **3 处负增量**（Sm→Gd、Tb→Dy、Dy→Ho，跨度 2.23 log）；"
     "**Spearman ρ = +0.434（部分相似）** ⇒ "
     "**同一配体在不同介质中曲线形状与单调性都不同**；"
     "★ 但本对照是「同一配体 × 不同介质」≠ H16 所需的「同分异构体对 × 同一介质」",
     "DERIVED（现算增量 + Spearman）",
     "PLAN_E/g104_dual_media/DUAL_MEDIA_DMDODGA.md; DEC-1111",
     "★★ 支持统一结论；★ H16 缺口不因此闭合"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add2 = ""
    for cid, claim, kind, src, note in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())