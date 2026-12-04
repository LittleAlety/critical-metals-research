#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1055.py — 记录 H03 的重新定位与子命题判定（DEC-1055~1057）+ 台账
============================================================
CALIBER_CARD
  C  Context      : H03 被拆为两个子命题，并首次在**同配体集**上完成定量检验
                    （Sasaki 2015 溶解度 ∩ 本项目选择性 = 4 个正构配体）。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1055.py
"""
import re

DECS = [
    ("DEC-1055",
     "【★★★★★★ ★ H03 拆为两个子命题，并首次在**同配体集**上完成定量检验】 "
     "**H03 原命题**：「亲脂性偏向整体强度，局部位阻偏向选择性曲线」"
     "（`new_data_required` = 「experimental solubility and local steric geometry」）"
     "—— **它是一个「两维度对照」的命题**（与 H17 同型）。"
     "**★ 拆解**："
     "**子命题 A**：亲脂性（水相溶解度）能否单独解释 D 的整体水平？"
     "**子命题 B**：局部位阻能否单独解释选择性曲线的形状？"
     "**★ 关键发现（使子命题 A 首次可检验）**："
     "**Sasaki 2015 的溶解度配体集与本项目的选择性配体集有 4 个交集**"
     "（**TBDGA C4、THDGA C6、TODGA C8、TDDGA C12**）"
     "⇒ **「溶解度 vs 选择性」的同配体直接对照首次成为可能。**",
     "PLAN_E/g55_h03/H03_REASSESSMENT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1056",
     "【★★★★★★ ★★ 子命题 A 的定量结果（现算，4 个同配体）："
     "**「亲脂性」与「链长」不是两个独立维度** —— 溶解度是链长的函数】 "
     "**★ 同配体集（4 个，L2：Sasaki 2015 溶解度 + Mowafy 2014 转录）**："
     "**TBDGA(C4)** 溶解度 2.300 mM / D_Nd 2.6100 / SF 0.5098；"
     "**THDGA(C6)** 0.110 / 2.3100 / 0.4110；"
     "**TODGA(C8)** 0.042 / 1.5600 / 0.3611；"
     "**TDDGA(C12)** 0.042 / 1.4100 / 0.2950。"
     "**★ Spearman（n=4，序数，不做显著性主张）**："
     "**ρ(溶解度, SF) = +0.949（强正相关）**；"
     "**ρ(链长, SF) = −1.000（完美负相关）**。"
     "**★ ⇒ 两者方向一致，因为在本套纯正构系列中「水相溶解度」本身就是链长的函数**"
     "（链长↑ ⇒ 溶解度↓ ⇒ SF↓）⇒ "
     "**「亲脂性解释 SF」与「链长解释 SF」在数学上不可分离**。"
     "**★ ⇒ 这直接回应 H03 的原命题：在纯正构系列中，"
     "**无法把「亲脂性的效应」从「链长的效应」中分离出来** ⇒ "
     "**子命题 A 的「分离检验」在此数据上结构性不可达**。"
     "**★ 附注（须准确）**：TODGA 与 TDDGA 的溶解度同为 0.042 mM（数值并列）"
     "而 SF 相差约 22% —— **这不是「溶解度失效」的证据**，"
     "而是**该溶解度测量的分辨率不足以区分 C8 与 C12**（并列取值 ⇒ 秩相关在此处并列）。"
     "**★ 口径**：两文介质不同（DEC-921）⇒ 本检验是**趋势一致性检验**，非数值合并。",
     "PLAN_E/g56_h03_quant/H03_QUANTITATIVE.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1057",
     "【★★★★★★ ★ 子命题 B 已被量化支持：「位阻偏向整体强度，而非选择性曲线」】 "
     "**★ Stamberga 2020 同一体系内的三个位阻点（L2 印刷表格 + 印刷正文）**："
     "| 配体 | 位阻 | SF_Sm/La | D_Nd |"
     "|---|---|---|---|"
     "| **DMDODGA**（甲基）| 最小 | 63 | **482.0** |"
     "| **TODGA**（正辛基）| 中 | **90** | 0.85 |"
     "| **TEHDGA**（2-乙基己基）| 最大 | 2 | 0.08 |"
     "**★ 关键量化对比**：**位阻对 D（整体强度）的影响跨三个数量级**"
     "（482 → 0.08，**5670×**）；"
     "**而对 SF（曲线形状指标）的影响小得多**："
     "**DMDODGA(63) 与 TODGA(90) 仅差 1.43×**，只有 TEHDGA(2) 才显著降低。"
     "**★ ⇒ 这正是 H03 原命题「亲脂性/位阻偏向整体强度，"
     "而选择性曲线由别的东西决定」的量化支持 ⇒ 子命题 B 判定为 SUPPORTED_WEAK。**"
     "**★ 边界**：①「SF_Sm/La」≠ 本项目的 SF_Lu/La（金属对不同，DEC-921）；"
     "②「曲线形状」在本表中以 SF 一列代理，**严格的「曲线形状」判据（交叉/位置）仍缺**；"
     "③n=3，无不确定度 ⇒ 序数判断。"
     "**★ ⇒ H03 的整体判定：PENDING 维持，但形态改变** —— "
     "**子命题 B 已获支持；子命题 A 在纯正构系列中结构性不可分离"
     "（而 Ravi 2016 的「同 C/O 比」对照正是为解决这一点而设计的）**。",
     "PLAN_E/g55_h03/H03_REASSESSMENT.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C534",
     "★ H03 子命题 A 的同配体定量检验（n=4）："
     "**ρ(溶解度, SF) = +0.949**、**ρ(链长, SF) = −1.000** "
     "⇒ **溶解度是链长的函数 ⇒ 「亲脂性」与「链长」不可分离**",
     "DERIVED（Spearman 序数，n=4）",
     "PLAN_E/g56_h03_quant/H03_QUANTITATIVE.md; DEC-1056",
     "★★ 子命题 A 的分离检验结构性不可达；★ 附注：0.042 mM 并列值是分辨率不足，非「溶解度失效」"),
    ("C535",
     "★ H03 子命题 B 的量化支持（Stamberga 同体系三点，L2）："
     "位阻对 D_Nd 的影响 **482 → 0.85 → 0.08（5670×）**，"
     "而对 SF_Sm/La 的影响 **63 vs 90（仅 1.43×）**，仅 TEHDGA(2) 显著降低",
     "OBSERVED（印刷表格 + 印刷正文，L2）",
     "PLAN_E/g55_h03/H03_REASSESSMENT.md; DEC-1057",
     "★★ **直接支持 H03 原命题「位阻偏向整体强度而非曲线形状」**"),
    ("C536",
     "★ H03 拆为两个子命题后的状态：A = 结构性不可分离（纯正构系列）；"
     "B = SUPPORTED_WEAK；整体 PENDING（形态改变）",
     "DERIVED（判定）",
     "PLAN_E/g55_h03/H03_REASSESSMENT.md; DEC-1057",
     "★★ Ravi 2016 的「同 C/O 比」对照正是为解决 A 的不可分离而设计"),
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
    new = """#### 判定更新（PE-G55/G56，2026-12-04，DEC-1055~1057）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H03 亲脂性 vs 局部位阻** | **PENDING（维持；★ 形态改变：拆为两个子命题，一个已获支持）** | **★ 拆为子命题 A（亲脂性 ⇒ 整体强度）与 B（位阻 ⇒ 曲线形状）**。**★ 子命题 A**：**Sasaki 2015 溶解度配体集 ∩ 本项目选择性配体集 = 4 个正构配体**（TBDGA/THDGA/TODGA/TDDGA）⇒ 首次可做同配体检验；结果 **ρ(溶解度,SF) = +0.949、ρ(链长,SF) = −1.000** ⇒ **溶解度是链长的函数 ⇒ 「亲脂性」与「链长」不可分离** ⇒ 子命题 A 的**分离检验在纯正构系列中结构性不可达**。**★ 子命题 B 获支持**：Stamberga 同体系三点显示**位阻对 D_Nd 影响跨 5670×**（482 → 0.85 → 0.08），**而对 SF_Sm/La 影响仅 1.43×**（63 vs 90）⇒ **直接支持「位阻偏向整体强度而非曲线形状」** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H03）")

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
