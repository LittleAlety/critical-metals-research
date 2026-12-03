#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
fix_state_919.py — 把 DEC-919 的口径修正同步到 PROJECT_STATE 与阶段报告
=====================================================================
CALIBER_CARD
  C  Context      : DEC-919 修正了「n 只能解释选择性 31%」这一关键数字，
                    但 PROJECT_STATE 与阶段报告仍写着旧的定性表述
                    「结构改变几乎不改 n（+0.069）却改选择性 9.47×」。
                    档案必须与最新判定一致。
  A  Assumption   : 目标文本唯一可定位。
  L  Limitation   : 纯文本替换；未找到则报错退出，不静默跳过。
  I  Input        : PROJECT_STATE.md, PLAN_D/PLAN_D_PROGRESS_2026-12-03.md
  B  Bounds       : 就地修改上述两文件
  E  Expectation  : 两处替换成功
  R  Reproduce    : python scripts/fix_state_919.py
"""
import sys

OLD_PS = """>   **⑤ 配位数 14/14 与原文自述吻合**（La/Ce/Pr=1:2，其余=1:3）；**结构改变几乎不改 n（+0.069）却改选择性 9.47×**。"""

NEW_PS = """>   **⑤ 配位数 14/14 与原文自述吻合**（La/Ce/Pr=1:2，其余=1:3）。
>   **★ 口径修正（DEC-919）**：原写「结构改变几乎不改 n（+0.069）却改选择性 9.47×」是**口径混用**
>   （平均值配端点极值）。**同口径重算**：n(Lu)−n(La) 从 1.0282→1.3275，**差 +0.2993**；
>   选择性 9.47× = **0.9765 log 单位** ⇒ **n 只能解释选择性变化的 31%，剩余 69% 需其他解释**
>   （配位几何、内球不对称性、外球结构）。**修正后论证更强**：给出定量解释力上限。
>   **另**：La/Ce/Pr 的 n 差为**负**（−0.19/−0.30/−0.16，对应 LII 的 1:2 物种），
>   故「几乎不改配位数」只适用于中重稀土 11 个。"""

OLD_PR = """  **★ 关键结论**：排除 La/Ce/Pr 后，其余 11 个金属的 n 在 LI vs LII 上平均差仅 +0.069
  ⇒ **结构改变（LI→LII）几乎不改变配位数，主要改变萃取强度**。"""

NEW_PR = """  **★ 关键结论（已按 DEC-919 修正口径）**：排除 La/Ce/Pr 后，其余 11 个金属的 n 平均差 +0.069；
  但**端点口径**下 n(Lu)−n(La) 从 1.0282→1.3275（**差 +0.2993**），
  而选择性 9.47× = **0.9765 log 单位** ⇒ **n 只能解释 31%，剩余 69% 需其他解释**。
  **⇒ 原「几乎不改变配位数」只适用于中重稀土 11 个**；La/Ce/Pr 的 n 差为负（1:2 物种）。"""


def patch(path, old, new, tag):
    try:
        t = open(path, encoding="utf-8").read()
    except OSError as e:
        print("[失败] 读不到 %s: %s" % (path, e), file=sys.stderr)
        return False
    if old not in t:
        print("[失败] %s 中未找到目标段落（%s）" % (path, tag), file=sys.stderr)
        return False
    open(path, "w", encoding="utf-8", newline="\n").write(t.replace(old, new))
    print("[OK] %s 已修正（%s）" % (path, tag))
    return True


def main():
    ok1 = patch("PROJECT_STATE.md", OLD_PS, NEW_PS, "配位数口径")
    ok2 = patch("PLAN_D/PLAN_D_PROGRESS_2026-12-03.md", OLD_PR, NEW_PR, "配位数口径")
    if ok1 and ok2:
        t = open("PROJECT_STATE.md", encoding="utf-8").read()
        t = t.replace("已到 **DEC-918**", "已到 **DEC-921**", 1)
        t = t.replace("已到 **DEC-916**", "已到 **DEC-921**", 1)
        t = t.replace("2026-12-03 21:35 更新", "2026-12-03 22:05 更新", 1)
        open("PROJECT_STATE.md", "w", encoding="utf-8", newline="\n").write(t)
        print("[OK] PROJECT_STATE 时间戳与 DEC 编号已更新")
    return 0 if (ok1 and ok2) else 1


if __name__ == "__main__":
    raise SystemExit(main())
