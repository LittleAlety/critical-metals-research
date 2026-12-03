#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1021.py — Ravi 2016 同分异构体组审计与「不均衡度不是同一个量」的判据（DEC-1021/1022）
============================================================
CALIBER_CARD
  C  Context      : 沿 PE-G25 的审计副产品推进：在「同 C/O 比」的系列中找 H01 所需的
                    「同组成不同分配」对照。审计 Ravi 2016 的 5 个配体后，
                    得到了一个**关键的方法学判据**。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1021.py
"""
import re

DECS = [
    ("DEC-1021",
     "【★★★★★ Ravi 2016 的 5 个配体中，4 个是真正的同分异构体组，但它们不能检验 H01】 "
     "**★ Ravi 2016 摘要原文的完整名称**给出了确切的臂分配："
     "**TODGA** = N,N,N′,N′-tetraoctyl；"
     "**DEHDODGA** = **N,N-di-2-ethylhexyl-N′,N′-di-octyl**；"
     "**TEHDGA** = N,N,N′,N′-tetra-2-ethylhexyl；"
     "**D²DHDGA** = **N,N-di-decyl-N′,N′-di-hexyl**；"
     "**DBD³DGA** = N,N-di-butyl-N′,N′-di-dodecyl。"
     "**★ 总组成审计**：**TODGA / D²DHDGA / DEHDODGA / TEHDGA 的总组成同为 C64H136**"
     "⇒ **它们构成一个真正的同分异构体组**（DBD³DGA 为 C104H216，单独）。"
     "**★ 实测 D 排序（L2，印刷正文）**：TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA。"
     "**★ 关键读法**：**对称且全正构的 TODGA 最好，对称但全支化的 TEHDGA 最差**，"
     "三个不对称的居中 ⇒ **在该体系中「对称/不对称」不是决定 D 的因素**，"
     "「两端的取代基身份」才是。"
     "**★ ⇒ 因此 Ravi 2016 的同分异构体组虽强，却不能直接用于 H01 的方向性检验**。",
     "PLAN_E/g26_ravi2016_audit/ravi2016_composition_audit.csv",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-1022",
     "【★★★★★★ ★★ 一条关键的方法学判据：「不均衡度」至少有两个互不相同的量】 "
     "**★ 两个独立体系的对照（`scripts/pe_g27_h01_curve.py`）**："
     "**体系 B（本项目 Lᴵ/Lᴵᴵ）**：总组成相同（Me×2+Oct×2），"
     "变的是「**同一组取代基在两端如何分配**」"
     "（Lᴵ 每端各 1×Me+1×Oct；Lᴵᴵ 一端 2×Me、另一端 2×Oct）"
     "⇒ **SF_Lu/La 4825.5714 vs 509.3684（9.4736×）** ⇒ **支持 H01**。"
     "**体系 A（Ravi 2016）**：变的是「**两端的取代基身份**」"
     "（组成也变）⇒ **分离的是身份维度，不是分配维度**。"
     "**★ ⇒ 「不均衡度」不是一个单维量**："
     "**① 分配不均衡度**（同一组取代基在两端的分布）—— **H01 问的是这个**；"
     "**② 身份不均衡度**（两端取代基种类的差异）—— Ravi 2016 的对照是这个。"
     "**★ 二者不矛盾，但也不能互相代替**。"
     "**★ ⇒ 由此得到 H01 的检验设计要求（精确化）**："
     "**要检验 H01，必须用「同组成、不同分配」的异构体对**，"
     "且**必须与「同 C/O 比但不同身份」的系列分开报告**。"
     "**★ 当前可得的「同组成不同分配」对**："
     "**① 本项目 Lᴵ/Lᴵᴵ**（唯一的镧系 SF 数据）；"
     "**② Kolesar 2024 的 6 组**（C12H25 / C14H30 / **C16H34 三者一组** / C18H38 / C20H42 / C9H20）"
     "—— **但它们在 Kolesar Table 1 中只有 D，没有 SF 与全镧系** ⇒ "
     "**需回到各自的原始文献（Ravi 22/24/28/31/33/34、Mossand 21/32、Tokheim 28）取数据**。",
     "PLAN_E/g27_h01_curve/H01_TWO_SYSTEM_CHECK.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C499",
     "★ Ravi 2016 的同分异构体组：**TODGA / D²DHDGA / DEHDODGA / TEHDGA 总组成同为 C64H136**"
     "（DBD³DGA 单独 C104H216）；D 排序 TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA；"
     "**对称/不对称不是决定因素，两端「身份」才是**",
     "OBSERVED（摘要原文完整名称 + 印刷正文排序，L2）",
     "PLAN_E/g26_ravi2016_audit/ravi2016_composition_audit.csv; DEC-1021",
     "★ 该组不能直接检验 H01（变的是身份不是分配）"),
    ("C500",
     "★ 「不均衡度」是两个独立的量：**分配不均衡度**（同组成两端的分布，H01 所问）"
     "vs **身份不均衡度**（两端取代基种类的差异，Ravi 2016 的对照）"
     "⇒ 二者不可互相代替；H01 检验必须用「同组成不同分配」的异构体对",
     "DERIVED（方法学判据）",
     "PLAN_E/g27_h01_curve/H01_TWO_SYSTEM_CHECK.md; DEC-1022",
     "★ 明确了下一步：回 Kolesar 各组配体的原始文献取 SF/全镧系数据"),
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
    new = """#### 判定更新（PE-G26/G27，2026-12-04，DEC-1021/1022）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H01 两端取代基分布均衡** | **SUPPORTED_WEAK（维持；★ 检验设计已精确化）** | **★ Ravi 2016 的 5 个配体中 4 个是真正的同分异构体组**（TODGA/D²DHDGA/DEHDODGA/TEHDGA，总组成同为 C64H136），但其 D 排序显示**对称/不对称不是决定因素、两端「身份」才是** ⇒ **该组不能直接检验 H01**。**★ 由此得到关键判据：「不均衡度」至少有两个独立的量** —— **分配不均衡度**（H01 所问）与**身份不均衡度**（Ravi 2016 的对照）；**二者不可互相代替** ⇒ **H01 检验必须用「同组成、不同分配」的异构体对**。**★ 当前可得的此类对**：本项目 Lᴵ/Lᴵᴵ（唯一含镧系 SF）+ Kolesar 的 6 组（**但其 Table 1 只有 D，无 SF/全镧系** ⇒ 需回各自原始文献取数） |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H01 检验设计）")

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
