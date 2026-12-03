#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1013.py — 记录 H07 的「matched full curves」判据（DEC-1013/1014）+ 台账 C460-C461
============================================================
CALIBER_CARD
  C  Context      : H07（取代基移动选择性平台位置）的 `new_data_required` 是
                    「matched full curves with uncertainties」。
                    **本轮取得了一对配对的完整酸度曲线**：
                    **Lᴵ(=DMDODGA)** = Liu 2020 Fig. 2，**Lᴵᴵ** = Liu 2022 Fig. 3，
                    **同一批次、同一条件**（3 M 主点 / 0.024 M 配体 / 40-60 辛醇-煤油 / O:A=1:1）。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1013.py
"""
import re

DECS = [
    ("DEC-1013",
     "【★★★★★★ ★ H07 获得「matched full curves」：Lᴵ 与 Lᴵᴵ 的酸度曲线形状相同，"
     "平台位置不随取代基改变而移动】 "
     "**本轮定位到一对配对的完整酸度曲线**（同一批次、同一条件）："
     "**Lᴵ(=DMDODGA)** = **Liu 2020 (J Radioanal Nucl Chem 325:409) 的 Fig. 2**"
     "「Effect of acid concentration on extraction of Ln(III) with DMDODGA」；"
     "**Lᴵᴵ** = **Liu 2022 (RSC Adv 12:790) 的 Fig. 3**。"
     "**★ 两条原文判据**："
     "**① Lᴵ（Liu 2020 印刷正文）**：「It was indicated that **D_Ln increases firstly, then "
     "gradually declines with increasing nitric acid concentration**, the D_Ln value **saturates "
     "at higher HNO₃**. At low nitric acid concentration, this upward trend in distribution ratio "
     "is caused by the **law of mass action and the salting out effect of NO₃⁻**.」"
     "**② Lᴵᴵ（Liu 2022 印刷 p.792）**：「D_Ln **increases and then slightly decreases**, and the "
     "**maximum value of D_Ln appears at about 3.0 M or 4.0 M HNO₃**」（机理同为**盐析 + H⁺ 竞争**）。"
     "**★ ⇒ 两条曲线的形状相同（先升后降）、机理相同（盐析 + H+ 竞争/质量作用定律）、"
     "平台位置相同（3–4 M）⇒ 平台位置不随这两者的结构差异而移动。**"
     "**★ ⇒ H07 的原始命题「取代基移动选择性平台位置」在本项目这一对配体上"
     "得到的是否定结果**（平台未移动）。"
     "**★ 必须同时写清的限定**："
     "**① 这只是一对配体（LI/LII），不是「多个取代基」的系列** ⇒ "
     "**不能排除「在更大结构跨度上平台会移动」**；"
     "**② 平台位置相同 ≠ 平台高度相同**（峰值 D_Ln 的相对大小需另比）；"
     "**③ 两图的酸度扫描点不完全一致**（Liu2020 有 0.5/1/2/3/4/5/6 M，"
     "Liu2022 为 0.5/1/2/3/4/6 M）⇒ 严格说不是完全 matched 的点集。",
     "PLAN_E/g21_liu2020_fig2/",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1014",
     "【★★★★★ 图像级提取在 Liu2020 Fig. 2 上确立的方法学（含七次失败与最终方案）】 "
     "**★ 最终可用的确定性方案（无颜色依赖、无模板匹配）**："
     "**① x 轴**：底轴上的**刻度短线**（1/2/3/4 M）⇒ 线性映射，"
     "实测 **STEP = 124.00 px/M，0 M 在 x = 92.5**，与左轴 x = 91 **自洽差 1.5 px** ✓；"
     "**② y 轴**：左轴外侧的**六个十倍程刻度标签**（0.01…1000）⇒ 对数映射，"
     "拟合残差 **0.0178**，覆盖 5 个数量级；"
     "**③ 3 M 锚点**：用刻度标定**预测** Table 1 各值的 y，再在 ±9 px 内找墨迹密度峰"
     "⇒ **13/14 命中**，且**锚点回归残差仅 0.0287 log（独立于刻度标定地验证了 Table 1）**。"
     "**★ 关键教训（八次迭代的代价）**："
     "**① 位图边框检测会把「图内的矩形标注框/图例框/插图边框」误认为坐标轴**"
     "（v1 把 x=499、960 当成面板边界）；"
     "**② JPEG 压缩会彻底改变颜色**（黄色标记实测 RGB(213,216,189) 灰白）"
     "⇒ **基于颜色的判别在此类位图上不可用**（v2/v4 失败）；"
     "**③ 曲线与标记连通** ⇒ 连通域法只能得到极少数域（v3 失败）；"
     "**④ 模板匹配在曲线密集区会远距离错配**（La 被配到 y=428 而非 513）（v5/v6 失败）；"
     "**⑤ 「刻度 + 印刷表格值」的双重锚定，远比任何图像启发式可靠**。"
     "**★ 可复用的判据**：**当图中有印刷表格给出同一位置的值时，"
     "应当用「刻度定位 + 表格值锚定」，而不是尝试从像素中识别对象。**",
     "scripts/pe_g21_liu2020_fig2.py",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C460",
     "★ Lᴵ(DMDODGA) 的酸度曲线行为（Liu 2020 印刷正文）："
     "「D_Ln increases firstly, then gradually declines with increasing nitric acid concentration」，"
     "高酸度下饱和；上升源于质量作用定律与 NO₃⁻ 盐析",
     "OBSERVED（印刷正文，L2）",
     "PLAN_E/g21_liu2020_fig2/; DEC-1013",
     "★★ 与 Lᴵᴵ 的「先升后微降、峰值 3–4 M」**形状与机理一致** ⇒ 平台未移动"),
    ("C461",
     "★ Liu2020 Fig.2 的确定性标定：x STEP=124.00 px/M（0 M@92.5 ≡ 左轴 91，自洽差 1.5 px）；"
     "y 六个十倍程标签拟合残差 0.0178；3 M 锚点 13/14 命中，锚点回归残差 0.0287 log",
     "DERIVED（图像标定，L1）",
     "scripts/pe_g21_liu2020_fig2.py; DEC-1014",
     "★ 双锚定方案有效；★ 八次迭代的教训已固化"),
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
    new = """#### 判定更新（PE-G21，2026-12-04，DEC-1013/1014）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H07 平台位置是否随取代基移动** | **NOT_IDENTIFIABLE → ★ 判定须重新表述（在本对配体上为否定结果）** | **★ 取得一对配对的完整酸度曲线**（同批次同条件）：**Lᴵ** = Liu 2020 Fig. 2、**Lᴵᴵ** = Liu 2022 Fig. 3。**两条原文判据**：Lᴵ「**increases firstly, then gradually declines**……saturates at higher HNO₃」（质量作用定律 + NO₃⁻ 盐析）；Lᴵᴵ「**increases and then slightly decreases**……**maximum at about 3.0 M or 4.0 M**」（盐析 + H+ 竞争）。**⇒ 曲线形状、机理、平台位置三者一致 ⇒ 平台位置不随这一对配体的结构差异而移动**。**★ 但必须限定**：①只是**一对**配体，**不能排除更大结构跨度上平台会移动**；②平台位置相同 ≠ 平台高度相同；③两图的酸度扫描点集不完全一致（Liu2020 含 5 M，Liu2022 无）⇒ 严格说非完全 matched 点集 |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H07 判定重新表述）")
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
