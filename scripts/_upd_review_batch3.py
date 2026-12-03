#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_batch3.py — 同步汇总报告的 H04/H12/H14/H17 条目（PE-G02 第三批）
============================================================
CALIBER_CARD
  C  Context      : 汇总报告必须与 DECISIONS/判定表一致，否则会出现两套结论。
  A  Assumption   : 各条目的「局限」段落唯一可定位。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : 四条目同步
  R  Reproduce    : python scripts/_upd_review_batch3.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

FIXES = [
    # H04
    ("""**局限**
- **只有 Nd/Dy 一个指标**单调；Lu/La 与整体斜率**无趋势**
- 是**单调**而非「最优」，所以原假说形式本身可能就是错的
- 需更多链长点才能确定渐近行为""",
     """**局限（2026-12-04 PE-G02 更新）**
- **只有 Nd/Dy 一个指标**单调；Lu/La 与整体斜率**无趋势**
- 是**单调**而非「最优」，所以原假说形式本身可能就是错的
- **★ 交叉检验**：Swami 2020 的独立链长序列（配体 C6/C8/C10）的 **LOC/CAC 单调上升**
  （8.86× / 10.58×），与本项目 SF 的**单调下降**（1.73×）方向相反但同样单调
  ⇒ **两条链上都没有「最优区间」迹象**
- **★ 缺口被精确化**：真正的问题不是「单调 vs 非单调」，而是
  **「只测了 4 个链长点（C4/C6/C8/C12）、只测了 Nd/Dy 一个金属对」**
  （DEC-956 已证明金属对间会符号翻转）
- **★ 下一线索**：Swami 的序列含 **C10**，恰补本项目缺的那个点"""),
    # H12
    ("""**局限**
- ORNL 那篇用 **HDEHP**（酸性磷）不是 DGA ⇒ **机制类比，非直接证据**
- 「聚集非单调」这个具体形式**仍未被检验**""",
     """**局限（2026-12-04 PE-G02 更新）**
- ORNL 那篇用 **HDEHP**（酸性磷）不是 DGA ⇒ **机制类比，非直接证据**
- **★ 新证据（Swami 2020 Table 2，L2）**：在**硝酸萃取**体系中观测到对应的非单调现象 ——
  **TDDGA 在 n-octane/decane/dodecane 均「16 M 无三相」，却在 n-tetradecane 中 CAC=12.7 M**
  ⇒ 「长稀释剂 + 中等链长配体反而最稳定」
- **★ 但仍是硝酸萃取，不是镧系萃取 ⇒ 仅机制类比**
  ⇒ 「聚集非单调」在**镧系**中**仍未被检验**"""),
    # H14
    ("""**局限**
- 仍无本文来源的三相数据
- 检测限（DL）完全缺失""",
     """**局限（2026-12-04 PE-G02 更新）**
- **★ 获得「本文来源的三相数据」**：Swami 2020 Table 2 给出 **16 行**
  LOC/CAC + 三相起始浓度（含 4 处有据的「16 M 无三相」否定）⇒ **证据等级 L2**
- **★ 缺口被精确定位**：本项目 H14 缺的是「**镧系萃取**的三相数据」，
  而**不是**「任何三相数据」——此前把两者混为一谈，是本轮的一个澄清
- **★ 仍缺**：镧系体系的三相数据；检测限（DL）仍完全缺失"""),
    # H17
    ("""**局限**
- **无定量溶解度数据** ⇒ 溶解度维度完全空白
- 聚集的数据也未拿到（Kajan 付费墙）""",
     """**局限（2026-12-04 PE-G02 更新）**
- **★ 从「无定量溶解度数据」升级为「有 LOC/CAC 指标定义与 16 行参照表」**：
  LOC（有机相硝酸上限）与 CAC（水相临界浓度）是 DGA 体系描述承载/三相的标准指标，
  今后检验 H17 应报告 LOC/CAC 而非笼统的「溶解度」
- **★ 但仍 NOT_IDENTIFIABLE**：Swami 的表测的是**硝酸萃取**、只有**对称 DGA**，
  **不含本项目的 LI(DMDODGA) 与 LII** ⇒ 镧系的溶解度维度**仍为空白**
- 聚集的其他数据仍未拿到（Kajan 付费墙）"""),
]


def main():
    txt = open(PATH, encoding="utf-8").read()
    n = 0
    for old, new in FIXES:
        if old in txt:
            txt = txt.replace(old, new, 1)
            n += 1
        else:
            print("[跳过] 锚点未找到：%s" % old.split("\n")[0][:40])
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("已更新 %d/%d 个条目" % (n, len(FIXES)))
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
