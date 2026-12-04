#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_h01_matrix.py — 同步汇总报告的 H01（7 配体、5 点序列、跨文献锚点）
============================================================
CALIBER_CARD
  C  Context      : H01 的证据矩阵补全至 4 条，需同步。
  A  Assumption   : 锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H01 同步
  R  Reproduce    : python scripts/_upd_review_h01_matrix.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

OLD = """**★★★★ 最终形式（2026-12-04 PE-G30~G35）：以 Figure 2 结构图为准，跨两体系一致**"""

NEW = """**★★★★★ 证据矩阵补全（2026-12-04 PE-G36~G38）：4 条证据全部同向**

**★ Ravi 2016 实际研究了 7 个配体**（本项目此前只记了 5 个，**遗漏 THDGA 与 TDDGA**），
**其中 5 个总组成同为 C32H98**（原文自述「these DGAs are **structural isomers**, having the
same carbon to oxygen ratio」）：

| 配体 | 总组成 | 臂分配 | δ | γ | D_Am (3 M HCl/正十二烷) |
|---|---|---|---|---|---|
| TODGA | octyl×4 | (octyl,octyl)\|(octyl,octyl) | 0 | 0 | 5.99 |
| TEHDGA | 2-EH×4 | (2-EH,2-EH)\|(2-EH,2-EH) | 0 | 0 | 0.11 |
| DEHDODGA | 2-EH×2+octyl×2 | (2-EH,2-EH)\|(octyl,octyl) | 0 | **1** | 1.05 |
| D²DHDGA | decyl×2+hexyl×2 | (decyl,decyl)\|(hexyl,hexyl) | **0.25** | 1 | 0.70 |
| DBD³DGA | butyl×2+dodecyl×2 | (butyl,butyl)\|(dodecyl,dodecyl) | **0.50** | 1 | — |

**⇒ δ×γ 的二维平面被良好覆盖**（δ = 0, 0, 0, 0.25, 0.50 × γ = 0, 0, 1, 1, 1）
⇒ **可用于分离「分配」与「身份」两个维度**
（另 THDGA C24、TDDGA C56 为不同总组成的对称配体，补「链长」维度）

**★ 跨文献锚点**：**Ravi 2016 与 Stamberga 2020 测了同一个 TODGA 与同一个 TEHDGA**
（总组成 + 臂分配均同）⇒ **TODGA 在两体系中均最高**（D_Am 5.99 / SF_Sm/La 90）、
**TEHDGA 均最低**（0.11 / 2）⇒ **排序一致 ✓**
⇒ **一种新的外部验证形式：不要求同条件，只要求排序一致**

**★ 剩余缺口（明确）**：①同一介质下 5 点序列的 **SF**（现只有 Am 的 D，且部分来自图内读数）；
②**δ 与 γ 的主效应分离**（需同总组成内 ≥3 个 δ 点）；③**介质复现**

**★★★★ 最终形式（2026-12-04 PE-G30~G35）：以 Figure 2 结构图为准，跨两体系一致**"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    if OLD not in txt:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(OLD, NEW, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("H01 条目已更新")
