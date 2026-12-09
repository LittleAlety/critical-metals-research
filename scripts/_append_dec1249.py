import io
import re

DECS = [
    ("DEC-1249",
     "【★★★★★★ ★★★ ★★ **发现并修正：项目【最重要的否定结果】H07 在终态汇总表里完全消失了】** "
     "**★ 盘点各 PLAN 时核对 `outputs/HYPOTHESIS_TERMINAL_TABLE.md`（标题：17 个假说的终态总表），"
     "发现它的分布表只有 16 个假设**："
     "**SUPPORTED_WEAK 6（H01/H04/H06/H08/H15/H16）+ PARTIAL_DESCRIPTIVE 1（H05）"
     "+ PENDING 5（H02/H03/H10/H13/H14）+ NOT_IDENTIFIABLE 4（H09/H11/H12/H17）= 16。**"
     "**★★ 漏掉的正是 H07 —— 它是【唯一】被改判为 `NOT_SUPPORTED` 的假设（DEC-1139），"
     "而分布表里【根本没有 NOT_SUPPORTED 这一行】。**"
     "**⇒ 也就是说：本项目最重要的一个【否定结果】（H07：「取代基移动选择性平台位置」被可得数据否定）"
     "在终态汇总表里【完全消失】。**"
     "**★ 这不是笔误，而是【汇总表缺少一整个类别】—— 比笔误更严重**："
     "**因为汇总表是下游（报告、门禁、自动化）读的唯一入口，缺类别会让「否定结果」系统性不可见。**"
     "**★★ 修正**：补上 `NOT_SUPPORTED | 1 | H07` 行 ⇒ **6+1+5+4+1 = 17 ✓，"
     "守恒检验通过，覆盖全部 17 个假设。**"
     "**★ 附带发现**：原表的 `NOT_IDENTIFIABLE` 行末尾**缺少结尾 `|`**（Markdown 表格已损坏），"
     "修正时一并修复。",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1250",
     "【★★★★★★ ★★★ **一条新的、可能最重要的纪律：汇总表缺少类别 = 否定结果系统性不可见**】 "
     "**★ 本轮的发现值得单独提炼，因为它揭示了一种【结构性的自我欺骗机制】**："
     "**· 假设有 5 种终态（SUPPORTED_WEAK / PARTIAL_DESCRIPTIVE / PENDING / "
     "NOT_IDENTIFIABLE / NOT_SUPPORTED）；**"
     "**· 但汇总表只列了 4 种 —— 【恰好漏掉 NOT_SUPPORTED】；**"
     "**· 于是任何读汇总表的人（包括自动化门禁）都会看到「没有假设被否定」；**"
     "**· 而事实上 H07 被否定了。**"
     "**★★ 为什么这比「写错一个数字」危险得多**："
     "**· 写错数字 → 数字还是错的、能被发现；**"
     "**· 缺少类别 → 【整个类别不存在】、永远不会被发现，因为没有东西提示它应该存在。**"
     "**★ 而它【恰好】漏掉的是否定结果 —— 人类/模型都倾向于让否定结果消失，"
     "因为否定结果让项目看起来「失败」。**"
     "**★★ ⇒ 纪律第二十一条：任何「汇总/分类」表，必须先用【守恒检验】核对"
     "「各类别之和 = 总项数」，并【显式列出全部可能的类别】（即使数量为 0）。** "
     "**因为「数量为 0」和「类别不存在」是两件完全不同的事 —— 前者是信息，后者是信息丢失。**"
     "**★ 这条与 DEC-1225（纪律第十六条「总量守恒」）同源，但更进一层**："
     "**第十六条说「分类判据要配守恒检验」；本条说「【类别的集合本身】也要核对」** —— "
     "**即：不能只查「加起来对不对」，还要查「该有的类别是否都在」。**",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1251",
     "【★★★★★★ ★★ **PLAN E 的真实状态：因数据不可得而【已停止在缺口处】，不是「进行中」**】 "
     "**★ 客观事实**：**`PLAN_E/SUMMARY.json` 明确写 `new_independent_DGA_experiments_verified: 0`** "
     "⇒ **PLAN E 的核心任务（扩充独立的 DGA 实验数据）【一件都没完成】。**"
     "**其余计数（Kajan 46 斜率、Liu 28 方程、MolGen 3113 行、FreeSolv 9 行）"
     "全部是【已有数据的重新打包】。**"
     "**★ 而它的 README 自述「**并非 PLAN E 已结题**」⇒ 它【知道】没完成，且没有假装完成。**"
     "**且文档里反复强调「不得把派生数值作为新增测量」「不要把 3113 当新增数据」** "
     "⇒ **这是本项目最诚实的一份自我限制声明。**"
     "**★★ ⇒ PLAN E 的产出是【一个诚实的负面结果】：在当前可及资源下无法获得新的独立 DGA 实验数据。**"
     "**★ 且它与 PLAN U 的 E5 不可达是【同一个结构性原因】**："
     "**PLAN U 需要「多配体浓度 × 绝对 D」；PLAN E 需要「新的独立 DGA 实验」；"
     "两者都受阻于【文献/实验数据的可获得性】，而不是分析方法。**"
     "**⇒ 应把它定性为「因数据不可得而终止」并写结题说明，而不是让它长期停留在「进行中」。**",
     "PLAN_E/PLAN_E_CLOSURE.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C724",
     "★★★ **H07 在终态汇总表里完全消失**：`HYPOTHESIS_TERMINAL_TABLE.md` 标题称「17 个假说」，"
     "**但分布表只有 16 个**（SUPPORTED_WEAK 6 + PARTIAL 1 + PENDING 5 + NOT_IDENTIFIABLE 4）；"
     "**漏掉的正是 H07 —— 唯一被改判为 NOT_SUPPORTED 的假设（DEC-1139），且表里根本没有 NOT_SUPPORTED 这一行** ⇒ "
     "**项目最重要的否定结果在汇总表里系统性不可见**；"
     "**修正后 6+1+5+4+1=17 ✓、覆盖全部 17 个**；**附带修复原表 NOT_IDENTIFIABLE 行缺失结尾 `|` 的表格损坏**",
     "OBSERVED（守恒检验）",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md; DEC-1249",
     "★★★ 否定结果消失"),
    ("C725",
     "★★★ **纪律第二十一条：汇总表缺少类别 = 否定结果系统性不可见** —— "
     "假设有 5 种终态，汇总表只列 4 种、**恰好漏掉 NOT_SUPPORTED** ⇒ 读者/自动化看到「没有假设被否定」，而 H07 实际被否定；"
     "**比写错数字危险得多**（写错数字能被发现；缺少类别永远不会被发现，因为没有东西提示它应该存在）；"
     "**且恰好漏掉的是否定结果——人/模型都倾向让否定结果消失，因为那让项目看起来失败** ⇒ "
     "**任何汇总/分类表必须用守恒检验核对「各类别之和 = 总项数」，并【显式列出全部可能类别】（即使数量为 0）** —— "
     "**「数量为 0」与「类别不存在」是两件不同的事：前者是信息，后者是信息丢失** "
     "（DEC-1225 第十六条说「分类判据要配守恒检验」，本条更进一层：「类别的集合本身也要核对」）",
     "DERIVED（纪律建立）",
     "outputs/HYPOTHESIS_TERMINAL_TABLE.md; DEC-1250",
     "★★★ 结构性自我欺骗"),
    ("C726",
     "★★ **PLAN E 因数据不可得而已停止在缺口处，不是「进行中」**：`SUMMARY.json` 明确 "
     "`new_independent_DGA_experiments_verified: 0` ⇒ **核心任务零完成**；其余计数全是已有数据重新打包；"
     "**README 自述「并非 PLAN E 已结题」且反复强调「不得把派生数值作新增测量」⇒ 最诚实的自我限制声明**；"
     "**⇒ 产出是【一个诚实的负面结果】**；**与 PLAN U 的 E5 不可达同因——都受阻于数据可获得性而非分析方法** ⇒ "
     "**应定性为「因数据不可得而终止」并写结题说明，而非长期停留「进行中」**",
     "OBSERVED（状态评估）",
     "PLAN_E/PLAN_E_CLOSURE.md; DEC-1251",
     "★★ 诚实的负面结果")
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