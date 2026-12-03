#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_plan_c_gap.py — 把 DEC-943 的负面结论写入 PLAN C 缺口表
==========================================================
CALIBER_CARD
  C  Context      : PLAN C 缺口表里的「无定量溶解度」等仍是空白。DEC-943 确认
                    「稀释剂对 Lu/La 选择性」的缺口无法用可获取文献补上，
                    应当作为**明确的负面结论**写入，而不是留作开放缺口。
  A  Assumption   : 目标章节唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_plan_c_gap.py
"""
PATH = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"

ANCHOR = """**⇒ PLAN D 的核心教训**：**「图内印制方程」比「像素数字化」更可靠**——
28 条方程直接给出配位数（斜率），无需数字化；而数字化因原图信息量不足而基本失败。

**⇒ 对后续工作的建议**：**优先寻找「表格形式」或「图内印制方程」的数据**，
而不是尝试数字化密集曲线图。

---"""

NEW = """**⇒ PLAN D 的核心教训**：**「图内印制方程」比「像素数字化」更可靠**——
28 条方程直接给出配位数（斜率），无需数字化；而数字化因原图信息量不足而基本失败。

**⇒ 对后续工作的建议**：**优先寻找「表格形式」或「图内印制方程」的数据**，
而不是尝试数字化密集曲线图。

### 7.2 ★ 缺口处置的最终结论（PLAN D 检索后，DEC-943）

**「稀释剂对 Lu/La 选择性」的缺口已做过确定性检索，结论是：无法用可获取的文献补上。**

检索过程（Crossref，10/10 查询成功，285 条去重）找到 **2 条标题直接命中的 2025 年文献**：

| DOI | 标题要点 | 状态 |
|---|---|---|
| `10.1080/07366299.2025.2511130` | 「The Effect of Diluents **and Phase Modifiers** on **Lanthanide(III) and Actinide(III)** Extraction」（Nobley & Jensen, *Sep. Extr. Ion Exch.* 2025） | 无 PMC、无开放许可 ⇒ **付费墙** |
| `10.1016/j.molliq.2025.128619` | 「Influence of diluents and Hofmeister series on diglycolamide **aggregation**」（Bawankule & Howarter, *J. Mol. Liquids* 2025） | 无 PMC、无开放许可 ⇒ **付费墙** |

**⇒ 应作为明确的负面结论写入判定表**：

> **条件 → 选择性 在「稀释剂」这一维度上，目前只有 Eu/Am 的证据（Kajan 2021，L2 级，23 行配位数 + 46 行热力学），
> 不能外推到 Lu/La。** 该缺口经 Crossref 确定性检索后确认**无可获取的文献可补**，
> 不是「尚未检索」而是「检索后确认受出版商限制」。

**★ 这个负面结论本身有价值**：它把一个开放缺口变成了**有边界的已知限制**，
避免后续重复投入检索。

---"""


def main():
    txt = open(PATH, encoding="utf-8").read()
    if "7.2 ★ 缺口处置的最终结论" in txt:
        print("[跳过] 已存在该节")
        return 0
    if ANCHOR not in txt:
        print("[失败] 未找到锚点")
        return 1
    txt = txt.replace(ANCHOR, NEW)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("已在 PLAN_C_COMPLETION_REPORT.md 插入 §7.2")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
