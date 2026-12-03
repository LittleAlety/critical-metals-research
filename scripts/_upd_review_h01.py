#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_h01.py — 在汇总报告的 H01 条目加入口径澄清（DEC-958）
============================================================
CALIBER_CARD
  C  Context      : PE-G03 发现 H01 的 9.47× 与 H02 的参照对比改的不是同一维度，
                    汇总报告的 H01 条目需加入这一澄清，否则读者可能误以为两者相关。
  A  Assumption   : 目标段落唯一可定位。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H01 条目含口径澄清
  R  Reproduce    : python scripts/_upd_review_h01.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

OLD = """**局限**
- 只有 **1 对配体**（LI/LII）⇒ 无法建立「取代基均衡度 ↔ 选择性」的曲线
- 观察到的是**相关性**，不是因果"""

NEW = """**局限**
- 只有 **1 对配体**（LI/LII）⇒ 无法建立「取代基均衡度 ↔ 选择性」的曲线
- 观察到的是**相关性**，不是因果
- **★ 口径澄清（DEC-958）**：这 9.47× 测的是「**对称 LI（DMDODGA，两端等价）vs 不对称 LII（两端不等价）**」，
  而 Mowafy 的 TODGA vs DMDODGA 改的是「**支化基团大小（甲基↔辛基）而两端仍等价**」——
  **两者改的不是同一维度，不可相减**。
  ⇒ 「同为 DMDODGA 的配体」**不等于**在讨论同一对比；
  ⇒ 反过来说，Mowafy 里「DMDODGA 相对 TODGA 在 Lu/La 上几乎无效应（1.06×）」
  **不能否定**本项目的 9.47×
- **★ 未排除的混淆**：DMDODGA 的两个端都是**甲基**（支化基团的极端值），
  故 9.47× 中可能混有「甲基 ↔ 辛基」这一特殊对比的贡献，
  而不只是「两端取代基不对称」这一泛化概念"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    if OLD not in txt:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(OLD, NEW, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("H01 条目已更新")
