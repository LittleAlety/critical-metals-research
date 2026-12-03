#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps974.py — 把 PE-G06 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Zhao 2025 提供 H01 的机制层解释与 H07 的平台实测，需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps974.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 口径纪律**：Tokheim 只测 Eu、有机相含 5–10% 辛醇、Eq. 5 本身有前提",
]

NEW = """>   **★ 口径纪律**：Tokheim 只测 Eu、有机相含 5–10% 辛醇、Eq. 5 本身有前提
>   ⇒ **只作交叉验证源，不并入主数据集、不进入任何回归**。
>   **㉒ ★ PE-G06：H01 获得首个机制层解释，H07 获得平台实测（DEC-974~976）**。
>   **Zhao et al. 2025**（*Nuclear Engineering and Technology* 57(5) 103379，
>   `10.1016/j.net.2024.103379`，**开放获取 CC BY-NC-ND，从 Koreascience 直接下载**）：
>   **★ 同 Liu2022 课题组，条件与本项目基本一致**（40/60 辛醇/煤油、3 M HNO₃、O:A=1:1）。
>   两个配体只差**支链位置**：**Lᴵ = DMDEHDGA（α-乙基己基）**、
>   **Lᴵᴵ = DMD2EHDGA（β-乙基己基）**。
>   **① 斜率（Fig.6，L1，R²=0.97–0.99）**：12 个值**全部 ≈ 2**（1.76–2.31）
>   ⇒ **与本项目 n(La/Ce/Pr) ≈ 2 一致**；
>   **★ Lᴵᴵ 的 6 个斜率高度整齐（1.76–2.04），而 Lᴵ 的 La 斜率 2.31 明显偏离其余**
>   ⇒ **与本项目「LI 的三个轻稀土 n 各不相同 + LI/LII 在 La–Pr 之间交叉」高度对应**。
>   **② 机制（原文 DFT/ESP/Mulliken）**：支链位置 ⇒ 两端酰胺氧**电荷分布**
>   （α-位相对均匀、β-位不均匀）与 **ESP** ⇒ 轻稀土配位几何 ⇒ 选择性
>   ⇒ **H01 首次获得机制层解释**。
>   **③ H07 获得平台的直接实测**：D_Ln 随 [HNO₃] **先升后降，最优在 3–4 M**
>   ⇒ 平台确实存在，本项目主实验的 3 M 恰在平台上。
>   **④ ★ 同一文献群体的内部张力**：Zhao 2025 正文**直接引用**「有机相与金属离子不聚集」
>   并据此把斜率直接当化学计量；**而 Sasaki 2015 与 Tokheim 2020 各自明确说该前提需
>   更详细的平衡分析** ⇒ **凡引用「n = 配位数」必须附带前提声明**（DEC-969 的执行）。"""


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
    for old, new in (("已到 **DEC-973**", "已到 **DEC-976**"),
                     ("2026-12-04 04:55 更新", "2026-12-04 05:15 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
