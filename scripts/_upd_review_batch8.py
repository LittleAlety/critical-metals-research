#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_batch8.py — 同步汇总报告的 H03/H02 条目（PE-G10）
============================================================
CALIBER_CARD
  C  Context      : Ravi 2016 的 C/O 比对照实验对 H03 构成反例，H02 获得外部解法示范。
  A  Assumption   : 各条目锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条目同步
  R  Reproduce    : python scripts/_upd_review_batch8.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

FIXES = [
    # H03
    ("""- **缺口精确化**：需要**同一套 DGA** 上同时有**水溶解度**与**分离因子**的配对测量""",
     """- **缺口精确化**：需要**同一套 DGA** 上同时有**水溶解度**与**分离因子**的配对测量
- **★ 2026-12-04 PE-G10：已有反例 —— 亲脂性不足以决定选择性**
  Ravi et al. 2016（*Sep. Sci. Technol.* 51(1), `10.1080/01496395.2015.1085874`）做了
  **「相同 C/O 比」对照实验**：**5 个 DGA 是结构同分异构体**（TODGA、D²DHDGA、DEHDODGA、
  DBD³DGA、TEHDGA），分子式相同 ⇒ **C/O 比完全相同 ⇒ 亲脂性被严格控制**，
  但 **D_Am 排序为 TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA**，
  原文称「**the third phase formation behavior and extractions … are significantly different**」
  ⇒ **亲脂性（以 C/O 比度量）不足以决定萃取行为/选择性**
  - **★ 判定依据性质性改变**：从「无证据」变为「**已有反例排除『亲脂性主导』的简单解释**」
  - **★ 表述须修正**：不是「亲脂性 vs 位阻」的二选一，而是「**烷基的具体结构**」
    （支化位置 / 链长 / 两端组合）——与 DEC-956/957、DEC-972 一致"""),
    # H02
    ("""- **★ 下一线索**：Swami 的序列含 **C10**，恰补本项目缺的那个点""",
     """- **★ 下一线索**：Swami 的序列含 **C10**，恰补本项目缺的那个点
- **★ 2026-12-04 PE-G10：外部「解法示范」** —— Ravi 2016 在**同 C/O 比**下
  同时隔离了两个变量：
  - **支化**：DEHDODGA（2-乙基己基+辛基，不对称+支化）vs TODGA（对称正构）
    vs TEHDGA（对称支化）
  - **链长**：**同为正构时** TODGA > D²DHDGA > DBD³DGA
  ⇒ **★ 这正是本项目 H02「支化与链长不可分离」困境的外部解法示范**：
  **用同分异构（同 C/O 比）而非不同分子式的配体来隔离变量**"""),
]


def main():
    txt = open(PATH, encoding="utf-8").read()
    n = 0
    for old, new in FIXES:
        if old in txt:
            txt = txt.replace(old, new, 1)
            n += 1
        else:
            print("[跳过] %s" % old.split("\n")[0][:44])
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("已更新 %d/%d" % (n, len(FIXES)))
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
