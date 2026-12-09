#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps993.py — 把 PE-G12 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Stamberga 2020 是本项目 H01 一直缺的「不对称 DGA × 全镧系 SF」参照，
                    需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps993.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    "与本项目 DEC-950（n 对酸度不敏感）互补。",
]

NEW = """（与本项目 DEC-950（n 对酸度不敏感）互补）。
>   **㉖ ★ PE-G12：Stamberga 2020 (Inorg. Chem.) —— H01 的外部定位与 H03 的原作者支持（DEC-993~996）**。
>   `10.1021/acs.inorgchem.0c02861`（PNNL + 爱达荷国家实验室）：**15 个 DGA × 14 个镧系**
>   （1=TODGA、2=TEHDGA、**3=DMDODGA=本项目 LI**、4–15 为新）、**triplicate**、3 M HCl、
>   Isopar L + 30% Exxal 13，**★ SF_Lu/La = D_Lu/D_La 与本项目同一指标定义**。
>   **① ★ H01 的外部定位**：原文「the reduction of the steric hindrance around the metal center
>   (**DMDODGA < TODGA < TEHDGA**) results in a dramatic increase in the extraction strength」
>   ⇒ **位阻越小结合越强**（甲基 > 辛基 > 2-乙基己基）
>   ⇒ **本项目 LI 正是位阻最小的一端** ⇒ 其高选择性有明确结构基础。
>   **② ★ H03 的原作者支持**：原文自述**亲脂性与位阻是两个相反方向的效应**（缩短链长：
>   位阻↓但相分离↓；支化：相分离改善但靠近氧则位阻↑）
>   ⇒ **是「张力」而非二选一**，完全支持 DEC-988 的表述修正；
>   并给出「**支化位置比支化程度更重要**」。
>   **③ H12**：非单调在**第三个独立体系**出现（Fig.5e/f）
>   ⇒ 「结构/条件 → 结合强度非单调」跨四个体系普遍；
>   但**镧系中直接测得分离因子非单调，本项目仍缺**。
>   **④ H08**：斜率随取代基**尺寸**与**立体位阻**增大而下降
>   ⇒ **n 有第三个驱动维度**（连同酸度、链长共三个）。
>   **★ 边界**：3 M HCl ≠ 本项目 3 M HNO₃，**数值不可直接比较，仅趋势可参照**。"""


def main():
    txt = open(PATH, encoding="utf-8").read()
    hit = None
    for a in ANCHORS:
        if a in txt:
            hit = a
            break
    if hit is None:
        print("[失败] 锚点未找到", file=sys.stderr)
        return 1
    txt = txt.replace(hit, NEW, 1)
    for old, new in (("已到 **DEC-992**", "已到 **DEC-996**"),
                     ("2026-12-04 05:20 更新", "2026-12-04 05:45 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
