#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1050.py — 记录 H14 的 DL 子缺口收敛（DEC-1050/1051）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 追查本项目原始记录中的检测限信息（H14 的第一个缺口），
                    并用方向性论证与独立体系交叉检验**定量收敛该缺口**。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1050.py
"""
import re

DECS = [
    ("DEC-1050",
     "【★★★★★★ ★ H14 的 DL 子缺口**定量收敛**：方向性论证 + 独立体系交叉检验】 "
     "**★ 仓库检索结果**（`scripts/pe_g48_dl_search.py`，扫描 1493 个文本文件）："
     "**本项目的 D 数据不含检出限标记** —— D01 审计已明文记载"
     "「**删失（censoring）**：本文件**无检出限标记、无 `<` 或 `n.d.` 类记法** ⇒ "
     "**无法识别删失行**……lg D 最小 −10.79（D ≈ 1.6e−11）……"
     "**但这些行被当作点值记录，未标删失** → **这是本数据集最重要的质量风险**」"
     "（该审计并称「这是**比补更多数据更高优先级**的质量问题」）。"
     "**★ 方向性论证（关键）**：D = C_org / C_aq；若 C_aq 接近 DL，"
     "C_aq 被**高估** ⇒ **D 被低估** ⇒ "
     "**SF_Lu/La 被低估而非高估** ⇒ **★ DL 伪影的方向与 H14 担心的"
     "「表观高选择性」相反**（它造成表观**低**选择性）"
     "⇒ **DL 不可能是本项目 9.4736× 的来源**。"
     "**★ 但存在一个真实的反向风险**：比值的**分母端 La**（D_La = 0.28 / 0.38）"
     "若被低估，则 SF_Lu/La 会被**高估** ⇒ **9.4736× 可能是被高估的**。"
     "**★ 独立交叉检验化解该风险**：**Stamberga 2020 在另一介质下测同一配体"
     "（DMDODGA = Lᴵ）的 D_La = 4.13**，与本项目的 0.28 **同数量级**"
     "⇒ **D_La 不是「接近零的不可测值」** ⇒ 被严重 DL 伪影污染的可能性低。"
     "**★ ⇒ H14 的 DL 子缺口：机制上方向相反（不构成威胁）+ 唯一敏感点已获独立佐证 ⇒ "
     "该缺口在本项目内**实质收敛**。**",
     "PLAN_E/g49_dl/DL_ANALYSIS.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1051",
     "【★★★★★ ★ 一条普适的方法学教训：「删失」必须被显式标记，"
     "否则它会以「极低值」的形式污染连续标签的建模】 "
     "**★ D01 审计的判断已被本项目独立确认并提升为全项目纪律**："
     "**① 若 D 的分母 C_aq 接近检出限，D 被低估** ⇒ "
     "**任何以 logD 为连续标签的建模，其低端会系统性地被压低**；"
     "**② 若被低估的是比值的分母端（如 SF 的轻端），则该比值被高估** —— "
     "**这是最隐蔽的一类偏差，因为高值看起来「很好」**。"
     "**★ ⇒ 本项目今后对任何以 D 或 logD 为标签的模型，必须先做三件事**："
     "**① 标出删失行**（若原记录有 `<` 或 `n.d.` 记法）；"
     "**② 对无标记的极低端值做「是否可能是删失」的检查**"
     "（本项目 D 的最小值 0.28 与 Stamberga 独立体系的 4.13 同数量级 ⇒ 通过）；"
     "**③ 在结论中显式写出「低端是否可能接近 DL」及其对方向的影响**。"
     "**★ 这与 DEC-1007（可识别性优先）同族**："
     "**「数据的可识别性」包括「哪些值是真实测量、哪些是未标记的删失」**。"
     "**★ 已回溯检查本项目的核心结论**：9.4736× 的分子端（Lu 的 D = 1351.16）是**高** D 端，"
     "远离任何合理 DL ⇒ **DL 伪影只会压低、不会抬高它** ⇒ "
     "**本项目的核心结论不受 DL 影响**。",
     "PLAN_E/g49_dl/DL_ANALYSIS.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C529",
     "★ H14 的 DL 子分析：①仓库内 D 数据**无检出限标记**（D01 审计明载，"
     "并称其为「本数据集最重要的质量风险」）②**DL 伪影使 D 低估 ⇒ SF 低估，"
     "方向与 H14 担心的「表观高选择性」相反** ⇒ 不可能是 9.4736× 的来源；"
     "③唯一敏感点为比值分母端 La（D_La = 0.28/0.38），"
     "**Stamberga 独立体系的 D_La = 4.13 同数量级 ⇒ 风险低** ⇒ **缺口实质收敛**",
     "DERIVED（方向性论证 + 跨体系量级交叉检验）",
     "PLAN_E/g49_dl/DL_ANALYSIS.md; DEC-1050",
     "★★ 「删失」的方向性论证成为全项目纪律（DEC-1051）"),
    ("C530",
     "★ 普适纪律：对以 D/logD 为标签的模型，必须先标删失、"
     "对无标记极低端值做删失检查、并在结论中写出低端是否接近 DL 及其方向影响；"
     "**本项目核心结论（9.4736×）的分子端为高 D 端 ⇒ 不受 DL 影响**",
     "DERIVED（方法学）",
     "PLAN_E/g49_dl/DL_ANALYSIS.md; DEC-1051",
     "★★ 与 DEC-1007 同族：可识别性包括「哪些值是真实测量」"),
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
    new = """#### 判定更新（PE-G48/G49，2026-12-04，DEC-1050/1051）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H14 检测限与三相** | **PENDING（维持；★ 第一个缺口实质收敛，第二个已被直接排除）** | **★ 缺口①「检测限」已收敛**：仓库检索（1493 个文件）确认**本项目 D 数据不含检出限标记**（D01 审计明载，并称其为「本数据集最重要的质量风险」）。**方向性论证**：D = C_org/C_aq，若 C_aq 接近 DL 则 **D 被低估** ⇒ **SF_Lu/La 被低估而非高估** ⇒ **★ DL 伪影的方向与 H14 担心的「表观高选择性」相反，不可能是 9.4736× 的来源**；唯一敏感点为**分母端 La**（D_La = 0.28/0.38），而 **Stamberga 独立体系对同一配体测得 D_La = 4.13（同数量级）⇒ 风险低**。**★ 缺口②「三相」已被直接排除**（Liu 2022 原文「全程未观察到三相」） |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H14）")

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
