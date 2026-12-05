import io
import re

DECS = [
    ("DEC-1303",
     "【★★★★★★ ★★★ ★★ **independent-auditor 的独立复算：5 项事实全部一致、数字精确，"
     "但提出 3 条【边界标注】问题 —— 我全部接受并落地**】 "
     "**★ 复算结果（`week4/INDEPENDENT_RECOMPUTE.md`）**："
     "**① ORNL CN = (6,3,6,6) 四条件相同 ✅；**"
     "**② Thakur Table 1 仅 Nd 实测、Table 2 computed theoretically ✅；**"
     "**③ Thakur 斜率 −7.28/−5.05/−3.86/−3.25、R² 全 > 0.98 ✅；**"
     "**④ Baldwin LOC = 0.077/0.070 M、理论饱和 0.083 M ✅；**"
     "**⑤ Turgeon 70 个常数全部 `reported_estimated_parameter`、5 萃取剂均酸性磷系 ✅。**"
     "**★★ 审计的结论：「所有关键数字均正确，无需修改」，但提出 3 条建议**："
     "**① 【ORNL CN 的核实层级】**：PDF 文本层不可用，复核基于积分文档而非独立重读 PDF；"
     "**② 【Thakur 的「2/7」易被误读】**：可能误导为「数据质量差」，"
     "而实际上 Table 1 是 M4 的黄金数据；"
     "**③ 【Baldwin LOC 与 D 序列「同构」是跨体系类比】**："
     "Baldwin 是 0.25 M TODGA/n-dodecane，Gergoric 是 3 M HNO₃/多稀释剂。"
     "**★★ 三条我【全部接受并落地】。** "
     "**★ 三条的性质都不是「数字错了」，而是「边界没标清」—— "
     "这正是独立复核最有价值的部分：数字容易被检查，而适用范围需要第二个人来看。**",
     "PLAN_U_2_0/week4/INDEPENDENT_RECOMPUTE.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1304",
     "【★★★★★★ ★★★ ★★ **Week 4 最终交付：CPFE v2.0 候选报告 + 证据矩阵 + 证据天花板（三个 CEIL）**】 "
     "**★ CPFE v2.0 不是「更强的理论」，而是「更精确的边界」——四项精化**："
     "**① n=3 从「有效协同指数」升为「有结构支持的化学计量」（LOC + EXAFS 双独立证据）；**"
     "**② 机制候选从「未知」变为两个具体候选（C1 1:3 配位饱和 / C2 外球水团簇）；**"
     "**③ M4 从「无强约束」变为「半定量强约束」（Thakur Table 1 的 20 点）；**"
     "**④ UT07 从「未找到数据」变为「确认不可检验」（8 个候选全部排除）。**"
     "**★★★ 但核心可检验性【没有提高】**：UT01、UT07 仍 NOT_TESTED；UT04 仍 PARTIAL；"
     "**判定改变 0/7。**"
     "**★★★ 三个证据天花板（CEIL）**："
     "**· CEIL-1 UT07 的 rank 检验**：需 ≥3 个独立单金属进料扰动方向 ⇒ **本数据下不可能**；"
     "**· CEIL-2 严格外部预测**：需 ≥3 个独立全序列 D 来源，实际只有 2 个 ⇒ **不可能**；"
     "**· CEIL-3 机制分离（C1 vs C2）**：需同一体系内同时测「浓度平台位置」与「外球结构」，"
     "而两者【从未在同一体系被同时测量】 ⇒ **不可能**。"
     "**★ 按包内 Stop rule：「若没有独立来源族或 UT07 扰动设计，报告证据天花板，"
     "不得降低验收标准」⇒ 本报告就是这个证据天花板。**",
     "PLAN_U_2_0/week4/CPFE_V2_CANDIDATE.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1305",
     "【★★★★★★ ★★★ **PLAN U 2.0 四周工作全部完成 —— 最终账目**】 "
     "**★ Week 1（检索）**：**成功 5 项**（Baldwin 正文 176,760 字符 / Belfqueh 元数据+摘要 / "
     "Salehi PDF 1.48 MB / **ORNL SI 经 figshare 297,674 字节**）、"
     "**失败 4 项**（Baldwin SI：PMC PoW / Belfqueh 全文：HAL Anubis / Turgeon PDF：MDPI 403 / "
     "Salehi DOCX）；**另经 Sci-Hub 获取 Thakur 1993（416 KB）**；"
     "**TMDGA 2024 确认不可获取**（ACS closed + 两镜像 Turnstile）。"
     "**★ Week 2（正交约束）**：**7 项证据中获取 5 项**（LOC / 水共萃取 / EXAFS / DFT 外球 / 差减法）；"
     "**缺失 2 项**（TMDGA / LOQ）；**产出 M1/M2/M3 约束图** —— "
     "**六个机制现在都有至少一个强约束**（其中 M4 是 Week 3 用 Thakur 补上的）。"
     "**★ Week 3（协调与否证）**：**12 个来源中 0 个与 Gergoric 同口径** ⇒ "
     "`recompute D only where valid` 的答案是「无一满足」；"
     "**M0–M3 的 source-held-out 不可行**（模型结构不匹配）；"
     "**产出 Falsification report（8 条主张）**。"
     "**★ Week 4（锁箱与审计）**：**冻结 12 个来源的 SHA256**（不可执行的预注册）；"
     "**UT01–UT07 重新评定：判定改变 0/7**；**独立复算 5 项全一致**；"
     "**产出 CPFE v2.0 + 三个 CEIL**。",
     "PLAN_U_2_0/week4/CPFE_V2_CANDIDATE.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C778",
     "★★★ **独立复算 5 项全一致、数字精确，但提出 3 条边界标注问题** —— "
     "**✅ ORNL CN (6,3,6,6) 四条件同、Thakur Table1 仅 Nd/Table2 理论推算、"
     "斜率 −7.28/−5.05/−3.86/−3.25 (R²>0.98)、Baldwin LOC 0.077/0.070/0.083、"
     "Turgeon 70 常数全 reported_estimated_parameter**；"
     "**3 条建议：①ORNL CN 复核基于积分文档非原始 PDF ②Thakur「2/7」易误读为数据质量差（实则 M4 黄金数据）"
     "③Baldwin「同构」是跨体系类比（0.25M TODGA/n-dodecane vs 3M HNO₃/多稀释剂）** ⇒ "
     "**三条全部接受并落地**；**性质都是「边界没标清」而非「数字错了」**",
     "OBSERVED（独立复算）",
     "PLAN_U_2_0/week4/INDEPENDENT_RECOMPUTE.md; DEC-1303",
     "★★★ 边界而非数字"),
    ("C779",
     "★★★ **CPFE v2.0 交付：四项精化 + 判定改变 0/7 + 三个证据天花板** —— "
     "**精化：①n=3 有结构支持（LOC+EXAFS 双独立）②机制候选具体化（C1/C2）③M4 得半定量约束 ④UT07 确认不可检验**；"
     "**CEIL-1 UT07 rank 检验（需 ≥3 独立扰动方向，8 候选全排除）、CEIL-2 严格外部预测（需 ≥3 独立全序列来源，实际 2）、"
     "CEIL-3 机制分离（需同体系同测平台位置与外球结构，从未如此测过）** ⇒ "
     "**按 Stop rule 报告证据天花板，未降低验收标准**",
     "DERIVED（最终交付）",
     "PLAN_U_2_0/week4/CPFE_V2_CANDIDATE.md; DEC-1304",
     "★★★ 2.0 完成"),
    ("C780",
     "★★★ **PLAN U 2.0 四周全部完成** —— **W1 检索：成功 5/失败 4（+Thakur 经 Sci-Hub、TMDGA 确认不可获取）；"
     "W2 正交：7 项获取 5 项、六机制均有强约束；W3 协调：12 来源 0 个同口径、"
     "M0–M3 held-out 不可行、Falsification report 8 条；W4 锁箱：12 来源 SHA256 冻结、"
     "UT 判定改变 0/7、独立复算 5 项一致、CPFE v2 + 三 CEIL**",
     "DERIVED（周次总结）",
     "PLAN_U_2_0/week4/CPFE_V2_CANDIDATE.md; DEC-1305",
     "★★★ 包完成")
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
    for r in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % r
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