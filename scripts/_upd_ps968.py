#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps968.py — 把 PE-G04 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Sasaki 2015 的提取结果（含一段关键的原文自我限定）需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps968.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 证据等级分层**：印刷表格 = L2；图内拟合方程 = L1；原文结论段的排序 = L2。",
]

NEW = """>   **★ 证据等级分层**：印刷表格 = L2；图内拟合方程 = L1；原文结论段的排序 = L2。
>   **⑳ ★ PE-G04：Sasaki 2015 逐格提取 —— H17 获得定量溶解度序列，H08 获得外部支持（DEC-968~970）**。
>   **Sasaki et al. 2015**（*SEIX* 33(7), `10.1080/07366299.2015.1087209`，10 个 DGA × 6 种稀释剂）：
>   **① 定量水溶解度（跨 4+ 数量级）**：TMDGA/TEDGA **无限溶解** → TPDGA 57 mM →
>   TBDGA 2.3 → TADGA 0.27 → THDGA 0.11 → TODGA/TDDGA **0.042 mM**；**与 D 值同批配体测量**。
>   **② 六稀释剂介电常数**（NB 35.7 … DD 2.02）与 **D 排序 NB>DCE>DD>OC>TL>CL**
>   ⇒ **亲脂性成为可测连续变量**（H03 的新维度）。
>   **③ 支化的独立对照**：TEHDGA/DMDPDGA（支化/不对称）的 D **明显低于**直链；
>   装载容量 **TDdDGA>TDDGA>TODGA>TEHDGA** ⇒ H02 的第三个独立支化对照。
>   **★★ 最重要的一条（DEC-969）**：原文印刷 p.12 **自我限定** ——
>   「This simplified analysis **assumes that the extractants do not aggregate**…
>   **must await more detailed equilibrium analysis**」。
>   **⇒ 与本项目三条独立发现（n 对酸度不敏感、Tokheim 斜率 5.9、Swami 聚集排序相反）
>   相互印证：「萃取剂不聚集」前提在真实体系中不成立
>   ⇒ **H08 判 SUPPORTED_WEAK 而非 SUPPORTED 的决定获得外部作者自己的支持**。
>   **★ 外部可得性分层**：Sasaki 的镧系 D 绝对值在 Supplemental Table S1（付费墙后），
>   本项目**只采用正文可得的定量部分**，凡涉及 D 绝对值处一律标「不可得」，**未做图读估算**。"""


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
    for old, new in (("已到 **DEC-967**", "已到 **DEC-970**"),
                     ("2026-12-04 04:00 更新", "2026-12-04 04:30 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
