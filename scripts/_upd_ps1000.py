#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps1000.py — 把 PE-G14 的成果写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : 首次像素级图像提取 + H16 的负面结果，需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps1000.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    "⇒ **跨介质比值 1.84**。",
]

NEW = """⇒ **跨介质比值 1.84**。
>   **㉘ ★ PE-G14：首次像素级图像数据提取 + H16 的负面结果（DEC-1000~1002）**。
>   **★ 工具能力更新**：**PyMuPDF（fitz）在本环境现已可用** ——
>   DEC-881 记录的「无 fitz/PyMuPDF/pdftoppm/gs/mutool」**已过期**（运行环境更新），
>   **图像级数据提取从此可行**（此前只能渲染整页再目视）。
>   **★ 方法链**：PyMuPDF 300 dpi 渲染 → ACS 图例色分割 → x 元素位聚类 →
>   簇心/局部密集峰 → **用印刷 Table 1 已知值反标定 y 轴** → 输出。
>   **★ 自校验机制实际生效**：v1 全配体统一提取时最大偏差 **2.13 log 单位 ⇒ 脚本拒绝输出**；
>   诊断出「配体 3（灰色）与灰度文字/误差棒同色，y 跨度 567 px」⇒ 改**分治**
>   （干净配体反标定 + 配体 3 用期望位置密集峰）⇒ **配体 1/9/10 全部通过
>   （最大偏差 0.037）**，**配体 3 仍不通过 ⇒ 如实排除**。
>   **★ 提取教训**：抗锯齿会摧毁「最近纯色」分割的前提（橙红叉号纯色像素仅 15 个/全图）
>   ⇒ 细笔画必须用**色相规则**；且**必须先检查「提取点数是否与图面合理预期相符」**
>   （4 vs 13），否则会把严重欠提取当成结果。
>   **★★ H16 的负面结果与表述修正**：H16 的 `new_data_required` 正是
>   「crossover interval in **independent isomer pairs**」⇒ 用异构体对 **9 vs 10** 检验：
>   **La→Sm 全程不交叉**（差值恒正）；而**非**异构体对的 TODGA(1) vs 9
>   反而在 **La–Ce 交叉**；本项目 LI vs LII 在 **Ce–Pr 交叉**
>   ⇒ **★ 交叉位置由「具体配体对」决定，而非由对称性决定**
>   ⇒ **H16 原表述过于笼统，须修正为「特定配体对的交叉位置可被实验测定，
>   但其位置不由对称性单一决定」。**"""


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
    for old, new in (("已到 **DEC-999**", "已到 **DEC-1002**"),
                     ("2026-12-04 06:10 更新", "2026-12-04 06:35 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
