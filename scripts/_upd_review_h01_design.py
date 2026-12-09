#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_h01_design.py — 同步汇总报告的 H01（检验设计精确化 + Ravi 2016 对照）
============================================================
CALIBER_CARD
  C  Context      : H01 的检验设计已精确化（两种「不均衡度」的区分），需同步。
  A  Assumption   : 锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H01 同步
  R  Reproduce    : python scripts/_upd_review_h01_design.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

OLD = """**★ 未升到 SUPPORTED 的理由**"""

NEW = """**★ 检验设计的精确化（2026-12-04 PE-G26/G27）：「不均衡度」有两个独立的量**

| 体系 | 变的是什么 | 分离的维度 | 能否检验 H01 |
|---|---|---|---|
| **本项目 Lᴵ/Lᴵᴵ** | **同一组取代基（Me×2+Oct×2）在两端的分配** | **分配不均衡度** | **能**（SF_Lu/La 9.4736×）|
| **Ravi 2016 的 4 配体组** | **两端的取代基身份**（组成也变）| **身份不均衡度** | **不能** |

**★ Ravi 2016 的同分异构体组**（PE-G26 审计）：**TODGA / D²DHDGA / DEHDODGA / TEHDGA
的总组成同为 C64H136**（摘要原文的完整名称确认了臂分配：N,N-di-2-ethylhexyl-N′,N′-di-octyl 等），
实测 D 排序 **TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA**。

**★ 读法**：**对称且全正构的 TODGA 最好，对称但全支化的 TEHDGA 最差**，三个不对称的居中
⇒ **在该体系中「对称/不对称」不是决定因素，「两端身份」才是**
⇒ **该组虽强，但不能直接检验 H01。**

**★ ⇒ 二者不矛盾，但也不能互相代替。**
**H01 的检验必须用「同组成、不同分配」的异构体对。**
当前可得的此类对：**① 本项目 Lᴵ/Lᴵᴵ**（唯一含镧系 SF）；
**② Kolesar 2024 的 6 组**（C12H25 / C14H30 / **C16H34 三者一组** / C18H38 / C20H42 / C9H20）
—— **但其 Table 1 只有 D，无 SF 与全镧系** ⇒ **需回各自原始文献取数**。

**★ 未升到 SUPPORTED 的理由**"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    if OLD not in txt:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(OLD, NEW, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("H01 条目已更新")
