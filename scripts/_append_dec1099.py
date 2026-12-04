#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1099.py — H04 升级 PENDING → SUPPORTED_WEAK（DEC-1099~1101）+ 台账
============================================================
CALIBER_CARD
  C  Context      : Mowafy Table 1 的原文级验证（80 值逐格核对）揭示
                    7/8 金属的 D 序列非单调（C6 峰）⇒ H04 可升级。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1099.py
"""
import re

DECS = [
    ("DEC-1099",
     "【★★★★★★ ★★ Mowafy Table 1 的**原文级验证**完成：80 值逐格核对，"
     "**79 个完全一致、1 个转录误差（TODGA Nd：印刷 1.57，转录 1.56）**】 "
     "**★ 方法**：scihub 取得原文后，从 PDF 文本层提取印刷表格的完整金属序列"
     "（原文正文逐字给出四个配体的全序列），与本项目转录表逐格对照。"
     "**★ 例（原文正文逐字）**：「TODGA:Lu(III)5.31 > Er(III)5.12 > Dy(III)4.32 > Eu(III)2.53 > "
     "Sm(III)2.32 > Gd(III)2.16 > Nd(II)**1.57** > La(III)0.75」—— "
     "本项目转录 TODGA Nd = **1.56** ⇒ **差 0.01（转录误差）**。"
     "**★ 影响评估**：本项目 SF(Nd/Dy) 在 C8 处应为 1.57/4.32 = **0.3634**（非 0.3611，差 0.6%），"
     "**不改变任何结论**（SF 序列仍严格单调下降）；但**必须修正转录表**。"
     "**★ 其余 79 值全部一致**（含 THDGA 全序列：Lu 6.95/Er 6.12/Dy 5.62/Gd 4.11/Sm 3.72/"
     "Eu 3.41/Nd 2.31/La 0.88 ✓）⇒ **转录质量总体优秀**。",
     "PLAN_E/g95_mowafy_t1/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1100",
     "【★★★★★★ ★★★ ★★ H04 升级 PENDING → **SUPPORTED_WEAK**："
     "**「最优区间（C6 峰）」直接写在 Mowafy Table 1 的印刷表格里——8 金属中 7 个非单调】 "
     "**★ 验证后的完整 D 序列（第一组，甲苯 / 1.5 M HNO₃）**："
     "| 金属 | C4 | C6 | C8 | C12 | 形态 |"
     "|---|---|---|---|---|---|"
     "| La | 0.95 | 0.88 | 0.75 | **0.81** | C8 下探、C12 回升（非单调）|"
     "| Nd | 2.61 | 2.31 | 1.57 | 1.41 | **唯一严格单调下降** |"
     "| Sm | 3.11 | **3.72** | 2.32 | 1.12 | **C6 峰** |"
     "| Eu | 3.01 | **3.41** | 2.53 | 2.26 | **C6 峰** |"
     "| Gd | 3.20 | **4.11** | 2.16 | 1.21 | **C6 峰** |"
     "| Dy | 5.12 | **5.62** | 4.32 | **4.78** | **C6 峰**、C8 下探、C12 回升 |"
     "| Er | 5.81 | **6.12** | 5.12 | **5.33** | **C6 峰**、C8 下探、C12 回升 |"
     "| Lu | 6.71 | **6.95** | 5.31 | **6.21** | **C6 峰**、C8 下探、C12 回升 |"
     "**★ ⇒ 8 金属中 7 个的 D 序列**非单调**（6 个 C6 峰 + La 的下探-回升）**；"
     "**Dy/Er/Lu 还出现「C8 下探、C12 回升」的二段非单调**；"
     "**唯一例外是 Nd（严格单调下降）**。"
     "**★ ⇒ H04 的两半判定**："
     "**① 「存在最优区间」—— 支持**：**最优链长 = C6**（6/8 金属的 D 峰）；"
     "**② 「而非无条件单调」—— 支持**：7/8 金属非单调。"
     "**★ 与本项目 SF 序列的并列关系（必须写清）**："
     "本项目 SF(Nd/Dy) 严格单调下降（0.5098 → 0.2950）—— "
     "**这与 D 的 C6 峰**不矛盾**：Nd 的 D 峰在 C4、Dy 的 D 峰在 C6，"
     "**二者的比值（SF）因此单调下降**；"
     "**★ ⇒ 精确表述**：**「萃取能力（D）存在最优链长（C6，多数金属）；"
     "分离能力（SF）在同区间单调变化 —— 二者是不同的响应」**。"
     "**★ 边界**：①只有 4 个链长点（C4/C6/C8/C12）⇒ C6 峰的形状细节（C5/C7）未知；"
     "②8 金属（非全镧系）；③单一稀释剂（甲苯）、单一酸度（1.5 M）；"
     "④**稀释剂改变函数形状**（Sasaki 2001：n-dodecane 中 C6–C8 平坦，DEC-1098）。"
     "**★ Sasaki 2001 的独立印证**：n-dodecane 中 C6→C8 平坦（−0.05 log）"
     "⇒ **两套文献、两种稀释剂都支持「非单调/平坦段」**。",
     "PLAN_E/g95_mowafy_t1/; PLAN_E/g93_sasaki2001/SASAKI2001_C10.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1101",
     "【★★★★★★ ★ 两处修正：Mowafy 表注的豁免列表有误（原文笔误）+ "
     "本项目转录表的一处 0.01 误差修正】 "
     "**★ 修正①（原文笔误）**：Mowafy 表注称「**Except for La(III) and Sm(III)**, … increase "
     "slightly from C4H9 to C6H13」，但验证后的数据显示：**La 与 Nd** 的 D 在 C4→C6 下降"
     "（0.95→0.88；2.61→2.31），**Sm 实际上升**（3.11→3.72）⇒ "
     "**豁免列表应为「La 和 Nd」，原文误写为「La 和 Sm」** "
     "⇒ **本项目引用该表注时必须注明此笔误**（不得照抄）。"
     "**★ 修正②（本项目转录）**：TODGA 的 D_Nd：印刷 **1.57**，本项目转录 1.56（差 0.01）"
     "⇒ **修正后 SF(Nd/Dy) 在 C8 = 1.57/4.32 = 0.3634**（原 0.3611）—— "
     "**不改变任何结论**，但转录表必须更正（DEC-961：发现即修正）。"
     "**★ 方法学**：**「L2 转录」标注的含义是「从印刷表格读取」，"
     "但『读取过』不等于『验证过』** —— 本项目此前从未对这份关键表格做过原文级复核，"
     "**本轮的复核发现了 1 处误差并验证了其余 79 处** ⇒ "
     "**今后对任何『直接决定结论的转录表』都应做一次原文级逐格复核**。",
     "PLAN_E/g95_mowafy_t1/",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C575",
     "★ **Mowafy Table 1 原文级验证**：80 值逐格核对 ⇒ **79 个完全一致、1 个转录误差**"
     "（TODGA Nd：印刷 1.57 vs 转录 1.56）⇒ SF(Nd/Dy) C8 修正为 0.3634（不改变结论）",
     "OBSERVED（原文正文序列逐字 vs 转录表逐格）",
     "PLAN_E/g95_mowafy_t1/; DEC-1099",
     "★★ **「读取过」≠「验证过」**：决定结论的转录表应做原文级复核"),
    ("C576",
     "★ **H04 升级 PENDING → SUPPORTED_WEAK**：验证后的 D 序列显示 "
     "**8 金属中 7 个非单调**（6 个 C6 峰 + La 下探-回升；Dy/Er/Lu 还有 C8 下探、C12 回升）；"
     "**唯一例外 Nd 严格单调** ⇒ **最优链长 = C6（多数金属）**；"
     "**与 SF 并列**：Nd 峰在 C4、Dy 峰在 C6 ⇒ SF(Nd/Dy) 单调下降与 D 的 C6 峰**不矛盾**",
     "OBSERVED（验证后的印刷表格）+ DERIVED",
     "PLAN_E/g95_mowafy_t1/; DEC-1100",
     "★★ **H04 两半均获支持**；★ 精确表述：**「D 存在最优链长（C6）；SF 是不同的响应」**"),
    ("C577",
     "★ 两处修正：**Mowafy 表注豁免列表笔误**（应为 La 和 Nd，误写 La 和 Sm）；"
     "**本项目转录表 TODGA Nd 1.56→1.57**（SF C8 修正为 0.3634，不改变结论）",
     "OBSERVED（原文 vs 转录对照）",
     "PLAN_E/g95_mowafy_t1/; DEC-1101",
     "★★ 引用该表注时必须注明原文笔误；发现即修正（DEC-961）"),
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
    new = """#### 判定更新（PE-G95，2026-12-04，DEC-1099~1101）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H04 正构链长的最优区间** | **PENDING → ★ SUPPORTED_WEAK** | **★★ Mowafy Table 1 原文级验证（80 值逐格核对，79 一致 + 1 处 0.01 转录误差已修正）后**：**8 金属中 7 个的 D 序列非单调** —— **6 个 C6 峰**（Sm 3.72 / Eu 3.41 / Gd 4.11 / Dy 5.62 / Er 6.12 / Lu 6.95）+ La 的 C8 下探-C12 回升；**Dy/Er/Lu 还有 C8 下探、C12 回升的二段非单调**；**唯一例外 Nd 严格单调下降** ⇒ **最优链长 = C6**。**★ 与 SF 的并列关系**：Nd 的 D 峰在 C4、Dy 的 D 峰在 C6 ⇒ **SF(Nd/Dy) 单调下降与 D 的 C6 峰不矛盾**（分子分母各自达峰，比值可单调）⇒ **精确表述：「萃取能力（D）存在最优链长（C6，多数金属）；分离能力（SF）在同区间单调变化 —— 二者是不同的响应」**。**★ 边界**：4 个链长点 / 8 金属 / 甲苯 / 1.5 M；稀释剂改变函数形状（DEC-1098）。**★ Sasaki 2001 独立印证**：n-dodecane 中 C6→C8 平坦（−0.05 log）|
| **（转录质量）** | — | **★ 80 值逐格核对：79 一致 + 1 处误差已修正**（TODGA Nd 1.56→1.57，SF C8 0.3611→0.3634，不改变结论）；**★ Mowafy 表注豁免列表笔误**（应为 La 和 Nd，误写 La 和 Sm）⇒ 引用须注明 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H04 升级）")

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
