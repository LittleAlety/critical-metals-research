#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_batch5.py — 同步汇总报告的 H08/H03 条目（PE-G05）
============================================================
CALIBER_CARD
  C  Context      : Tokheim 2020 的化学计量数据使 H08 证据链达三条独立路径；
                    其反例影响 H03。汇总报告需同步。
  A  Assumption   : 各条目锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条目同步
  R  Reproduce    : python scripts/_upd_review_batch5.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

FIXES = [
    # H08 —— 在「解决了什么」后加入三路径
    ("""- 用 **28 条印制方程**独立于任何数字化得到（L2 级）
- 确认了**物种的化学性质**：醚氧配位弱于酰胺氧（键长 +0.191~0.217 Å、BCP 比 0.583–0.613、IR 位移小，**三法一致 10/10**）；Ln–O 以离子性为主（∇²ρ 全正 30/30）""",
     """- 用 **28 条印制方程**独立于任何数字化得到（L2 级）
- **★ 2026-12-04：证据链已达三条独立路径（均为 L2）**
  - ① 本项目 28 条图内印制方程的斜率
  - ② Nd 论文的 **ESI-MS 直接质谱测定**（[Nd+3L+NO₃]²⁺，m/z 681.6）
  - ③ **Tokheim 2020 的配体浓度扫描斜率法**（每配体 4 浓度 × ≥3 重复 = 12 点，
    n = **2.93–3.36**，全部 ≈ 3，且原文对 TODGA 做了独立确认实验）
  - ⇒ Eu 的 n：本项目 3.1106（Liu2022 图内方程）vs Tokheim 3.04–3.36（斜率法）——**一致**
- 确认了**物种的化学性质**：醚氧配位弱于酰胺氧（键长 +0.191~0.217 Å、BCP 比 0.583–0.613、IR 位移小，**三法一致 10/10**）；Ln–O 以离子性为主（∇²ρ 全正 30/30）"""),
    # H08 —— 局限里补充前提的未验证性
    ("""- ⚠ Kajan 的证据显示 **n 本身是可变量**（换稀释剂 n 跨度 0.96–1.45）⇒ n 不能当固定物性用""",
     """- ⚠ Kajan 的证据显示 **n 本身是可变量**（换稀释剂 n 跨度 0.96–1.45）⇒ n 不能当固定物性用
- **★ 前提的未验证性（2026-12-04）**：Sasaki 2015 明确写道其 M:L 分析
  「**assumes that the extractants do not aggregate**… must await more detailed equilibrium
  analysis」；Tokheim 的 Eq. 5 同样假设「每个配合物含 1 个金属离子」且「忽略水与硝酸的萃取」
  ⇒ **三条路径都建立在这一未被独立验证的前提上**
- ★ 极性 vs 非极性溶剂给出不同的 M:L 稳定性（1:1/1:2 vs 1:2/1:3/1:4）⇒ n 依赖体系"""),
    # H03 —— 加入反例
    ("""- **缺口精确化**：需要**同一套 DGA** 上同时有**水溶解度**与**分离因子**的配对测量""",
     """- **缺口精确化**：需要**同一套 DGA** 上同时有**水溶解度**与**分离因子**的配对测量
- **★ 反例（2026-12-04，Tokheim 2020）**：**位阻更小反而 D 更低** ——
  吗啉环（–NC₄H₈O）比哌啶环位阻更小，原文预期络合更强，
  **实测却小幅下降**；原文归因于「**吗啉的 Lewis 碱性氧与硝酸成氢键 ⇒ 萃取更多硝酸
  ⇒ 自由配体浓度下降 ⇒ 抑制金属分配比**」
  ⇒ **机理是「自由配体浓度」而非「位阻」** ⇒ **位阻不是主导变量**"""),
]


def main():
    txt = open(PATH, encoding="utf-8").read()
    n = 0
    for old, new in FIXES:
        if old in txt:
            txt = txt.replace(old, new, 1)
            n += 1
        else:
            print("[跳过] %s" % old.split("\n")[0][:44])
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("已更新 %d/%d" % (n, len(FIXES)))
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
