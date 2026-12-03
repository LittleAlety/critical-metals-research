#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps1021.py — 把 PE-G26/G27 写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : 「两种不均衡度」的判据需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps1021.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ DEC-1016 的纪律本身仍然完全正确**（必须比较总组成），",
]

NEW = """>   **★ DEC-1016 的纪律本身仍然完全正确**（必须比较总组成），
>   **㊲ ★★ PE-G26/G27：「不均衡度」有两个独立的量 ⇒ H01 的检验设计精确化（DEC-1021/1022）**。
>   **★ Ravi 2016 的同分异构体组审计**：摘要原文的完整名称给出确切臂分配
>   （TODGA = tetraoctyl；**DEHDODGA = N,N-di-2-ethylhexyl-N′,N′-di-octyl**；
>   **D²DHDGA = N,N-di-decyl-N′,N′-di-hexyl**；TEHDGA = tetra-2-ethylhexyl）
>   ⇒ **TODGA / D²DHDGA / DEHDODGA / TEHDGA 的总组成同为 C64H136**
>   ⇒ **构成真正的同分异构体组**（DBD³DGA 单独 C104H216）。
>   实测 D 排序 **TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA**
>   ⇒ **对称且全正构的 TODGA 最好，对称但全支化的 TEHDGA 最差**，三个不对称的居中
>   ⇒ **在该体系中「对称/不对称」不是决定因素，「两端身份」才是**
>   ⇒ **该组虽强，但不能直接检验 H01**。
>   **★ 关键判据：「不均衡度」至少有两个互不相同的量** ——
>   **① 分配不均衡度**（同一组取代基在两端的分布）= **H01 所问**；
>   **② 身份不均衡度**（两端取代基种类的差异）= **Ravi 2016 的对照**。
>   **★ 二者不矛盾，但也不能互相代替** ⇒ H01 的检验必须用「同组成、不同分配」的异构体对。
>   **★ 当前可得的此类对**：本项目 Lᴵ/Lᴵᴵ（唯一含镧系 SF）；
>   Kolesar 的 6 组（**但其 Table 1 只有 D、无 SF/全镧系**）
>   ⇒ **下一步：回 Ravi 22/24/28/31/33/34、Mossand 21/32、Tokheim 28 取数**。
>   **★ 顺带重建了汇总报告的 H01 条目**（清除重复段落与已被撤销的旧表述）。"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    hit = None
    for a in ANCHORS:
        if a in txt:
            hit = a
            break
    if hit is None:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(hit, NEW, 1)
    for old, new in (("已到 **DEC-1020**", "已到 **DEC-1022**"),
                     ("2026-12-04 10:20 更新", "2026-12-04 10:50 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
