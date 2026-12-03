#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_c422.py — 追加台账 C422（稀释剂检索的负面结论）
======================================================
CALIBER_CARD
  C  Context      : DEC-943 的负面结论需要进台账，才能被下游检索到。
  A  Assumption   : 台账以 C 编号行追加，编号连续。
  L  Limitation   : 纯文本追加。
  I  Input        : EVIDENCE_LEDGER.md
  B  Bounds       : 就地追加
  E  Expectation  : 追加成功且编号连续
  R  Reproduce    : python scripts/_append_c422.py
"""
import re

ROWS = [
    ("C422",
     "★ 稀释剂效应文献的确定性检索：Crossref 10/10 查询成功、285 条去重，"
     "找到 2 条标题直接命中的 2025 文献（10.1080/07366299.2025.2511130 镧系+相改性剂；"
     "10.1016/j.molliq.2025.128619 聚集角度），但均无 PMC/开放许可 ⇒ 不可得",
     "OBSERVED（检索）",
     "PLAN_D/raw/literature/diluent_candidates_check.csv; PLAN_D/raw/literature/diluent_lit_search.csv; DEC-943",
     "⇒ 「稀释剂对 Lu/La 选择性」缺口经检索确认**无可获取文献可补**；"
     "应作为明确负面结论而非开放缺口（条件 → 选择性在稀释剂维度只有 Eu/Am 证据）"),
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
