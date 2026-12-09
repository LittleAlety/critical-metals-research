#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1015.py — ★ 自我纠错：撤销 DEC-1008/1009 的错误前提（DEC-1015/1016）+ 台账修订
============================================================
CALIBER_CARD
  C  Context      : 核查发现 **DEC-1008/1009 的前提错误**，必须撤销并修订下游结论。
  A  Assumption   : 纯文本插入 + 台账行修订。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 撤销 DEC-1008/1009 的相关主张，下调 H15 的子主张定级，并落一条新台账
  R  Reproduce    : python scripts/_append_dec1015.py
"""
import re

DECS = [
    ("DEC-1015",
     "【★★★★★★ ★★ 自我纠错：DEC-1008/1009 的「同一取代基集合三点序列」前提错误，予以撤销】 "
     "**错误内容**：DEC-1008/1009 声称「Stamberga 2020 的配体 **3 / 9 / 10** 的取代基总数"
     "完全相同（2×甲基 + 2×正辛基），仅分配到两端的方式不同，构成 **H15 所需的"
     "「matched structure operation contrast」的理想三点序列**」，"
     "并据此把 H15 的「效应可能非单调」子主张由 SUPPORTED_WEAK 升级为 SUPPORTED。"
     "**★ 核查方法**：用 `scripts/pe_g24_composition_check.py` 把每个臂的逗号写法"
     "**展开为取代基多重集**（例：「n-octyl, methyl」= 1 个辛基 + 1 个甲基），"
     "再统计全部取代基的总组成。**★ 核查结果**："
     "**配体 3 = 甲基×1 + 正辛基×1**（**二取代基 DGA**，不是四取代基）；"
     "**配体 9 = 甲基×2 + 正辛基×2**；**配体 10 = 甲基×1 + 正辛基×2**。"
     "**⇒ 三者的总组成互不相同 ⇒ 不存在「同一集合、不同分配」的配体对。**"
     "**★ 因此**："
     "**① 「9 → 10 → 3 构成同一取代基集合的不均衡度递增三点序列」不成立**；"
     "**② 由该前提推出的「分布不均衡实测到强烈非单调（9→10→3 的 D_Nd 跨 2410×、先降后升）」"
     "必须撤销**（那三个数来自**总组成不同的三个配体**，"
     "混合了「分布」与「组成」两个变量，**不是干净的分布不均衡对照**）；"
     "**③ H15 的「效应可能非单调」子主张的升级必须撤回**。"
     "**★ 幸而非单调性在另一处独立成立**：Stamberga 的**支化位置系列 B**"
     "（配体 13/14/15，SF_Sm/La **32 → 211 → 97**）⇒ "
     "「效应可能非单调」仍由**支化位置**这一个操作支持 ⇒ "
     "H15 整体判定仍为 **SUPPORTED_WEAK**（不降级），"
     "但其「升级依据」必须换成本条。",
     "scripts/pe_g24_composition_check.py",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1016",
     "【★★★★★ ★ 由此得到一条普适的「matched」判定纪律：必须比较**总组成**，"
     "而不是比较「臂」】 "
     "**★ 本次错误的根源**：把「两个臂的取代基写法」当成「分子的取代基集合」，"
     "忽略了 Table 1 的臂写法里**逗号分隔表示同一臂上有多个取代基**"
     "（如「n-octyl, methyl」）。"
     "**★ 判定规则（此后所有「matched 对照」必须遵守）**："
     "**① 先把每个臂展开为取代基多重集**；"
     "**② 比较两分子的总组成多重集**；"
     "**③ 只有总组成相同才可能是「同分异构体」**（分配方式不同的对照）；"
     "**④ 总组成不同 ⇒ 该对照必然同时改变「组成」与「分配」两个变量，不是 matched 对照**。"
     "**★ 与既有纪律的关系**：本条是 **DEC-921（口径一致）** 在「结构对照」场景下的具体化 —— "
     "**比较任何两个分子/体系前，必须先确认它们是「同一物的两个状态」"
     "还是「不同的物」**。"
     "**★ 该纪律的直接后果**："
     "**① 本项目目前已确认存在的真正「同总组成异构体对」为零**"
     "（Stamberga 15 个、Kolesar 16 个配体中均未发现）⇒ "
     "**H01 的「matched N substitution arrangements」在本项目可及的全部文献中不可得**；"
     "**② H15 的「分布不均衡」子主张在现有文献中缺 matched 对照** ⇒ "
     "该子主张只能靠**结构推演 + 本项目新实验**推进；"
     "**③ Kolesar 的 16 个 DGA 全部是「R1 ≠ R2 的不对称」配体，"
     "其对称/不对称轴是「取代基身份」而非「同一集合的分配」** ⇒ "
     "它们是「取代基身份」维度的对照，**不是** H01 所要的「分配」维度对照。",
     "scripts/pe_g24_composition_check.py",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C491",
     "★ 自我纠错核查结果：Stamberga 配体 3/9/10 的**总取代基组成互不相同**"
     "（3 = Me×1+Oct×1；9 = Me×2+Oct×2；10 = Me×1+Oct×2）⇒ "
     "不存在「同一集合、不同分配」的配体对 ⇒ DEC-1008/1009 的三点序列前提错误",
     "DERIVED（臂展开后的多重集统计）",
     "scripts/pe_g24_composition_check.py; DEC-1015",
     "★★ 撤销「分布不均衡三点非单调」的结论；H15 的升级依据更换为支化位置系列 B"),
    ("C492",
     "★ 「matched 对照」判定纪律：必须比较**总取代基组成多重集**（臂内逗号须展开），"
     "总组成相同才可能是同分异构体对照；总组成不同则同时改变了「组成」与「分配」两个变量",
     "DERIVED（方法学）",
     "scripts/pe_g24_composition_check.py; DEC-1016",
     "★★ DEC-921 在结构对照场景下的具体化；"
     "★ 后果：已取得文献中真正的同总组成异构体对为**零** ⇒ H01 的该类数据不可得"),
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

    # ---- 修订 C488（原「三点非单调」台账行）----
    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    t2 = t2.replace(
        "| C488 | ★ 该三点序列上的非单调：D_La 3.690/0.340/4.130；D_Sm >3000/23.2/259；"
        "SF_Sm/La 22/69/63；D_Nd 0.200/3.61/482（跨 2410×，先降后升） | "
        "OBSERVED（印刷表格，L2） | PLAN_E/g18_h15/H15_OPERATION_CONTRAST_TABLE.md; DEC-1008 | "
        "★★ 「分布不均衡」实测强烈非单调（首次） |",
        "| C488 | ⚠ **【已撤销 · DEC-1015】** 原记「配体 9/10/3 三点序列上的非单调："
        "D_La 3.690/0.340/4.130；D_Sm >3000/23.2/259；SF_Sm/La 22/69/63；"
        "D_Nd 0.200/3.61/482」——**三个数的总取代基组成互不相同**"
        "（3 = Me×1+Oct×1；9 = Me×2+Oct×2；10 = Me×1+Oct×2）⇒ "
        "**混合了「组成」与「分配」两个变量，不是干净的分布不均衡对照** ⇒ 结论撤销 | "
        "WITHDRAWN（由 DEC-1015 撤销） | PLAN_E/g18_h15/H15_OPERATION_CONTRAST_TABLE.md; "
        "scripts/pe_g24_composition_check.py; DEC-1015 | "
        "⚠ **保留原数值作为「三个不同组成的配体」的事实记录，不作为 matched 对照使用** |")

    add2 = ""
    for cid, claim, kind, src, note in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    # ---- 判定表修订 ----
    p3 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t3 = open(p3, encoding="utf-8").read()
    old = ("| **H15 三种改变类型** | **SUPPORTED_WEAK（维持；★ 其中一支升级为 SUPPORTED）** |")
    new = ("| **H15 三种改变类型** | **SUPPORTED_WEAK（维持；★ 升级已撤回，见 DEC-1015）** |")
    if old in t3:
        t3 = t3.replace(old, new, 1)
    # 在该行后追加撤销说明
    anchor = "**★ 但整体仍 SUPPORTED_WEAK** ——「支化距离独立」子主张所需的纯位置对照"
    if anchor in t3:
        t3 = t3.replace(anchor,
                        "**⚠ 【DEC-1015 撤销】** 原「分布不均衡实测到强烈非单调（9→10→3 的 D_Nd 跨 2410×）」"
                        "**前提错误**：三者的**总取代基组成互不相同**（3 = Me×1+Oct×1；"
                        "9 = Me×2+Oct×2；10 = Me×1+Oct×2）⇒ **不是 matched 对照**。"
                        "**非单调性改由支化位置系列 B（32→211→97）支持**。"
                        "**★ 已取得文献中真正的「同总组成异构体对」为零**（DEC-1016）"
                        "⇒ **H01 的「matched N substitution arrangements」在现有文献中不可得**。\n\n"
                        + anchor, 1)
    open(p3, "w", encoding="utf-8", newline="\n").write(t3)
    print("判定表已修订（H15 升级撤回）")

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    print("C488 状态: %s" % ("已撤销" if "已撤销" in t2 else "★未修订"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
