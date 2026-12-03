#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps962.py — 把 PE-G03/G04 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : 沿参考文献链找到 3 篇关键文献（Swami 2018 / Tokheim 2020 / Sasaki 2015），
                    需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps962.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 方法学（DEC-961）**：Python 推导式中误用外层残留变量名会**静默**产生错误输出",
]

NEW = """>   **⑲ ★ PE-G03/G04：沿参考文献链找到 3 篇关键文献（DEC-962~967）**。
>   **① Swami 2018（IECR，`10.1021/acs.iecr.8b02396`，含 Nd(III)）**：
>   **H12 聚集非单调在镧系体系中的直接机制证据** —— 同一链长序列（C6/C8/C10/C12）上
>   **自聚集 THDGA<TODGA<TDDGA<TDdDGA**（短链更强），
>   而**载 Nd/酸后聚集尺寸 TDdDGA<TDDGA<TODGA<THDGA**（短链**更大**），
>   **方向完全相反** ⇒ **聚集行为不是链长的单调函数**。
>   另补上**镧系三相数据 10 条**（含 4 处有据的「未观察到三相」）。
>   **② Tokheim 2020（`10.1007/s10967-020-07368-2`，不对称 DGA ×6）**：
>   Table 1 给出三个不对称配体的 **D_Eu 酸度序列**（L2）；
>   Figure 8 的**酸度依赖斜率随酰胺环 1.9→2.7→5.9**（仅酰胺环不同）
>   ⇒ **★ H07 的表述需修正：表观斜率 >1 意味其本身含聚集贡献，
>   「n = 配位数」在高酸度下不成立**。
>   **③ Sasaki 2015（`10.1080/07366299.2015.1087209`）**：同一批 DGA 上同时测
>   **水/有机相溶解度**与**镧系分配比** ⇒ **H03/H17 的理想文献**（尚未逐格提取）。
>   **★ 口径纪律再次生效**：三篇与本项目**四项口径全不同**（有机相含辛醇/仅 Eu/
>   酸度区间/配体链长）⇒ **均只作独立参照，不并入主数据集**。
>   **★ 证据等级分层**：印刷表格 = L2；图内拟合方程 = L1；原文结论段的排序 = L2。
>   **★ 方法学（DEC-961）**：Python 推导式中误用外层残留变量名会**静默**产生错误输出"""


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
    for old, new in (("已到 **DEC-961**", "已到 **DEC-967**"),
                     ("2026-12-04 03:45 更新", "2026-12-04 04:00 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
