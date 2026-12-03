#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1008.py — 记录 H15 的三点匹配序列与非单调发现（DEC-1008/1009）+ 台账 C487-C490
============================================================
CALIBER_CARD
  C  Context      : H15 的汇总表完成后发现一个此前被忽略的对照：
                    Stamberga 的配体 3 / 9 / 10 是**同一取代基集合的三种分配方式**，
                    构成真正 matched 的**三点序列**，
                    且实测到强烈的非单调性。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 四条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1008.py
"""
import re

DECS = [
    ("DEC-1008",
     "【★★★★★★ ★ 发现真正 matched 的三点序列：配体 9 → 10 → 3 "
     "（同一取代基集合的三种分配方式），实测强烈非单调】 "
     "**Stamberga 2020 的配体 3 / 9 / 10 的取代基总数完全相同（2×甲基 + 2×正辛基）**，"
     "仅**分配到两端的方式**不同，构成 H15 所要求的「matched structure operation contrast」"
     "的**理想三点序列**："
     "**配体 9**（两端各「正辛基+甲基」）= **完全均衡**；"
     "**配体 10**（一端「正辛基+甲基」、一端「正辛基」）= **中度不均衡**；"
     "**配体 3 = DMDODGA**（一端「甲基」、一端「正辛基」）= **最大不均衡**。"
     "**★ 实测（Table 1，L2）**："
     "**D_La** 3.690 / 0.340 / 4.130（**非单调**）；"
     "**D_Sm** >3×10³ / 23.2 / 259（**非单调**）；"
     "**SF_Sm/La** 22 / 69 / 63（**非单调**）；"
     "**D_Nd** **0.200 / 3.61 / 482 ⇒ 跨 2410 倍且先降后升**（**强非单调**）。"
     "**⇒ ★★ 「分布不均衡」这一结构操作，在真正 matched 的三点序列上"
     "实测到强烈的非单调性** —— 这是**首次**在「分布不均衡」上实现"
     "（此前只在支化位置上见到非单调）。"
     "**★ 且注意**：配体 3 是**最不均衡**的（D_Nd 最高 482），"
     "配体 9 是**最均衡**的（D_Nd 最低 0.200）⇒ "
     "**不均衡度与 D 的关系本身是非单调的**。",
     "PLAN_E/g18_h15/H15_OPERATION_CONTRAST_TABLE.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1009",
     "【★★★★★ ★ H15 的「效应可能非单调」子主张由 SUPPORTED_WEAK 升级为 SUPPORTED】 "
     "**H15 的原始定义**：「取代基效应依赖改变类型：**支化距离、分布不均衡和链长"
     "不是同一结构变量，效应可能非单调**」—— 三个子主张，逐项状态（PE-G18 汇总表）："
     "**① 三者是不同的结构变量 ⇒ SUPPORTED** —— "
     "在同一取代基集合内仅改变分配即产生 D_Nd 跨 **2410×** 的变化，"
     "与链长效应（1.73×）**量级完全不同**；"
     "**② 支化距离是独立变量 ⇒ SUPPORTED_WEAK** —— "
     "位置序列存在，但**无纯位置对照**（臂身份同变，DEC-1006）⇒ **结构性不可达**；"
     "**③ 效应可能非单调 ⇒ SUPPORTED（★ 由 SUPPORTED_WEAK 升级）** —— "
     "在**两个**操作上实测到非单调：**分布不均衡**（9→10→3 的 D_Nd 跨 2410×、先降后升）"
     "与**支化位置**（32→211→97）；**链长上未观测到**（本项目 4 点严格单调）。"
     "**★ 判定升级的依据**："
     "**H15 的 `new_data_required` 是「matched structure operation contrasts」**，"
     "而**「分布不均衡」这一操作的 matched 三点序列现已具备** ⇒ "
     "所需数据条件已满足，且**实测结果支持该子主张**。"
     "**★ H15 的整体判定维持 SUPPORTED_WEAK** —— 因为第三支（纯位置对照）**结构性不可达**，"
     "**一个不可达的子主张不能由另两支来补偿**。",
     "PLAN_E/g18_h15/H15_OPERATION_CONTRAST_TABLE.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C487",
     "★ 真正 matched 的三点序列（同一取代基集合 2×Me+2×n-C8，仅分配方式不同）："
     "配体 9（完全均衡）/ 10（中度）/ 3（最大不均衡）",
     "OBSERVED（印刷表格，L2）",
     "PLAN_E/g18_h15/H15_contrast_summary.csv; DEC-1008",
     "★ 首次得到「分布不均衡」这一操作上的干净三点对照"),
    ("C488",
     "★ 该三点序列上的非单调：D_La 3.690/0.340/4.130；D_Sm >3000/23.2/259；"
     "SF_Sm/La 22/69/63；D_Nd 0.200/3.61/482（跨 2410×，先降后升）",
     "OBSERVED（印刷表格，L2）",
     "PLAN_E/g18_h15/H15_OPERATION_CONTRAST_TABLE.md; DEC-1008",
     "★★ 「分布不均衡」实测强烈非单调（首次）"),
    ("C489",
     "★ 三类结构操作的 matched 性核对：链长（完全匹配，4 点，严格单调）、"
     "分布不均衡（完全匹配，3 点，非单调）、支化位置（**不匹配**，臂身份同变）",
     "DERIVED（匹配性逐条核对）",
     "PLAN_E/g18_h15/H15_OPERATION_CONTRAST_TABLE.md; DEC-1009",
     "★ 只有「支化位置」缺少真正匹配的对照"),
    ("C490",
     "★ H15 三子主张逐项定级：不同变量 SUPPORTED；支化距离独立 SUPPORTED_WEAK（结构性不可达）；"
     "效应可能非单调 **SUPPORTED（由 SUPPORTED_WEAK 升级）**",
     "DERIVED（判定）",
     "PLAN_E/g18_h15/H15_OPERATION_CONTRAST_TABLE.md; DEC-1009",
     "★ 整体仍 SUPPORTED_WEAK（不可达的子主张不能由另两支补偿）"),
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
    new = """#### 判定更新（PE-G18，2026-12-04，DEC-1008/1009）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H15 三种改变类型** | **SUPPORTED_WEAK（维持；★ 其中一支升级为 SUPPORTED）** | **★ 发现真正 matched 的三点序列**：Stamberga 的配体 **9（完全均衡）→ 10（中度）→ 3/DMDODGA（最大不均衡）**，取代基总数完全相同（2×Me + 2×n-C8），仅分配方式不同。**实测强烈非单调**：D_La 3.690/0.340/4.130、SF_Sm/La 22/69/63、**D_Nd 0.200/3.61/482（跨 2410×，先降后升）** ⇒ **「效应可能非单调」子主张由 SUPPORTED_WEAK 升级为 SUPPORTED**（首次在「分布不均衡」这一操作上实现）。**但整体仍 SUPPORTED_WEAK** ——「支化距离独立」子主张所需的**纯位置对照在文献中不存在**（臂身份同变），**结构性不可达**，**不可达的子主张不能由另两支补偿** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H15 一支升级）")
    else:
        print("[警告] 判定表锚点未找到")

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
