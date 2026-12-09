#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec955.py — 记录链长维度对照的结论（DEC-955）与台账 C430-C431
============================================================
CALIBER_CARD
  C  Context      : Swami 2020 的链长数据与本项目 H02 数据做了口径对齐对照，
                    结论是「机制层相容但不改变任何判定」，需记录以免后续误引。
  A  Assumption   : 纯文本插入（DECISIONS.md 与 EVIDENCE_LEDGER.md）。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账，编号连续
  R  Reproduce    : python scripts/_append_dec955.py
"""
import re

DEC = (
    "DEC-955",
    "【★★★★ 链长维度对照：Swami 2020 与本项目 H02 机制层相容，但不改变任何判定】 "
    "**口径对齐检查（DEC-921）**：Swami 2020 是「**稀释剂**链长 → **聚集尺寸**（SAXS）」，"
    "本项目 H02 是「**配体**链长 → **Nd/Dy 分离因子**」——**变量不同、响应不同、体系不同"
    "（TODGA+锕系 vs DMDODGA/不对称DGA+镧系）⇒ 数值不可直接比较**。"
    "**各自定量关系**：Swami 稀释剂链长 C8→C16 ⇒ 聚集峰位 4.5→13 nm（**2.89×**，单调增大）；"
    "本项目配体链长 C4→C12 ⇒ SF(Nd/Dy) 0.510→0.295（**1.73×**，严格单调下降）。"
    "**机制相容性**：两者可由**同一机制**解释——链长改变聚集/界面结构，进而改变选择性。"
    "**★ 但四个假说判定全部维持不变**："
    "**H02 维持 NOT_IDENTIFIABLE**（本项目失败原因是「支化与链长无法分离」，"
    "需**更多链长数据点**，机制文献解决不了）；"
    "**H12 维持 NOT_IDENTIFIABLE**（Swami 只测了单调增大，**未测「非单调」**）；"
    "**H14 维持 PENDING**（获得「短链DGA+长链烷烃⇒更早三相」的**定性判据**，但无数值，"
    "本项目缺的仍是「本文来源的三相数据」）；"
    "**H17 维持 NOT_IDENTIFIABLE**（获得 **LOC/CAC 的标准定义**，"
    "⇒ 今后检验 H17 应报告 LOC/CAC 而非笼统的「溶解度」）。"
    "**★ 本文献的真正价值是给出方法学路线（SAXS + LOC/CAC），不是提供判定证据。**"
    "**★ 证据等级声明**：聚集峰位为 `office_render` 渲染页的**目视读图估值（L1）**，"
    "非原文表格数字（L2），精度 ±0.5 nm",
    "PLAN_E/g02_papers/SWAMI2020_FINDINGS.md",
    "★★★★ 已记录（2026-12-04）",
)

ROWS = [
    ("C430",
     "★ 稀释剂链长 → SAXS 聚集尺寸峰位：n-octane 4.5 / n-decane 5.5 / n-dodecane 9.0 / "
     "n-tetradecane 13.0 nm（C8→C16 共 2.89×，单调）",
     "OBSERVED（图内读数，L1）",
     "PLAN_E/g02_papers/swami2020_chainlength_aggregation.csv; DEC-953",
     "★ 读图估值 ±0.5 nm，非原文表格数；体系为 TODGA+锕系，仅机制类比"),
    ("C431",
     "★ 第三相的「链长反向匹配」判据：短链 DGA + 长链 n-烷烃 ⇒ 更早三相形成；"
     "并给出 LOC/CAC 的标准定义",
     "OBSERVED（原文引述）",
     "PLAN_E/g02_papers/swami2020_key_quotes.csv; DEC-953",
     "⇒ 为 H14 提供定性判据、为 H17 提供可量化指标定义，但均无数值 ⇒ 判定不变"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    txt = txt.replace(marker, "| %s | %s | `%s` | %s |\n\n" % (DEC[0], DEC[1], DEC[2], DEC[3]) + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add = ""
    for cid, claim, kind, src, note in ROWS:
        add += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    t2 = t2.rstrip("\n") + "\n" + add
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("DEC: %d 条, DEC-%03d..DEC-%03d, 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("台账: %d 条, C%03d..C%03d, 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
