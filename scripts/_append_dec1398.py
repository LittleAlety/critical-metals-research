import io
import re

DECS = [
    ("DEC-1398",
     "【★★★★★★ ★★★ ★★ **U050 准备阶段发现并修复【DOI 归一化失败】—— "
     "这是 U050 必须先解决的前置问题**】 "
     "**★★ 发现的问题**：**U2.1.1 的文献索引里，同一文献被记成两个不同标识**："
     "**· `10.1039/d1ra07020g`（Liu2022）与 `ID:d1ra07020g`；**"
     "**· `10.1007/s10967-020-07242-1`（DGDGA2020）与 `ID:s10967-020-07242-1`；**"
     "**· `10.1016/j.net.2024.103379` 与 `NEEDS_MANUAL`（因为文件名 `10_1016_j_net_2024_103379.pdf` "
     "未被解析）；**"
     "**· 还发现 `10.1007/s12598-`（**尾部被截断的 DOI**）。**"
     "**★★★ ⇒ 若不归一化，U050 的「独立来源计数」会【直接错】—— "
     "因为它把同一篇论文算成两个来源。**"
     "**★ 归一化规则（已实现，可复现）**："
     "**① RSC 内部号 `[sd]\\d[a-z]+\\d{5}[a-z]` ⇒ 补 `10.1039/`；**"
     "**② Springer 内部号 `s\\d{5}-\\d{3}-\\d{5}-\\d` ⇒ 补 `10.1007/`；**"
     "**③ 文件名形态 `10_1016_j_net_2024_103379.pdf` ⇒ 前两段用 `/`、其余段用 `.` "
     "⇒ `10.1016/j.net.2024.103379`；**"
     "**④ 尾部截断的 DOI ⇒ 标 **INCOMPLETE**，【不用它做计数】。**"
     "**★★ 效果：唯一标识 **27 → 25**，合并 **4 组**重复。**",
     "outputs/u050/DOI_NORMALIZATION_REPORT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1399",
     "【★★★★★★ ★★★ **在写归一化代码时【连续犯两个 bug】，都是「规则想当然」而非「数据驱动」**】 "
     "**★★ bug 1：`lstrip('./')` 剥前缀**（U2.1.1 的 MANIFEST 核对脚本）—— "
     "**把 `.gitignore` / `.gitattributes` 的【点号也剥掉了】** ⇒ **报 2 个假 MISSING**。"
     "**修正：`while p.startswith('./'): p = p[2:]`。**"
     "**★★ bug 2：文件名恢复 DOI**（本轮）—— **我用 `tail.replace('_','/')`，"
     "结果得到 `10.1016/j/net/2024/103379`（**错**），正确是 `10.1016/j.net.2024.103379`。**"
     "**修正：前两段用 `/`、其余段用 `.`。**"
     "**★★★ ⇒ 两个 bug 的【共同结构】**："
     "**· 都是【字符串处理规则】写错；**"
     "**· 都是【想当然的简化】而非【对照真实数据】；**"
     "**· 都会【静默产生错误结果】（假 MISSING / 错 DOI），不会报错；**"
     "**· 都是【我自己发现的】，不是工具报错。**"
     "**★ ⇒ 一条可操作的检查习惯**：**任何字符串归一化规则，"
     "必须先用【至少 3 个真实样本】验证输出，再用于批量处理。**"
     "**这比「写完就跑」多花 30 秒，但能避免整批数据错。**",
     "outputs/u050/DOI_NORMALIZATION_REPORT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1400",
     "【★★★★★★ ★★ **U2.1.1 的 Reviewer 验收【仍在进行中】—— 不得提前解锁 U050 正式开发**】 "
     "**★ 当前状态（实测）**：**`team_overview` 显示 `independent-auditor` 的 `availability = working`；"
     "`outputs/u2111/REVIEWER_VERDICT.md` **尚不存在**。**"
     "**★★ 按 PLAN U 3.0 §10 的阶段门禁**：「U2.1.1 通过 ⇒ U050/U051」，"
     "**而 §3.5 第 6 条要求「Reviewer 独立验收」⇒ **因此 U2.1.1 **尚未通过**。**"
     "**★ 我本轮做的 U050 工作【只是准备阶段】，且【不依赖验收结论】**："
     "**· DOI 归一化是【U050 的前置数据清洗】，无论 U2.1.1 是否通过都必须做；**"
     "**· 它不修改任何 U2.1.1 的产物，也不声称 U050 已开始。**"
     "**★★★ ⇒ 纪律**：**等待验收期间，可以推进【不依赖该验收的下游准备工作】，"
     "但不能声称下游阶段已启动。** "
     "**★ 这与「并行」不同：并行是【两个都获准的任务同时做】；"
     "本轮是【一个获准 task 的准备工作】。**"
     "**⇒ 若 Reviewer 判 FAIL，U050 的正式开发必须等 U2.1.1 修复后重启。**",
     "outputs/u050/DOI_NORMALIZATION_REPORT.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C873",
     "★★★ **U050 准备：发现并修复 DOI 归一化失败** —— **同一文献被记成两个标识："
     "`10.1039/d1ra07020g` vs `ID:d1ra07020g`、`10.1007/s10967-020-07242-1` vs `ID:s10967-020-07242-1`、"
     "`10.1016/j.net.2024.103379` vs NEEDS_MANUAL、还有截断的 `10.1007/s12598-`** ⇒ "
     "**不归一化会让 U050 独立来源计数直接错** ⇒ **规则：RSC内部号→10.1039/、Springer内部号→10.1007/、"
     "文件名10_1016_j_net_2024_103379→10.1016/j.net.2024.103379、截断→INCOMPLETE不计数** ⇒ "
     "**效果：唯一标识 27→25，合并 4 组**",
     "OBSERVED（数据清洗）",
     "outputs/u050/DOI_NORMALIZATION_REPORT.md; DEC-1398",
     "★★★ 前置修复"),
    ("C874",
     "★★★ **连续两个字符串处理 bug，共同结构是「想当然而非数据驱动」** —— "
     "**bug1 用 lstrip('./') 把 .gitignore 的点也剥掉⇒2个假 MISSING（MANIFEST核对）；"
     "bug2 用 replace('_','/') 得到 10.1016/j/net/2024/103379（错），正确是 10.1016/j.net.2024.103379** ⇒ "
     "**共同点：都是字符串规则写错、都是想当然简化、都会静默产生错结果不报错、都是我自己发现** ⇒ "
     "**检查习惯：任何归一化规则必须先用≥3个真实样本验证输出再批量用**",
     "DERIVED（自查）",
     "outputs/u050/DOI_NORMALIZATION_REPORT.md; DEC-1399",
     "★★★ 静默错误"),
    ("C875",
     "★★ **Reviewer 验收仍在进行（availability=working，REVIEWER_VERDICT.md 不存在）⇒ U2.1.1 未通过** —— "
     "**按 §10 门禁「U2.1.1 通过⇒U050/U051」与 §3.5 第6条「Reviewer 独立验收」，U2.1.1 尚未通过** ⇒ "
     "**本轮做的 U050 工作只是【准备阶段】：DOI 归一化是前置数据清洗、无论验收是否通过都必须做、"
     "不改 U2.1.1 产物、不声称 U050 已启动** ⇒ "
     "**纪律：等待验收期间可推进不依赖该验收的下游准备，但不能声称下游阶段已启动；若 Reviewer 判 FAIL，"
     "U050 正式开发必须等 U2.1.1 修复后重启**",
     "DERIVED（门禁纪律）",
     "outputs/u050/DOI_NORMALIZATION_REPORT.md; DEC-1400",
     "★★ 未解锁")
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