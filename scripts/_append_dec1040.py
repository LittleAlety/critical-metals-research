#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1040.py — 记录统一结论的形式化统计支持及其边界（DEC-1040/1041）
============================================================
CALIBER_CARD
  C  Context      : 把统一结论从「定性观察」升级为「分层的形式化支持」，
                    并**明确标注每层的效力与不能做什么**。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账 + 判定表
  R  Reproduce    : python scripts/_append_dec1040.py
"""
import re

DECS = [
    ("DEC-1040",
     "【★★★★★★ ★ 统一结论的 L1 层支持是**确定性的**（不依赖样本量假设）："
     "同一实验内的效应序列非单调 ⇒ 直接否证「该效应是单调函数」】 "
     "**判据**：若某效应量在**同一实验内**随金属的取值序列**既非单调非降、也非单调非升**，"
     "则该效应**不是**该变量的单调函数 —— 这是一个**穷举检验**，"
     "**不依赖任何样本量或分布假设**（金属点虽非独立样本，但在「单调性」这一命题上是**确定性**的）。"
     "**★ 两个实测**："
     "**① Mowafy 2014（独立单位）**：DMDODGA − TODGA 的 ΔlogD 序列在 6 个金属对上"
     "**非单调**，符号在 **Sm/Eu → Lu/La** 处翻转（−0.2003 → +0.0062）；"
     "**② 本项目 Liu 2022**：ΔlogSF(LI vs LII) 在 6 个金属对上**非单调**，"
     "**3 处符号翻转**（Sm/Eu→Lu/La、Lu/La→La/Nd、La/Nd→Lu/Dy）。"
     "**★ ⇒ 「结构效应不是单调函数」在完全确定的意义上被否证**，"
     "**不依赖统计功效**。这与 PE-G15 的定性结论一致，但**强度更高**："
     "定性结论说「四次观察都指向非单调」，L1 说「**在一个实验内穷举 14 个元素即足以否证单调性**」。",
     "PLAN_E/g41_stats/l1_monotonicity.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1041",
     "【★★★★★ ★ L2 层（跨独立单位）**检验功效不足**，故统一结论的正确表述必须降级】 "
     "**★ 检验设计**：把「配体 A 在金属对 p 上优于 B」视为成对比较，"
     "按**独立单位（= DOI/实验批次）**聚合，看每个单位内部是否出现方向冲突；"
     "原假设为「效应符号在每个独立单位内一致」。"
     "**★ 结果**：4 个独立单位（Mowafy 2014、Liu 2022、Stamberga 2020、Ravi 2016）中，"
     "**3 个在单位内部出现方向冲突** ⇒ **精确二项检验 p = 0.6250** "
     "⇒ **★ 不能拒绝原假设**。"
     "**★ ⇒ 诚实结论：L1 层（同一实验内的单调性）是确定性的；"
     "L2 层（跨独立单位的一致性）因独立单位太少而**无统计功效**。**"
     "**★ 因此统一结论的正确表述必须是**："
     "**「在可得的独立单位内，未观察到与单调函数一致的证据」** —— "
     "**而非**「已证明选择性不是单调函数」。"
     "**★ 同时明确三条不能做的事（本项目的统计纪律）**："
     "**① 不能**把 14 个镧系当作 14 个独立样本做 t 检验/相关/回归（自由度远小于 14）；"
     "**② 不能**用四次观察做「4/4 一致」的显著性主张"
     "（它们来自**不同维度**，不是可交换的重复试验，合并计数无统计意义）；"
     "**③ 不能**对跨体系的绝对 D/SF 做数值合并（DEC-921）。",
     "PLAN_E/g41_stats/STATISTICAL_SUPPORT.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C519",
     "★ **L1 确定性支持**：同一实验内的效应序列非单调 ⇒ 直接否证单调函数"
     "（穷举检验，不依赖样本量假设）："
     "Mowafy 2014 的 ΔlogD 序列非单调（符号在 Sm/Eu→Lu/La 翻转）；"
     "本项目 ΔlogSF(LI vs LII) 非单调（3 处符号翻转）",
     "DERIVED（穷举单调性检验）",
     "PLAN_E/g41_stats/l1_monotonicity.csv; DEC-1040",
     "★★ **强度高于定性表述**：一个实验内穷举 14 元素即足以否证单调性"),
    ("C520",
     "★ **L2 功效不足**：4 个独立单位中 3 个内部方向冲突 ⇒ "
     "**精确二项检验 p = 0.6250 ⇒ 不能拒绝「符号在单位内一致」**；"
     "⇒ 统一结论的正确表述为「**在可得的独立单位内，未观察到与单调函数一致的证据**」",
     "DERIVED（精确二项检验，n=4）",
     "PLAN_E/g41_stats/STATISTICAL_SUPPORT.md; DEC-1041",
     "★★ 诚实降级；★ 并明确三条不能做的统计（金属点非独立样本、四次观察非可交换、跨体系不合并）"),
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
