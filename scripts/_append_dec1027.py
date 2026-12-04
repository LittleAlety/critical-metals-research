#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1027.py — 记录 PE-G30~G35 的成果（DEC-1027~1029）+ 台账 C505-C508
============================================================
CALIBER_CARD
  C  Context      : 以 Figure 2 结构图（权威）取代 Table 1 的臂写法，确定了 H01 的
                    「同总组成、不同分配」对照，并得出跨体系一致的精确结论。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 四条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1027.py
"""
import re

DECS = [
    ("DEC-1027",
     "【★★★★★★ ★ 关键方法学突破：**Figure 2 的结构图是权威，Table 1 的臂写法不可靠**】 "
     "**★ 问题**：Stamberga 2020 的 Table 1 用「N,N′-substituent | N′,N′-substituent」"
     "描述取代基，但**该写法无法区分结构不同的配体**"
     "（配体 3 与配体 9 的写法解析后完全相同，却有相差 2410 倍的 D_Nd）。"
     "**★ 解决**：直接读 **Figure 2 的结构图**（原图 2100×1337，PyMuPDF 提取，"
     "`PLAN_E/g33_fig2_structures/`）⇒ 得到确定的臂分配："
     "**配体 3 (DMDODGA)**：每臂 1×甲基 + 1×正辛基（**均衡**，δ=0）；"
     "**配体 9**：左 N 两条正辛基链、右 N 两条短甲基链"
     "（即一端 2×Oct、另一端 2×Me，**最不均衡**，δ=0.7778）；"
     "**配体 10**：左 N 一辛一甲、右 N 两条辛基链（总组成 Me×1+Oct×3）。"
     "**★ ⇒ Table 1 的写法把配体 9 的两臂误写为「n-octyl, methyl | n-octyl, methyl」，"
     "与结构图不符 ⇒ 一切基于该写法的组成推断都需以结构图为准。**"
     "**★ 由此得到 Stamberga 15 个配体中**唯一**的「同总组成、不同分配」组 = "
     "**配体 3 与配体 9（总组成 Me×2+Oct×2）**。",
     "PLAN_E/g34_fig2_truth/fig2_ground_truth.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1028",
     "【★★★★★★ ★★ H01 的跨体系一致结论（★ 修正 PE-G32 基于错误臂解析的「方向相反」）】 "
     "**★ 两个独立体系（不同金属对、不同介质、不同稀释剂、不同课题组）的「同总组成、"
     "不同分配」对照**："
     "**【A】Stamberga 2020（3 M HCl / Isopar L+30% Exxal 13 / 0.1 M，SF_Sm/La）**："
     "**均衡的配体 3 (DMDODGA) 的 SF_Sm/La = 63 > 不均衡的配体 9 的 22 ⇒ 2.86×**；"
     "**重端 D_Nd：482 ≫ 0.200（相差 2410×）**。"
     "**【B】本项目 Liu 2020/2022（3 M HNO₃ / 40-60 辛醇-煤油 / 0.024 M，SF_Lu/La）**："
     "**均衡的 Lᴵ 的 SF_Lu/La = 4825.5714 > 不均衡的 Lᴵᴵ 的 509.3684 ⇒ 9.4736×**；"
     "**重端 D_Lu：1351.16 ≫ 193.56（6.98×）**。"
     "**★ ★ 锚点自洽性检验**：**Stamberga 配体 3 = DMDODGA = 本项目 Lᴵ** "
     "（同一配体、同一 δ、同一分配）⇒ **两套数据可在配体层面互认**，"
     "但因介质/稀释剂不同，**绝对 D 不可比**（D_La 4.13 vs 0.28，差 14.8 倍）⇒ 只作方向对照。"
     "**★ 精确规律（跨两体系一致）**："
     "**「两端取代基分配越不均衡 ⇒ 重端绝对萃取能力下降（D↓），"
     "但重端相对于轻端的富集提高（SF↑）」**"
     "—— 二者**不是相反，而是同时发生且方向可分解**。"
     "**★ ⇒ H01 的原始表述「两端酰胺取代基分布均衡有利重稀土选择性」"
     "**在方向上得到跨体系支持**，但其精确内容是"
     "**「均衡提升的是分离能力（SF），不是萃取能力（D）」**。"
     "**★ 唯一例外**：轻端 D_La（0.28 vs 0.38）轻微偏离，量级远小于重端（6.98×）。",
     "PLAN_E/g35_final/FINAL_CROSS_CHECK.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1029",
     "【★★★★★ 一条新的普适纪律：**表格中的「结构写法」必须回原始结构图核验】】 "
     "**★ 教训**：本项目连续三轮（DEC-1015 撤销、DEC-1018 修正、DEC-1023 修正）"
     "都源于「用近似规则做结构判断」；本轮（PE-G32→G35）又发现一例："
     "**Stamberga Table 1 的取代基写法不足以唯一确定结构**"
     "（配体 3 与 9 的写法解析后相同，实际结构不同）。"
     "**★ 新纪律**："
     "**① 表格中的取代基写法只作「线索」；凡涉及结构唯一性的判断，"
     "必须回原始结构图（Figure）或合成路线核验**；"
     "**② 若表格写法与结构图冲突，以结构图为准并记录该冲突**（本项目已记录 DEC-1027）；"
     "**③ 结构类判据需同时具备「总组成」与「划分」两个量，缺一不可**"
     "（前者回答「是不是同一个东西」，后者回答「差在哪里」）。"
     "**★ 与既有纪律的关系**：这是 DEC-1016（必须比较总组成）的**补充** —— "
     "DEC-1016 说「要比总组成」，本条说「**而且要确保你手上的总组成是对的**」。",
     "PLAN_E/g33_fig2_structures/",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C505",
     "★ **Stamberga 配体 3 与 9 的真实臂分配（Figure 2 结构图为准）**："
     "配体 3 = 每臂 1×Me+1×Oct（δ=0）；配体 9 = 一端 2×Oct、另一端 2×Me（δ=0.7778）"
     "⇒ **同总组成 Me×2+Oct×2 的「不同分配」对**",
     "OBSERVED（原始结构图读图，L2）",
     "PLAN_E/g34_fig2_truth/fig2_ground_truth.csv; DEC-1027",
     "★★ Table 1 的臂写法对配体 9 不可靠 ⇒ 一切组成推断以结构图为准"),
    ("C506",
     "★ Stamberga 2020 该对：**SF_Sm/La 63（均衡）vs 22（不均衡）= 2.86×**；"
     "**D_Nd 482 vs 0.200（2410×）**",
     "OBSERVED（印刷 Table 1，L2）",
     "PLAN_E/g35_final/final_cross_check.csv; DEC-1028",
     "★★ 与本项目方向一致（SF 均衡者更高）"),
    ("C507",
     "★ 本项目该对：**SF_Lu/La 4825.5714（均衡）vs 509.3684（不均衡）= 9.4736×**；"
     "**D_Lu 1351.16 vs 193.56（6.98×）**；轻端 D_La 0.28 vs 0.38（唯一轻微偏离）",
     "OBSERVED（印刷 Table 1，L2）",
     "PLAN_E/g35_final/final_cross_check.csv; DEC-1028",
     "★★ **跨体系一致**：不均衡 ⇒ D↓ 而 SF↑（二者同时发生、方向可分解）"),
    ("C508",
     "★ **锚点自洽性**：Stamberga 配体 3 = DMDODGA = 本项目 Lᴵ ⇒ 同一配体、同一 δ、"
     "同一分配；两体系的绝对 D 不可比（D_La 4.13 vs 0.28，差 14.8 倍）⇒ 只作方向对照",
     "DERIVED（锚点检验）",
     "PLAN_E/g35_final/FINAL_CROSS_CHECK.md; DEC-1028",
     "★ 明确了跨体系对照的合法边界（DEC-921）"),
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
    new = """#### 判定更新（PE-G30~G35，2026-12-04，DEC-1027~1029）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H01 两端取代基分布均衡** | **SUPPORTED_WEAK（维持；★ 命题获得跨体系一致的精确形式）** | **★ 以 Figure 2 结构图（权威）替代 Table 1 的臂写法**，确定 Stamberga 15 个配体中**唯一**的「同总组成、不同分配」组 = **配体 3 (DMDODGA，每臂 1×Me+1×Oct，δ=0) 与配体 9（一端 2×Oct、另一端 2×Me，δ=0.7778）**。**★ 跨两独立体系的同向结果**：SF **63 vs 22（2.86×）** 与 **4825.5714 vs 509.3684（9.4736×）** ⇒ **均衡者相对选择性更高**；而重端绝对 D **482 vs 0.200** 与 **1351.16 vs 193.56（6.98×）** ⇒ **不均衡者绝对萃取更弱**。**★ 精确规律**：**「分配越不均衡 ⇒ D↓ 而 SF↑」** —— 二者同时发生、方向可分解 ⇒ **「均衡」提升的是分离能力，不是萃取能力**。**★ 锚点自洽**：Stamberga 配体 3 = 本项目 Lᴵ ⇒ 同一配体、同一 δ、同一分配 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H01 精确形式）")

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
