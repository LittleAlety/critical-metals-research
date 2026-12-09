#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec950.py — 记录 PE-G02 的三大发现（DEC-950 ~ DEC-952）
============================================================
CALIBER_CARD
  C  Context      : 通过 scihub 获得 4 篇论文并做了交叉核对，得到三个实质结果：
                    ①Nd 论文对 n=3 的独立实验确证（H08）
                    ②Liu2020 热力学转录经原文渲染核对确认正确，且符号错误获得解析证明
                    ③一项自我纠错：不能对已确认有符号错误的源表用自洽性做转录判据。
  A  Assumption   : 目标段落唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC 依次插入，编号连续
  R  Reproduce    : python scripts/_append_dec950.py
"""
import re

DECS = [
    ("DEC-950",
     "【★★★★★ H08 获得第三方独立实验确证：n(Nd, LII) = 3，由 ESI-MS 直接测定】 "
     "经 scihub 获得 RSC Adv. 2021, 11, 27969（Nd 论文）全文并逐页核对，得到 **三条硬证据**："
     "**① ESI-MS 直接测定**：m/z 681.6 = [Nd + 3Lᴵ + NO₃]²⁺、m/z 385.5 = [Lᴵ+H⁺]ᴵ、"
     "m/z 385.5 = [Lᴵᴵ+H⁺]ᴵ ⇒ **配位数 n = 3，1:3 化学计量比**（结构式 [NdL₃]³⁺）；"
     "**② 斜率分析（Fig. 5）**：在 **1/2/3 M 三个不同酸度**下分别拟合，"
     "方程为 **y=2.9678x+5.7961（3 M）、3.0646x+4.9356（2 M）、3.0579x+4.2468（1 M）** "
     "⇒ **斜率全部约为 3**，且 **n 对酸度不敏感**（跨 1–3 M 变化 <0.1）；"
     "**③ 原文明确**：「the slopes are all around 3, indicating that the stoichiometric ratio "
     "of Nd(III) to Lᴵᴵ in the extracted species was **1:3**」。"
     "**★ 与本项目独立结果一致**：本项目从 28 条图内印制方程独立得出 n(Nd, LII) = **2.8625 ≈ 3**，"
     "且 n(La/Ce/Pr) ≈ 2、其余 ≈ 3 ⇒ **H08 的 1:2/1:3 归属得到外部实验确证**（此前仅有原文自述）。"
     "**★ 附带结论（对 H07 有意义）**：n 在 1/2/3 M 三个酸度下几乎不变 "
     "⇒ **配位数对酸度不敏感**，酸度效应不能归因于配位数变化",
     "PLAN_E/g02_papers/ (Nd 论文 PDF, scihub)",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-951",
     "【★★★★★ Liu2020 热力学转录经原文渲染逐格核对确认正确，且符号错误获得解析证明】 "
     "经 scihub 的 Nd 论文 Table 2 交叉核对发现异常后，**渲染 Liu2020 原文第 6 页逐格核对**："
     "原文 Table 2 的 ΔH/ΔS/ΔG 与本项目转录 **一字不差**"
     "（La −13.53/−10.91/−16.78 … Lu −57.64/−68.68/−78.11）。"
     "**★ 解析证明（此前只有数值吻合）**：若原文 ΔG 用 **ΔH + T·ΔS**（符号错），"
     "则残差 ΔG_印出 −(ΔH − T·ΔS) 严格等于 **2·T·ΔS**。"
     "**实测：14 行中 12 行残差与 2·T·ΔS 精确吻合（偏差 ≤0.006 kJ/mol），"
     "仅 Sm（0.60）与 Eu（1.48）例外** —— 与 DEC-938 识别出的同两例完全一致。"
     "**⇒ 结论**：①**转录正确**；②**Liu2020 确实用错符号公式**，"
     "且「ΔG 符号错误」这一发现从「数值吻合」升级为**解析证明**；"
     "③Liu2022 的 LI 列 **14/14 自洽**（已修正）、LII 列 **13/14**（仅 Nd，0.8σ，DEC-941）",
     "scripts/pd_liu2020_thermo_explain.py; outputs/c248",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-952",
     "【★★★★★ 自我纠错：对已确认有符号错误的源表，不能用「ΔG 自洽性」当转录正确性判据】 "
     "本轮一度判「Liu2020 热力学转录有误」，依据是 14/14 行 ΔG 自洽性检验失败（残差 −6.5~−40.9）。"
     "**该判据本身错了**——它只适用于「ΔG 本身正确」的情形；"
     "**对一个已确认用错符号公式的源表做自洽性检验，必然全行失败**，"
     "因而「不自洽」恰恰是「符号错误」的证据，而不是「转录错误」的证据。"
     "**⇒ 方法学规则（追加到 DEC-921）**：**验证判据必须先确认其前提成立**，"
     "否则会把「被验证对象的已知缺陷」误判为「提取错误」。"
     "**★ 正确做法**：先用**独立来源**（第三方论文的同表）交叉核对转录，"
     "再用**解析恒等式**（如 残差 ≡ 2·T·ΔS）确认缺陷性质，最后才做自洽性检验。"
     "本轮的三步顺序错了（先自洽性、后交叉核对），差点得出错误结论并撤销一个正确发现",
     "scripts/pd_liu2020_thermo_explain.py; scripts/pe_g02_nd_thermo.py",
     "★★★★★ 已记录（2026-12-04）"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    if marker not in txt:
        print("[失败] 找不到模板行")
        return 1
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("DEC 总数:", len(ids), "范围: DEC-%03d - DEC-%03d" % (ids[0], ids[-1]),
          "缺口:", gaps if gaps else "无")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
