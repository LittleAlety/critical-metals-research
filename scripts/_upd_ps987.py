#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps987.py — 把 PE-G10 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Ravi 2016 的 C/O 比对照实验对 H03 构成反例，需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps987.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    "**★ 教训：「获得了一个名字相近的量」≠「检验了原假说」**",
]

NEW = """**★ 教训：「获得了一个名字相近的量」≠「检验了原假说」**
>   **㉔ ★ PE-G10：Ravi 2016「相同 C/O 比」对照 ⇒ H03 获得反例（DEC-987~989）**。
>   `10.1080/01496395.2015.1085874`（*Sep. Sci. Technol.* 51(1) 32–40，BARC 印度）：
>   **5 个 DGA 是结构同分异构体**（TODGA、D²DHDGA、DEHDODGA、DBD³DGA、TEHDGA），
>   分子式相同 ⇒ **C/O 比完全相同 ⇒ 亲脂性被严格控制**，但
>   **D_Am 排序 TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA**，
>   原文称「**the third phase formation behavior and extractions … are significantly different**」
>   ⇒ **★ 亲脂性不足以决定萃取行为/选择性**。
>   **★ H03 判定依据性质性改变**：从「无证据」变为「**已有反例排除『亲脂性主导』**」；
>   **表述须修正**：不是「亲脂性 vs 位阻」二选一，而是「**烷基的具体结构**」。
>   **★ H02 获得外部解法示范**：同 C/O 比下同时隔离支化（DEHDODGA vs TODGA vs TEHDGA）
>   与链长（**同为正构时 TODGA > D²DHDGA > DBD³DGA**）
>   ⇒ **用同分异构而非不同分子式的配体来隔离变量**。
>   **★ H01 候选清单已全部定位**：反查 Kolesar 2024 得 **10 篇 DGA 实验数据源 DOI**
>   （含 **Liu 2022 = 本项目 LI/LII 原文**），**已取得 3/10**
>   （Ravi 2012、Stamberga 2020、Ravi 2016）。"""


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
    for old, new in (("已到 **DEC-979**", "已到 **DEC-989**"),
                     ("2026-12-04 04:00 更新", "2026-12-04 04:45 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
