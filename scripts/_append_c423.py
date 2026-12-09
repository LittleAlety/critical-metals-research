#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_c423.py — 追加台账 C423（OSTI 界面自组装文献）
====================================================
CALIBER_CARD
  C  Context      : DEC-944 的发现需要进台账，才能被下游检索到。
  A  Assumption   : 台账以 C 编号行追加，编号连续。
  L  Limitation   : 纯文本追加。
  I  Input        : EVIDENCE_LEDGER.md
  B  Bounds       : 就地追加
  E  Expectation  : 追加成功且编号连续
  R  Reproduce    : python scripts/_append_c423.py
"""
import re

ROWS = [
    ("C423",
     "★ 界面自组装可作「外球/超分子」机制的文献支撑：轻稀土 La–Dy 界面有序单层、"
     "重稀土 Er–Lu 界面更无序（SFG 振动光谱 + X 射线散射，ORNL，J. Phys. Chem. B 2026）",
     "OBSERVED（全文可得，CC BY 4.0）",
     "PLAN_D/raw/literature/osti_17419961_10.1021_acs.jpcb.6c03936.pdf; DEC-944",
     "原文结论「界面组织是控制镧系萃取化学的关键因素」；"
     "★ 体系为 HDEHP（酸性磷）而非 DGA ⇒ 仅作机制类比，不外推数值"),
    ("C424",
     "两条 2025 年高相关稀释剂文献（10.1080/07366299.2025.2511130；10.1016/j.molliq.2025.128619）"
     "在 Crossref 可检得但 OSTI 无收录、出版商付费墙",
     "OBSERVED（可得性核实）",
     "PLAN_D/raw/literature/osti_exact_check.csv; PLAN_D/raw/literature/diluent_candidates_check.csv; DEC-943; DEC-944",
     "⇒ 「稀释剂对 Lu/La 选择性」缺口经三路检索（Crossref / OSTI / PMC）确认无可获取文献可补"),
]


def main():
    path = "EVIDENCE_LEDGER.md"
    txt = open(path, encoding="utf-8").read()
    add = ""
    for cid, claim, kind, src, note in ROWS:
        add += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    txt = txt.rstrip("\n") + "\n" + add
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    ids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", txt, re.M)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("台账:", len(ids), "C%03d-C%03d" % (ids[0], ids[-1]), "缺口:", gaps if gaps else "无")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
