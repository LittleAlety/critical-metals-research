#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_batch11.py — 同步汇总报告的 H01 条目（结构异构体证据 + 9.47× 的限定）
============================================================
CALIBER_CARD
  C  Context      : Stamberga Table 1 给出 H01 的直接量化，并迫使本项目的 9.47×
                    结论加上「仅限 Lu/La 一对」的限定。汇总报告需同步。
  A  Assumption   : 各条目锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H01 同步 + 全局限定段落
  R  Reproduce    : python scripts/_upd_review_batch11.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

FIX_H01 = ("""**★ 外部定位（2026-12-04 PE-G12，Stamberga et al. 2020, *Inorg. Chem.*）**""",
           """**★★ 最直接的量化（2026-12-04 PE-G13，Stamberga 2020 Table 1，L2，±1σ）**
- **配体 3 (DMDODGA) 与配体 9 是结构同分异构体**：同样的取代基集合，
  只是分配到两端的方式不同
  （3 = N,N′-二甲基 + N,N′-二正辛基；9 = 两端各为「正辛基+甲基」）
- **实测**：D_La 4.13 vs 3.69；**D_Sm 259 vs >3×10³**；**D_Nd 482 vs 70.5**
- 且原文明确「**only 9 formed a third phase**」
- ⇒ **★ 「取代基放在哪一端」能改变数倍至十余倍的 D，并翻转三相行为**
  ⇒ 这把 H01 从「两端是否等价」精确化为「**两端取代基如何分配**」

**★ 外部定位（2026-12-04 PE-G12，Stamberga et al. 2020, *Inorg. Chem.*）**""")

FIX_LIMIT = ("""- **★ 未排除的混淆**：DMDODGA 的两个端都是**甲基**（支化基团的极端值），""",
              """- **★★ 2026-12-04 PE-G13 交叉检验带来的限定（重要）**：
  Stamberga 2020 同体系（3 M HCl）的 **SF_Sm/La = TODGA 90 > DMDODGA 63 > TEHDGA 2.9**
  ⇒ **对称的 TODGA 在 Sm/La 上反而高于不对称的 DMDODGA**
  ⇒ **而本项目的 9.47× 是在 Lu/La 上得的**
  ⇒ **★ 本项目的 9.47× 须明确限定为「Lu/La 这一对」上的结论，不是镧系全体的结论**
  （与 DEC-956「支化效应符号随金属对翻转」完全一致）
- **★ 未排除的混淆**：DMDODGA 的两个端都是**甲基**（支化基团的极端值），""")

FIX_MEDIA = ("""- **★ 边界**：介质为 **3 M HCl**（本项目 3 M HNO₃）、有机相为 Isopar L + 30% Exxal 13
  ⇒ **数值不可直接比较，仅趋势可参照**""",
             """- **★ 边界**：介质为 **3 M HCl**（本项目 3 M HNO₃）、有机相为 Isopar L + 30% Exxal 13
  ⇒ **数值不可直接比较，仅趋势可参照**
- **★ 计划落空（如实记录）**：原计划的「SF_Lu/La 交叉检验」**不可行** ——
  原文 Table 1 **无 D_Lu** ⇒ 无法算 SF_Lu/La，而本项目核心指标正是 SF_Lu/La
  ⇒ **指标不同，不可对照**（DEC-921）""")

FIX_ALL = ("""**★ 已回溯检查本项目现有结论**：本项目的核心对照（LI vs LII，9.47×）是在
**3 M HNO₃ / [L]=0.024 M / 40/60 辛醇-煤油**这一**单一固定条件**下测得的，
**其结论仅在该条件下成立** —— 这一限定此前未显式写出，现予补上。""",
            """**★ 已回溯检查本项目现有结论**：本项目的核心对照（LI vs LII，9.47×）是在
**3 M HNO₃ / [L]=0.024 M / 40/60 辛醇-煤油**这一**单一固定条件**下测得的，
**其结论仅在该条件下成立** —— 这一限定此前未显式写出，现予补上。

**★★ 2026-12-04 PE-G13 再补一条更硬的限定（跨金属对）**：
Stamberga 2020 的同体系数据给出 **SF_Sm/La = TODGA 90 > DMDODGA 63 > TEHDGA 2.9**
⇒ **对称的 TODGA 在 Sm/La 上反而高于不对称的 DMDODGA**，
而本项目在 **Lu/La** 上是不对称的 LI 以 **9.47×** 远高于 LII
⇒ **两者方向相反** ⇒ **本项目的 9.47× 只是「Lu/La 这一对」上的结论**，
**不能推广为「不对称 DGA 对镧系更优」的一般命题**。
**★ 这是本项目对自己最重要的结论所作的一次自我限定。**""")

FIXES = [FIX_H01, FIX_LIMIT, FIX_MEDIA, FIX_ALL]


def main():
    txt = open(PATH, encoding="utf-8").read()
    n = 0
    for old, new in FIXES:
        if old in txt:
            txt = txt.replace(old, new, 1)
            n += 1
        else:
            print("[跳过] %s" % old.split("\n")[0][:50])
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("已更新 %d/%d" % (n, len(FIXES)))
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
