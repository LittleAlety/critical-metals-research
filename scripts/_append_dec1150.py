#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1150.py — 记录文献可达性判定 + 一次「新发现」的纠正（DEC-1150~1152）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 本轮尝试获取两篇候选文献（H02/H01 用），全部不可达；
                    并发现上轮 DEC-1147 把一个【已登记】的发现当成了新发现。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1150.py
"""
import re

DECS = [
    ("DEC-1150",
     "【★★★★★★ ★★ 两篇候选文献的**可达性判定**：H02 的最佳候选【确认为不可得】，"
     "H01 的第四类同分异构体对【CC-BY 但三路皆封】】 "
     "**★ ① J. Rare Earths 2025, 43(4), 815–821**（`10.1016/j.jre.2024.04.011`，"
     "「Extraction properties of diglycolamide for rare earth: Contribution of N-substituents」，"
     "**13 个系列变化配体，含 branched N-取代基**）—— "
     "**OpenAlex：`is_oa=False`、`oa_status=closed`、`any_repository_has_fulltext=False`**；"
     "**Semantic Scholar：`openAccessPdf.status=CLOSED`，且【连摘要都没有】**；"
     "**scihub：两镜像均 captcha / verification page。**"
     "**⇒ 该文【确认为不可得】—— 它不是「不存在」，而是「存在但所有可达路径都被封」。**"
     "**★ ② RSC NJ 2023**（`10.1039/d2nj05663a`，「Synthesis and evaluation of new modified "
     "diglycolamides with **different stereochemistry**」—— **syn/anti 非对映体**，"
     "即**第四类同分异构体对（立体异构）**）—— "
     "**OpenAlex：`is_oa=True`、`oa_status=hybrid`、CC-BY，且有 3 个位置**："
     "**RSC 主站（403 Forbidden）、University of Twente 仓库（403）、JuSER/Jülich（返回 248 字节 HTML，被拦）** "
     "⇒ **CC-BY 但仍不可得**。"
     "**★ ⇒ 对本项目的意义**：**「文献可得」这一缺口类型必须细分为三档**："
     "**（i）存在且已取到**；**（ii）存在但不可得（本轮的 2 篇）**；**（iii）不存在**。"
     "**只有（ii）与（iii）都排除了，才能说「需要新实验」。**",
     "PLAN_E/g134_literature_access/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1151",
     "【★★★★★★ ★★ **纠正 DEC-1147 的「新发现」表述**：「La/Ce/Pr = 1:2、其余 11 个 = 1:3」"
     "**本项目早已登记（DEC-877 / PC05）** —— 上轮把它当成新发现，是我没查已有记录】 "
     "**★ 事实**：DEC-877（PC05，2026-12-03）在「络合物种证据：能回答与不能回答的明确边界」里"
     "**逐字记载**：「**能回答**：… ③ **La/Ce/Pr = 1:2，其余 11 个 = 1:3**」。"
     "**★ 而上轮 DEC-1147 写成「H08 获得逐元素的物种证据（PE-G132）」并把"
     "「同一配体/介质/酸度/浓度，仅因金属不同，化学计量从 1:2 变到 1:3」当作本轮所得 "
     "⇒ **这个「发现」早在 2026-12-03 就已登记，本轮只是从 d1ra07020g 原文"
     "找到了它的**出处**（此前是 PC05 的二手记录，现在是原文逐字）。**"
     "**★ ⇒ 必须重新表述**：**本轮的真实贡献不是「发现了逐元素 n」，"
     "而是「为已登记的结论补上了原文出处的逐字引证」** —— "
     "这两件事在证据等级上不同（二手记录 → 原文 L2），但**不是新事实**。"
     "**★ 这是本项目第四次「以为缺/以为新、其实已有」**"
     "（前三次：H02 的 Stamberga 4/5/6、H16 的 Zhao α/β、H16 的本项目 CSV 的 unc 列）。"
     "**★ ⇒ 纪律再强化**：**任何要写「新发现」的地方，第一步必须是"
     "在 DECISIONS.md 里检索该事实的关键词（不是凭记忆）** —— "
     "本轮我就是先写、后检索，才产生这个错误。",
     "PLAN_E/g134_literature_access/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1152",
     "【★★★★★★ ★ H02 的缺口状态**再精确一档**：本项目自己已有 3 组同分子式配体，"
     "且已分析过（DEC-875），结论是「三种支化形式效应方向不一致」】 "
     "**★ 本项目自己的数据（Mowafy 2014，10 个配体，每个 8 金属，严格同条件）**"
     "**含 3 组同分子式配体**（DEC-875：**C36 三个 / C20 两个 / C28 两个**）。"
     "**★ 当时（PC03）的结论**：**组内 Lu/La 只差 1.16–1.64×、Nd/Dy 只差 1.17–1.75×**；"
     "**但拆开看「三种支化形式效应方向不一致」** ——"
     "**C36 全支化（T2EHDGA）ΔlogD 在 ±0.1 内几乎无影响**；"
     "**C20（TIBDGA）只有 Nd 一个点变 −0.286**；"
     "**C36 半支化（D2EHDODGA）ΔlogD 系统性约 −0.2（7/8 为负）** "
     "⇒ **当时据此判 H02 为 NOT_IDENTIFIABLE。**"
     "**★ ⇒ H02 的缺口必须表述为三档**："
     "**（i）已有的 3 组同分子式配体：[已分析，结论「方向不一致」]；**"
     "**（ii）Stamberga 的 4/5/6（β→δ→ε）：[已分析，与链长不可分离]；**"
     "**（iii）干净的「同碳数 × ≥3 个支化位置」系列：[J. Rare Earths 2025 可能是，但不可得]。**"
     "**★ ⇒ 因此 H02 的正确表述不是「需化学合成」，而是：**"
     "**「在可得数据上，支化位置与链长/支化次数不可分离；可能的干净系列存在于一篇不可得的文献中。」**",
     "PLAN_E/g134_literature_access/",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C625",
     "★★ **两篇候选文献的可达性判定**：**J. Rare Earths 2025**（`10.1016/j.jre.2024.04.011`，"
     "13 个系列变化配体）—— **closed、无摘要、scihub 两镜像 captcha ⇒ 不可得**；"
     "**RSC NJ 2023**（`10.1039/d2nj05663a`，**syn/anti 非对映体 = 第四类同分异构体对**）—— "
     "**CC-BY 但 RSC 403 / Twente 403 / JuSER 被拦 ⇒ 仍不可得**；"
     "**⇒ 「文献可得」须细分为三档：(i) 已取到 / (ii) 存在但不可得 / (iii) 不存在**",
     "OBSERVED（OpenAlex + S2 + scihub + 三条仓库路径逐一尝试）",
     "PLAN_E/g134_literature_access/; DEC-1150",
     "★★ 只有 (ii)(iii) 都排除后才能说「需新实验」"),
    ("C626",
     "★★ **纠正 DEC-1147 的「新发现」表述**：「**La/Ce/Pr = 1:2、其余 11 个 = 1:3**」"
     "**本项目早已登记（DEC-877 / PC05，2026-12-03）**；上轮把它当成新发现是**没先检索已有记录**；"
     "**本轮真实贡献 = 为已登记结论补上原文逐字出处（二手 → L2 原文），不是新事实**；"
     "**这是第四次「以为新/以为缺、其实已有」** ⇒ "
     "**纪律：写「新发现」前必须先在 DECISIONS.md 检索关键词（不凭记忆）**",
     "DERIVED（纠错记录）",
     "PLAN_E/g134_literature_access/; DEC-1151",
     "★★ 先写后检索 = 错误来源"),
    ("C627",
     "★ **H02 缺口再精确一档**：本项目自己已有 **3 组同分子式配体**（Mowafy，C36×3/C20×2/C28×2）"
     "且已分析（DEC-875：**三种支化形式效应方向不一致** ⇒ 当时判 NOT_IDENTIFIABLE）；"
     "加上 Stamberga 4/5/6（β→δ→ε，与链长不可分离）；"
     "⇒ **H02 缺口三档**：(i) 已有 3 组已分析；(ii) Stamberga 已分析但混淆；"
     "(iii) 干净的「同碳数 × ≥3 位置」系列可能在不可得文献中 ⇒ "
     "**正确表述不是「需合成」，而是「位置与链长/支化次数不可分离」**",
     "OBSERVED（已有记录汇总）+ DERIVED（缺口分档）",
     "PLAN_E/g134_literature_access/; DEC-1152",
     "★★ 三档缺口比单一「需新实验」精确")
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