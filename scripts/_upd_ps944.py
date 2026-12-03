#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps944.py — 把 DEC-944 的发现写入 PROJECT_STATE.md
=========================================================
CALIBER_CARD
  C  Context      : OSTI 检索的发现（ORNL 界面自组装论文）与三路检索的负面结论
                    需要进 PROJECT_STATE 的当前状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本替换；反引号在 shell 中需转义，故用独立脚本。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 替换成功
  R  Reproduce    : python scripts/_upd_ps944.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 给后续的核心建议：优先寻找「表格形式」或「图内印制方程」的数据，**",
    ">   **⇒ 下一步应该找新的表格数据源，而不是继续挖这四篇 PDF。**",
    ">   **⇒ PLAN D 的核心建议：优先寻找「表格形式」或「图内印制方程」的数据，**",
]

NEW = """>   **★ 给后续的核心建议：优先寻找「表格形式」或「图内印制方程」的数据，**
>   **而不是尝试数字化密集曲线图** —— 本轮四条数字化路径全部失败，
>   而最成功的产出（28 条方程）恰恰是**不需要数字化**的那部分。
>   **⑮ ★ 缺口检索已做到尽头（DEC-943/944）**：稀释剂方向经 **Crossref（10/10 查询、285 条）**
>   + **OSTI.gov（作者接受版本库）+ PMC** 三路检索，找到 2 条标题直接命中的 2025 文献
>   （镧系+相改性剂 / 稀释剂+聚集），但**均无 OA 且 OSTI 未收录** ⇒
>   **「稀释剂对 Lu/La 选择性」的缺口确认无可获取文献可补**
>   （负面结论已写入 PLAN C §7.2 与台账 C424）。
>   **★ 但同批检索找到一篇 ORNL 的 CC BY 4.0 开放获取论文**：
>   `10.1021/acs.jpcb.6c03936`（*J. Phys. Chem. B* 2026, 130, 11002–11010）——用
>   **SFG 振动光谱 + X 射线散射**证明**轻稀土 La–Dy 界面有序单层、重稀土 Er–Lu 界面更无序**，
>   明确「**界面组织是控制镧系萃取化学的关键因素**」
>   ⇒ **为本项目补上了长期缺失的「机制层」文献支撑**（体系为 HDEHP，仅作机制类比，不外推数值）。"""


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
    txt = txt.replace("已到 **DEC-943**", "已到 **DEC-944**", 1)
    txt = txt.replace("已到 **DEC-942**", "已到 **DEC-944**", 1)
    txt = txt.replace("2026-12-03 23:12 更新", "2026-12-03 23:45 更新", 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新（DEC-944 锚点命中）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
