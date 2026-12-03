#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_h17.py — 单独更新汇总报告的 H17 条目（空格差异导致上批跳过）
============================================================
CALIBER_CARD
  C  Context      : H17 的锚点与 H14/H12 的相似文本导致批量替换误命中，
                    需用 H17 特有的锚点（末尾「聚集的数据也未拿到」）单独更新。
  A  Assumption   : H17 特有锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H17 条目更新
  R  Reproduce    : python scripts/_upd_review_h17.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

OLD = """**局限**
- **无定量溶解度数据**⇒ 溶解度维度完全空白
- 聚集的数据也未拿到（Kajan 付费墙）"""

NEW = """**局限（2026-12-04 PE-G02 更新）**
- **★ 从「无定量溶解度数据」升级为「有 LOC/CAC 指标定义与 16 行参照表」**：
  LOC（有机相硝酸上限）与 CAC（水相临界浓度）是 DGA 体系描述承载/三相的标准指标，
  今后检验 H17 应报告 LOC/CAC 而非笼统的「溶解度」
- **★ 但仍 NOT_IDENTIFIABLE**：Swami 2020 的表测的是**硝酸萃取**、只有**对称 DGA**，
  **不含本项目的 LI(DMDODGA) 与 LII** ⇒ 镧系的溶解度维度**仍为空白**
- 聚集的其他数据仍未拿到（Kajan 付费墙）"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    if OLD not in txt:
        print("[失败] H17 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(OLD, NEW, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("H17 条目已更新")
