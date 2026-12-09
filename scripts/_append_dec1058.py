#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1058.py — 记录剩余 PENDING 假说的统一重新定位（DEC-1058/1059）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 把「重新定位」模式形式化并应用到剩余 4 个 PENDING 假说。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1058.py
"""
import re

DECS = [
    ("DEC-1058",
     "【★★★★★★ ★ 「重新定位」模式形式化：每个假说给出定位四元组，"
     "并应用到剩余 4 个 PENDING 假说（H06/H16/H10/H13）】 "
     "**★ 定位四元组**：**① 它问的是什么（形式化）② 现有证据支持到哪一步 "
     "③ 缺什么（精确到数据项）④ 定位类型**。"
     "**★ 定位类型枚举（沿用 PE-G45）**："
     "**① 真不可识别**（数据不存在且需新实验）/ **② 数据已齐、结论为负** / "
     "**③ 提问方式需改写（子命题可析出）** / **④ 已被统一结论吸收** / "
     "**⑤ 缺口可精确化**（数据可能在文献可得）。"
     "**★ 四个假说的定位结果**："
     "**H06 → ⑤**：机理证据**已在手**（Ellis 2020 的应变能二次依赖 + NBO 增益 +35.0 kcal/mol；"
     "Zhao 2026 的预组织能与 5d/4f 切换），"
     "**缺的只是「在本项目条件（3 M HNO₃ / LI）下的复现」**"
     "（Ellis 用的是 TODGA/TMDGA + HCl）；"
     "**H16 → ⑤**：**已得三组判据**（同总组成对不交叉、非同总组成对反而交叉、"
     "本项目同分异构体对在 Ce–Pr 交叉），"
     "**缺的是「第二对同分异构体在同一介质下的逐元素交叉区间」**；"
     "**H10 → ①**：**内球水这一侧已被明确排除**（PM24 三法一致：内球水 = 0），"
     "缺口收敛为**仅剩「有机相总水含量」一项**（需 Karl Fischer / TGA）；"
     "**H13 → ①**：**「水相已被控制」这一前提已明确**"
     "（本项目固定 3 M HNO₃ + 示踪浓度），"
     "缺口收敛为**「进料组成扫描 + 分相解释」两项新实验**。",
     "PLAN_E/g57_reposition/REMAINING_PENDING_REPOSITION.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1059",
     "【★★★★★★ ★ 模式的可复用性确认：「重新定位」是本项目最有效的判定推进手段】 "
     "**★ 统计**：本项目 8 个 PENDING 假说中，"
     "**5 个（H03、H04、H07、H06、H16）已完成「形态改变 + 缺口精确化到数据项」**，"
     "**2 个（H10、H13）确认为需新实验但缺口已收敛到具体项**，"
     "**1 个（H05 为 PARTIAL_DESCRIPTIVE，缺口已明确为「构象集合 + 独立光谱」**。"
     "**★ 方法学的关键点**："
     "**「不可识别 / 待判定」这一标签掩盖了三种完全不同的状态** ——"
     "**① 真的没有数据**、**② 有数据但命题是混合的**、**③ 有数据但缺的是特定条件下的复现**。"
     "**逐个核查后，这三种状态被分开** ⇒ "
     "**每个假说的下一步从「模糊的缺口」变成「可执行的清单」**。"
     "**★ 这是 DEC-1007（「可识别性优先」）的深化**："
     "**不仅要说「不能识别」，还要说「属于哪一种不能识别」**（DEC-1047 已记录该纪律），"
     "**本条给出它在 17 个假说上的完整落点**。",
     "PLAN_E/g57_reposition/REMAINING_PENDING_REPOSITION.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C537",
     "★ 剩余 4 个 PENDING 假说的定位四元组："
     "**H06 → ⑤**（机理证据已在手，缺本项目条件下的复现）、"
     "**H16 → ⑤**（三组判据已在手，缺第二对同分异构体的逐元素交叉区间）、"
     "**H10 → ①**（内球水侧已排除，缺口仅剩「有机相总水」）、"
     "**H13 → ①**（「水相已被控制」已明确，缺口为「进料扫描 + 分相」）",
     "DERIVED（定位审计）",
     "PLAN_E/g57_reposition/REMAINING_PENDING_REPOSITION.md; DEC-1058",
     "★★ 全部缺口精确到数据项"),
    ("C538",
     "★ 「重新定位」模式的统计效果：8 个 PENDING 中 5 个完成形态改变 + 缺口精确化、"
     "2 个确认为需新实验但缺口收敛、1 个 PARTIAL_DESCRIPTIVE 缺口已明确；"
     "**「不可识别/待判定」标签掩盖的三种状态被逐个分开**",
     "DERIVED（方法学统计）",
     "PLAN_E/g57_reposition/REMAINING_PENDING_REPOSITION.md; DEC-1059",
     "★★ 每个假说的下一步从「模糊的缺口」变成「可执行的清单」"),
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
    new = """#### 判定更新（PE-G57，2026-12-04，DEC-1058/1059）

**★ 「重新定位」模式形式化**：每个假说给出定位四元组
（① 问的是什么（形式化）② 现有证据支持到哪一步 ③ 缺什么（精确到数据项）④ 定位类型），
定位类型枚举：**① 真不可识别 / ② 数据已齐结论为负 / ③ 提问方式需改写 / ④ 已被统一结论吸收 /
⑤ 缺口可精确化**。

| 假说 | 定位类型 | 缺什么（精确到数据项）|
|---|---|---|
| **H06** | **⑤** | 形变能与配位几何在**本项目条件（3 M HNO₃ / LI）**下的复现（Ellis 2020 用的是 TODGA/TMDGA + HCl）|
| **H16** | **⑤** | **第二对同分异构体**在同一介质下的**逐元素交叉区间**（Stamberga 配体 3/9 只给 SF_Sm/La，无逐元素曲线）|
| **H10** | **①** | **有机相总水含量**（Karl Fischer / TGA）—— 内球水侧已被 PM24 明确排除 |
| **H13** | **①** | **进料组成对照扫描 + 「结构效应分相解释」** —— 「水相已被控制」这一前提已明确 |

**★ 累计效果**：8 个 PENDING 中 **5 个（H03、H04、H07、H06、H16）完成形态改变 + 缺口精确化**，
2 个（H10、H13）确认为需新实验但缺口已收敛，1 个（H05）缺口已明确为「构象集合 + 独立光谱」。

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（剩余 PENDING 定位）")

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
