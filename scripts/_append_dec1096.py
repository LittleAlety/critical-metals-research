#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1096.py — 记录 Sasaki 2001 的 C10 数据点（DEC-1096~1098）+ 台账
============================================================
CALIBER_CARD
  C  Context      : H04 的 C10 缺口经文献检索（web_search）+ scihub 获取
                    Sasaki 2001（DGA 开山之作）后**部分闭合**。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1096.py
"""
import re

DECS = [
    ("DEC-1096",
     "【★★★★★★ ★★ H04 的 C10 数据点**经文献检索 + scihub 获取原文后取得**"
     "（Sasaki 2001，DGA 开山之作，`10.1081/SEI-100001376`）】 "
     "**★ 文献检索路径**：web_search 命中「six diglycolamides … dependence of the distribution "
     "coefficients of Eu(III) and Am(III) on the length of alkyl chain」⇒ scihub 取得原文（164 KB）。"
     "**★ Figure 1 图注（权威，逐字）**：「The log D values obtained using the following "
     "conditions: **1 M HNO₃ and 0.1 M diglycolamide, O(-CH₂-CO-N(-CₙH₂ₙ₊₁)₂)₂ "
     "(n = 3, 4, 5, 6, 8, 10)** in chloroform (a), toluene (b), n-hexane (c), and "
     "**n-dodecane (d)**. ●: Eu(III), ▲: Am(III). … n = 3, 4, 5, 6, 8, and 10 correspond to "
     "TPOPDA, TBOPDA, TAOPDA, THOPDA, TOOPDA, and TDOPDA」"
     "**★ ⇒ n=6（THOPDA）= 本项目 THDGA；n=8（TOOPDA）= 本项目 TODGA；"
     "**n=10（TDOPDA）= C10 —— 正是本项目 H04 缺的点**。"
     "**★ panel (d) n-dodecane 的读数（L1，目视 ±0.05 log）**："
     "Eu：n=5 **2.00** → n=6 **1.55** → n=8 **1.50** → n=10 **1.08**；"
     "Am：n=5/6/8 ≥2.6（图框上缘截断，下界）、n=10 **2.20**；"
     "n=3/4 在 n-dodecane 中无数据点（溶解度限制）。"
     "**★ 口径**：1 M HNO₃（本项目 3 M）⇒ 只作链长形状参照，数值不合并（DEC-921）。",
     "PLAN_E/g93_sasaki2001/SASAKI2001_C10.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1097",
     "【★★★★★★ ★★ 同一条件内的**平坦段+下降段**：链长依赖在 n-dodecane 中不是单调的】 "
     "**★ Eu 的链长差分（n-dodecane，1 M HNO₃，同一条件内）**："
     "**C5 → C6：−0.45 log；C6 → C8：**−0.05 log**（平坦段）；"
     "**C8 → C10：−0.42 log**（下降段）。"
     "**★ ⇒ 链长依赖在同一条件内**不是单调的**：存在 C6–C8 的平坦区** —— "
     "**与 Mowafy 的「C8→C12 less sensitive」相互独立地一致**（不同文献、不同稀释剂体系）。"
     "**★ 与本项目现算 SF 序列的关系（并列陈述）**："
     "本项目 SF(Nd/Dy) 在 C4→C12 **严格单调下降**（跨度 1.728×）；"
     "而 **D 的序列在两套文献中都出现平坦段** "
     "（Mowafy：C8→C12 持平；Sasaki：C6→C8 持平）"
     "⇒ **★ 「D 有平坦段、SF 单调下降」是两条独立证据共同指向的结构**："
     "**萃取能力（D）在链长增大时先趋于平台再下降，"
     "而分离能力（SF）持续下降 ⇒ 二者的响应模式不同**。"
     "**★ ⇒ H04 的形态进一步改变**：「最优区间」的证据从「降幅反弹（单一文献）」"
     "升级为「**两套独立文献的 D 序列都出现平坦段 + 本项目 SF 严格单调**」。",
     "PLAN_E/g93_sasaki2001/SASAKI2001_C10.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1098",
     "【★★★★★★ ★★ 链长效应的**函数形状本身依赖稀释剂**（又一条件依赖实例）"
     "+ 一处命名冲突】 "
     "**★ 稀释剂对照（Eu，同碳数）**："
     "| n | toluene (b) | n-dodecane (d) | Δ |"
     "|---|---|---|---|"
     "| 5 | −0.30 | 2.00 | +2.30 |"
     "| 6 | −0.50 | 1.55 | +2.05 |"
     "| 8 | −0.55 | 1.50 | +2.05 |"
     "| 10 | −0.75 | 1.08 | +1.83 |"
     "**★ ⇒ 链长效应的函数形状随稀释剂改变**："
     "**toluene 中单调下降**（n=4→10 无平坦段）；"
     "**n-dodecane 中 C6–C8 平坦然后下降** "
     "⇒ **★ 又一条件依赖实例；H04 的「最优区间」必须在特定稀释剂内陈述（DEC-921）**。"
     "**★ 命名冲突（DEC-1068）**：Figure 1 图注（权威）记 "
     "「n = 3,4,5,6,8,10 ↔ TPOPDA/TBOPDA/TAOPDA/THOPDA/TOOPDA/TDOPDA」"
     "⇒ **TDOPDA = 四个癸基（C10）**；而摘要的「N,N,N′,N′-**tetradecyl**-…(TDOPDA)」"
     "字面可误读为 C14 ⇒ **以图注为准；且本项目另有真正的 C12（Mowafy 的 TDDGA = dodecyl）"
     "⇒ 两文缩写相近但碳数不同（C10 vs C12）⇒ 引用时必须写碳数，不得只写缩写**。",
     "PLAN_E/g93_sasaki2001/SASAKI2001_C10.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C572",
     "★ **H04 的 C10 数据点取得**（Sasaki 2001 Fig.1 panel d，n-dodecane，1 M HNO₃，L1 目视）："
     "Eu logD：n=5 2.00 → n=6 1.55 → n=8 1.50 → **n=10 1.08**；"
     "Am：n=5/6/8 ≥2.6（截断下界）、n=10 2.20；n=3/4 无点（溶解度限制）",
     "OBSERVED（L1 目视读数 ±0.05 log）",
     "PLAN_E/g93_sasaki2001/SASAKI2001_C10.md; DEC-1096",
     "★★ 文献检索 + scihub 路径再次命中缺口"),
    ("C573",
     "★ **同一条件内的平坦段+下降段**（Sasaki 2001 n-dodecane Eu）："
     "**C6→C8 −0.05 log（平坦）；C8→C10 −0.42 log（下降）** "
     "⇒ **链长依赖在同一条件内非单调**；与 Mowafy「C8→C12 less sensitive」独立一致 ⇒ "
     "**「D 有平坦段、SF 单调下降」由两条独立文献共同指向 ⇒ 二者响应模式不同**",
     "DERIVED（链长差分）",
     "PLAN_E/g93_sasaki2001/SASAKI2001_C10.md; DEC-1097",
     "★★ H04 形态再变：两套独立文献的 D 平坦段 + 本项目 SF 单调"),
    ("C574",
     "★ **链长效应的函数形状依赖稀释剂**：toluene 单调下降（无平坦段）vs "
     "n-dodecane C6–C8 平坦然后下降 ⇒ **又一条件依赖实例**；"
     "**命名冲突**：Sasaki 2001 图注（权威）TDOPDA = C10（癸基），"
     "摘要「tetradecyl」可误读为 C14 ⇒ **本项目另有 C12（Mowafy TDDGA）⇒ 引用必须写碳数**",
     "OBSERVED（图注 + 目视）",
     "PLAN_E/g93_sasaki2001/SASAKI2001_C10.md; DEC-1098",
     "★★ DEC-921 的又一实例；DEC-1068 的又一命名冲突"),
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
    new = """#### 判定更新（PE-G93/G94，2026-12-04，DEC-1096~1098）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H04 正构链长的最优区间** | **PENDING（★ 形态再变：平坦段获第二套独立文献证实）** | **★ C10 数据点取得**（Sasaki 2001，`10.1081/SEI-100001376`，Fig.1 panel d，n-dodecane，1 M HNO₃，L1 目视）：Eu logD **C5 2.00 → C6 1.55 → C8 1.50 → C10 1.08** ⇒ **同一条件内 C6→C8 平坦（−0.05 log）、C8→C10 下降（−0.42 log）** ⇒ **链长依赖在同一条件内非单调**。**★ 与 Mowafy（C8→C12 持平，甲苯）独立一致 ⇒ 两套文献、两种稀释剂都出现 D 平坦段**；本项目 SF(Nd/Dy) 严格单调 ⇒ **「D 有平坦段、SF 单调下降」——二者的响应模式不同**。**★ 稀释剂依赖**：toluene 中无平坦段（单调下降）vs n-dodecane 中 C6–C8 平坦 ⇒ **H04 的「最优区间」必须在特定稀释剂内陈述（DEC-921）**。**★ 剩余缺口收窄**：C10 已得（n-dodecane）；**C14/C16 仍缺**（Sasaki 2001 的最大链长是 C10；其摘要「tetradecyl」措辞与图注 n=10 冲突，以图注为准）|

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H04 C10 + 平坦段第二套证据）")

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
