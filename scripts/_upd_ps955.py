#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps955.py — 把 PE-G02 第二批成果写入 PROJECT_STATE.md
========================================================
CALIBER_CARD
  C  Context      : PE-G02 第二批（Swami 链长×聚集、Ce(IV) 边界）需要进状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps955.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 同时用解析恒等式（残差 ≡ 2·T·ΔS，12/14 行偏差 ≤0.006）证明 Liu2020 的 ΔG 符号错误**，",
]

NEW = """>   **★ 同时用解析恒等式（残差 ≡ 2·T·ΔS，12/14 行偏差 ≤0.006）证明 Liu2020 的 ΔG 符号错误**，
>   **⑰ ★ PE-G02 第二批：链长 × 聚集（DEC-953~955）**。scihub 获 Swami et al.
>   （*J. Mol. Struct.* 2020，BARC 印度，与 Kajan 同组）：**SAXS 测得稀释剂链长 C8→C16
>   ⇒ 聚集峰位 4.5 → 13 nm（2.89×，单调）**；原文给出**第三相「链长反向匹配」判据**
>   （短链 DGA + 长链烷烃 ⇒ 更早三相）与 **LOC/CAC 标准定义**。
>   **★ 但四个假说判定全部维持不变**（H02/H12/H17 仍 NOT_IDENTIFIABLE、H14 仍 PENDING）：
>   本文献给的是**方法学路线（SAXS + LOC/CAC）**，不是判定证据。
>   **★ 口径纪律**：Swami 是「稀释剂链长→聚集尺寸」，本项目是「配体链长→SF」，
>   **变量/响应/体系三者皆不同，数值不可直接比较**（DEC-921）。
>   **★ 证据等级**：聚集峰位为读图估值（L1，±0.5 nm），非原文表格数（L2）。"""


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
    for old, new in (("已到 **DEC-952**", "已到 **DEC-955**"),
                     ("2026-12-04 02:50 更新", "2026-12-04 03:15 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
