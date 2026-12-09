#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1042.py — 记录 H07 的正式判定（DEC-1042/1043）+ 台账
============================================================
CALIBER_CARD
  C  Context      : H07（取代基移动选择性平台位置）用印刷表格 + 原文判据正式判定，
                    并明确其形态变化与剩余缺口。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1042.py
"""
import re

DECS = [
    ("DEC-1042",
     "【★★★★★★ ★ H07 的正式判定：在 Lᴵ/Lᴵᴵ 这一对（同分异构体）上，"
     "**平台位置相同（3–4 M），未随取代基移动** ⇒ H07 的原始命题在本对配体上得到否定结果】 "
     "**★ 匹配性**：H07 的 `new_data_required` 是「matched full curves」—— "
     "**本项目已满足**："
     "**① Lᴵ 与 Lᴵᴵ 是同分异构体对**（总组成同为 Me×2+Oct×2，仅两端分配方式不同；"
     "DEC-1018 以 Liu 2022 原文两处命名确认）；"
     "**② 同一课题组、同一条件**（3 M HNO₃ / 40-60 辛醇-煤油 / O:A=1:1 / [L]=0.024 M）；"
     "**③ 两图的酸度扫描点集一致**（0.5 / 1 / 2 / 3 / 4 / 6 M）。"
     "**★ 两条原文判据**："
     "**Lᴵ（Liu 2020 印刷正文）**：「It was indicated that **D_Ln increases firstly, then "
     "gradually declines** with increasing nitric acid concentration, the D_Ln value "
     "**saturates at higher HNO₃**」；机理为「the **law of mass action** and the "
     "**salting out effect of NO₃⁻**」；"
     "**Lᴵᴵ（Liu 2022 印刷 p.792）**：「D_Ln **increases and then slightly decreases**, and the "
     "**maximum value of D_Ln appears at about 3.0 M or 4.0 M HNO₃**」；机理为盐析 + H⁺ 竞争。"
     "**★ ⇒ 两条曲线的形状与机理相同，平台位置相同 ⇒ 未移动。**"
     "**★ 口径准确说明**：**Lᴵ 的曲线来自 Liu 2020**"
     "（Liu 2022 的 Table 1 中 Lᴵ 列标注「Literature: 16」= Liu 2020），"
     "**Lᴵᴵ 的曲线来自 Liu 2022 的新测** ⇒ 二者是同课题组同条件下的两条曲线，"
     "**但严格说不是同一张实验表的两列**（DEC-921 已记录）。",
     "PLAN_E/g44_h07_assess/h07_assessment.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1043",
     "【★★★★★ H07 的判定形态变化：从「不可识别」变为「已在一对配体上得到否定结果，"
     "但单对不足以定论」，并附四个明确缺口】 "
     "**★ 判定：PENDING（维持），但形态实质改变** —— "
     "不再是「拿不到数据」，而是「**数据齐了、结论是负的、但样本量不足以定论**」。"
     "**★ 四个剩余缺口**："
     "**① 只有一对配体** ⇒ 不能排除「更大结构跨度上平台会移动」；"
     "**② 平台位置相同 ≠ 平台高度相同** ⇒ 需逐元素比较峰值 D 的相对大小"
     "（现有数据只有 3 M 一个点）；"
     "**③ 逐元素峰值酸度尚未做成可复算的数值表** —— "
     "**本轮尝试像素级提取未达标**（Lᴵ 图的图例行检测出 17 组而非 14 组；"
     "Lᴵᴵ 图的图例行检测为 0 组），"
     "**⇒ 本判定的证据等级为 L2（印刷表格 + 原文判据），不是 L1 的逐元素读数**；"
     "**④ 曲线各点的误差棒未系统给出** ⇒ `new_data_required` 中的「uncertainties」未完全满足。"
     "**★ 方法学记录（决策点）**：本轮明确**放弃像素级提取路线**，"
     "改用「印刷表格 + 原文判据 + 图面结构确认」判定 —— "
     "理由是**像素提取的投入产出比已持续下降**，"
     "而 **H07 的问题并不依赖新的像素提取**。"
     "**★ 这与 DEC-1029/1014 的纪律一致**："
     "**当「精确读数」不是结论的必要条件时，不应为了它牺牲结论的可靠性。**",
     "PLAN_E/g44_h07_assess/h07_assessment.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C521",
     "★ H07 的 matched full curves 证据：Lᴵ（Liu 2020）与 Lᴵᴵ（Liu 2022）"
     "为同分异构体对、同条件、酸度点集一致；"
     "原文判据显示两者曲线形状相同（先升后降）、机理同源（盐析 + H+ 竞争/质量作用定律）、"
     "**平台位置相同（3–4 M）**",
     "OBSERVED（印刷正文，L2）",
     "PLAN_E/g44_h07_assess/h07_assessment.md; DEC-1042",
     "★★ H07 原始命题在本对配体上得到**否定结果**（平台未移动）"),
    ("C522",
     "★ H07 的四个剩余缺口：只有一对配体 / 平台位置相同≠高度相同 / "
     "逐元素峰值酸度未做成可复算数值表（像素提取未达标，判定等级 L2）/ "
     "曲线各点误差棒未系统给出",
     "DERIVED（缺口界定）",
     "PLAN_E/g44_h07_assess/h07_assessment.md; DEC-1043",
     "★ 判定形态从「不可识别」变为「已得否定结果但样本量不足」；"
     "★ **放弃像素提取路线**，改用印刷表格 + 原文判据判定"),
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

    p3 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t3 = open(p3, encoding="utf-8").read()
    anchor = "#### 新增可引用事实（不改变判定，但可供后续引用）"
    new = """#### 判定更新（PE-G44，2026-12-04，DEC-1042/1043）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H07 平台位置是否随取代基移动** | **NOT_IDENTIFIABLE → ★ PENDING（形态实质改变）** | **★ 匹配性已满足**：Lᴵ 与 Lᴵᴵ 是**同分异构体对**、同条件、酸度点集一致 ⇒ **本项目已具备 H07 所需的 matched full curves**。**★ 原文判据**：Lᴵ「**increases firstly, then gradually declines**……saturates at higher HNO₃」（质量作用定律 + NO₃⁻ 盐析）；Lᴵᴵ「**increases and then slightly decreases**……**maximum at about 3.0 M or 4.0 M**」（盐析 + H⁺ 竞争）⇒ **形状与机理相同，平台位置相同 ⇒ 未随取代基移动 ⇒ H07 原始命题在本对配体上得到否定结果**。**★ 四个剩余缺口**：①只有一对配体；②平台位置相同 ≠ 平台高度相同；③逐元素峰值酸度未做成可复算数值表（**判定等级 L2**）；④曲线各点误差棒未系统给出 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H07 形态改变）")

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
