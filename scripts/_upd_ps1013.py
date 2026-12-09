#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps1013.py — 把 PE-G20/G21 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : H07 的一对配对曲线与图像提取方法学需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps1013.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   剩余缺口明确为「**改变辛醇含量时三相边界如何移动**」的实测。",
]

NEW = """>   剩余缺口明确为「**改变辛醇含量时三相边界如何移动**」的实测。
>   **㉝ ★ PE-G20/G21：H07 取得一对配对的完整酸度曲线 + 图像提取方法学定案（DEC-1013/1014）**。
>   **★ H07 的判定须重新表述**：H07 的 `new_data_required` 是「matched full curves」，
>   本轮定位到**同批次同条件**的一对：**Lᴵ = Liu 2020 Fig. 2**、
>   **Lᴵᴵ = Liu 2022 Fig. 3**。**两条原文判据**：
>   Lᴵ「**increases firstly, then gradually declines**……saturates at higher HNO₃」
>   （质量作用定律 + NO₃⁻ 盐析）；Lᴵᴵ「**increases and then slightly decreases**……
>   **maximum at about 3.0 M or 4.0 M HNO₃**」（盐析 + H+ 竞争）。
>   **⇒ 形状、机理、平台位置三者一致 ⇒ 在这一对配体上平台未移动 ⇒ H07 原始命题为否定结果**。
>   **★ 限定**：只是一对配体（不能排除更大跨度上会移动）；平台位置相同 ≠ 平台高度相同；
>   两图酸度扫描点集不完全一致（Liu2020 含 5 M，Liu2022 无）。
>   **★ 图像提取方法学定案（八次迭代的代价）**：
>   **① 位图边框检测会把图内标注矩形/图例框/插图边框误认为坐标轴**；
>   **② JPEG 压缩会彻底改变颜色**（黄色标记实测 RGB(213,216,189) 灰白）⇒ **颜色判别不可用**；
>   **③ 曲线与标记连通** ⇒ 连通域法失效；**④ 模板匹配在密集区远距离错配**；
>   **⑤ ★ 最终有效方案：「刻度定位 + 印刷表格值锚定」**
>   （x：刻度短线 ⇒ STEP=124.00 px/M、0 M@92.5 ≡ 左轴 91、自洽差 1.5 px；
>   y：六个十倍程标签 ⇒ 残差 0.0178；3 M 锚点 13/14 命中、**回归残差 0.0287 log**，
>   独立于刻度标定地验证了 Table 1）。
>   **★ 可复用判据：当图中有印刷表格给出同一位置的值时，应当用「刻度定位 + 表格值锚定」，
>   而不是尝试从像素中识别对象。**"""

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
    for old, new in (("已到 **DEC-1012**", "已到 **DEC-1014**"),
                     ("2026-12-04 08:15 更新", "2026-12-04 09:10 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
