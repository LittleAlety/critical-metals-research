#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_batch9.py — 同步汇总报告的 H08/H12/H14 + 新增「表述纪律」小节
============================================================
CALIBER_CARD
  C  Context      : Ravi 2012 的「选择性排序随浓度反转」是一条**全项目表述纪律**，
                    需写入汇总报告；H08/H12/H14 也需同步。
  A  Assumption   : 各条目锚点唯一。
  L  Limitation   : 纯文本替换 + 追加小节。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条目同步 + 新增小节
  R  Reproduce    : python scripts/_upd_review_batch9.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

FIXES = [
    # H08 —— 加入 n 对链长敏感的维度
    ("""- ★ 极性 vs 非极性溶剂给出不同的 M:L 稳定性（1:1/1:2 vs 1:2/1:3/1:4）⇒ n 依赖体系""",
     """- ★ 极性 vs 非极性溶剂给出不同的 M:L 稳定性（1:1/1:2 vs 1:2/1:3/1:4）⇒ n 依赖体系
- **★ n 对「链长」敏感、对「酸度」不敏感** —— Ravi 2012 Fig.5 的配体浓度依赖斜率：
  **DHDODGA 4 > D²DODGA = D³DODGA 3**（链长↓ ⇒ n↑），
  而本项目 DEC-950 测得 n 对酸度（1/2/3 M）不敏感
  ⇒ **两个互相独立的维度**，「n 是固定物性」被进一步排除"""),
    # H12
    ("""- **★ 新证据（Swami 2020 Table 2，L2）**：在**硝酸萃取**体系中观测到对应的非单调现象 ——
  **TDDGA 在 n-octane/decane/dodecane 均「16 M 无三相」，却在 n-tetradecane 中 CAC=12.7 M**
  ⇒ 「长稀释剂 + 中等链长配体反而最稳定」
- **★ 但仍是硝酸萃取，不是镧系萃取 ⇒ 仅机制类比**
  ⇒ 「聚集非单调」在**镧系**中**仍未被检验**""",
     """- **★ 新证据（Swami 2020 Table 2，L2）**：在**硝酸萃取**体系中观测到对应的非单调现象 ——
  **TDDGA 在 n-octane/decane/dodecane 均「16 M 无三相」，却在 n-tetradecane 中 CAC=12.7 M**
  ⇒ 「长稀释剂 + 中等链长配体反而最稳定」
- **★ 方法学路线（Ravi 2012/2013，modifier-free）**：**链长↑ ⇒ LOC/CAC 单调↑**
  （CAC **3.2 → 9.3 M，2.91×**；三相起始酸度 **4 → 12 M**）
  ⇒ **不用相改性剂也能压住三相**；机制为「链长↑ ⇒ 酰胺羰基**质子化↑** ⇒ 极性↑」
  （与 DEC-982 的质子化机制相互印证）
- **★ 但仍是硝酸萃取，不是镧系萃取 ⇒ 仅机制类比**
  ⇒ 「聚集非单调」在**镧系**中**仍未被检验**"""),
    # H14
    ("""- **★ 仍缺**：镧系体系的三相数据；检测限（DL）仍完全缺失""",
     """- **★ 仍缺**：镧系体系的三相数据；检测限（DL）仍完全缺失
- **★ 方法学路线已获（Ravi 2012/2013）**：**用链长而非相改性剂**来抬高三相阈值
  （CAC 3.2 → 9.3 M；三相起始酸度 4 → 12 M）⇒ **H14 的缺口不是「做不到」，
  而是「本项目尚未做这条测量」**"""),
]

DISCIPLINE = """
---

## 八、★ 一条影响全项目表述的纪律（2026-12-04 PE-G11 新增）

**「结构 → 选择性」不是单值映射：配体的相对优劣会随条件改变。**

Ravi et al. 2012（*J. Radioanal. Nucl. Chem.* 295, 1283）实测：

| 配体浓度 | D_Am(III) 的配体排序 |
|---|---|
| **0.1 M** | D³DODGA < D²DODGA < DHDODGA |
| **0.03 M** | D³DODGA < **DHDODGA** < **D²DODGA** ← **D² 与 DH 交换** |

**⇒ 同样的三个配体，仅改变配体浓度，相对次序就反转。**

**★ 因此，本项目此后所有「配体 A 优于配体 B」的陈述，必须同时写明配体浓度与酸度**，
否则该陈述不成立——可被同一篇文献的反转数据直接推翻。

**★ 这与本项目 PM24 的发现同源**（相改性剂使 Lu/La 从 120 变到 15–21，**8×**）：
**条件是选择性的主导变量，配体身份的排序本身是条件依赖的。**

**★ 已回溯检查本项目现有结论**：本项目的核心对照（LI vs LII，9.47×）是在
**3 M HNO₃ / [L]=0.024 M / 40/60 辛醇-煤油**这一**单一固定条件**下测得的，
**其结论仅在该条件下成立** —— 这一限定此前未显式写出，现予补上。
"""


def main():
    txt = open(PATH, encoding="utf-8").read()
    n = 0
    for old, new in FIXES:
        if old in txt:
            txt = txt.replace(old, new, 1)
            n += 1
        else:
            print("[跳过] %s" % old.split("\n")[0][:44])
    # 追加纪律小节
    if "## 八、★ 一条影响全项目表述的纪律" not in txt:
        txt = txt.rstrip("\n") + "\n" + DISCIPLINE
        n += 1
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("已更新 %d 处" % n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
