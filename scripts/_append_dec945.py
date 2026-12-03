#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec945.py — 记录 H01–H17 整理报告（DEC-945）
====================================================
CALIBER_CARD
  C  Context      : 用户要求整理「各假说分别解决了什么、有什么局限」。
                    该整理必须建立在可复算的数字上，故先建了核实脚本。
  A  Assumption   : 目标段落唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功且编号连续
  R  Reproduce    : python scripts/_append_dec945.py
"""
import re

DEC = (
    "DEC-945",
    "【★★★★★ H01–H17 假设总整理已出，并经 23 项数字全量核实】 "
    "产出 `outputs/H01_H17_CONSOLIDATED_REVIEW.md`：逐假说写「解决了什么 / 局限在哪」，"
    "并归纳出**三条横向结论**与**三个方法学陷阱**。"
    "**★ 三层统一结论**：**选择性的主变量是「条件」而不是「结构」，更不是「物种」**——"
    "条件影响（浓度 11.5–21.3×、相改性剂 8×、稀释剂 n 跨度 0.96–1.45）普遍强于结构影响（9.47×），"
    "而物种只解释约 31%。"
    "**★ 最重要的否定性结论**：「结构 → 选择性」这条链**断在中间**——"
    "结构确实改选择性（同条件绝对 D 对照 9.47×），但 **12 个 2D 描述符中 10 个零信息或不可区分**，"
    "能区分的 2 个相对变化仅 4.7%/13.7% 而选择性变化 847%（差 1–2 个数量级），"
    "**配位数又只解释 31%** ⇒ **缺失的那 69% 在本数据集里没有对应的可测量**。"
    "**★ 明确区分「不可识别」与「未检验」**：6 个 NOT_IDENTIFIABLE（证据在付费墙后或变量无法分离）"
    "vs 8 个 PENDING（只是还没做）——这决定了「再努力一次」还是「换数据源」。"
    "**★ 记录三个方法学陷阱**：循环测量（D01 三条路径自报 12/10/12 通过、三重自检实为 1/2/3）、"
    "口径混用（n 差用平均 vs 选择性用端点、「7/7」未分级、报告滞后于数据）、"
    "以及「不可识别 ≠ 未检验」。"
    "**★ 数字核实**：新建 `scripts/pd_verify_review_numbers.py`，**23 项关键数字全部现算复核，"
    "0 项不符**（选择性 9.4736、端点 n 差 0.2993、解释力 30.65%、浓度影响 11.51/21.26×、"
    "重合对判读、热力学总表 88 行 TRUE73/FALSE14/CONDITIONAL1）",
    "outputs/H01_H17_CONSOLIDATED_REVIEW.md",
    "★★★★★ 已记录（2026-12-03）",
)


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    dec, body, src, status = DEC
    entry = "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    if marker not in txt:
        print("[失败] 找不到模板行")
        return 1
    txt = txt.replace(marker, entry + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("DEC 总数:", len(ids), "范围: DEC-%03d - DEC-%03d" % (ids[0], ids[-1]),
          "缺口:", gaps if gaps else "无")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
