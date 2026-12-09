#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps1008.py — 把 PE-G18 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : H15 的三点匹配序列与一支升级需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps1008.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    "真正隔离需「同一臂/同一碳数/仅支化点不同」的配体（**目前不存在**）。",
]

NEW = """>   真正隔离需「同一臂/同一碳数/仅支化点不同」的配体（**目前不存在**）。
>   **㉛ ★★ PE-G18：H15 汇总表 → 找到真正 matched 的三点序列，一支升级（DEC-1008/1009）**。
>   **★ 关键发现**：Stamberga 的配体 **9（完全均衡）→ 10（中度）→ 3/DMDODGA（最大不均衡）**
>   的取代基总数**完全相同**（2×甲基 + 2×正辛基），**仅分配方式不同**
>   ⇒ 构成 H15 所要求的「matched structure operation contrast」的**理想三点序列**。
>   **实测（Table 1，L2）**：D_La 3.690/0.340/4.130；D_Sm >3000/23.2/259；
>   SF_Sm/La 22/69/63；**D_Nd 0.200/3.61/482 ⇒ 跨 2410× 且先降后升**。
>   **⇒ ★★ 「分布不均衡」这一操作实测到强烈非单调**（**首次**在分布不均衡上实现，
>   此前只在支化位置上见过）；且**最不均衡的配体 3 反而 D_Nd 最高**。
>   **★ H15 三子主张逐项定级**：不同变量 **SUPPORTED**；支化距离独立 **SUPPORTED_WEAK**
>   （结构性不可达）；**效应可能非单调 SUPPORTED（由 SUPPORTED_WEAK 升级）**。
>   **★ 整体仍 SUPPORTED_WEAK** —— 不可达的子主张不能由另两支补偿。
>   **★ 三类操作的 matched 性核对**：链长（完全匹配，4 点，严格单调）、
>   分布不均衡（完全匹配，3 点，非单调）、支化位置（**不匹配**，臂身份同变）。"""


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
    for old, new in (("已到 **DEC-1007**", "已到 **DEC-1009**"),
                     ("2026-12-04 07:25 更新", "2026-12-04 07:50 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
