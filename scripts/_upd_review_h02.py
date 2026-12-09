#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_h02.py — 更新 outputs/H01_H17_CONSOLIDATED_REVIEW.md 的 H02 条目
============================================================
CALIBER_CARD
  C  Context      : PE-G03 对 H02 做了因子分解，判定虽未变但依据升级，
                    汇总报告的 H02 条目需同步，否则报告与 DECISIONS 不一致。
  A  Assumption   : 目标段落唯一可定位。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H02 条目与新依据一致
  R  Reproduce    : python scripts/_upd_review_h02.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

OLD = """**局限（这正是降级原因）**
- **「支化」不是单一变量**：C36 全支化几乎无影响（ΔlogD 在 ±0.1 内）、C20 半支化只有 Nd 一个点变 −0.286、C36 半支化系统性 −0.2
- **效应依赖链长**：C4 支化掉 43%，C8 支化只掉 9% ⇒ 存在链长×支化交互
- ⇒ **在现有数据下无法把「支化」分离出来**。需要 C1/C2/C3 系列配体"""

NEW = """**局限（2026-12-04 PE-G03 升级依据）**
- **★ 决定性证据：支化的 ΔlogD 按金属对符号不同** —— DMDODGA 相对 TODGA：
  Nd/Dy **−0.2049**、Sm/Eu **−0.2003**、Eu/Gd **−0.1238**、Lu/La **+0.0062**、Lu/Dy **+0.1039**、La/Nd **+0.3026**
  ⇒ **正 2 / 负 3 / 近零 1** ⇒ 支化**改变选择性曲线的形状而非平移曲线**
  ⇒ **不构成可分离的一维变量**（与 H09「方向随条件翻转 ⇒ 不可归因于结构」同源）
- **★ 「支化」至少含两个因子**：C8 处**同为两端支化**的三配体效应相差 **3.3 倍**
  —— DMDODGA(甲基×2) −0.2049、DIBDODGA(异丁基×2) −0.0628、D2EHDODGA(2-乙基己基×2) −0.0684
  ⇒ 「支化端数」不足以刻画；**支化基团的体积/极性同样在起作用**
- 效应也依赖链长（C4 支化掉 43%，C8 只掉 9%）
- ⇒ **在现有数据下无法把「支化」分离出来**。需要**更多链长的数据点**，且需把「端数」与「基团性质」分开控制"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    if OLD not in txt:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(OLD, NEW, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("H02 条目已更新")
