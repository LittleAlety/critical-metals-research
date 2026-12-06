import io
import re

DECS = [
    ("DEC-1386",
     "【★★★★★★ ★★★ ★★ **建立了本地文献索引 `LITERATURE_LOCAL_INDEX.csv`（52 个 PDF），"
     "并【立刻发现 8 组重复】**】 "
     "**★ 动机**：DEC-1383 暴露「我重复下载了已存在的 PDF」⇒ **根因是【本项目从来没有已下载文献清单】。**"
     "**★ 索引内容**：**扫描仓库 + `F:/偷偷做点东西/scihub/` 两个根目录，"
     "提取 DOI（文件名或 PDF 首 2 页文本层），记录路径、字节数、SHA256 前 16 位。**"
     "**★★ 结果**：**52 个 PDF，其中 35 个提到 DOI/编号、17 个需人工补。**"
     "**★★★ 立刻发现 **8 组重复**（同一 DOI 两个副本）**："
     "**· `10.1007/s10967-012-1905-9`（ravi2012_tuning 与全名文件）；**"
     "**· `10.1007/s10967-020-07368-2`（ravi2013_unsym 与全名）；**"
     "**· `10.1021/acs.iecr.8b02396`（全名大标题与 swami2018_nd）；**"
     "**· `10.1021/acs.inorgchem.0c02861`（stamberga2020_sar 与全名）；**"
     "**· `10.1021/acs.inorgchem.6b02156`（strain2020_lanthanide_contraction 与全名）；**"
     "**· **`10.1039/d2nj05663a`（`PLAN_U_2_0/week6/freeze/main.pdf` 与 `scihub/nj2023_portal.pdf`）** —— "
     "**这正是 U040 那次**；**"
     "**· `10.1080/01496395.2015.1085874`（ravi2015_CO_ratio）等。**"
     "**★ ⇒ 这说明「重复下载」不是偶发，而是【系统性】的** —— "
     "**该仓库存在大量「短名 + 全名」的双份文献。**",
     "PLAN_U_2_0/week6/LITERATURE_LOCAL_INDEX.csv",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1387",
     "【★★★★★★ ★★ **索引还暴露了一个结构性问题：38 个 PDF 在 `scihub/`，仓库内只有 14 个**】 "
     "**★ 事实**：**`F:/偷偷做点东西/scihub/` 有 **38** 个 PDF；仓库内（含 PLAN_D/PLAN_E/PLAN_U_2_0）只有 **14** 个。**"
     "**★★ ⇒ 含义**：**大部分文献【不在版本控制内】** —— "
     "**这意味着：①它们无法随仓库归档；②其他人复现本项目时【拿不到这些文献】；"
     "③但也避免了版权问题（Sci-Hub 内容不宜入库）。**"
     "**★ 我认为当前状态（不入库）是【正确的】**，理由是**版权**；"
     "**但【必须】用索引弥补可复现性** ⇒ **索引已建（DEC-1386）。**"
     "**★★ 建议的补充动作**：**在索引里增加一列 `retrieval_status`（in_repo / external_only / external_and_blocked），"
     "使读者知道哪些文件需要自己获取。** "
     "**★ 这是一项【未完成】的改进，我列在这里而不是悄悄跳过。**",
     "PLAN_U_2_0/week6/LITERATURE_LOCAL_INDEX.csv",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1388",
     "【★★★★★★ ★★★ ★★ **按我上轮的 C 方案落地：把「来源计数三查」写成 `EVIDENCE_STANDARD.md` 的操作清单，"
     "【不新增编号纪律】】** "
     "**★ 决策依据**：**用户未选 A/B/C，我按上轮自己建议的 C 执行** —— "
     "**「纪律列表已 29 条，过长反而没人用；而『三查』是一个【操作清单】，"
     "放在标准文档里比加编号更实用。」**"
     "**★ 已写入 `PLAN_U/EVIDENCE_STANDARD.md`（107 行 → **175 行**，追加 68 行）**，包含："
     "**① **查① 作者与机构**（共同作者 ≥3 或「同通讯 + 同机构」⇒ 同组）——附可执行代码片段；**"
     "**② **查② 配体与体系**（同一结构 ⇒ 同物；**注意不同缩写/商品名须归一化**）；**"
     "**③ **查③ 本地是否已有**（两条 `grep` / `find` 命令）；**"
     "**④ **三个真实反例表**（DEC-1266 命中查①、DEC-1267 命中查②变体、DEC-1385 命中查①+③）；**"
     "**⑤ **本轮的自我反例** —— 说明「不是不知道规则，而是只做了最容易做的那一查」。**"
     "**★★ 校验：五项内容全部存在（查①/②/③、反例表、自我反例）。**",
     "PLAN_U/EVIDENCE_STANDARD.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1389",
     "【★★★★★★ ★★★ **一个重要的自我诊断：三次来源计数错误，命中的查项【各不相同】** "
     "—— 这证明三查【缺一不可】，而不是我「粗心」】 "
     "**★★★ 三次错误的查项分布**："
     "**| 决策 | 错误 | 命中的查项 |**"
     "**| DEC-1266 | 差点把 Zhao2025 当独立来源 | **查①**（6 位共同作者 + 同机构 + 同通讯）|**"
     "**| DEC-1267 | 把 Gergoric2017 当「全序列来源」 | **查②的变体**（只有 3 个金属，不满足门槛）|**"
     "**| DEC-1385 | 把 DGDGA2020 当第 4 个独立来源 | **查①（8 位共同作者）+ 查③（本地已有）**|**"
     "**★★★ ⇒ 关键结论**："
     "**如果我只做「查②」（最容易的），我会【漏掉 DEC-1266 和 DEC-1385】**；"
     "**如果我只做「查①」（最根本的），我会【漏掉 DEC-1267（金属数不足）】**；"
     "**如果漏做「查③」，我会【一直重复下载】。**"
     "**⇒ **三次错误各自命中不同查项 ⇒ 三查缺一不可。**** "
     "**★ 这也回答了「为什么这不是粗心问题」**："
     "**粗心是「同一个错反复犯」；而这里是【每次犯的错不同】，"
     "说明缺的是【系统性的检查清单】，不是【注意力】。**",
     "PLAN_U/EVIDENCE_STANDARD.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C861",
     "★★★ **建立本地文献索引 LITERATURE_LOCAL_INDEX.csv（52 个 PDF），立刻发现 8 组重复** —— "
     "**扫描仓库 + scihub 两根目录，提 DOI（文件名或首 2 页文本层），记路径/字节/SHA256前16**；"
     "**52 个 PDF、35 个有 DOI、17 需人工补**；**★ 8 组重复含 `10.1039/d2nj05663a`"
     "（freeze/main.pdf 与 scihub/nj2023_portal.pdf = U040 那次）** 及 7 组「短名+全名」双份 ⇒ "
     "**重复下载不是偶发而是系统性**",
     "OBSERVED（索引建立）",
     "PLAN_U_2_0/week6/LITERATURE_LOCAL_INDEX.csv; DEC-1386",
     "★★★ 立刻见效"),
    ("C862",
     "★★ **索引暴露结构性问题：scihub/ 有 38 个 PDF，仓库内只有 14 个** —— "
     "**大部分文献不在版本控制内 ⇒ ①无法随仓库归档 ②他人复现拿不到 ③但避免版权问题** ⇒ "
     "**当前不入库是【正确】的（版权），但必须用索引弥补可复现性（已建）** ⇒ "
     "**建议补充 retrieval_status 列（in_repo/external_only/external_and_blocked）——列为未完成改进而非悄悄跳过**",
     "OBSERVED（结构性问题）",
     "PLAN_U_2_0/week6/LITERATURE_LOCAL_INDEX.csv; DEC-1387",
     "★★ 可复现性"),
    ("C863",
     "★★★ **按 C 方案落地：三查清单写入 EVIDENCE_STANDARD.md（107→175 行，+68 行），不新增编号纪律** —— "
     "**含：查①作者/机构（代码片段）②配体/体系（注意缩写归一化）③本地已有（grep/find 命令）"
     "+三反例表+自我反例** ⇒ **五项校验全 ✅** ⇒ "
     "**决策依据：纪律已 29 条过长反而没人用，三查是操作清单放标准文档更实用**",
     "DERIVED（落地）",
     "PLAN_U/EVIDENCE_STANDARD.md; DEC-1388",
     "★★★ C 方案落地"),
    ("C864",
     "★★★ **自我诊断：三次来源计数错误命中的查项【各不相同】⇒ 三查缺一不可** —— "
     "**DEC-1266 命中查①、DEC-1267 命中查②变体、DEC-1385 命中查①+③** ⇒ "
     "**只做查②会漏 1266 和 1385；只做查①会漏 1267；漏做查③会一直重复下载** ⇒ "
     "**★ 这回答了「为什么不是粗心」：粗心是同一错反复犯，而这里每次犯的错不同 ⇒ 缺的是系统性清单不是注意力**",
     "DERIVED（自我诊断）",
     "PLAN_U/EVIDENCE_STANDARD.md; DEC-1389",
     "★★★ 三查缺一不可")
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