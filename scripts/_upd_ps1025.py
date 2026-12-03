#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps1025.py — 把 PE-G29 写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : 统一指标与「碳数均衡≠结构均衡」的结构性发现需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps1025.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 仍不足以升 SUPPORTED**：①体系 A 只有 D 排序、无 SF/全镧系；",
]

NEW = """>   **★ 仍不足以升 SUPPORTED**：①体系 A 只有 D 排序、无 SF/全镧系；
>   **㊴ ★★★ PE-G29：统一的「分配不均衡度」指标 + ★ 一个结构性发现（DEC-1025/1026）**。
>   **★ 指标**：一个 DGA 由「多重集 M（4 个 N-取代基）」+「划分（两臂各 2 个）」定义；
>   **δ = |C₁−C₂|/(C₁+C₂)**（**只依赖两臂碳数分配 ⇒ 跨体系可比**）；
>   **γ = 0/1**（两臂基团种类是否相同，用于分离「分配」与「身份」）。
>   **★ 6 个点**：TODGA(0,0,D 5.99)、TEHDGA(0,0,D 0.11)、DEHDODGA(0,1,D 1.05)、
>   D²DHDGA(0.25,1,D 0.70)、**Lᴵ(0,0,SF 4825.57)**、**Lᴵᴵ(0.78,1,SF 509.37)**。
>   **★★ 结构性发现：「碳数均衡」≠「结构均衡」** ——
>   **δ=0 的四个点响应跨度达 5.99 : 1.05 : 0.11（54×）与 4825.57**
>   ⇒ **「分配」（δ）与「身份」（γ）是两个正交维度，单一标量不足以描述 H01**
>   ⇒ **★ H01 的原始表述「分布均衡」未指明哪个维度，必须细化为"
>   「碳数分配均衡」与「基团身份均衡」两个独立命题**。
>   **★ 两个维度的效应方向与量级不同**：γ=0 侧 **TODGA ≫ TEHDGA（54×）**
>   ⇒ **完全均衡的结构下支化本身就能改变 D 达 54 倍**；
>   δ 增大侧 D²DHDGA < DEHDODGA ⇒ **碳数分配不均衡使 D 下降**；
>   跨体系 Lᴵ > Lᴵᴵ ⇒ **同一 δ 维度上方向一致**。
>   **★ 这也解释了「为什么 H01 还不是 SUPPORTED」：需要至少 2×2 的设计"
>   （δ 两档 × γ 两档）。**"""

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
    for old, new in (("已到 **DEC-1024**", "已到 **DEC-1026**"),
                     ("2026-12-04 11:15 更新", "2026-12-04 11:40 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
