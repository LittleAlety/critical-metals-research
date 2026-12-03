#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec959.py — 记录 PE-G02 第三批：LOC/CAC 定量表与 H04/H12/H14/H17 的作用
============================================================
CALIBER_CARD
  C  Context      : 从 Swami 2020 渲染页读取 Table 2（16 行 LOC/CAC），
                    并做了 H04 交叉检验。需记录数据、证据等级与判定影响。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec959.py
"""
import re

DECS = [
    ("DEC-959",
     "【★★★★★ 获得 16 行 LOC/CAC 定量表：H17 从「无任何定量溶解度数据」升级为「有指标与参照表」】 "
     "从 Swami et al. 2020（*J. Mol. Struct.*，DOI `10.1016/j.molstruc.2020.128795`）"
     "**Table 2（印刷 p.12）**逐格读取（`office_render` 200 dpi，**原文印刷表格 ⇒ L2**）："
     "**LOC（有机相硝酸上限）/ CAC（水相临界浓度）/ 三相起始 [HNO₃]**，"
     "覆盖 **4 稀释剂 × 4 配体 = 16 行**（含 4 处有据的「16 M 无三相」否定）。"
     "**三条定量规律**："
     "**① 稀释剂链长↑ ⇒ LOC/CAC 单调下降**（TODGA: LOC 0.50→0.21 = 2.38×；"
     "CAC 7.8→3.1 = 2.52×）；"
     "**② 配体链长↑ ⇒ LOC/CAC 单调上升**（n-C16: THDGA 0.07/1.2 → TODGA 0.21/3.1 → "
     "TDDGA 0.62/12.7，CAC **10.58×**）⇒ 链越长越能承载硝酸、越不易三相；"
     "**③ ★ 非单调**：TDDGA 在 n-octane/decane/dodecane 均为「16 M 无三相」，"
     "却在 n-tetradecane 中 CAC=12.7 M ⇒ **长稀释剂 + 中等链长配体反而最稳定**。"
     "**★ 对本项目的判定影响**："
     "**H17 维持 NOT_IDENTIFIABLE**（测的是硝酸萃取、只有对称 DGA、"
     "**不含本项目 LI(DMDODGA) 与 LII**），但从「无任何定量溶解度数据」"
     "**升级为「有可用的指标定义与参照表」**；"
     "**H14 维持 NOT_IDENTIFIABLE**，但**缺口被精确定位**："
     "本项目 H14 缺的是「**镧系萃取**的三相数据」，而非「任何三相数据」；"
     "**H12 维持 NOT_IDENTIFIABLE**（规律③正是「非单调」现象，"
     "但出现在硝酸萃取 ⇒ 仅机制类比，非直接证据）",
     "PLAN_E/g02_papers/swami2020_table2_LOC_CAC.csv",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-960",
     "【★★★★ H04 交叉检验：两条独立链长序列都单调，方向相反；H04 维持 PENDING 但缺口被精确化】 "
     "**Swami 的 LOC/CAC 链**（n-tetradecane，配体 C6/C8/C10）："
     "LOC 0.07→0.21→0.62（**8.86×**）、CAC 1.20→3.10→12.70（**10.58×**）**单调上升**；"
     "**本项目的 SF 链**（Mowafy 正构 C4/C6/C8/C12）：Nd/Dy = 0.510→0.411→0.361→0.295"
     "（**1.73×**）**单调下降**。"
     "**⇒ 两条链方向相反但都单调 ⇒ 链长同时提高「承载能力」与降低「选择性」，"
     "两条链上都没有「最优区间」的迹象**（与 H04 原判定方向一致）。"
     "**★ 但 H04 不能因此升级**：LOC/CAC 问的是「三相承载阈值」，"
     "**不是选择性** ⇒ 即便单调也不能判定 SF 是否单调（响应量不同，DEC-921）。"
     "**★ H04 的真正问题被精确化为**：不是「单调 vs 非单调」，而是"
     "**「只测了 4 个链长点、只测了 Nd/Dy 一个金属对」**（且 DEC-956 已证明"
     "支化效应在金属对上会符号翻转）。"
     "**⇒ 缺口：需要镧系 SF 在更密的链长点（含 C10/C14/C16）且多个金属对上的测量。**"
     "**★ 可执行线索**：Swami 的配体链长序列含 **C10**，恰好补上本项目缺的点；"
     "其引用文献 [24]（同组前作，n-dodecane 中的链长研究）可能含镧系数据",
     "scripts/pe_g02_h04_crosscheck.py",
     "★★★★ 已记录（2026-12-04）"),
    ("DEC-961",
     "【★★★ 方法学：Python 推导式中的残留变量会静默产生错误输出】 "
     "本轮写 LOC/CAC 分析脚本时，效应二的推导式里误用了外层循环残留的变量名 `lig`，"
     "**未触发异常**，却静默打印了上一个循环的最后一个配体名"
     "（全部显示为 TDDGA，而实际是 THDGA/TODGA/TDDGA）。"
     "**★ 这是比报错更危险的一类错误**：因为循环变量名在作用域内合法，"
     "Python 3 的推导式独立作用域并不阻止读取外层同名变量。"
     "**⇒ 规则追加（DEC-921 同族）**："
     "**在循环内构造派生数据时，必须使用带下划线前缀的独立变量名"
     "（`_lig`/`_loc`），不得依赖外层同名变量**；"
     "**且必须用「输出抽查」验证 —— 即检查打印结果是否符合预期序列**，"
     "而不仅仅看脚本是否报错。"
     "**★ 这条规则与 DEC-901「改代码要逐步重跑并重新读取新文件」同源："
     "脚本不报错 ≠ 结果正确**",
     "scripts/pe_g02_loc_cac.py",
     "★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C435",
     "★ LOC/CAC 定量表 16 行（4 稀释剂 × 4 配体）：TODGA 的 LOC 0.50→0.43→0.29→0.21、"
     "CAC 7.8→6.5→4.4→3.1（随稀释剂链长单调下降，2.38×/2.52×）；"
     "n-C16 下 LOC 0.07/0.21/0.62、CAC 1.2/3.1/12.7（随配体链长单调上升，10.58×）",
     "OBSERVED（原文印刷表格逐格读取，L2）",
     "PLAN_E/g02_papers/swami2020_table2_LOC_CAC.csv; DEC-959",
     "★ 体系为硝酸萃取 + 对称 DGA，不含 LI/LII ⇒ 仅机制类比"),
    ("C436",
     "★ 非单调现象：TDDGA 在 n-octane/decane/dodecane 均「16 M 无三相」，"
     "却在 n-tetradecane 中 CAC=12.7 M、三相起始 14 M ⇒ 长稀释剂+中等链长配体最稳定",
     "OBSERVED（原文印刷表格，L2）",
     "同上; DEC-959",
     "⇒ H12「聚集非单调」在**硝酸萃取**体系中的对应现象；镧系中仍无证据"),
    ("C437",
     "★ 两条链长序列的单调方向对照：LOC/CAC（配体链长 C6→C10）8.86×/10.58× **上升**；"
     "SF(Nd/Dy)（C4→C12）1.73× **下降** ⇒ 链长同时提高承载能力、降低选择性，"
     "两条链均无「最优区间」迹象",
     "DERIVED（跨文献单调性对照，口径已核）",
     "scripts/pe_g02_h04_crosscheck.py; DEC-960",
     "★ 响应量不同（承载阈值 vs 选择性）⇒ 不可互推，仅方向对照"),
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
    new = """#### 判定更新（PE-G02 第三批，2026-12-04，DEC-959/960）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H17 溶解度/聚集** | **NOT_IDENTIFIABLE（维持）** | 从「**无任何定量溶解度数据**」升级为「**有 LOC/CAC 指标定义与 16 行参照表**」（L2，印刷表格逐格读取）。仍 NOT_IDENTIFIABLE 的原因：测的是**硝酸萃取**、只有**对称 DGA**、**不含 LI/LII** |
| **H14 检测限/三相** | **NOT_IDENTIFIABLE（维持）** | 获得**「本文来源的三相数据」**（16 行，含 4 处有据的「16 M 无三相」）。**缺口被精确定位为「缺的是镧系萃取的三相数据」，而非「任何三相数据」** |
| **H12 聚集非单调** | **NOT_IDENTIFIABLE（维持）** | 在**硝酸萃取**体系中观测到对应的非单调现象（TDDGA 在 n-C16 中 CAC=12.7 M 而在其他稀释剂中 16 M 无三相）⇒ 仅**机制类比**，镧系中仍无直接证据 |
| **H04 链长最优区间** | **PENDING（维持）** | 两条独立链长序列都单调、方向相反（LOC/CAC 升 8.86–10.58×、SF 降 1.73×）⇒ **均无「最优区间」迹象**。但缺口被精确化：**不是「单调 vs 非单调」，而是「只测 4 个链长点、只测 Nd/Dy 一个金属对」** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H17/H14/H12/H04 依据）")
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
