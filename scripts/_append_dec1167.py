#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1167.py — SF-效率秩检验（含两次自我纠正）（DEC-1167~1169）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 用原文「稀释剂效率次序」做不需绝对 D 的排序检验，
                    过程中两次自我纠正（符号反了 + 隐含比值方向写反）。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1167.py
"""
import re

DECS = [
    ("DEC-1167",
     "【★★★★★★ ★★★ 用原文「稀释剂效率次序」做的排序检验（不需绝对 D、不需 LOD 数值）"
     "—— **这是本项目在「无绝对 D」条件下仍能判决的一个范例**】 "
     "**★ 前提（原文逐字）**：「The efficiency of the diluents decreases in the following order: "
     "**hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol**」 "
     "⇒ 效率秩（1=最高）：Hexane 1、Cyclohexanone 2、Solvent 70 3、Toluene 4、1-Octanol 5。"
     "**★ 数据缺口（诚实交代）**：**本项目只从 Fig.3a 图读了【甲苯】的 Nd log D**，"
     "**没有其余 4 种稀释剂的绝对 D** ⇒ **无法直接算 50 个 C_aq**。"
     "**★ 但排序检验不需要绝对 D**："
     "**若 D_Dy 被同一上限 D_max 钉住 ⇒ `SF = D_max/D_Nd`** "
     "⇒ **效率越高的稀释剂（D_Nd 越大）⇒ SF 越小** ⇒ "
     "**因效率秩 1=最高，故 SF 与效率秩【同向】⇒ ρ(效率秩, SF) → +1。**"
     "**★ 三个假说的预言互不相同**："
     "**H-LOD（统一钉住）⇒ ρ → +1 且高浓度段才出现；**"
     "**H-real（D_max ∝ D_Nd）⇒ SF ≈ 常数 ⇒ ρ → 0；**"
     "**H-diluent（纯稀释剂化学）⇒ ρ ≈ 0 且不随浓度系统变化。**"
     "**★ 实测 ρ**：**−0.300（0.01 M）→ +0.300（0.05）→ +0.300（0.10）→ +0.400（0.20）"
     "→ +0.821（0.40）** ⇒ **单调递增**；高浓度段平均 **+0.61**、低浓度段平均 **0.00**。"
     "**★ ⇒ 方向与浓度依赖都符合 H-LOD 的预言**："
     "**浓度越高 ⇒ 萃取越完全 ⇒ C_aq 越低 ⇒ 越容易被同一下限钉住。**",
     "PLAN_U/v02_finite_loading/SF_RANK_FIXED.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1168",
     "【★★★★★★ ★★ **两次自我纠正**：①符号搞反（本项目第七次同类错误）；"
     "②「隐含比值随浓度上升」写反】 "
     "**★ 纠正一（符号）**：`pe_g140` 写「SF = D_max/D_Nd ⇒ SF 与稀释剂效率**负相关**（ρ→−1）」。"
     "**正确**：效率越高 ⇒ D_Nd 越大 ⇒ 1/D_Nd 越小 ⇒ **SF 越小**；"
     "而效率秩 1=最高 ⇒ **同向 ⇒ 正相关，ρ→+1**。"
     "**⇒ `pe_g140` 的判读文字全部反了**：它看到 ρ 从 −0.30 升到 +0.821 说「与 LOD 钉住相反」，"
     "**实际是「越来越符合 LOD 钉住」。**"
     "**★ 纠正二（方向）**：我在一次临时核算中说「隐含 C_aq(Nd)/C_aq(Dy) 随浓度**上升**」——"
     "**实测是【下降】**：**678.4 → 303.2 → 205.8 → 103.2 → 55.6**。"
     "**而下降恰恰是 H-LOD 所预言的**（Dy 端被钉住 ⇒ C_aq_Dy ≈ 常数，"
     "而 C_aq_Nd 继续下降 ⇒ 比值下降），**故该表述错误但结论方向一致。**"
     "**★ ⇒ 这是本项目第七次「符号/方向」类错误** —— "
     "**共同特征：都是「比值/倒数」结构中的方向判断** ⇒ "
     "**纪律（第八条）：凡涉及比值 Q = A/B 的方向判断，必须写出「A↑ ⇒ Q↑ 还是 Q↓」的显式代数，"
     "并代入一个数值算例验证，不得凭直觉。**",
     "PLAN_U/v02_finite_loading/SF_RANK_FIXED.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1169",
     "【★★★★★★ ★★ 本检验的**边界**（不得过度宣称）：ρ 的正值不能把 H-LOD 与"
     "「D_max ∝ D_Nd 的真实平台」分开；且 0.40 M 的极差收缩需要额外解释】 "
     "**★ 边界一（不可分辨性）**：**H-real 的一个变体**（各稀释剂有自己的 D_max，"
     "**且 D_max ∝ D_Nd**，但 D_Dy 的增长比 D_Nd 慢）**也会给出正 ρ** ⇒ "
     "**本排序检验不能把 H-LOD 与「D_max 正比于 D_Nd 的真实平台」分开。**"
     "**★ 能分开它们的仍是 DEC-1164 的 ppb 换算**（Dy 35 ppb vs 作者声明的 ppm 量程）—— "
     "**那条是定量的，本条是排序的**；**两条方向一致、相互加强，但都不是独立判决。**"
     "**★ 边界二（一个未解释的现象）**：**SF 的极差随浓度为** "
     "**2.79× → 2.97× → 3.94× → 5.29×（0.20 M）→ 1.67×（0.40 M）**"
     "⇒ **先扩大、但在最高浓度突然收缩到 1.67×。**"
     "**★ 若 Dy 真的被同一个 C_min 钉住，则 SF 的极差应等于「1/D_Nd 的极差」** ⇒ "
     "**0.40 M 处的 1.67× 意味着各稀释剂的 D_Nd 在该处【高度趋同】** —— "
     "**而这需要独立验证（本项目没有 0.40 M 的逐稀释剂 D_Nd）。**"
     "**⇒ 因此本检验的诚实结论是**：**H-LOD 在 0.20–0.40 M 的排序层面获得支持，"
     "但 0.40 M 的极差收缩是一个【尚未解释的残余异常】；"
     "低浓度段（ρ = 0.00）明确不支持 H-LOD，其 SF 峰仍是独立反例。**",
     "PLAN_U/v02_finite_loading/SF_RANK_FIXED.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C642",
     "★★★ **排序检验（不需绝对 D / 不需 LOD 数值）**：以原文「hexane > cyclohexanone > "
     "Solvent 70 > toluene > 1-octanol」为效率秩，检验 **ρ(效率秩, SF)**；"
     "**H-LOD 预言 ρ→+1 且高浓度段才出现**；实测 **−0.300 → +0.300 → +0.300 → +0.400 → +0.821（单调递增）**，"
     "高浓度段平均 **+0.61**、低浓度段 **0.00** ⇒ **方向与浓度依赖均符合 H-LOD**",
     "OBSERVED（原文效率次序 + Table 2 的 25 个 SF）+ DERIVED（秩相关）",
     "PLAN_U/v02_finite_loading/SF_RANK_FIXED.md; DEC-1167",
     "★★ 无绝对 D 条件下仍可判决的范例"),
    ("C643",
     "★★ **两次自我纠正**：①`pe_g140` 把 `SF = D_max/D_Nd` 的方向写反（应为 **ρ→+1**，不是 −1），"
     "导致判读全部反转；②临时核算中「隐含 C_aq(Nd)/C_aq(Dy) 随浓度上升」也写反（**实测下降**："
     "678→303→206→103→56，而下降**正是** H-LOD 的预言）；"
     "**⇒ 第七次「符号/方向」类错误，共同特征是比值/倒数结构** ⇒ "
     "**纪律第八条：凡比值方向判断，必须写显式代数 + 代入数值算例**",
     "DERIVED（纠错记录）",
     "PLAN_U/v02_finite_loading/SF_RANK_FIXED.md; DEC-1168",
     "★★ 两次同轮出现 ⇒ 需机制性纪律"),
    ("C644",
     "★★ **本检验的两条边界**：①**H-real 的变体（D_max ∝ D_Nd 但 D_Dy 增长较慢）也会给出正 ρ** ⇒ "
     "排序检验不能把 H-LOD 与「D_max 正比于 D_Nd 的真实平台」分开（能分开的是 DEC-1164 的定量 ppb 换算）；"
     "②**SF 极差先扩大到 5.29×（0.20 M）再突然收缩到 1.67×（0.40 M）** ⇒ "
     "若 Dy 被同一 C_min 钉住，则 0.40 M 的 1.67× 意味着各稀释剂 D_Nd 高度趋同，**需独立验证** ⇒ "
     "**诚实结论：0.20–0.40 M 获排序支持，0.40 M 极差收缩是未解释的残余异常，低浓度段明确不支持**",
     "DERIVED（边界声明）",
     "PLAN_U/v02_finite_loading/SF_RANK_FIXED.md; DEC-1169",
     "★★ 不得过度宣称"),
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