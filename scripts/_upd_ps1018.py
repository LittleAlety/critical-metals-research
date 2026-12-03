#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps1018.py — 把 PE-G25 的审计与 H01 升级写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : 系统性总组成审计 + H01 判定升级，需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps1018.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   ⇒ **H01 的「matched N substitution arrangements」在现有文献中不可得**",
]

NEW = """>   ⇒ **H01 的「matched N substitution arrangements」在现有文献中不可得**
>   （⚠ **该推论已由 DEC-1018 修正**）。
>   **㊱ ★★★ PE-G25：系统性「总组成重核」⇒ ★ H01 判定升级（DEC-1018~1020）**。
>   **★ 审计方法**：按**总 (C,H) 分子式**分组（与命名无关的独立判据），
>   把 Stamberga 15 + Kolesar 16 + 本项目 LI/LII 全部纳入。
>   **★★ 修正了上一轮的一个过度推广**：上一轮只查了 Stamberga 一家，
>   便断言「真正的同分异构体对为零」—— **这是错的**：
>   **① 本项目的 Lᴵ 与 Lᴵᴵ 本身就是真正的同分异构体对**（Liu 2022 原文两处写明
>   「**N,N′-dimethyl-N,N′-dioctyl (Lᴵ)**」与「**N,N-dimethyl-N′,N′-dioctyl (Lᴵᴵ)**」，
>   并自述为「**Two isomeric diglycolamide extractants**」⇒ 总组成同为 **Me×2+Oct×2**，
>   **仅两端分配方式不同**）；**② Kolesar 2024 的 16 个 DGA 含 6 个同分异构体组**
>   （C12H25、C14H30、**C16H34 三者一组**、C18H38、C20H42、C9H20）。
>   **★★ ⇒ H01 的 `new_data_required`（matched N substitution arrangements）**
>   **恰好由本项目的核心对照本身满足**。
>   **★ ⇒ H01 方向性检验通过（DEC-1020）**：较均衡的 Lᴵ vs 最不均衡的 Lᴵᴵ，
>   **LI 优于 LII 的元素 12/14**（仅 La 0.7368、Ce 0.6509 例外）；
>   **SF_Lu/La 4825.5714 vs 509.3684（9.4736×）**；
>   轻稀土段 La–Nd 中位数 **1.2239**、重稀土段 Gd–Lu 中位数 **6.9806**
>   ⇒ **「分布越均衡 ⇒ 重端相对轻端越富集」的方向成立**。
>   **★ 精确表述**：均衡提高的是**重端相对轻端的富集**，**不是所有元素的 D**。
>   **★ H01 判定：PENDING → SUPPORTED_WEAK**（未升 SUPPORTED：只有一对配体、
>   交叉点在 Ce–Pr、仅一个介质）。
>   **★ DEC-1016 的纪律本身仍然完全正确**（必须比较总组成），
>   **被修正的只是那句过度推广的推论**。"""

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
    for old, new in (("已到 **DEC-1017**", "已到 **DEC-1020**"),
                     ("2026-12-04 09:45 更新", "2026-12-04 10:20 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
