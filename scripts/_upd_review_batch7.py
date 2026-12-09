#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_batch7.py — 同步汇总报告的 H05/H06/H08 条目（PE-G07）
============================================================
CALIBER_CARD
  C  Context      : Zhao 2026 提供了预组织能（但**不足以升级 H05**，DEC-978）、
                    轨道机制（H06）与 ESI-MS（H08 第四路径）。汇总报告需同步。
  A  Assumption   : 各条目锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条目同步
  R  Reproduce    : python scripts/_upd_review_batch7.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

FIXES = [
    # H05
    ("""**局限**
- **无新构象数据**：没有构象采样、没有自由能面
- PARTIAL_**DESCRIPTIVE** 意味着只有描述性陈述，没有定量检验""",
     """**★ 一次「险些误升级」的纠错（2026-12-04 PE-G07，DEC-978）**
- Zhao et al. 2026 (NET, 开放获取) 给出 **DMDODGA 的预组织能**：
  **381.784 (La) → 378.659 (Eu) → 364.189 (Yb) kJ/mol**（DFT PBE0），随原子序数**单调下降**
- **但不能据此升级**：H05 的原始定义是「配位预组织**构象占比**优于单最低能构象」，
  其所需数据为「**conformer ensembles** and independent spectral evidence」
- **预组织能是「配体调整为预组织构象所需的能量」（配体-金属相互作用能），
  不是「构象集合内部的布居占比」** ⇒ 口径不同 ⇒ **维持 PARTIAL_DESCRIPTIVE**
- **★ 教训**：**获得了一个名字相近的量 ≠ 检验了原假说**。
  判定升级前必须逐字引用 `historical_definition` 与 `new_data_required`，
  并写出「新证据是否逐项覆盖」的对照表

**局限**
- **无新构象数据**：没有构象采样、没有自由能面
- PARTIAL_**DESCRIPTIVE** 意味着只有描述性陈述，没有定量检验"""),
    # H06
    ("""**局限**
- **缺 E_def**（弹性形变能）⇒ 收缩与应变无法分离
- 键长收缩是**相关性**，不能直接归因于选择性""",
     """**★ 机制层答案（2026-12-04 PE-G07，Zhao et al. 2026 NET，开放获取）**
- **轨道机制**：**轻稀土成键主要经 5d 轨道，重稀土主要经 4f 轨道**
  ⇒ 轻稀土对配体几何/预组织更敏感，重稀土的成键不受空间位阻主导 ⇒ 配合物更稳定
- **键长单调收缩**：O_ether 2.724(La) → 2.548(Eu) → 2.464(Yb)，**收缩 0.260 Å**；
  O_carbonyl 2.507 → 2.396 → 2.316（DFT，L2）
- **预组织能单调下降**（381.784 → 378.659 → 364.189 kJ/mol）⇒ 原文机理：
  镧系收缩使离子半径减小、电荷密度升高 ⇒ **配体不再需要大幅构象调整**
- ⇒ **收缩与「配体所需形变量」被联系起来**

**局限**
- **缺 E_def**（弹性形变能）⇒ 收缩与应变**仍未分离**
  （预组织能与形变能相关但**不等同**，不能替代）
- **结构数据为 DFT 计算值**，非晶体学实测；只有 La/Eu/Yb 三个元素
- 键长收缩是**相关性**，不能直接归因于选择性"""),
    # H08
    ("""- ★ 极性 vs 非极性溶剂给出不同的 M:L 稳定性（1:1/1:2 vs 1:2/1:3/1:4）⇒ n 依赖体系""",
     """- ★ 极性 vs 非极性溶剂给出不同的 M:L 稳定性（1:1/1:2 vs 1:2/1:3/1:4）⇒ n 依赖体系
- **★ 第四条独立路径（2026-12-04 PE-G07）**：Zhao et al. 2026 (NET) 的 **ESI-MS 直接测得**
  DMDODGA 与 La/Eu/Yb 的 **1:3**（m/z 668/672/685 = [Ln-L3-NO3]²⁺），
  **且该文独立确认「萃取体系中 DMDODGA 与 La 是 2:1」**
  ⇒ 与本项目 n(La)=2.0339、其余≈3 **完全对应**
  ⇒ **★「1:2/1:3 之分是体系依赖的」**（萃取体系 vs 溶液体系）这一机制获得支持"""),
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
