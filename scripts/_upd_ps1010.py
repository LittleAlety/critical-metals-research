#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps1010.py — 把 PE-G19 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Liu2022 的本介质核对、身份精化与两条新判据需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps1010.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 三类操作的 matched 性核对**：链长（完全匹配，4 点，严格单调）、",
]

NEW = """>   **★ 三类操作的 matched 性核对**：链长（完全匹配，4 点，严格单调）、
>   **㉜ ★ PE-G19：Liu 2022 Table 1 本介质核对 + 身份精化 + 两条新判据（DEC-1010~1012）**。
>   **① 逐值核对**：Liu 2022 印刷 Table 1（3 M HNO₃ / 40-60 辛醇-煤油 / O:A=1:1 /
>   [L]=0.024 M / [Ln]=3 mM）的 **28 个 D 值与本项目转录偏差全部 0.0000**；
>   交叉点 **Ce–Pr**、SF_Lu/La 比 **9.4736×** 全部复现。
>   **② ★ 身份精化**：**Liu 2020 全文无印刷的「全镧系 D 值表」**（其 Table 1 = 斜率、
>   Table 2 = 热力学；D 值在图 1/2）；**Liu 2022 的 Table 1 是同一实验的印刷表格版本**
>   （Lᴵ 列标 'Literature: 16' = Liu 2020；**Lᴵᴵ 列亦标 'Previous study'**）
>   ⇒ **不构成独立验证**；且 **9.47× 对照的两个数据点来自同一批次、同一张表**
>   ⇒ 是「**一次实验中的两组配体对比**」⇒ **数值不变，但「经独立实验交叉验证」的表述强度需下调**。
>   **★ 注**：**PC01 审计的 CL-001 已记录此事**（独立批次 = 2，不是 3），
>   本条为**高精度复核与精化**，**不是新发现**。
>   **③ ★ H07 本介质直接实测**：原文「D_Ln increases and then slightly decreases, and the
>   **maximum value of D_Ln appears at about 3.0 M or 4.0 M HNO₃**」（0.5–6 M 范围）；
>   机理为**盐析（NO₃⁻）+ H⁺ 竞争**
>   ⇒ **与本项目「n 对酸度不敏感」相容 ⇒ 平台成因是自由配体浓度/竞争，非配位数变化**
>   ⇒ **H07 的两个要素（平台存在、平台成因）现已齐备**。
>   **④ ★ H14 本体系被直接排除**：原文「**Third phase formation was not observed during all
>   the extraction processes**」⇒ **本项目的 9.47× 不可能是三相伪影**；
>   剩余缺口明确为「**改变辛醇含量时三相边界如何移动**」的实测。"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    hit = None
    for a in ANCHORS:
        if a in txt:
            hit = a
            break
    if hit is None:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(hit, NEW, 1)
    for old, new in (("已到 **DEC-1009**", "已到 **DEC-1012**"),
                     ("2026-12-04 07:50 更新", "2026-12-04 08:15 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
