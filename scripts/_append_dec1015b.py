#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1015b.py — 修订 C487 / C489 / C490 三条台账（同样含错误前提）
============================================================
CALIBER_CARD
  C  Context      : DEC-1015 撤销后，C487（matched 三点序列）、C489（matched 性核对）、
                    C490（H15 子主张定级）三条台账均含已失效的前提，必须同步修订。
  A  Assumption   : 纯文本替换（就地改写这三行）。
  L  Limitation   : 纯文本。
  I  Input        : EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条台账状态修订完成
  R  Reproduce    : python scripts/_append_dec1015b.py
"""
import re


def main():
    p = "EVIDENCE_LEDGER.md"
    t = open(p, encoding="utf-8").read()
    n = 0

    old487 = "| C487 | ★ 真正 matched 的三点序列（同一取代基集合 2×Me+2×n-C8，仅分配方式不同）：配体 9（完全均衡）/ 10（中度）/ 3（最大不均衡） | OBSERVED（印刷表格，L2） |"
    if old487 in t:
        t = t.replace(old487,
                      "| C487 | ⚠ **【已撤销 · DEC-1015】** 原记「真正 matched 的三点序列"
                      "（同一取代基集合 2×Me+2×n-C8，仅分配方式不同）：配体 9/10/3」"
                      "——**核查后不成立**：三者总取代基组成互不相同"
                      "（3 = Me×1+Oct×1；9 = Me×2+Oct×2；10 = Me×1+Oct×2）"
                      "⇒ **不存在该三点序列** | WITHDRAWN（由 DEC-1015 撤销） |", 1)
        n += 1

    old489 = "| C489 | ★ 三类结构操作的 matched 性核对：链长（完全匹配，4 点，严格单调）、分布不均衡（完全匹配，3 点，非单调）、支化位置（**不匹配**，臂身份同变） | DERIVED（匹配性逐条核对） |"
    if old489 in t:
        t = t.replace(old489,
                      "| C489 | ★ 三类结构操作的 matched 性核对（**按总取代基组成重核 · DEC-1016**）："
                      "**链长**（完全匹配：本项目正构 C4/C6/C8/C12 支化恒 0）、"
                      "**分布不均衡**（**不匹配**：现有文献无同总组成异构体对）、"
                      "**支化位置**（**不匹配**：臂身份同变）| DERIVED（总组成逐条核对） |", 1)
        n += 1

    old490 = "| C490 | ★ H15 三子主张逐项定级：不同变量 SUPPORTED；支化距离独立 SUPPORTED_WEAK（结构性不可达）；效应可能非单调 **SUPPORTED（由 SUPPORTED_WEAK 升级）** | DERIVED（判定） |"
    if old490 in t:
        t = t.replace(old490,
                      "| C490 | ★ H15 三子主张逐项定级（**DEC-1015 修订后**）："
                      "不同变量 **SUPPORTED_WEAK**（依据更换为「各操作效应量级与方向可分」）；"
                      "支化距离独立 **SUPPORTED_WEAK**（结构性不可达）；"
                      "效应可能非单调 **SUPPORTED_WEAK**"
                      "（**升级已撤回**；仅支化位置一例：32→211→97）| DERIVED（判定） |", 1)
        n += 1

    open(p, "w", encoding="utf-8", newline="\n").write(t)
    print("修订 %d 条台账" % n)

    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t, re.M)))
    cgaps = [x for x in range(cids[0], cids[-1] + 1) if x not in cids]
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    for cid in ("C487", "C489", "C490"):
        line = [l for l in t.split("\n") if l.startswith("| %s " % cid)]
        if line:
            print("  %s: %s" % (cid, "已撤销" if "已撤销" in line[0]
                                  else ("已修订" if "修订" in line[0] else "★未改")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
