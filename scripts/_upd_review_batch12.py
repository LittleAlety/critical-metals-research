#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_batch12.py — 同步汇总报告的 H16 条目（表述修正 + 负面结果）
============================================================
CALIBER_CARD
  C  Context      : H16 获得一个明确的负面结果并需要表述修正，汇总报告必须同步。
  A  Assumption   : 锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H16 同步
  R  Reproduce    : python scripts/_upd_review_batch12.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

OLD = """**局限**
- 只有 **1 对配体**（LI/LII）⇒ 无法建立「取代基均衡度 ↔ 选择性」的曲线"""

NEW = """**★ 表述修正与一个明确的负面结果（2026-12-04 PE-G14）**

**★ 原表述「配体结构决定镧系选择性曲线的交叉位置」过于笼统。**

用**像素级图像数据提取**（PyMuPDF 渲染 + 颜色分割 + 局部密集峰 + Table 1 反标定，
**自校验最大偏差 0.037 log 单位**）测得 Stamberga 2020 Figure 4d 的两个结构异构体对：

| 元素 | logSF(配体9/La) | logSF(配体10/La) |
|---|---|---|
| La | 0.000 | 0.000 |
| Ce | 0.376 | 0.282 |
| Pr | 0.753 | 0.718 |
| Nd | 1.223 | 0.965 |
| Sm | 2.835 | 1.682 |

- **异构体对 9 vs 10**：差值**全程为正 ⇒ 不交叉**
- **非异构体对 TODGA(1) vs 9**：反而在 **La–Ce 之间交叉**
- **本项目 LI vs LII**：在 **Ce–Pr 之间交叉**

**⇒ ★ 交叉位置由「具体配体对」决定，而非由「对称性 vs 不对称」决定。**
**更准确的表述**：*特定配体对的交叉位置可被实验测定，但其位置不由对称性单一决定。*

**局限**
- 只有 **1 对配体**（LI/LII）⇒ 无法建立「取代基均衡度 ↔ 选择性」的曲线"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    if OLD not in txt:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(OLD, NEW, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("H16 条目已更新")
