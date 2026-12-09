import io
import re

DECS = [
    ("DEC-1393",
     "【★★★★★★ ★★★ ★★ **PLAN U 3.0 启动：U2.1.1 阶段一至三完成（8 个产物全部生成），"
     "但【Reviewer 验收尚未完成 ⇒ U2.1.1 未通过】】** "
     "**★★ 已完成的 8 个产物（`outputs/u2111/`）**："
     "**`BASELINE_AUDIT.md`、`BASELINE_MANIFEST.json`、`GIT_STATE.json`、"
     "`RECONCILIATION_REPORT.md`、`UPDATED_DELIVERY_INDEX.md`、`UPDATED_EVIDENCE_STANDARD.md`、"
     "`UPDATED_LITERATURE_LOCAL_INDEX.csv`、`FINAL_U21_CLOSURE_STATE.md`**，"
     "另加 `MANIFEST_AUDIT.md/json`、`MANIFEST_REVISION_LOG.json`、`LITERATURE_INDEX_UPGRADE.md`。"
     "**★★★ 关键事实（实测，不引用历史叙述）**："
     "**· 本地 HEAD `61ff982` vs 远端 main `c02c995` ⇒ 本地【落后】；**"
     "**· 11 个「未跟踪」目录（PLAN_C/D/E/U、PLAN_U_2_0、outputs、scripts 等）"
     "在远端【全部存在】⇒ 这是【本地 git 索引落后】，不是「未推送」；**"
     "**· **本地与远端的 `DECISIONS.md`、`EVIDENCE_LEDGER.md`、`PROJECT_STATE.md`、"
     "`MANIFEST.sha256` 内容【完全一致】**（逐字节 SHA256 相同）——"
     "**此前「不同」是 GitHub contents API 对 >1MB 文件返回空 content 的假象**；**"
     "**· MANIFEST 2590 条与历史一致。**"
     "**★ ⇒ 一个重要的方法论点**：**`git status` 显示「未跟踪」≠「远端缺失」** —— "
     "**历史推送走 API、未经 git commit，因此本地索引从未记录这些文件；"
     "但远端内容是全的。**",
     "outputs/u2111/BASELINE_AUDIT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1394",
     "【★★★★★★ ★★★ ★★ **§3.2 四处数字不一致全部修复，且【保留历史】而非覆盖**】 "
     "**★ A. GOAL_ACCEPTANCE_AUDIT 的 10 vs 12**：**根因是把「一级要求」与「可查子要求」混用。**"
     "**新增「统计口径说明」明确：一级要求 = **10**（goal 分句）；可查子要求 = **12**"
     "（把 R4 拆为 R4a/R4b/R4c，因 goal 对 R4 有括号内三个具体限定）；证据文件 = **27**。**"
     "**★ B. DELIVERY_INDEX 的 16 vs 27**：**16 = 工作包主交付物；27 = 验收证据文件**。"
     "**新增「两数字关系说明」+ §3.2.B 要求的【交付物四分类】**"
     "（原始交付物 / 后续补充 / 汇总报告 / 自动化验收证据）。**"
     "**★ C. README 的 325 / 236**：**实测真值为 DEC **1392**、Ledger **C867** ⇒ 已更新，"
     "**并保留「v0.3 时曾记录 325/236」作为历史版本信息**（不删除，保可追溯）。"
     "**★ 另发现一个【比数字过时更严重】的问题**：**README 的「实际状态与限制」段与 "
     "`PROJECT_STATE.md` 的【文件末尾】都是 PHASE 0–2 / P02 时期的内容**"
     "（「主体系候选 Nd/Dy」「frozen = false」「人工审核关口四件事」），"
     "**与当前 PLAN U 3.0 完全脱节 ⇒ 任何从末尾读的人会得到错误印象。**"
     "**⇒ 已在 PROJECT_STATE 追加「当前状态入口」区块（68 行），"
     "明确标注上方 P02 内容为历史记录，并给出五要素（当前阶段/上一阶段/最新 DEC/"
     "最新台账/最新日期）+ 缺口 + 下一入口。**"
     "**★ D. PROJECT_STATE 的版本标记 `已到 DEC-1392` 与实测**一致**。**",
     "outputs/u2111/RECONCILIATION_REPORT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1395",
     "【★★★★★★ ★★★ ★★ **§3.2.E MANIFEST 逐项核对：2586 OK / 0 MISSING / 4 HASH_MISMATCH / 0 重复；"
     "4 条更新【全部保留旧哈希】**】 "
     "**★ 核对结果（2590 条）**：**OK **2586**、MISSING **0**、HASH_MISMATCH **4**、"
     "路径重复 **0**、关键文件未列入 **0**。**"
     "**★★ 4 个不符文件【全部是本轮 §3.2 刚修改的】** ⇒ 分类为**「合法版本变化」**："
     "`GOAL_ACCEPTANCE_AUDIT.md`（加口径说明）、`PLANU21_DELIVERY_INDEX.md`（加两数字关系）、"
     "`PROJECT_STATE.md`（加当前状态入口）、`README.md`（更新台账数字）。**"
     "**★★★ 按 §3.2.E 的硬要求「禁止为了让校验通过而覆盖原始哈希，保留历史哈希和修订原因」**："
     "**① **旧值备份到 `MANIFEST_REVISION_LOG.json`**（含 old_sha256 / new_sha256 / reason / phase）；**"
     "**② **再更新 4 条；" 
     "**③ **在 `MANIFEST_README.md` 追加修订记录（含诊断表 + 4 条明细 + 未纳入清单的文件及理由）。**"
     "**★ 一个自查发现并修复的 bug**：**首版脚本用 `path.lstrip('./')` 剥前缀，"
     "把 `.gitignore`/`.gitattributes` 的【点号也剥掉了】⇒ 报 2 个假 MISSING。**"
     "**改为 `while p.startswith('./'): p = p[2:]` 后，MISSING 归零。**"
     "**⇒ 这说明「检查器本身也会错」—— 遇到 MISSING 应先怀疑检查器。**",
     "outputs/u2111/MANIFEST_AUDIT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1396",
     "【★★★★★★ ★★★ ★★ **§3.3 文献索引字段拆分：13 列，五个状态【互不派生】已获实测验证**】 "
     "**★ 核心要求（§3.3）**：「**不要把文件是否在仓库中、能否获取、是否允许重新分发混成一个字段。**」"
     "**★ 新索引 `UPDATED_LITERATURE_LOCAL_INDEX.csv`（52 行 × 13 列）**："
     "`doi_or_id, doi_verified, local_path, file_name, bytes, sha256, "
     "repository_status, access_status, redistribution_status, retrieval_status, "
     "source_url, duplicate_group, manual_review_required`。**"
     "**★★★ 互不派生的【实测验证】**：**仓库内有 **14** 个 PDF，其 `redistribution_status` "
     "取值为 **[ALLOWED:CC-BY-3.0, PROHIBITED]** —— **不全是 ALLOWED ⇒ "
     "「在仓库里」不等于「有权分发」⇒ 两字段确实互不派生。**"
     "**★ 分布**：**repository_status**：EXTERNAL_ONLY 38 / IN_REPO 12 / "
     "**IN_REPO_COPYRIGHT_RISK 2**；**access_status**：OBTAINED 35 / UNKNOWN 17；"
     "**redistribution_status**：**PROHIBITED 50** / ALLOWED:CC-BY-3.0 2；"
     "**duplicate_group**：重复 18 / 非重复 34。**"
     "**★★ 两个设计决策**：**① `redistribution_status` 【默认 PROHIBITED】"
     "（因为「能下载」≠「能分发」，尤其 Sci-Hub 内容）；"
     "② 哈希从「前 16 位前缀」升级为【全文件 SHA256】，重复检测改为【按哈希而非按 DOI】。**"
     "**★ 需人工复核 21 个（40.4%）**：DOI_UNRESOLVED 17、IN_REPO_BUT_NO_REDISTRIBUTION_RIGHT 13、"
     "COPYRIGHT_RISK_IN_REPO 2。**",
     "outputs/u2111/UPDATED_LITERATURE_LOCAL_INDEX.csv",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1397",
     "【★★★★★★ ★★★ ★★ **§3.4 五维独立性框架建立，5/5 案例通过；"
     "并【修正了我此前对 DGDGA2020 的判断】】** "
     "**★★★ 核心修正**：**旧「三查」用【同一个二元规则】处理三个不同性质的问题，这是错的。**"
     "**§3.4 原话**：「**相同配体不等于相同实验；作者重叠不必然等于相同实验；"
     "同一 PDF 已存在更不代表实验数据不独立。**」"
     "**★ 五维（各自独立赋值、不合并）**：**① Publication identity（影响文献计数，不单独决定）；"
     "② Experimental independence（★最高权重，可直接判 DEPENDENT）；"
     "③ Chemical system identity（★只影响适用域，不决定独立性）；"
     "④ Local file identity（★纯书目信息，与科学性无关）；"
     "⑤ Data lineage（★最高权重，可直接判 DEPENDENT）。**"
     "**★★ 关键设计：只有维度 2 与维度 5 能【直接】导致 DEPENDENT。**"
     "**★ 判定规则（事先固定）**：INDEPENDENT / PROBABLY_INDEPENDENT / DEPENDENT / UNCERTAIN，"
     "**每个判定必须附理由**。"
     "**★★★ 5/5 案例通过，含 §3.4 点名的陷阱**。"
     "**★ 由此修正我上轮（DEC-1382）的判断**：**我当时说「DGDGA2020 与 Liu2022 同组 8 人 ⇒ 非独立」，"
     "但按本框架【下得太快】**："
     "**① 我【没有】实验批次的直接证据；② 作者重叠是【风险信号】而非【判决】；"
     "③ 配体不同（vs Liu2022）反而是【反向信号】。**"
     "**⇒ 正确判定应为 **`UNCERTAIN`**，不是 `DEPENDENT`。**"
     "**★★ 但这【不改变来源计数结论】**：**即使实验独立，它仍不能提升 CEIL-2 计数 —— "
     "理由是【维度3】（与 Flores2022 同配体 DMDODGA）。**"
     "**⇒ 「不能计入独立来源」与「不是独立实验」是【两个不同的判断】，我上轮混为一谈了。**",
     "outputs/u2111/UPDATED_EVIDENCE_STANDARD.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C868",
     "★★★ **PLAN U 3.0 启动：U2.1.1 的 8 个产物全部生成，但【Reviewer 验收未完成 ⇒ 未通过】** —— "
     "**实测：本地 HEAD 61ff982 落后远端 c02c995；11 个「未跟踪」目录在远端【全部存在】⇒ 是本地 git 索引落后而非未推送；"
     "DECISIONS/EVIDENCE_LEDGER/PROJECT_STATE/MANIFEST 本地与远端【逐字节一致】**（此前「不同」是 contents API 对 >1MB "
     "返回空 content 的假象）⇒ **方法论点：git status「未跟踪」≠「远端缺失」**",
     "OBSERVED（基线审计）",
     "outputs/u2111/BASELINE_AUDIT.md; DEC-1393",
     "★★★ 8/8 产物"),
    ("C869",
     "★★★ **§3.2 四处数字不一致全部修复且保留历史** —— **A. 10=一级要求/12=子要求(R4拆R4a,b,c)/27=证据文件，三数字不同层次；"
     "B. 16=主交付物/27=验收证据 + 交付物四分类；C. README 325/236→1392/867 并保留历史；"
     "D. PROJECT_STATE 版本标记一致** ⇒ **另发现更严重问题：README「实际状态」段与 PROJECT_STATE【文件末尾】"
     "都是 PHASE 0–2/P02 内容（Nd/Dy、frozen=false、人工审核四件事）与当前完全脱节 ⇒ "
     "已追加「当前状态入口」68 行并标注上方为历史**",
     "OBSERVED（数字对账）",
     "outputs/u2111/RECONCILIATION_REPORT.md; DEC-1394",
     "★★★ 四类全修"),
    ("C870",
     "★★★ **§3.2.E MANIFEST 核对：2586 OK / 0 MISSING / 4 MISMATCH / 0 重复，4 条更新保留旧哈希** —— "
     "**4 个不符文件全是本轮 §3.2 刚改的 ⇒ 合法版本变化**；**按 §3.2.E 硬要求：旧值备份到 "
     "MANIFEST_REVISION_LOG.json（old/new/reason/phase）+ MANIFEST_README 追加修订记录** ⇒ "
     "**★ 自查修复一个 bug：首版用 lstrip('./') 把 .gitignore 的点也剥掉 ⇒ 2 个假 MISSING；"
     "改 while startswith('./') 后归零 ⇒ 检查器本身也会错，遇 MISSING 先怀疑检查器**",
     "OBSERVED（MANIFEST 核对）",
     "outputs/u2111/MANIFEST_AUDIT.md; DEC-1395",
     "★★★ 旧哈希保留"),
    ("C871",
     "★★★ **§3.3 文献索引 13 列，五个状态互不派生已实测验证** —— "
     "**仓库内 14 个 PDF 的 redistribution_status = [ALLOWED:CC-BY-3.0, PROHIBITED] 不全是 ALLOWED "
     "⇒ 「在仓库里」≠「有权分发」⇒ 字段确实互不派生**；**分布：EXTERNAL_ONLY 38/IN_REPO 12/"
     "IN_REPO_COPYRIGHT_RISK 2；PROHIBITED 50/CC-BY 2；重复18** ⇒ "
     "**两设计决策：①redistribution 默认 PROHIBITED ②哈希升级为全文件 SHA256、按哈希判重；"
     "需人工复核 21 个(40.4%)**",
     "OBSERVED（索引升级）",
     "outputs/u2111/UPDATED_LITERATURE_LOCAL_INDEX.csv; DEC-1396",
     "★★★ 互不派生"),
    ("C872",
     "★★★ **§3.4 五维独立性框架：5/5 案例通过，并修正我此前对 DGDGA2020 的判断** —— "
     "**五维：①文献身份（影响计数）②实验批次（最高权重）③化学体系（只影响适用域）④本地文件（纯书目）"
     "⑤数据谱系（最高权重）** ⇒ **★ 只维度2与5能直接判 DEPENDENT** ⇒ "
     "**修正 DEC-1382：我判「同组8人⇒非独立」下得太快——无实验批次直接证据、作者重叠是风险信号非判决、"
     "配体不同反而是反向信号 ⇒ 正确应为 UNCERTAIN** ⇒ "
     "**但不改变来源计数：即使实验独立仍不能提升 CEIL-2（因与 Flores 同配体）⇒ "
     "「不能计入独立来源」≠「不是独立实验」，我上轮混为一谈**",
     "DERIVED（框架建立+自我修正）",
     "outputs/u2111/UPDATED_EVIDENCE_STANDARD.md; DEC-1397",
     "★★★ 修正旧判")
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