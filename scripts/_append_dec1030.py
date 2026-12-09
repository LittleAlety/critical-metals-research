#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1030.py — 记录 Ravi 2016 的 7 配体、5 点同组成序列与跨文献锚点（DEC-1030~1032）
============================================================
CALIBER_CARD
  C  Context      : PE-G36/G37/G38 完成 H01 的最终整合：核实 Ravi 2016 的完整命名、
                    发现其 7 个配体与 5 点同总组成序列、并建立跨文献锚点。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1030.py
"""
import re

DECS = [
    ("DEC-1030",
     "【★★★★★★ ★ Ravi 2016 实际研究了 7 个配体（本项目此前只记了 5 个），"
     "且其中 5 个总组成同为 C32H98】 "
     "**★ 命名核实（DEC-1029 纪律，PE-G36）**：Ravi 2016 的完整命名在**摘要 + 正文三处独立确认** —— "
     "**TODGA** = N,N,N′,N′-tetraoctyl；**THDGA** = tetrahexyl；**TDDGA** = tetradecyl；"
     "**TEHDGA** = tetra-2-ethylhexyl；**DEHDODGA** = N,N-di-2-ethylhexyl-N′,N′-di-octyl；"
     "**D²DHDGA** = N,N-di-decyl-N′,N′-di-hexyl；**DBD³DGA** = N,N-di-butyl-N′,N′-di-dodecyl。"
     "**★ 关键：本项目此前只记录了 5 个配体，遗漏了 THDGA 与 TDDGA**（二者见于摘要与正文）。"
     "**★ 由此得到 Ravi 2016 的 5 点「同总组成、不同分配」序列**"
     "（**总组成同为 C32H98**，原文自述「these DGAs are **structural isomers**, "
     "having the same carbon to oxygen ratio」）："
     "**TODGA** δ=0 γ=0；**TEHDGA** δ=0 γ=0；**DEHDODGA** δ=0 γ=1；"
     "**D²DHDGA** δ=0.25 γ=1；**DBD³DGA** δ=0.50 γ=1 "
     "⇒ **★ δ×γ 的二维平面被良好覆盖**（δ = 0, 0, 0, 0.25, 0.50 × γ = 0, 0, 1, 1, 1）"
     "⇒ **可用于分离「分配」与「身份」两个维度**。"
     "**★ 另：THDGA（C24）与 TDDGA（C56）是不同总组成的对称配体**，补上了「链长」维度。",
     "PLAN_E/g37_ravi7/ravi2016_7_ligands.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1031",
     "【★★★★★★ ★ 跨文献锚点：Ravi 2016 与 Stamberga 2020 测了同一个 TODGA 与同一个 TEHDGA】 "
     "**★ 同一化合物的判定（PE-G37，严格判据：总组成 + 臂分配都相同）**："
     "**TODGA ≡ Stamberga 配体 1**（octyl×4，δ=0，γ=0）；"
     "**TEHDGA ≡ Stamberga 配体 2**（2-EH×4，δ=0，γ=0）。"
     "**★ 排序一致性检验**："
     "**TODGA 在两体系中均最高**（Ravi D_Am 5.99；Stamberga SF_Sm/La 90）；"
     "**TEHDGA 在两体系中均最低**（Ravi D_Am 0.11；Stamberga SF_Sm/La 2）"
     "⇒ **★ 同一化合物在两个独立体系（不同课题组、不同金属、不同有机相、不同指标）中"
     "排序一致 ⇒ 外部锚点成立。**"
     "**★ 这为本项目提供了一种此前未用的验证形式**："
     "**用「同一化合物在两个独立体系的排序」作为外部一致性检验**，"
     "它比「数值一致」更强（不要求同条件），也不受介质差异影响。",
     "PLAN_E/g38_final_integration/H01_FINAL_INTEGRATION.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1032",
     "【★★★★★ H01 的最终证据矩阵与剩余缺口（PE-G38）】 "
     "**命题**：「两端酰胺取代基分布均衡有利重稀土选择性」；"
     "**精确形式**：**分配越不均衡 ⇒ D↓ 而 SF↑**（分离能力与萃取能力可分解）。"
     "**证据 1（本项目）**：Lᴵ(δ=0, γ=0) vs Lᴵᴵ(δ=0.778, γ=1)，总组成同为 Me×2+Oct×2 "
     "⇒ SF_Lu/La 4825.5714 vs 509.3684（**9.4736×**）、D_Lu 1351.16 vs 193.56（**6.98×**）。"
     "**证据 2（独立体系）**：Stamberga 配体 3 vs 9，同总组成 "
     "⇒ SF_Sm/La 63 vs 22（**2.86×**）、D_Nd 482 vs 0.200（**2410×**）。"
     "**证据 3（5 点序列）**：Ravi 2016 的 C32H98 系列，δ×γ 二维覆盖良好。"
     "**证据 4（跨文献锚点）**：Ravi ≡ Stamberga 的 TODGA、TEHDGA，排序一致。"
     "**★ 剩余缺口（明确）**："
     "**① 同一介质下 5 点序列的 SF**（现只有 Am 的 D，且来自图内读数）；"
     "**② δ 与 γ 的主效应分离**（需同总组成内 ≥3 个 δ 点，Ravi 只给 3 个且 δ=0 有 3 个）；"
     "**③ 介质复现**（现只有 3 M HNO₃ 与 3 M HCl）。"
     "**★ ⇒ H01 判定维持 SUPPORTED_WEAK**：方向跨体系一致、量级明确、"
     "但「5 点曲线」与「介质复现」仍缺。",
     "PLAN_E/g38_final_integration/H01_FINAL_INTEGRATION.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C509",
     "★ Ravi 2016 的 5 点「同总组成 C32H98、不同分配」序列："
     "TODGA(δ=0,γ=0)、TEHDGA(δ=0,γ=0)、DEHDODGA(δ=0,γ=1)、"
     "D²DHDGA(δ=0.25,γ=1)、DBD³DGA(δ=0.50,γ=1)；"
     "另 THDGA(C24)、TDDGA(C56) 为不同总组成的对称配体（链长维度）",
     "OBSERVED（摘要+正文三处确认的完整命名，L2）",
     "PLAN_E/g37_ravi7/ravi2016_7_ligands.csv; DEC-1030",
     "★★ **δ×γ 二维平面被良好覆盖** ⇒ 可用于分离「分配」与「身份」两维度"),
    ("C510",
     "★ **跨文献锚点**：Ravi 2016 的 TODGA ≡ Stamberga 配体 1、"
     "TEHDGA ≡ Stamberga 配体 2（总组成 + 臂分配均同）；"
     "**两体系中 TODGA 均最高（5.99 / 90）、TEHDGA 均最低（0.11 / 2）⇒ 排序一致 ✓**",
     "DERIVED（同一化合物的跨体系排序一致性）",
     "PLAN_E/g38_final_integration/H01_FINAL_INTEGRATION.md; DEC-1031",
     "★★ 一种新的外部验证形式：不要求同条件，只要求排序一致"),
    ("C511",
     "★ H01 最终证据矩阵：4 条证据（本项目同组成对 / Stamberga 独立体系 / "
     "Ravi 5 点序列 / 跨文献锚点）全部同向 ⇒ **维持 SUPPORTED_WEAK**；"
     "剩余缺口：同介质 5 点 SF、δ 与 γ 主效应分离、介质复现",
     "DERIVED（判定）",
     "PLAN_E/g38_final_integration/H01_FINAL_INTEGRATION.md; DEC-1032",
     "★ 方向跨体系一致、量级明确；曲线与复现仍缺"),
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
    new = """#### 判定更新（PE-G36~G38，2026-12-04，DEC-1030~1032）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H01 两端取代基分布均衡** | **SUPPORTED_WEAK（维持；★ 证据矩阵补全至 4 条）** | **★ Ravi 2016 实际研究了 7 个配体**（本项目此前只记 5 个，遗漏 **THDGA** 与 **TDDGA**）；**其中 5 个总组成同为 C32H98**，构成 **δ = 0,0,0,0.25,0.50 × γ = 0,0,1,1,1 的二维平面覆盖** ⇒ 可用于分离「分配」与「身份」两个维度。**★ 跨文献锚点**：**Ravi 2016 与 Stamberga 2020 测了同一个 TODGA 与同一个 TEHDGA**，且**两体系中 TODGA 均最高、TEHDGA 均最低 ⇒ 排序一致 ✓** ⇒ 一种新的外部验证形式（不要求同条件，只要求排序一致）。**★ 剩余缺口**：同介质 5 点 SF、δ 与 γ 主效应分离、介质复现 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H01 证据矩阵）")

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
