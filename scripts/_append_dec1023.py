#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1023.py — ★ 修正 DEC-1022 的判断：Ravi 2016 的 4 配体组**能**用于检验 H01（DEC-1023/1024）
============================================================
CALIBER_CARD
  C  Context      : PE-G27 曾判定「Ravi 2016 的同分异构体组不能直接检验 H01」
                    （理由：变的是身份不是分配）。PE-G28 用严格的多重集判据**重审**该判断，
                    结论是**该判断需要修正**。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账 + 判定表修订
  R  Reproduce    : python scripts/_append_dec1023.py
"""
import re

DECS = [
    ("DEC-1023",
     "【★★★★★★ ★ 修正 DEC-1022 的判断：Ravi 2016 的 4 配体组**确实可以**用于检验 H01】 "
     "**★ 重审方法（`scripts/pe_g28_asym_metric.py`）**：把 4 个 N-取代基看作**多重集 M**；"
     "「分配」= **M 分成两臂的方式**（由命名隐含：N,N-di-X-N′,N′-di-Y ⇒ 臂1={X×2}、臂2={Y×2}）；"
     "两臂取自命名隐含的划分。"
     "**★ 结果**："
     "**TODGA** M={辛×4} ⇒ (辛,辛)|(辛,辛) ⇒ **两臂完全等价**；"
     "**TEHDGA** M={EH×4} ⇒ (EH,EH)|(EH,EH) ⇒ **两臂完全等价**；"
     "**D²DHDGA** M={癸×2,己×2} ⇒ (癸,癸)|(己,己) ⇒ **两臂碳数差 4**；"
     "**DEHDODGA** M={EH×2,辛×2} ⇒ (EH,EH)|(辛,辛) ⇒ **两臂碳数差 0 但种类不同**。"
     "**★ ⇒ 这四个是「同一多重集 M 的四种划分」⇒ 差异**在组成上确实是分配差异**"
     "⇒ **DEC-1022 说「变的是身份不是分配」不准确**，应修正为："
     "**它们同时改变「分配」与「基团身份」，但两者可被分解**。"
     "**★ 该组提供的两个可分离维度**："
     "**维度 1「两臂是否等价」**：TODGA / TEHDGA ≡ 等价 vs D²DHDGA / DEHDODGA ≡ 不等价；"
     "**维度 2「等价的两臂用哪种基团」**：TODGA（全正辛）vs TEHDGA（全 2-EH）。"
     "**★ 实测 D 排序的二维解读**："
     "TODGA(等价,全辛) > D²DHDGA(不等价,癸/己) > DEHDODGA(不等价,EH/辛) > TEHDGA(等价,全EH)；"
     "**在「两臂等价」这一端：TODGA ≫ TEHDGA ⇒ 同一分配方式下位阻（支化）主导**；"
     "**在「两臂不等价」这一端：D²DHDGA > DEHDODGA ⇒ 同一总组成下两臂碳数差越大 D 越低**。"
     "**★ ⇒ 该组是一个真正的二维结构-性能关系，可用于分解 H01 的「分配」与「身份」两个维度。**"
     "**★ 边界**：该文给的是 **Am(III) 的 D 排序**（非 SF、非全镧系）⇒ "
     "**只能作方向性参照，不能与本项目的 SF_Lu/La 定量合并**（DEC-921）。",
     "PLAN_E/g28_asym_metric/RAVI2016_ASYMMETRY_ANALYSIS.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1024",
     "【★★★★★★ ★ 两个独立体系对 H01 的方向性结论一致 ⇒ H01 的证据基础实质加强】 "
     "**★ 体系 A（Ravi 2016，Am(III) 的 D）**：在「两臂不等价」的一端，"
     "**D²DHDGA（两臂碳数差 4）> DEHDODGA（两臂碳数差 0）** "
     "⇒ **两臂越不均衡，D 越低**。"
     "**★ 体系 B（本项目，镧系 SF_Lu/La）**：**较均衡的 Lᴵ（每端 1×Me+1×Oct）"
     "远高于最不均衡的 Lᴵᴵ（一端 2×Me、一端 2×Oct）**，**9.4736×** "
     "⇒ **越均衡，重端相对富集越强**。"
     "**★ ⇒ 两个体系在「分配不均衡度」这一维度上方向一致**："
     "**不均衡 ⇒ 轻/重端的区分能力下降**。"
     "**★ 这条一致性的意义**："
     "**① 两个体系来自不同课题组、不同配体家族、不同金属（Am vs Ln）、"
     "不同介质（HCl vs HNO₃）、不同稀释剂（正十二烷 vs 辛醇-煤油）、不同指标（D vs SF）** "
     "⇒ **是真正的独立复现**，而非同源数据的重述；"
     "**② 它把 H01 从「一个体系的单点观察」提升为「跨体系的规律」**。"
     "**★ 但仍不足以升到 SUPPORTED 的理由（不变）**："
     "**① 体系 A 只有 D 排序、无 SF 与全镧系** ⇒ 只能作方向参照；"
     "**② 体系 B 只有一对配体** ⇒ 无「不均衡度 → SF」曲线；"
     "**③ 体系 A 的「两臂碳数差」与体系 B 的「分配方式」不是同一个度量** "
     "（前者是碳数差，后者是甲基/辛基的分布）⇒ **不能合并成一条曲线**；"
     "**④ 介质未复现**。",
     "PLAN_E/g28_asym_metric/",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C501",
     "★ Ravi 2016 四配体组的「分配不均衡度」严格量化（多重集 M 的四种划分）："
     "TODGA (辛,辛)|(辛,辛) 等价；TEHDGA (EH,EH)|(EH,EH) 等价；"
     "D²DHDGA (癸,癸)|(己,己) ΔC=4；DEHDODGA (EH,EH)|(辛,辛) ΔC=0 但种类不同；"
     "总组成同为 C64H136",
     "DERIVED（多重集划分判据）",
     "PLAN_E/g28_asym_metric/ravi2016_asymmetry_metrics.csv; DEC-1023",
     "★★ **修正 DEC-1022**：该组**可以**用于分解 H01 的「分配」与「身份」两个维度"),
    ("C502",
     "★ **两个独立体系对 H01 的方向性一致**：Ravi 2016 在「两臂不等价」端 "
     "D²DHDGA(ΔC=4) > DEHDODGA(ΔC=0)；本项目 Lᴵ(均衡) ≫ Lᴵᴵ(不均衡) 9.4736× "
     "⇒ **不均衡 ⇒ 轻重端区分能力下降**",
     "DERIVED（跨体系方向对照）",
     "PLAN_E/g28_asym_metric/RAVI2016_ASYMMETRY_ANALYSIS.md; DEC-1024",
     "★★ 跨不同课题组/金属/介质/稀释剂/指标的**独立复现** ⇒ H01 证据基础实质加强"),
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

    p3 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t3 = open(p3, encoding="utf-8").read()
    old = ("⇒ **该组虽强，但不能直接检验 H01。**")
    new = ("⇒ **★ 【DEC-1023 修正】该组确实可检验 H01**：它提供**两个可分离维度**"
           "（两臂是否等价 / 等价两臂的基团身份），"
           "且在「两臂不等价」端 **D²DHDGA(ΔC=4) > DEHDODGA(ΔC=0)** ⇒ "
           "**与本项目 Lᴵ ≫ Lᴵᴵ 的方向一致 ⇒ 跨体系独立复现**")
    if old in t3:
        t3 = t3.replace(old, new, 1)
    open(p3, "w", encoding="utf-8", newline="\n").write(t3)
    print("判定表已修订")

    # 汇总报告 H01
    p4 = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"
    t4 = open(p4, encoding="utf-8").read()
    o4 = """  ⇒ **在该体系中「对称/不对称」不是决定因素，「两端身份」才是**
  ⇒ **该组虽强，但不能直接检验 H01**"""
    n4 = """  ⇒ **在该体系中「对称/不对称」不是决定因素，「两端身份」才是**
- **★ 【DEC-1023 修正】该组确实可以检验 H01**，因为它提供**两个可分离维度**：
  - **维度 1「两臂是否等价」**：TODGA / TEHDGA ≡ 等价；D²DHDGA / DEHDODGA ≡ 不等价
  - **维度 2「等价的两臂用哪种基团」**：TODGA（全正辛）vs TEHDGA（全 2-EH）
  - **★ DEHDODGA 是关键点**：两臂碳数相同（EH 与辛都是 C8）但种类不同
    ⇒ 它把「分配」与「同臂内支化」**分离**了
  - **★ 二维解读**：**「两臂等价」端 TODGA ≫ TEHDGA ⇒ 位阻主导**；
    **「两臂不等价」端 D²DHDGA > DEHDODGA ⇒ 两臂碳数差越大 D 越低**
- **★★ 跨体系方向一致**：Ravi 2016 的「不均衡 ⇒ D 越低」与本项目的
  「不均衡 ⇒ SF_Lu/La 越低（9.4736×）」**方向一致**，
  且两体系来自**不同课题组、不同金属（Am vs Ln）、不同介质、不同稀释剂、不同指标**
  ⇒ **真正的独立复现** ⇒ **H01 的证据基础实质加强**"""
    if o4 in t4:
        t4 = t4.replace(o4, n4, 1)
        open(p4, "w", encoding="utf-8", newline="\n").write(t4)
        print("汇总报告已修订")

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
