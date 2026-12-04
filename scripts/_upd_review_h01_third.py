#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_h01_third.py — 同步汇总报告的 H01（第三维度发现）
============================================================
CALIBER_CARD
  C  Context      : H01 剩余缺口②已解决，但暴露第三维度，需同步。
  A  Assumption   : 锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H01 同步
  R  Reproduce    : python scripts/_upd_review_h01_third.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

OLD = """**★ 剩余缺口（明确）**：①同一介质下 5 点序列的 **SF**（现只有 Am 的 D，且部分来自图内读数）；
②**δ 与 γ 的主效应分离**（需同总组成内 ≥3 个 δ 点）；③**介质复现**"""

NEW = """**★★★★★ 剩余缺口②已解决，但代价是发现第三个维度（2026-12-04 PE-G39）**

**★ Ravi 2016 自己的 Table 1（结构表，权威）**给出每个配体的 R¹/R²
（并修正本项目此前对 DBD³DGA 的 R¹/R² 顺序记录：实为 **Dodecyl | Butyl**）

**★ 主效应分离检验**（C32H98 同总组成子集内，log10(D_Am) ~ [1, δ, γ]）：

| 配体 | R¹ \| R² | δ | γ | D_Am |
|---|---|---|---|---|
| TODGA | Octyl \| Octyl | 0 | 0 | 5.990 |
| TEHDGA | 2-EH \| 2-EH | 0 | 0 | 0.110 |
| DEHDODGA | 2-EH \| Octyl | 0 | 1 | 1.050 |
| D²DHDGA | Decyl \| Hexyl | 0.25 | 1 | 0.700 |

- **设计矩阵秩 = 3（满秩）⇒ δ 与 γ 的主效应在数学上可分离 ✓**
- 拟合 **log10(D_Am) = −0.0906 − 0.7044·δ + 0.1118·γ** ⇒ **δ↑ ⇒ 绝对萃取变弱**

**★★ 但模型严重失配**：
**TODGA 与 TEHDGA 的 (δ, γ) 完全相同（0, 0），而 D_Am 相差 54.45×**
⇒ 残差 **±0.868 log 单位**（全部点中最大）

**⇒ ★ 「δ（碳数分配）+ γ（身份差异）」两个维度不足以描述同总组成系列。**
**⇒ 缺失的第三维度是「基团的绝对属性（支化程度/位阻）」** ——
它**不是「两臂之间」的差异**，而是分子整体的绝对属性。

**⇒ ★ 修正 DEC-1026 的「两维度」说法为「两相对维度（δ, γ）+ 一绝对维度（基团属性）」。**

**★ 剩余缺口（更新）**：①同一介质下 5 点序列的 **SF**（现只有 Am 的 D，且部分来自图内读数）；
**②介质复现**；**③ 新增：含「绝对基团属性」的三维模型需要更多点**

**★ 剩余缺口（明确）**：①同一介质下 5 点序列的 **SF**（现只有 Am 的 D，且部分来自图内读数）；
②**δ 与 γ 的主效应分离**（需同总组成内 ≥3 个 δ 点）；③**介质复现**"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    if OLD not in txt:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(OLD, NEW, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("H01 条目已更新")
