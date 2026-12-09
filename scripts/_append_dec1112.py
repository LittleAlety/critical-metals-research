#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1112.py — 记录维度隔离案例（DEC-1112/1113/1114）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 命中并登记本项目**第一个真正的「只变一个维度」隔离案例**；
                    同时如实记录一次被主动放弃的定量提取。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1112.py
"""
import re

DECS = [
    ("DEC-1112",
     "【★★★★★★ ★★★ ★★ 找到本项目**第一个真正「只变一个维度」的隔离案例**："
     "Narita & Tanaka 2013（同一配体 MODGA=DMDODGA、同一稀释剂、同一 [L]、"
     "同一酸度范围，**只变酸根**）】 "
     "**★ 文献**：H. Narita & M. Tanaka, *Solvent Extraction Research and Development, "
     "Japan*, **2013, 20, 115–121**（J-STAGE 开放获取，7 页，scihub 无需介入）。"
     "**★ 条件（逐字）**：「0.1 M **N,N′-dimethyl-N,N′-di-n-octyl-diglycolamide (MODGA)** "
     "in **80 vol% n-dodecane—20 vol% 2-ethylhexanol**」；"
     "「relatively high concentrations of **HNO₃, HCl and H₂SO₄ solutions (0.1 – 7 M)**」；"
     "「The separation of **Nd(III) and Dy(III)** from Fe(III) and Ni(II)」。"
     "**★ 身份核对（DEC-1068 记号纪律）**：**MODGA = N,N′-dimethyl-N,N′-di-n-octyl-DGA "
     "= DMDODGA = 本项目 Lᴵ** ⇒ **同一配体**；且金属 **Nd 与 Dy 正是本项目 SF(Nd/Dy) "
     "链长序列所用的那一对**。"
     "**★ 与既往对照的区别（这是关键）**：PE-G104 的「同配体 × 双介质」有**四项**同时变化"
     "（酸根/稀释剂/[L]/进料）⇒ 无法归因；**本案例只有酸根一项变化** "
     "⇒ **这是本项目第一次可以做「单维度归因」的跨酸对照**。"
     "**★ 与 DEC-1003/1010 的关系**：DEC-1003/1010 一直把「维度隔离」列为统一结论的"
     "路线图核心，但此前**从未有过单一维度隔离的数据** ⇒ **本案例部分填补该空缺**"
     "（维度：酸根；配体固定；金属对固定为 Nd/Dy）。",
     "PLAN_E/g106_modga_acids/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1113",
     "【★★★★★★ ★★★ ★★ 酸根效应的**方向**：HNO₃ 给出**更高的萃取率但更差的 Nd/Dy 分离** —— "
     "「萃取能力 ↑」与「分离能力 ↑」可以**反向**】 "
     "**★ 原文（印刷，逐字）**："
     "**① 全局**：「In **all systems**, the extraction percentage (E%) value for **Dy(III) "
     "is higher than that for Nd(III)**, and the E% values for Nd(III) and Dy(III) "
     "**increase with an increase in the acid concentration**」；"
     "**② HNO₃ 侧**：「In the studied HNO₃ concentration range, **almost 100% of Dy(III) "
     "is extracted**. The E% value for Nd(III) increases with increasing HNO₃ concentration "
     "and then **attained nearly 100% at 0.7 M**」"
     "⇒ **在 HNO₃ 中，0.7 M 以上 Dy 与 Nd 都接近 100% 萃取 ⇒ 二者的萃取率趋同 ⇒ Nd/Dy 分离变差**；"
     "**③ 分离可行性**：「The separation of Nd(III) from Dy(III) is **effectively performed** "
     "in the forward extraction at **~1 M HCl and ~1 M H₂SO₄**」"
     "⇒ **在 HCl 与 H₂SO₄ 中（~1 M）才能有效分离 Nd/Dy**。"
     "**★ ⇒ 结论（单维度归因成立）**：**在配体、稀释剂、[L]、酸度范围全部固定的条件下，"
     "仅改变酸根，就使 Nd/Dy 的可分离性从「HNO₃ 中几乎不可分」变为「HCl/H₂SO₄ 中可有效分离」** "
     "⇒ **★ 「萃取能力更高」不等于「分离能力更好」—— 二者可以反向**，"
     "**且该反向由单一维度（酸根）驱动。**"
     "**★ 这与本项目的统一结论直接吻合**（DEC-1003/1004："
     "「结构/条件 → 选择性」不是函数关系；维度间有交互），"
     "**并为它提供了第一个「单变量」实例**。"
     "**★ 边界**：①**E%（萃取率）≠ D**，不能与本项目 D 直接比较；"
     "②只有 Nd/Dy 两个金属；③该文的酸为 HCl/HNO₃/H₂SO₄，与本项目的 HNO₃ 同族但稀释剂不同。",
     "PLAN_E/g106_modga_acids/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1114",
     "【★★★★★★ 一次**被主动放弃**的定量提取，及其理由（DEC-1043/1054 原则的第三次应用）】 "
     "**★ 尝试**：对 Narita 2013 的 Fig.2A/3A/4A（三酸 E% vs 酸度）做矢量提取。"
     "**★ 图确实可提取**：三张图均为矢量（**443/464/421 drawings，0 位图**），"
     "且 y 轴刻度（0/20/40/60/80/100）与 x 轴刻度（0.1/1/10）**都在 PDF 文本层**"
     "⇒ 标定本应可行（类似 PE-G101 的成功案例）。"
     "**★ 但遇到两个使提取不可靠的障碍**："
     "**① 标记被「填充+描边」成对绘制** ⇒ 同一数据点产生两个路径 ⇒ **重复计数**"
     "（实心菱形 20 个 + 空心圆 30 个，而 Nd/Dy 各应有约 7–8 个点）；"
     "**② 形状—图例映射未解**：该图全部标记为**黑色**，Nd 与 Dy 靠**形状**区分，"
     "而图例标记与文字的位置关系不足以可靠配对。"
     "**★ ⇒ 决定：停止微观提取。** 理由："
     "**该文的印刷陈述（DEC-1113）已足以支撑「酸根效应的方向」这一结论**；"
     "**精确的逐点 E% 数值对结论并非必要** "
     "⇒ **不为「更精确」而牺牲「可靠」** —— 这正是 DEC-1043 与 DEC-1054 两次"
     "确立的同一原则的第三次应用。"
     "**★ 已产出可复用的事实**：三图的矢量结构、刻度位置与版面几何（左右双面板）"
     "已记录在 `pe_g107_modga_extract.py` 中，**若将来确需逐点数值，可从该脚本续做**。",
     "PLAN_E/g106_modga_acids/",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C587",
     "★★★ **本项目第一个「只变一个维度」的隔离案例**：Narita & Tanaka 2013"
     "（*Solv. Extr. Res. Dev. Jpn.* 20, 115–121，J-STAGE 开放获取）—— "
     "**MODGA(= DMDODGA = 本项目 Lᴵ)**，0.1 M / 80% 正十二烷+20% 2-乙基己醇，"
     "**HNO₃/HCl/H₂SO₄ 各 0.1–7 M**，金属 **Nd(III) 与 Dy(III)** ⇒ "
     "**只变酸根**（配体/稀释剂/[L]/酸度范围全部固定）",
     "OBSERVED（摘要与条件逐字）",
     "PLAN_E/g106_modga_acids/; DEC-1112",
     "★★★ 填补 DEC-1003/1010 的「维度隔离」空缺（维度 = 酸根）"),
    ("C588",
     "★★★ **酸根效应的方向**（单维度归因成立）：原文印刷 —— "
     "「almost 100% of Dy(III) is extracted」且 Nd「nearly 100% at 0.7 M」（HNO₃）"
     "⇒ **0.7 M 以上 Dy 与 Nd 萃取率趋同 ⇒ Nd/Dy 分离变差**；"
     "而「separation of Nd(III) from Dy(III) is **effectively performed** at ~1 M HCl "
     "and ~1 M H₂SO₄」⇒ **仅换酸根就使可分离性从「几乎不可分」变为「可有效分离」** "
     "⇒ **「萃取能力更高」≠「分离能力更好」，二者可反向（单一维度驱动）**",
     "OBSERVED（印刷正文，逐字）+ DERIVED（归因）",
     "PLAN_E/g106_modga_acids/; DEC-1113",
     "★★ 为统一结论提供第一个「单变量」实例；★ E% ≠ D，不可与本项目 D 直接比较"),
    ("C589",
     "★ **一次被主动放弃的定量提取**（DEC-1043/1054 原则第三次应用）：三图均为矢量"
     "（443/464/421 drawings，刻度在文本层），但①标记被「填充+描边」成对绘制 ⇒ 重复计数；"
     "②全黑标记需按形状配对图例而未解 ⇒ **停止微观提取**；"
     "**理由：印刷陈述已足以支撑结论方向，精确逐点数值非必要**",
     "DERIVED（决策记录）",
     "PLAN_E/g106_modga_acids/; DEC-1114",
     "★★ 不为「更精确」牺牲「可靠」；★ 版面几何与刻度位置已留档，可续做"),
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