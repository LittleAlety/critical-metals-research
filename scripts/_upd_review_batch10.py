#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_batch10.py — 同步汇总报告的 H01/H03/H12/H08 条目（PE-G12）
============================================================
CALIBER_CARD
  C  Context      : Stamberga 2020 提供了 H01 的外部定位、H03 的原作者支持、
                    H12 的第三体系非单调、H08 的第三维度。
  A  Assumption   : 各条目锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : 四条目同步
  R  Reproduce    : python scripts/_upd_review_batch10.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

FIXES = [
    # H01
    ("""**★ 首次获得机制层解释（2026-12-04 PE-G06，Zhao et al. 2025 NET，开放获取）**""",
     """**★ 外部定位（2026-12-04 PE-G12，Stamberga et al. 2020, *Inorg. Chem.*）**
- 该文给出 **15 个 DGA × 14 个镧系**、**triplicate**、**SF_Lu/La = D_Lu/D_La（与本项目同一指标）**
  的 SAR 研究，**其中配体 3 就是 DMDODGA = 本项目的 LI**
- 原文给出**立体位阻的定量排序**：「the reduction of the steric hindrance around the metal
  center (**DMDODGA < TODGA < TEHDGA**) results in a dramatic increase in the extraction strength」
  ⇒ **位阻越小结合越强**（甲基 > 辛基 > 2-乙基己基）
  ⇒ **★ 本项目 LI 正是位阻最小的一端 ⇒ 其高选择性有明确的结构基础**
- **★ 边界**：介质为 **3 M HCl**（本项目 3 M HNO₃）、有机相为 Isopar L + 30% Exxal 13
  ⇒ **数值不可直接比较，仅趋势可参照**

**★ 首次获得机制层解释（2026-12-04 PE-G06，Zhao et al. 2025 NET，开放获取）**"""),
    # H03
    ("""⇒ **机理是「自由配体浓度」而非「位阻」** ⇒ **位阻不是主导变量**""",
     """⇒ **机理是「自由配体浓度」而非「位阻」** ⇒ **位阻不是主导变量**
- **★ 原作者层面的支持（PE-G12，Stamberga 2020 印刷 p.3）**：原文自己就把两者表述为
  **两个相反方向的效应**——
  缩短链长 ⇒ 位阻↓（萃取效率↑）**但**溶解度/相分离↓；
  支化 ⇒ 分散力↑（相分离改善）**但**若太靠近氧则位阻↑（结合强度↓）
  ⇒ **亲脂性与位阻是「张力」而非二选一** ⇒ 完全支持本条目的表述修正
  ⇒ 并给出「**支化位置比支化程度更重要**」"""),
    # H12
    ("""- **★ 但仍是硝酸萃取，不是镧系萃取 ⇒ 仅机制类比**
  ⇒ 「聚集非单调」在**镧系**中**仍未被检验**""",
     """- **★ 但仍是硝酸萃取，不是镧系萃取 ⇒ 仅机制类比**
  ⇒ 「聚集非单调」在**镧系**中**仍未被检验**
- **★ 第三个独立体系中的非单调（PE-G12，Stamberga 2020 Fig.5e/f，L1）**：
  取代位置序列的 log D_Gd 呈**非单调**：3(2.35) → 4(1.75) → 5(0.9) → 6(1.1)
  与 12(1.6) → 13(0.55) → 14(0.25) → 15(1.1)
  ⇒ **「结构 → 结合强度非单调」已在四个独立体系出现**
  （Swami 2018 镧系 / Swami 2020 硝酸 / Ravi 2012 浓度 / Stamberga 2020 HCl）
  ⇒ **但「镧系中直接测得分离因子的非单调」本项目仍缺**"""),
    # H08
    ("""- **★ n 对「链长」敏感、对「酸度」不敏感** —— Ravi 2012 Fig.5 的配体浓度依赖斜率：""",
     """- **★ n 的第三个驱动维度（PE-G12，Stamberga 2020 Fig.5h/i）**：**斜率随取代基「尺寸」
  增大而下降**、**斜率随「立体位阻」增大而下降** ⇒ **n 由两个可分离的结构因素共同决定**
  ⇒ 连同本项目已知的「对酸度不敏感」「对链长敏感」，**n 至少有三个驱动维度**
- **★ n 对「链长」敏感、对「酸度」不敏感** —— Ravi 2012 Fig.5 的配体浓度依赖斜率："""),
]


def main():
    txt = open(PATH, encoding="utf-8").read()
    n = 0
    for old, new in FIXES:
        if old in txt:
            txt = txt.replace(old, new, 1)
            n += 1
        else:
            print("[跳过] %s" % old.split("\n")[0][:44])
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("已更新 %d/%d" % (n, len(FIXES)))
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
