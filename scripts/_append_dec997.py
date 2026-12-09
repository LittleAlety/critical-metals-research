#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec997.py — 记录 Stamberga Table 1 与交叉检验（DEC-997~999）+ 台账 C475-C477
============================================================
CALIBER_CARD
  C  Context      : Stamberga 2020 Table 1 逐格录入完毕，并做了与本项目的交叉检验，
                    得到两条关键结论（结构异构体的巨大差异；SF 排序依金属对而变）。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec997.py
"""
import re

DECS = [
    ("DEC-997",
     "【★★★★★★ Stamberga 2020 Table 1 全表录入（15 DGA × 7 指标，误差 ±1σ，L2）】 "
     "已逐格读取**印刷 Table 1**（印刷 p.6）：15 个 DGA 的 "
     "**D_La / D_Sm / SF_Sm/La / D_Pr / D_Nd / SF_Nd/Pr**。"
     "**★ 配体 3 = DMDODGA（本项目 LI）的完整数据**："
     "**D_La 4.13±0.02、D_Sm 259±0.2、SF_Sm/La 63±8、D_Pr 17.5±0.0、D_Nd 482±0.0、"
     "SF_Nd/Pr 2.8±0.1**（3 M HCl / 0.1 M DGA / Isopar L + 30 vol% Exxal 13 / 25 °C）。"
     "**★ 三个已知 DGA 的 SF_Sm/La**：TODGA **90**、TEHDGA **2.9**、DMDODGA **63**。"
     "**★ 条件**：**3 M HCl**（本项目 3 M HNO₃）⇒ 绝对值不可比。"
     "**★ 重要限制**：原文 Table 1 **无 D_Lu** ⇒ **无法计算 SF_Lu/La**，"
     "而本项目的核心指标正是 SF_Lu/La ⇒ **原计划的「SF_Lu/La 交叉检验」不可行**"
     "（口径不同，DEC-921）——**这是一个必须如实记录的计划落空**。",
     "PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-998",
     "【★★★★★★ ★ 结构异构体的巨大差异：H01「两端取代基均衡」的直接量化】 "
     "**Stamberga 配体 3 (DMDODGA) 与配体 9 是结构异构体**（同样的取代基集合，"
     "只是分配到两端的方式不同）："
     "**配体 3 = N,N′-二甲基 + N,N′-二正辛基**；"
     "**配体 9 = 两端各为「正辛基+甲基」**。"
     "**实测差异**：D_La 4.13 vs 3.69（1.1×）；**D_Sm 259 vs >3×10³（>12×）**；"
     "**D_Nd 482 vs 70.5（6.8×）**；"
     "且原文明确「Among all DGAs tested, **only 9 formed a third phase**」。"
     "**⇒ ★ 「取代基放在哪一端」能改变数倍至十余倍的 D，并翻转三相行为** —— "
     "**「哪一端是甲基」不是细节，而是决定性的结构变量。**"
     "**⇒ 这是 H01「两端取代基均衡」迄今最直接的量化证据**，"
     "且**直接以本项目的 LI 配体为一端**。"
     "**★ 同时它把 H01 的问题从「两端是否等价」精确化为「两端的取代基如何分配」**。",
     "PLAN_E/g12_stamberga2020/STAMBERGA2020_TABLE1_CROSSCHECK.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-999",
     "【★★★★★ ★ 交叉检验得到一条与本项目一致的负面结论：SF 排序依金属对而变】 "
     "**同体系内对照（Stamberga，3 M HCl）**：SF_Sm/La = TODGA **90** > DMDODGA **63** "
     "> TEHDGA **2.9**。"
     "**⇒ ★ 在 Sm/La 这一对上，对称的 TODGA 反而高于不对称的 DMDODGA**，"
     "**而本项目在 Lu/La 上是不对称的 LI(=DMDODGA) 以 9.47× 远高于 LII**。"
     "**⇒ 两者方向相反 ⇒ 「不对称 DGA 更强」不是跨金属对成立的普遍命题。**"
     "**★ 这与本项目 DEC-956 的发现完全一致**"
     "（「支化的效应符号随金属对翻转」）⇒ **再次印证："
     "不能把某一个金属对的排序当作普遍的「结构 → 选择性」规律。**"
     "**★ 本项目此前的「9.47×」结论必须加上这一限定**："
     "它是 **Lu/La 这一对**上的结论，**不是镧系全体的结论**。"
     "**★ 另一条可用对照（同配体、同指标定义、不同介质）**："
     "SF_Sm/La 在本项目（3 M HNO₃，LI=DMDODGA）= **116.04** vs Stamberga（3 M HCl，配体 3）= **63** "
     "⇒ **跨介质比值 1.84** ⇒ **介质使 SF 改变约 1.8 倍** —— "
     "这是本项目此前**从未做过的检验**（同配体、同指标、不同介质的直接对照）。",
     "PLAN_E/g12_stamberga2020/STAMBERGA2020_TABLE1_CROSSCHECK.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C475",
     "★ Stamberga 2020 Table 1 全表（15 DGA × D_La/D_Sm/SF_Sm/La/D_Pr/D_Nd/SF_Nd/Pr，±1σ）；"
     "配体 3 = DMDODGA 的 D_La 4.13、D_Sm 259、SF_Sm/La 63、D_Nd 482",
     "OBSERVED（印刷表格逐格读取，L2）",
     "PLAN_E/g12_stammerga2020/stamberga2020_table1_15_DGA.csv; DEC-997",
     "★ 3 M HCl ≠ 本项目 3 M HNO3 ⇒ 绝对值不可比；★ 无 D_Lu ⇒ 无 SF_Lu/La"),
    ("C476",
     "★ 结构异构体的差异：配体 3（DMDODGA，二甲基+二正辛基）vs 配体 9（两端各正辛基+甲基）——"
     "D_Sm 259 vs >3×10³、D_Nd 482 vs 70.5；且**只有配体 9 形成三相**",
     "OBSERVED（印刷表格逐格读取 + 正文明示，L2）",
     "PLAN_E/g12_stamberga2020/STAMBERGA2020_TABLE1_15_DGA.csv; DEC-998",
     "★★ **H01「两端取代基均衡」的直接量化**：取代基放在哪一端是决定性变量"),
    ("C477",
     "★ 同体系 SF_Sm/La：TODGA 90 > DMDODGA 63 > TEHDGA 2.9；"
     "与本项目 Lu/La 上 DMDODGA 远高于 LII 的方向**相反**",
     "OBSERVED（印刷表格逐格读取，L2）",
     "PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv; DEC-999",
     "★★ **SF 排序依金属对而变**（印证 DEC-956）⇒ 本项目 9.47× 须限定为 Lu/La 一对"),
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
    new = """#### 判定更新（PE-G13，2026-12-04，DEC-997~999）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H01 两端取代基均衡** | **PENDING（维持；★ 获得迄今最直接的量化）** | **★ Stamberga 2020 Table 1（L2，±1σ）**：**配体 3 (DMDODGA) 与配体 9 是结构异构体**（同样的取代基集合，分配方式不同）—— **D_Sm 259 vs >3×10³、D_Nd 482 vs 70.5**，且**只有配体 9 形成三相** ⇒ **「取代基放在哪一端」是决定性变量** ⇒ H01 从「两端是否等价」精确化为「**两端取代基如何分配**」。**★ 但介质为 3 M HCl，且原文无 D_Lu ⇒ 无法做 SF_Lu/La 对照** |
| **（本项目 9.47× 的限定）** | — | **★★ 交叉检验得到与本项目一致的负面结论**：Stamberga 同体系 **SF_Sm/La = TODGA 90 > DMDODGA 63**（对称的 TODGA 反而高于不对称的 DMDODGA），**而本项目 Lu/La 上是不对称的 LI 以 9.47× 远高于 LII** ⇒ **两者方向相反 ⇒ 「不对称 DGA 更强」不是跨金属对成立的普遍命题** ⇒ **本项目 9.47× 须明确限定为「Lu/La 这一对」上的结论，不是镧系全体的结论**（印证 DEC-956） |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H01 量化、9.47× 限定）")
    else:
        print("[警告] 判定表锚点未找到")

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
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
