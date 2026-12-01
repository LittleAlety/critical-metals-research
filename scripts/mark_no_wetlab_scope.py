# -*- coding: utf-8 -*-
"""给所有「实验设计类」文档加「本项目不做湿实验」声明。

CALIBER_CARD（zip 7 字段）
1. 量: 加声明的文件数（整数）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅计数；每个文件插入后校验声明存在且文件变长。
5. 来源: 用户 2026-12-01 明确说明「我们不做湿实验」。
6. 独立 n: 独立单位 = 文件。
7. 阈值: 合格线 = 目标文件全部带声明。

可复现: python scripts/mark_no_wetlab_scope.py
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BANNER = '''> ## 🔴 范围声明：本项目**不做湿实验**（2026-12-01 用户明确）
>
> **本文档是「若将来有条件做实验时该怎么做」的假设性设计，不是待办事项。**
>
> 本项目性质是**纯数据/计算研究**：数据审计、配对重建、模型训练、可识别性检验、方法学结论。
> **不做湿实验、不做合成、不做采购、不委托第三方。**
>
> 因此本文档里的样品数、批次、成本、预实验、精度要求等，
> **在本项目内不会被执行，也不构成需要用户批准的事项。**
> 见 `outputs/SCOPE_CORRECTION_NO_WET_LAB.md`。

---

'''

MARK = "范围声明：本项目**不做湿实验**"

TARGETS = [
    "outputs/c218/USER_APPROVAL.md",
    "outputs/c218/PRECISION_TEST_SOP.md",
    "outputs/c218/PREREGISTRATION_C218.md",
    "outputs/c218/DESIGN_SPEC_FROM_DATA.md",
    "outputs/c218/DECISION_METRICS_GAP.md",
    "outputs/c218/DOE_PROPOSAL.md",
    "outputs/c218/DECISION_SUMMARY.md",
    "outputs/c218/COST_SAFETY.md",
    "outputs/c218/MATRIX_POWERED_README.md",
    "outputs/c218/STOPPING_RULES.md",
    "outputs/c218/BLINDING_PLAN.md",
]


def main():
    ok = 0
    for rel in TARGETS:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print(f"  [MISS] {rel}")
            continue
        s = io.open(p, encoding="utf-8").read()
        if MARK in s:
            print(f"  [SKIP] {rel}（已有声明）")
            ok += 1
            continue
        before = len(s)
        lines = s.split("\n")
        # 插到第一个标题行之后
        ins = 0
        for i, l in enumerate(lines):
            if l.startswith("# "):
                ins = i + 1
                break
        out = "\n".join(lines[:ins] + ["", BANNER] + lines[ins:])
        io.open(p, "w", encoding="utf-8").write(out)
        after = len(io.open(p, encoding="utf-8").read())
        good = MARK in io.open(p, encoding="utf-8").read() and after > before
        print(f"  [{'OK  ' if good else 'FAIL'}] {rel}  ({before}→{after} B)")
        if good:
            ok += 1
    print(f"\n{ok}/{len(TARGETS)} 已加范围声明")
    return 0 if ok == len(TARGETS) else 1


if __name__ == "__main__":
    sys.exit(main())
