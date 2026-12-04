#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_h01_final.py — 同步汇总报告的 H01（Figure 2 权威 + 跨体系精确规律）
============================================================
CALIBER_CARD
  C  Context      : H01 的最终形式需同步：结构以 Figure 2 为准，且有跨体系一致结论。
  A  Assumption   : 锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H01 同步
  R  Reproduce    : python scripts/_upd_review_h01_final.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

OLD = """**★★★ 统一的「分配不均衡度」指标与一个结构性发现（2026-12-04 PE-G29）**"""

NEW = """**★★★★ 最终形式（2026-12-04 PE-G30~G35）：以 Figure 2 结构图为准，跨两体系一致**

**★ 关键方法学突破：Figure 2 的结构图是权威，Table 1 的臂写法不可靠**
（配体 3 与配体 9 的 Table 1 写法解析后完全相同，实际结构不同，D_Nd 相差 2410 倍）
⇒ 直接读结构图（`PLAN_E/g33_fig2_structures/`）得到确定的臂分配，
并找到 Stamberga 15 个配体中**唯一**的「同总组成、不同分配」组：

| 配体 | 臂分配（Figure 2） | δ | γ | 体系/指标 | **SF** | **重端 D** |
|---|---|---|---|---|---|---|
| **3 (DMDODGA)** | 每臂 1×Me + 1×Oct（**均衡**）| 0.0000 | 0 | Stamberga / SF_Sm/La | **63** | **482** (D_Nd) |
| **9** | 一端 2×Oct、另一端 2×Me（**最不均衡**）| 0.7778 | 1 | Stamberga / SF_Sm/La | **22** | **0.200** (D_Nd) |
| **Lᴵ (=DMDODGA)** | 每臂 1×Me + 1×Oct（**均衡**）| 0.0000 | 0 | 本项目 / SF_Lu/La | **4825.5714** | **1351.16** (D_Lu) |
| **Lᴵᴵ** | 一端 2×Me、另一端 2×Oct（**最不均衡**）| 0.7778 | 1 | 本项目 / SF_Lu/La | **509.3684** | **193.56** (D_Lu) |

**★★ 跨两独立体系的同向结果**

| 体系 | 金属对 | SF(均衡) | SF(不均衡) | SF 比 | D(均衡) | D(不均衡) | D 比 |
|---|---|---|---|---|---|---|---|
| Stamberga 2020 | Sm/La | 63 | 22 | **2.86×** | 482 | 0.200 | 2410× |
| 本项目 | Lu/La | 4825.5714 | 509.3684 | **9.4736×** | 1351.16 | 193.56 | 6.98× |

**⇒ 精确规律：**
> **「两端取代基分配越不均衡 ⇒ 重端绝对萃取能力下降（D↓），但重端相对于轻端的富集提高（SF↑）」**
> —— 二者**不是相反，而是同时发生且方向可分解**。

**★ ⇒ H01 的原始表述「两端酰胺取代基分布均衡有利重稀土选择性」在方向上得到跨体系支持，
但其精确内容是「**均衡提升的是分离能力（SF），不是萃取能力（D）**」。**
（唯一例外：轻端 D_La 0.28 vs 0.38，量级远小于重端。）

**★ 锚点自洽性**：**Stamberga 配体 3 = DMDODGA = 本项目 Lᴵ** ⇒ 同一配体、同一 δ、同一分配
⇒ 两套数据可在配体层面互认；但因介质/稀释剂不同，**绝对 D 不可比**
（D_La 4.13 vs 0.28，差 14.8 倍）⇒ 只作方向对照（DEC-921）

**★★★ 统一的「分配不均衡度」指标与一个结构性发现（2026-12-04 PE-G29）**"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    if OLD not in txt:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(OLD, NEW, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("H15 条目已更新")
