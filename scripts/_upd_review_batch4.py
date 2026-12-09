#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_batch4.py — 同步汇总报告的 H03/H08/H17 条目（PE-G04）
============================================================
CALIBER_CARD
  C  Context      : Sasaki 2015 的提取结果影响 H03/H08/H17 三条，汇总报告需同步。
  A  Assumption   : 各条目锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条目同步
  R  Reproduce    : python scripts/_upd_review_batch4.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

FIXES = [
    # H03
    ("""**局限**
- 无新证据；且已知**疏水性维度在这套数据上无变异**（所有配体都是同系 DGA）""",
     """**局限（2026-12-04 PE-G04 更新）**
- **★ 获得两个新维度**（Sasaki 2015）：**水溶解度**（TMDGA/TEDGA 无限溶解 →
  TODGA/TDDGA 0.042 mM，**跨 4+ 个数量级**）与**六种稀释剂的介电常数**
  （NB 35.7 / DCE 10.45 / OC 10.34 / CL 4.9 / TL 2.24 / DD 2.02）及对应 D 排序
  （**NB > DCE > DD > OC > TL > CL**）
- ⇒ **亲脂性/极性成为可测量的连续变量**，而非本项目此前面对的
  「在 LI/LII 上完全相同、无法分离」的困境
- **缺口精确化**：需要**同一套 DGA** 上同时有**水溶解度**与**分离因子**的配对测量"""),
    # H08
    ("""**局限（PLAN D 后新增的削弱证据）**""",
     """**★ 外部支持（2026-12-04 PE-G04）**：Sasaki 2015 明确写道其 M:L 分析
「**assumes that the extractants do not aggregate**… **must await more detailed equilibrium
analysis**」—— 本项目三条独立发现（n 对酸度不敏感、Tokheim 斜率 5.9、Swami 2018 聚集排序相反）
**共同表明该前提在真实体系中不成立** ⇒ 支持本项目「配位数非充分原因」的谨慎判定。
另：原文称 1:1/1:2 稳定于极性溶剂、1:2/1:3/1:4 稳定于非极性溶剂 ⇒ **配位数依赖体系**。

**局限（PLAN D 后新增的削弱证据）**"""),
    # H17
    ("""**局限（2026-12-04 PE-G02 更新）**
- **★ 从「无定量溶解度数据」升级为「有 LOC/CAC 指标定义与 16 行参照表」**：""",
     """**局限（2026-12-04 PE-G04 更新）**
- **★ 再升级：从「有 LOC/CAC 参照表」到「有跨 4 个数量级的定量水溶解度序列」**：
  Sasaki 2015 给出 12 个 DGA 的水溶解度（TMDGA/TEDGA 无限溶解 → TODGA/TDDGA 0.042 mM），
  **且与分配比 D 在同一批配体上测量** ⇒ 这是 H17 需要的**配对数据**
- **局限（2026-12-04 PE-G02 更新）**
- **★ 从「无定量溶解度数据」升级为「有 LOC/CAC 指标定义与 16 行参照表」**："""),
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
