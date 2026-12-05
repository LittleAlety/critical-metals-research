import io
import re

DECS = [
    ("DEC-1310",
     "【★★★★★★ ★★★ ★★ **U040：D2NJ05663A 定向检索 —— 结论是【论文存在、含 Ln(III) D 数据、"
     "但 8 个渠道全部访问受限】** "
     "**★ 按用户要求的四件事逐项核实**："
     "**① 全文/SI：都不能**（8 渠道全拦；SI 在 JuSER 标 **Restricted**）；"
     "**② 是否含实验 D**：**部分确认 —— JuSER 官方摘要（dc:description）明写**"
     "「the **distribution ratios for An(III) and Ln(III)** were found to be generally lower "
     "than for the unsubstituted parent molecules due to steric hindrance」"
     "⇒ **是实验 D，不是仅 SF/常数/计算**；"
     "**但摘要没说「14 个镧系」⇒ 该数字未验证**；"
     "**③ 数据继承**：作者机构为 **FZ Jülich IEK-6 + U Twente（Verboom 组）**，"
     "**与 Liu2022（Harbin/Yang Gao）、Flores2022（Idaho/ORNL）、Baldwin2018（Colorado Mines）"
     "【无共同作者】⇒ 作者层面独立性成立**；但数据层面审计需原文；"
     "**④ 条件/误差/完整序列**：**不能恢复**（无全文）。"
     "**★★★ 8 个渠道的失败分类**：RSC html/pdf **403**（Cloudflare）、RSC suppdata **404**、"
     "U Twente **403**、**JuSER record/files 返回 200 但只有 248 字节的 `fast-challenge` 反爬页**、"
     "CORE 下载 **403**（API 能查到 record id 147711213）、Sci-Hub **captcha**、"
     "r.jina.ai/fatcat/scholar.archive **网络不可达**（WinError 10060）。"
     "**★★ ⇒ 关键事实：JuSER 的主文档【是 OpenAccess】（924.32 KB + 916.3 KB），"
     "但下载路径被反爬中间页拦截 ⇒ 这不是「没有开放版本」，而是「开放版本被反爬拦住」。**",
     "PLAN_U_2_0/week5/U040_D2NJ05663A.md",
     "★★★★★★ 已记录（2026-12-06）"),
    ("DEC-1311",
     "【★★★★★★ ★★★ ★★ **CEIL-2 状态【改变】但【未解除】：从「2 个已获取」变为"
     "「2 个已获取 + 1 个存在但不可获取」—— 同时我给出【比用户判断更保守】的结论**】 "
     "**★ 按用户要求的三分类**："
     "**① 论文不存在 —— 否**（OpenAlex / Unpaywall / S2 / JuSER OAI 四源交叉确认）；"
     "**② 论文不含所需数据 —— 不确定，倾向「含」**（摘要明写 Ln(III) distribution ratios）；"
     "**③ 论文存在但访问受限 —— ✅ 是**（8 渠道全拦）。"
     "**★★ 状态变化**：从「检索不到」→「已知存在、已知有 Ln D 数据、访问受限」。"
     "**⇒ 这是实质改进（从「不知道有没有」变成「知道有但拿不到」），但【门槛没有达到】——"
     "没有数字化数据就进不了验证集。**"
     "**★★★ 我【不能同意】用户的「第三个完整序列来源成立（有条件）」这一步，理由**："
     "**· 「14 个镧系」我无法核实；**"
     "**· 「Figure 4 四条曲线」我无法核实；**"
     "**· 只有【摘要级别的 Ln(III) D】是可确认的。**"
     "**⇒ 正确表述：「该论文【很可能】是第三个独立来源，但在能核实的范围内只能确认它有 "
     "Ln(III) 分配比数据，不能确认它是完整 14 序列。」**"
     "**★ 同时我指出用户消息中的三处引用问题**：PMC2747508 **是 2008 年文章、与本文无关**；"
     "images.openai.com 链接 **是 reCAPTCHA 占位图不是 Figure 4**；"
     "「9 页」与 NJC 4619–4627 **页数一致 ✓ 但内容无法核实**。",
     "PLAN_U_2_0/week5/U040_D2NJ05663A.md",
     "★★★★★★ 已记录（2026-12-06）"),
    ("DEC-1312",
     "【★★★★★★ ★★★ **纪律第二十五条：判定「没有某类数据」之前必须检查【四类载体】** "
     "—— 接受用户的方法论批评】 "
     "**★ 用户的批评（原文）**：「之前我们认为它没有完整镧系 D 数据，"
     "是因为只检查了摘要和表格，没有认真检查 Figure 4」、"
     "「今后检索必须同时检查正文图、补充材料、原始表格，"
     "**不能把『没有 D 表』误判为『没有 D 数据』**」。"
     "**★ 我接受这条批评，并核查了自己的行为**："
     "**· 在 DEC-1306 中我把 `d2nj05663a` 归为「403 未获取 ⇒ 无法判定」—— 这是【正确的】，没有误判为「无数据」；**"
     "**· 但在更早的检索中（如 RSC Adv 2025 的 `d5ra00815h`），我确实【只看了表格就判「无 D 值表」】。**"
     "**★★★ ⇒ 纪律第二十五条**：**判定一个来源「没有某类数据」之前，必须检查【四类载体】："
     "① 正文表格；② 正文图；③ 补充材料；④ 正文中的数值陈述。**"
     "**「只查表格就判『无数据』」是不成立的 —— 图里的曲线同样是数据，只是尚未数字化。」** "
     "**★ 这与 DEC-1224（端点最大值不是峰）同族：都是【判定的前提未被检验】。**",
     "PLAN_U_2_0/week5/U040_D2NJ05663A.md",
     "★★★★★★ 已记录（2026-12-06）"),
]

ROWS = [
    ("C785",
     "★★★ **U040：D2NJ05663A 定向检索完成，结论「论文存在 + 含 Ln(III) D + 8 渠道访问受限」** —— "
     "**四事核实：①全文/SI 都不能 ②JuSER 官方摘要明写「distribution ratios for An(III) and Ln(III)」⇒ 含实验 D "
     "③作者为 FZ Jülich + U Twente，与 Liu/Flores/Baldwin 无共同作者⇒作者层面独立 ④条件/误差不能恢复**；"
     "**8 渠道：RSC 403、RSC suppdata 404、U Twente 403、JuSER 248 字节 fast-challenge 页、CORE 403、"
     "Sci-Hub captcha、jina/fatcat 不可达**；"
     "**★ 关键：JuSER 主文档标 OpenAccess（924.32/916.3 KB）但被反爬拦 ⇒ 非「无开放版本」而是「开放版本被拦」**",
     "OBSERVED（定向检索）",
     "PLAN_U_2_0/week5/U040_D2NJ05663A.md; DEC-1310",
     "★★★ 三分类结论"),
    ("C786",
     "★★★ **CEIL-2 状态改变但未解除** —— **分类：①论文不存在=否（四源确认）②不含所需数据=不确定倾向含 "
     "③存在但访问受限=是**；**从「检索不到」→「已知存在、有 Ln D、访问受限」是实质改进，但无数据则进不了验证集**；"
     "**★ 我比用户更保守：不能同意「第三个完整序列来源成立」** —— **14 镧系与 Figure 4 四条曲线我均无法核实，"
     "只能确认摘要级 Ln(III) D**；**并指出用户消息三处引用问题（PMC2747508 是 2008 年文章、"
     "openai 图片链接是 reCAPTCHA 占位、9 页页数一致但内容未核）**",
     "DERIVED（保守裁决）",
     "PLAN_U_2_0/week5/U040_D2NJ05663A.md; DEC-1311",
     "★★★ 更保守的结论"),
    ("C787",
     "★★★ **纪律第二十五条：判定「没有某类数据」前必须查【四类载体】** —— "
     "**①正文表格 ②正文图 ③补充材料 ④正文数值陈述**；**「只查表格就判无数据」不成立 —— 图里的曲线同样是数据，"
     "只是尚未数字化**；**★ 自查：DEC-1306 把 d2nj05663a 归为「403 未获取⇒无法判定」是正确的；"
     "但更早对 RSC Adv 2025 只查表格就判「无 D 值表」确实犯了此错** ⇒ **与 DEC-1224 同族：判定的前提未被检验**",
     "DERIVED（纪律建立）",
     "PLAN_U_2_0/week5/U040_D2NJ05663A.md; DEC-1312",
     "★★★ 纪律第二十五条")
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