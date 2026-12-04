#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1073.py — 记录方法学成果入库（DEC-1073/1074）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 把本轮及近期的可迁移技术资产写入核心成果文件的方法学节。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1073.py
"""
import re

DECS = [
    ("DEC-1073",
     "【★★★★★★ ★ 核心成果文件的方法学节扩充：新增 §6.4「矢量图提取法」与 "
     "§6.5「结论服从数据」，§6.1 纪律表由 6 条增至 11 条；"
     "「如果只记住三件事」扩为四条】 "
     "**★ §6.4 矢量图提取法（本项目的可迁移技术资产，本轮首次确立）**："
     "**核心手法五步** —— ①坐标框取「长直线路径」；②主刻度网格取「短直线路径」"
     "（**等距 ⇒ 等比刻度**，线性或对数）；③数据标记取「小填充路径」并**按描边颜色分组**；"
     "④曲线取「长折线路径」；⑤锚点用「物理上必然为零/已知」的量（如 La 的 D ≈ 0）定零线。"
     "**★ 三处「看起来对但其实错」的陷阱（本项目逐一踩过并修正）**："
     "**ⓐ 图例符号混在数据点里**（每条曲线多 2 个标记；"
     "判据：x 间距末段恰为前段的 2 倍 ⇒ 自洽确认）；"
     "**ⓑ 「每刻度间隔 = 多少单位」不能靠图面读数直接取**"
     "（Lᴵ 图面读数 0/30/…/150，但主刻度有 11 个 ⇒ 10 个间隔覆盖 150 ⇒ **每间隔 15 单位**）；"
     "**ⓒ 零线不等于图框下沿**（Lᴵᴵ 的图框下沿刻度并非 D=0，"
     "必须用「La 在最小酸度处 D≈0」锚定）。"
     "**★ 与位图法对比**：坐标框/刻度/数据点在矢量法下**全部确定性可得**，"
     "而位图法分别受「图内标注框干扰」「JPEG 破坏」「曲线与标记连通」之苦 ⇒ "
     "**★ 经验：优先检查 PDF 里的图是否为矢量 —— 若是，则位图法的一切困难都可避免。**",
     "outputs/CORE_FINDINGS.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1074",
     "【★★★★★★ ★ 核心成果文件的顶层结论同步更新："
     "新增「结构维度的规律不可跨配体族外推」作为与统一结论同等重要的结论；"
     "「如果只记住三件事」扩为四条】 "
     "**★ 「一句话结论」节新增**："
     "**「结构维度的规律不可跨配体族外推」** —— 本项目的"
     "「两端分布更均衡 ⇒ 重端相对富集提高」在同一配体族内成立，"
     "但在 Zhao 2025 的另一个配体族（同一分子式、仅支化位置不同）中**方向相反**"
     "（SF_α > SF_β 仅 22.9%）。"
     "**★ 「八、如果只记住四件事」**："
     "**① 「结构 → 选择性」不是函数关系**；"
     "**② 描述 DGA 的结构不均衡至少需要三个坐标**；"
     "**③ 「均衡提升的是分离能力，不是萃取能力」—— 但只在同一配体族内成立**；"
     "**④ ★ 方法学同样重要**：矢量图提取法、交叉引用一致性门禁、"
     "以及「结论段落不得硬编码」这条硬纪律。"
     "**★ 意义**：本项目的对外表达**不只包含结论，也包含可迁移的技术资产与纪律** —— "
     "这使它同时具备「可引用性」与「可复用性」。",
     "outputs/CORE_FINDINGS.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C552",
     "★ 核心成果文件的方法学节扩充：新增 §6.4「矢量图提取法」（五步核心手法 + "
     "三处陷阱 + 与位图法对比）与 §6.5「结论服从数据」（三条规则）；"
     "§6.1 纪律表由 6 条增至 11 条；「三件事」扩为四条；新增顶层结论「结构维度不可跨族外推」",
     "DERIVED（成果文件同步）",
     "outputs/CORE_FINDINGS.md; DEC-1073",
     "★★ 使本项目同时具备「可引用性」与「可复用性」"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add2 = ""
    for cid, claim, kind, src, note in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
