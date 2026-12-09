#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
fix_project_state.py — 修正 PROJECT_STATE 中关于 D01 的失效结论
============================================================
CALIBER_CARD
  C  Context      : D01 的预测-搜索法被证伪（DEC-907），但 PROJECT_STATE 仍写着
                    「三方独立收敛 56/57/56」。必须改为如实记录，否则档案失真。
  A  Assumption   : 目标段落文本唯一可定位。
  L  Limitation   : 纯文本替换；若段落已被改动则报错退出。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改该文件
  E  Expectation  : 段落替换成功且断言通过
  R  Reproduce    : python scripts/fix_project_state.py
"""
import sys

PATH = "PROJECT_STATE.md"

OLD = """>   **④ 预测-搜索法**（先用方程预测位置再局部定位）实现**三方独立收敛**：A 56 点 / B 57 点 / Lead 56 点，
>   **p1 与 p2 点数三方完全一致（20/25）**；合格率 12/12、10/12、12/14。**局限**：该方法以方程为输入，**不能独立发现方程错误**。
>   **★ 路径 A 迭代 12 版才达标，根因是「思路方向错」而非「标定不准」**——换方向比调参数有效。"""

NEW = """>   **④ ⚠ 预测-搜索法已被证伪（DEC-907，Lead 自查发现）**：该方法用固定 XS 常量
>   `[-1.9,-1.6,-1.3,-1.15,-0.93]` 假设三个面板的浓度点位置，但实测真实数据点列
>   **对齐率仅 p1 1/5、p2 0/5、p3 1/5**（偏差最大 179 px）⇒ 窗口多数落在**拟合线**上，
>   而 y 又由方程预测 ⇒ **回归得到的就是方程本身，属循环测量**。
>   **⇒ 撤回**：「12/14 通过」「三方独立收敛 56/57/56」「RMS 2.63 px」。
>   **★ 方法学教训（DEC-908）**：当「标准答案」同时被用作「采样依据」时，验证即失效；
>   验收标准必须含「采样位置是否落在真实数据点上」这一独立项。
>   **★ 责任在 Lead**：提供了错误常量与无法发现该缺陷的验收标准。"""


def main():
    txt = open(PATH, encoding="utf-8").read()
    if OLD not in txt:
        print("[失败] 未找到目标段落，可能已被修改", file=sys.stderr)
        return 1
    txt = txt.replace(OLD, NEW)
    txt = txt.replace("已到 **DEC-906**", "已到 **DEC-911**", 1)
    txt = txt.replace("2026-12-03 21:25 更新", "2026-12-03 21:35 更新", 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已修正")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
