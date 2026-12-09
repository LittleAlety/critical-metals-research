#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1144.py — 记录 d1ra07020g 的发现（DEC-1144~1146）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 从 PMC 取得 d1ra07020g 全文，确认它是本项目主数据集的来源，
                    并发现 H16 的缺口四项要求本来就已全部满足。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1144.py
"""
import re

DECS = [
    ("DEC-1144",
     "【★★★★★★ ★★★ ★★ **确认本项目主数据集的真实来源**：`li_lii_table1.csv` 来自 "
     "d1ra07020g（*RSC Adv.* 2022，PMC8978646，gold OA），**14/14 元素逐位相同**】 "
     "**★ 获取路径**：RSC 被 Cloudflare 拦、scihub 两镜像均 captcha ⇒ "
     "**改由 OpenAlex 取 PMC 编号（8978646）⇒ PMC 全文 HTML（201 KB）**。"
     "**★ 同源判定**：该文 Table 1（3 M HNO₃，40/60 辛醇-煤油，[L]=0.024 M）的 "
     "**D_Lᴵ 与本项目 CSV 的 14 个元素【逐位相同】**"
     "（La 0.28、Ce 1.51、Pr 2.93、Nd 4.81、Sm 32.49、Eu 49.21、Gd 78.04、Tb 162.82、"
     "Dy 222.64、Ho 576.38、Er 945.35、Tm 975.70、Yb 1035.87、Lu 1351.16）"
     "⇒ **本项目主数据集即来自该文。**"
     "**★ 而本项目的来源标注本来就对**：`grade_note` 写「Liu2022 Table 1 逐值转录；"
     "**LI 列来自 ref.16(Liu2020) 转抄**」 —— **原文确有「Literature 16 Previous study」标注**。"
     "**★ ⇒ 由此得到一个必须写清的口径事实**：**该表的 Lᴵ 列是转抄（来自 Liu 2020），"
     "Lᴵᴵ 列是新测** ⇒ **两列来自【不同研究】** ⇒ "
     "**任何「Lᴵ vs Lᴵᴵ」的比较都是跨研究比较**，须标注（DEC-921）。",
     "PLAN_E/g129_d1ra07020g/TABLE1_FULL.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1145",
     "【★★★★★★ ★★★ ★★ **H16 的缺口【完全闭合】**：四项要求本来都已满足，"
     "而我此前一直以为缺 —— 第三次「以为缺、其实已有」】 "
     "**★ H16 的缺口原文**：「第二对同分异构体在同一介质下的**逐元素交叉区间**」。"
     "**★ 逐项核对（见 PE-G130）**："
     "**① 同分异构体对 ✓**（Lᴵ/Lᴵᴵ，同一分子式 Me×2+C8H17×2）；"
     "**② 同一介质 ✓**（3 M HNO₃ / 40/60 正辛醇-煤油 / O:A=1:1 / [L]=0.024 M）；"
     "**③ 逐元素 ✓（14 个全镧系，非 6 个）**；"
     "**④ ★ 误差棒 ✓** —— **本项目的 `li_lii_table1.csv` 里本来就有 `unc_LI` 与 `unc_LII` 两列**"
     "（La ±0.01、Pr ±0.02/±0.03 等）⇒ **我此前写「无误差棒」是没看自己的数据表。**"
     "**★ ⇒ 缺口四项全部满足，H16 的缺口【完全闭合】。**"
     "**★ 实测交叉**：**La 0.737、Ce 0.651（Lᴵᴵ 更高）→ Pr 1.458（Lᴵ 更高）** "
     "⇒ **交叉在 Ce–Pr 之间**；"
     "**且 14/14 个元素的 |D(Lᴵ)−D(Lᴵᴵ)| 均超过两侧不确定度之和** ⇒ "
     "**整条选择性曲线是【良好确定】的，交叉不是噪声。**"
     "**★ 幅度**：Pr 处 2.93±0.02 vs 2.01±0.03（Δ=0.92，不确定度和仅 0.05）"
     "⇒ **超出 18 倍**。",
     "PLAN_E/g129_d1ra07020g/TABLE1_FULL.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1146",
     "【★★★★★★ ★★★ **H16 的判定更新：PENDING → SUPPORTED_WEAK** "
     "（在「交叉位置是『配体对 × 金属对』联合属性」这一精化形式上）】 "
     "**★ H16 的原始命题**：「配体结构决定镧系选择性曲线的交叉位置」。"
     "**★ 现有两对独立同分异构体、共 20 个「配体对 × 元素」的数据**："
     "**① Lᴵ/Lᴵᴵ（14 元素，带 ±）**：**交叉在 Ce–Pr**，14/14 元素的 Δ 超不确定度；"
     "**② α/β（6 元素）**：**3/6 有交叉**（Pr 2.09 M、Er 2.22 M、Tb 2.82/3.16 M）、"
     "**3/6 全程无交叉**（La、Eu、Yb）⇒ **交叉的存在性本身随元素而变**。"
     "**★ ⇒ 命题在精化形式上获支持**："
     "**「交叉的存在性与位置都是『配体对 × 金属对』的联合属性」** —— "
     "**它不是配体对单独的属性**（α/β 有 3 个元素无交叉），"
     "**也不是金属对单独的属性**（同一金属对在两对配体上的交叉情况不同）。"
     "**★ 但只能是 SUPPORTED_WEAK，不能是 SUPPORTED**："
     "**① 只有两对独立同分异构体**；"
     "**② Lᴵ/Lᴵᴵ 的 Lᴵ 列是跨研究转抄（DEC-1144）⇒ 该对的对比是跨研究比较**；"
     "**③ α/β 只有 6 元素、5 个酸度点。**",
     "PLAN_E/g129_d1ra07020g/TABLE1_FULL.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C619",
     "★★★ **确认主数据集来源**：`li_lii_table1.csv` = d1ra07020g（*RSC Adv.* 2022，PMC8978646）"
     "Table 1，**14/14 元素逐位相同**；**且该表 Lᴵ 列是「Literature 16 Previous study」转抄、"
     "Lᴵᴵ 列为新测** ⇒ **「Lᴵ vs Lᴵᴵ」的比较是跨研究比较**（DEC-921 须标注）；"
     "**获取路径**：RSC Cloudflare 拦 + scihub captcha ⇒ 由 OpenAlex 取 PMC 编号 ⇒ PMC 全文 HTML",
     "OBSERVED（逐值核对）",
     "PLAN_E/g129_d1ra07020g/TABLE1_FULL.md; DEC-1144",
     "★★★ 项目此前的 grade_note 标注本来就对"),
    ("C620",
     "★★★ **H16 的缺口完全闭合（第三次「以为缺、其实已有」）**：四项要求全部满足 —— "
     "同分异构体对 ✓ / 同一介质 ✓ / **逐元素 14 个** ✓ / "
     "**误差棒 ✓（`li_lii_table1.csv` 本来就有 unc_LI 与 unc_LII 两列，我此前写「无误差棒」是没看自己的数据表）**；"
     "**实测交叉在 Ce–Pr**（La 0.737、Ce 0.651 → Pr 1.458），"
     "**14/14 元素 Δ 超不确定度之和**，Pr 处 Δ=0.92 对不确定度和 0.05 ⇒ **超出 18 倍**",
     "OBSERVED（现算比值 + 不确定度判据）",
     "PLAN_E/g129_d1ra07020g/TABLE1_FULL.md; DEC-1145",
     "★★★ 交叉不是噪声；整条曲线良好确定"),
    ("C621",
     "★★★ **H16 判定更新：PENDING → SUPPORTED_WEAK**（精化形式）—— "
     "**「交叉的存在性与位置都是『配体对 × 金属对』的联合属性」**："
     "Lᴵ/Lᴵᴵ 交叉在 Ce–Pr；α/β 3/6 有交叉、3/6 无 ⇒ "
     "**既不是配体对单独属性、也不是金属对单独属性**；"
     "**只能 WEAK**：仅两对独立对、Lᴵ 列为跨研究转抄、α/β 只有 6 元素 5 酸度点",
     "DERIVED（两对数据合并判定）",
     "PLAN_E/g129_d1ra07020g/TABLE1_FULL.md; DEC-1146",
     "★★ 与 DEC-1144 的跨研究口径联合使用"),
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