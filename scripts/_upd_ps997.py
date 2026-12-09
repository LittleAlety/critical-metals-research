#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps997.py — 把 PE-G13 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Stamberga Table 1 的交叉检验得到对本项目最重要结论的一次自我限定，
                    需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps997.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    "**★ 边界**：3 M HCl ≠ 本项目 3 M HNO₃，**数值不可直接比较，仅趋势可参照**。",
]

NEW = """**★ 边界**：3 M HCl ≠ 本项目 3 M HNO₃，**数值不可直接比较，仅趋势可参照**。
>   **㉗ ★★★ PE-G13：Stamberga Table 1 全表录入 + 对本项目最重要结论的一次自我限定（DEC-997~999）**。
>   15 个 DGA 的 D_La/D_Sm/SF_Sm/La/D_Pr/D_Nd/SF_Nd/Pr **全表逐格读取（印刷表格，L2，±1σ）**。
>   **① ★ H01 最直接的量化**：**配体 3 (DMDODGA) 与配体 9 是结构同分异构体**
>   （同样的取代基集合、分配方式不同）—— **D_Sm 259 vs >3×10³、D_Nd 482 vs 70.5**，
>   且**只有配体 9 形成三相** ⇒ **「取代基放在哪一端」是决定性变量**
>   ⇒ H01 从「两端是否等价」精确化为「**两端取代基如何分配**」。
>   **② ★★ 本项目 9.47× 的重要限定（自我纠错）**：Stamberga 同体系
>   **SF_Sm/La = TODGA 90 > DMDODGA 63 > TEHDGA 2.9**
>   ⇒ **对称的 TODGA 在 Sm/La 上反而高于不对称的 DMDODGA**，
>   **而本项目在 Lu/La 上是不对称的 LI 以 9.47× 远高于 LII** ⇒ **两者方向相反**
>   ⇒ **★ 本项目的 9.47× 只是「Lu/La 这一对」上的结论，不能推广为
>   「不对称 DGA 对镧系更优」的一般命题**（与 DEC-956 完全一致）。
>   **③ 一条本项目从未做过的检验**：同配体、同指标定义、不同介质的
>   SF_Sm/La 对照 —— 本项目（3 M HNO₃）**116.04** vs Stamberga（3 M HCl）**63**
>   ⇒ **跨介质比值 1.84**。
>   **④ 计划落空（如实记录）**：原计划的「SF_Lu/La 交叉检验」**不可行** ——
>   原文 Table 1 **无 D_Lu** ⇒ 指标不同，不可对照（DEC-921）。"""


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
    for old, new in (("已到 **DEC-996**", "已到 **DEC-999**"),
                     ("2026-12-04 05:45 更新", "2026-12-04 06:10 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
