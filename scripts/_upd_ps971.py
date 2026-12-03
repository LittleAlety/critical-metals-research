#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps971.py — 把 PE-G05 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Tokheim 2020 的化学计量数据使 H08 证据链达三条独立路径，
                    需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps971.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 外部可得性分层**：Sasaki 的镧系 D 绝对值在 Supplemental Table S1（付费墙后），",
]

NEW = """>   **★ 外部可得性分层**：Sasaki 的镧系 D 绝对值在 Supplemental Table S1（付费墙后），
>   本项目**只采用正文可得的定量部分**，凡涉及 D 绝对值处一律标「不可得」，**未做图读估算**。
>   **㉑ ★ PE-G05：H08 证据链达三条独立路径（DEC-971~973）**。Tokheim 2020 **Table 2**
>   （印刷 p.8，L2）用**配体浓度扫描斜率法**（4 浓度 × ≥3 重复 = **12 点/配体**，
>   [HNO₃]=1.004 M 固定，¹⁵²·¹⁵⁴Eu 示踪，log D 对 log[UDGA] 拟合）测得
>   **n = 2.93–3.36 全部 ≈ 3**：DHpyrDGA 3.10±0.02、DHpipDGA 3.36±0.04、
>   DOpyrDGA 3.21±0.13、DOpipDGA 3.04±0.07、TODGA 2.93±0.01、
>   DHmorDGA 3.13±0.08、DOmorDGA 3.34±0.13；且原文对 TODGA 做了独立确认实验。
>   **★ 至此 n = 3（1:3）有三条独立 L2 路径**：①本项目 28 条图内方程斜率；
>   ②Nd 论文 ESI-MS 直接质谱；③Tokheim 配体浓度扫描斜率法。
>   Eu 的 n：本项目 **3.1106** vs Tokheim **3.04–3.36** ⇒ **一致**。
>   **★ 但仍非 SUPPORTED**：①配位数只解释选择性的 31%（DEC-930）；
>   ②**三条路径都依赖「萃取剂不聚集」这一未验证前提**（Sasaki 与 Tokheim 均自认）。
>   **★ H03 获得反例**：**位阻更小反而 D 更低**（吗啉 vs 哌啶）——
>   原文归因于「Lewis 碱性氧与硝酸成氢键 ⇒ 萃取更多硝酸 ⇒ **自由配体浓度下降**
>   ⇒ 抑制金属分配比」⇒ **机理是自由配体浓度，不是位阻**
>   ⇒ 再次呼应 DEC-946 的**总浓度 vs 自由浓度**口径问题。
>   **★ 口径纪律**：Tokheim 只测 Eu、有机相含 5–10% 辛醇、Eq. 5 本身有前提
>   ⇒ **只作交叉验证源，不并入主数据集、不进入任何回归**。"""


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
    for old, new in (("已到 **DEC-970**", "已到 **DEC-973**"),
                     ("2026-12-04 04:30 更新", "2026-12-04 04:55 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
