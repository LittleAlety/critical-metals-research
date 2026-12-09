#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps1003.py — 把统一结论写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : 统一结论是本项目的核心产出之一，须写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps1003.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    "⇒ **H16 原表述过于笼统，须修正为「特定配体对的交叉位置可被实验测定，",
]

NEW = """⇒ **H16 原表述过于笼统，须修正为「特定配体对的交叉位置可被实验测定，
>   但其位置不由对称性单一决定」。**
>   **㉙ ★★★ PE-G15：确立统领性结论 ——「结构 → 选择性」不是函数关系（DEC-1003/1004）**。
>   用 `scripts/pe_g15_consolidate.py` 把**四次独立观察全部现算复现**：
>   **① 符号随金属对翻转**（Mowafy 2014，本复核正3/负3；DEC-956 另一集合正2/负3/近零1
>   ⇒ 两个独立金属对集合都成立）；**② 配体排序随配体浓度反转**（Ravi 2012）；
>   **③ 同一配体对在不同金属对方向相反**（Stamberga SF_Sm/La：TODGA 90 > DMDODGA 63
>   vs 本项目 SF_Lu/La：DMDODGA 4825.57 ≫ LII 509.37）；
>   **④ 交叉位置由具体配体对决定**（异构体对 9vs10 不交叉；非异构体对 1vs9 在 Ce–Pr 交叉）。
>   **★ 统一结论**：**在 DGA 溶剂萃取体系中，「配体结构 → 镧系选择性」不是一个函数关系**；
>   选择性是**多维依赖**的（**金属对 × 配体浓度 × 介质 × 链长 × 支化位置 × 稀释剂**），
>   且**维度之间存在交互作用**（改变一个维度会改变另一维度上的排序）。
>   **★ 边界（防止过度引用）**：**不**意味着「结构无影响」（9.47×、>12× 确实存在）、
>   **不**意味着「无法预测」（固定条件下仍可精确建模）、**不**意味着「所有排序都会翻转」、
>   **四个观察不可合并成定量关系**。
>   **★ 与既有结论相容**：「物种非充分原因（31%）」可推广为
>   「**任何单一结构维度都不足以解释选择性**」；PM24 的「相改性剂 8× 且内球不变」
>   正是「多维依赖」的一个实例。
>   **★ 汇总报告已新增「零之补」核心节**，统领全部 17 个条目。"""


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
    for old, new in (("已到 **DEC-1002**", "已到 **DEC-1004**"),
                     ("2026-12-04 06:35 更新", "2026-12-04 07:00 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
