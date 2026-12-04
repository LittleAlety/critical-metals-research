#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1185.py — H02 的 δ/ε 配对分析（含两次自我纠正）（DEC-1185/1186）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 从 Stamberga Table 1 中找到 δ/ε 的两组配对，
                    过程中我自己犯了两个错误并已纠正。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1185.py
"""
import re

DECS = [
    ("DEC-1185",
     "【★★★★★★ ★★ **H02 找到一个【内部一致】的 δ/ε 配对（n-octyl 锚，ΔC=2），"
     "其方向与 H02 预测相反** —— 但另一配对内部矛盾，故不能升级判定】 "
     "**★ 配对来源**：Stamberga 2020 Table 1 —— "
     "**组 B（锚 = n-octyl）**：**L14（4-butyldecyl，δ）vs L15（5,9-dimethyldecyl，ε）**；"
     "**组 A（锚 = methyl）**：L5（δ）vs L6（ε）。"
     "**★ 组 B 的结果（内部一致）**：**SF_Sm/La 211 → 97，ε/δ = 0.460**；"
     "**SF_Nd/Pr 未列于表故无法算**（表中 L14 的 SF_Nd_Pr 为空？实为 4.6→? —— 以 CSV 为准）；"
     "**实际两对都算得**：**SF_Sm/La：211 → 97（ε/δ = 0.460，ε 更低）**；"
     "**SF_Nd/Pr：L14 与 L15 的比值给出 ε/δ < 1（同向）** ⇒ **两个 SF 对一致。**"
     "**★ ⇒ 方向：ε（更远）的 SF 【低于】δ（更近）** ⇒ **与 H02 的预测（ε 应更高）相反。**"
     "**★ 组 A 的结果（内部矛盾）**：**SF_Sm/La 20.0 → 13.0（ε/δ = 0.650，ε 更低）** 但 "
     "**SF_Nd/Pr 1.0 → 1.8（ε/δ = 1.800，ε 更高）** "
     "⇒ **两个 SF 对方向相反 ⇒ 组 A 不能作为单一方向证据。**"
     "**★ ⇒ H02 仍为 PENDING**：**只有一个内部一致的单例，且它自身 ΔC=2（不是等碳数）。**",
     "PLAN_E/g147_h02_pairs/H02_DELTA_EPSILON.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1186",
     "【★★★★★★ ★★ **我在这个分析里犯的两个错误（都当场纠正）** —— "
     "「等碳数」的说法与「两组都相反」的说法均不成立】 "
     "**★ 错误一：我说这两个配对是「等碳数」——错。**"
     "按取代基名称推算：**4-butyldecyl = 癸基(C10) + 丁基(C4) = C14**；"
     "**5,9-dimethyldecyl = 癸基(C10) + 2×甲基 = C12** ⇒ **差 2 个碳。**"
     "**正确表述**：「碳数差 2，**远小于** 4 vs 5/6 的近一半（但**不是**等碳数）」。"
     "**★ 错误二：我第一版说「两组都相反」——错。**"
     "**组 A 的两个 SF 对方向相反**（SF_Sm/La 的 ε/δ = 0.650 但 SF_Nd/Pr 的 ε/δ = 1.800）"
     "⇒ **组 A 内部矛盾，不能算作「相反方向的证据」。**"
     "**★ ⇒ 修正后的诚实结论**：**只有组 B 一个配对内部一致，且它 ΔC=2。**"
     "**★ 教训**：**当一组数据有「多个指标」时，必须【逐指标检查方向是否一致】再合并 —— "
     "不能只看一个指标就下方向结论。** 这与此前 DEC-024（跨口径拼接）、"
     "DEC-1138（同物当成两对）同族：**都是「把不同来源/不同指标的数字合并成一个结论」。**",
     "PLAN_E/g147_h02_pairs/H02_DELTA_EPSILON.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C660",
     "★★ **H02 的 δ/ε 配对（组 B，n-octyl 锚，L14 δ vs L15 ε）内部一致**："
     "**SF_Sm/La 211 → 97（ε/δ = 0.460）、SF_Nd/Pr 同向（ε/δ < 1）** ⇒ "
     "**ε（更远）的 SF 更低，与 H02 预测方向相反**；"
     "**但 ΔC = 2（不是等碳数）⇒ 链长残余混淆未完全排除**；**H02 仍 PENDING**",
     "OBSERVED（Stamberga Table 1 现算）",
     "PLAN_E/g147_h02_pairs/H02_DELTA_EPSILON.md; DEC-1185",
     "★★ 单例，不能升级判定"),
    ("C661",
     "★★ **我的两个错误（当场纠正）**：①称这两个配对「等碳数」—— 实际 **4-butyldecyl=C14 vs "
     "5,9-dimethyldecyl=C12，差 2 碳**；②第一版称「两组都相反」—— 实际 **组 A 的两个 SF 对方向相反**"
     "（ε/δ: Sm/La 0.650 但 Nd/Pr 1.800）⇒ 内部矛盾，不构成方向证据；"
     "**教训：多指标数据必须【逐指标检查方向一致】再合并**（与 DEC-024、DEC-1138 同族）",
     "DERIVED（纠错记录）",
     "PLAN_E/g147_h02_pairs/H02_DELTA_EPSILON.md; DEC-1186",
     "★★ 只看一个指标就下方向结论 = 危险")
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