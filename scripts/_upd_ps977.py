#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps977.py — 把 PE-G07 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Zhao 2026 提供 DMDODGA 的结构/预组织能/ESI-MS/轨道机制，
                    并触发一次「险些误升级」的纠错，需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps977.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    "**凡引用「n = 配位数」必须附带前提声明**（DEC-969 的执行）。",
]

NEW = """**凡引用「n = 配位数」必须附带前提声明**（DEC-969 的执行）。
>   **㉓ ★ PE-G07：Zhao et al. 2026 (NET) —— 测的正是本项目的 LI 配体（DEC-977~979）**。
>   `10.1016/j.net.2025.103927`（*Nuclear Engineering and Technology* 58(2) 103927，
>   **开放获取，从 Koreascience 直接下载**）：**DMDODGA 与 La/Eu/Yb** 的
>   ¹H NMR 滴定 + 发光光谱 + **ESI-MS** + DFT（IGMH/EDA/ETS-NOCV）。
>   **① 键长单调收缩**：O_ether **2.724 → 2.548 → 2.464 Å**（收缩 **0.260 Å**），
>   O_carbonyl 2.507 → 2.396 → 2.316；MBO 平均 0.208 → 0.215 → 0.221（**弱共价**）
>   ⇒ 配位主要经 **O_carbonyl**（与本项目 PC05 一致）。
>   **② 预组织能 381.784 → 378.659 → 364.189 kJ/mol（单调下降）**。
>   **③ ESI-MS：m/z 668/672/685 = [La/Eu/Yb-L3-NO3]²⁺ ⇒ 1:3**（H08 第四条独立路径）。
>   **④ 机制：轻稀土走 5d、重稀土走 4f 成键** ⇒ **H06 的机制层答案**。
>   **★ 原文独立确认「萃取体系中 DMDODGA 与 La 是 2:1」**（ESI-MS 样品制备中转为 3:1）
>   ⇒ 与本项目 n(La)=2.0339、其余≈3 **完全对应** ⇒ **「1:2/1:3 之分是体系依赖的」**。
>   **★★★ 但本轮触发一次「险些误升级」的纠错（DEC-978）**：初看预组织能数值，
>   我一度认为 H05 可升 SUPPORTED_WEAK；**核对假说原始定义后发现不成立** ——
>   H05 问的是「预组织**构象占比**」，所需数据是「**conformer ensembles** + 独立光谱证据」，
>   而预组织能是「配体-金属相互作用能」⇒ **口径不同，不升级**。
>   **★ 教训：「获得了一个名字相近的量」≠「检验了原假说」** ——
>   判定升级前必须逐字引用 `historical_definition` 与 `new_data_required`，
>   并写出「新证据是否逐项覆盖」的对照表。"""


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
    for old, new in (("已到 **DEC-976**", "已到 **DEC-979**"),
                     ("2026-12-04 05:15 更新", "2026-12-04 05:40 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
