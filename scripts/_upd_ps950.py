#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps950.py — 把 PE-G02 的成果写入 PROJECT_STATE.md
==========================================================
CALIBER_CARD
  C  Context      : PE-G02 通过 scihub 获得 H08 的第三方实验确证，需要写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps950.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   ⇒ **为本项目补上了长期缺失的「机制层」文献支撑**（体系为 HDEHP，仅作机制类比，",
    ">   **⇒ 为本项目补上了长期缺失的「机制层」文献支撑**（体系为 HDEHP，仅作机制类比，不外推数值）。",
]

NEW = """>   ⇒ **为本项目补上了长期缺失的「机制层」文献支撑**（体系为 HDEHP，仅作机制类比，
>   不外推数值）。
>   **⑯ ★ PE-G02：H08 获第三方实验确证（DEC-950~952）**。经 scihub 获得 RSC Adv. 2021, 11, 27969
>   （Nd 论文）全文，**ESI-MS 直接测得 [Nd+3L+NO₃]²⁺（m/z 681.6）⇒ n=3、1:3 化学计量比**；
>   斜率分析在 **1/2/3 M 三个酸度**下分别给出 **2.9678 / 3.0646 / 3.0579**（均≈3）
>   ⇒ **与本项目 28 条图内方程独立得出的 n 完全一致**（H08 支持增强）。
>   **★ 附带结论：n 对酸度不敏感（跨度 <0.1）⇒ 酸度效应不能归因于配位数变化**（对 H07 的新约束）。
>   **★ 同时用解析恒等式（残差 ≡ 2·T·ΔS，12/14 行偏差 ≤0.006）证明 Liu2020 的 ΔG 符号错误**，
>   并纠正一条方法学错误（DEC-952：验证判据必须先确认前提）。"""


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
    for old, new in (("已到 **DEC-931**", "已到 **DEC-952**"),
                     ("2026-12-04 01:50 更新", "2026-12-04 02:50 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
