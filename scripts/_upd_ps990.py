#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps990.py — 把 PE-G11 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Ravi 2012 的三张表与「选择性排序反转」需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps990.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    "（Ravi 2012、Stamberga 2020、Ravi 2016）。",
]

NEW = """（Ravi 2012、Stamberga 2020、Ravi 2016）。
>   **㉕ ★ PE-G11：Ravi 2012/2013 (JRNC) —— 表述纪律 + modifier-free 路线（DEC-990~992）**。
>   `10.1007/s10967-012-1905-9`（*J. Radioanal. Nucl. Chem.* 295, 1283–1292，BARC 印度；
>   0.03/0.1 M DGA / n-十二烷，**无辛醇、无相改性剂**）。
>   **① Table 3**：**链长↑ ⇒ LOC/CAC 单调↑**（DHDODGA 0.08/3.2 → TODGA 0.18/5.1
>   → D²DODGA 0.20/5.6 → **D³DODGA 0.28/9.3**；三相起始酸度 **4 → 12 M**）
>   ⇒ **用链长替代相改性剂**的完整示范；机制「**链长↑ ⇒ 酰胺羰基质子化↑ ⇒ 极性↑**」
>   （与 DEC-982 相互印证）；**DGA:HNO₃ 化学计量随链长 1:1→1:2→1:3**。
>   **② ★★★ 全项目表述纪律**：**D_Am 的配体排序随配体浓度反转**
>   （0.1 M：D³DODGA<D²DODGA<DHDODGA；**0.03 M：D³DODGA<DHDODGA<D²DODGA**）
>   ⇒ **「结构→选择性」不是单值映射**；**任何「配体 A 优于 B」的陈述必须同时写明
>   配体浓度与酸度**，否则会被同一篇文献的反转数据推翻。
>   **★ 已回溯检查**：本项目核心对照（LI vs LII，9.47×）是在单一固定条件下测得，
>   **该结论仅在该条件下成立** —— 此限定此前未显式写出，现予补上。
>   **③ Fig.5 斜率**：DHDODGA **4** > D²DODGA = D³DODGA **3**
>   ⇒ **n 对「链长」敏感、对「酸度」不敏感**（两个独立维度），
>   与本项目 DEC-950（n 对酸度不敏感）互补。"""


def main():
    txt = open(PATH, encoding="utf-8").read()
    hit = None
    for a in ANCHORS:
        if a in txt:
            hit = a
            break
    if hit is None:
        print("[失败] 锚点未找到", file=sys.stderr)
        return 1
    txt = txt.replace(hit, NEW, 1)
    for old, new in (("已到 **DEC-989**", "已到 **DEC-992**"),
                     ("2026-12-04 04:45 更新", "2026-12-04 05:20 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
