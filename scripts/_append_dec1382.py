import io
import re

DECS = [
    ("DEC-1382",
     "【★★★★★★ ★★★ ★★ **teammate 的核查推翻了我上轮的判断：DGDGA2020 与 Liu2022 【同组同源】"
     "—— 署名重叠 8 人】】 "
     "**★★★ 决定性事实（我独立核实 PDF 首页署名 + 比对 Liu2022）**："
     "**· **DGDGA2020 作者**：Yaoyang Liu · Chuang Zhao · Zhibin Liu · Yu Zhou · Caishan Jiao · "
     "Meng Zhang · Hongguo Hou · Yang Gao · Hui He · Guoxin Tian（Harbin Engineering）；**"
     "**· **Liu2022 作者**：Yaoyang Liu · Chuang Zhao · Zhibin Liu · Sheng Liu · Yu Zhou · "
     "Caishan Jiao · Meng Zhang · Yang Gao · Hui He · Shaowen Zhang；**"
     "**· ****共同作者 8 人**：Yaoyang Liu / Chuang Zhao / Zhibin Liu / Yu Zhou / "
     "Caishan Jiao / Meng Zhang / Yang Gao / Hui He。**"
     "**★★★ ⇒ 重叠 8 / 10 ⇒ 同机构 + 8 位共同作者 ⇒ 【同组同源】（远超「≥3 人」的判据，DEC-1266）。**"
     "**★ 因此 DGDGA2020 有【两重不独立】**："
     "**① **与 Flores2022 同配体**（DMDODGA）；**"
     "**② **与 Liu2022 同组**（8 位共同作者）。**"
     "**★★ 这推翻了我上轮 DEC-1379 的判断** —— 我只看到「同配体」，"
     "**漏了「同组」这个【更根本】的冲突。**"
     "**★ 而这个漏检是【teammate 发现的】—— 它在核查报告的「附注」里写了作者与机构。**",
     "PLAN_U_2_0/week6/u049/U049_DGDGA2020_FINAL_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1383",
     "【★★★★★★ ★★★ **teammate 还发现了一个【我该自己知道】的事实：该 PDF 本地早已存在**】 "
     "**★★ 事实**：**`PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf` 存在，"
     "1,312,596 字节，时间戳 2025-12-03 18:41** —— **比本轮早 4 天。**"
     "**★★★ ⇒ 我上轮用 Sci-Hub 重新下载了同一篇（1.3 MB），而仓库里【本来就有】。**"
     "**⇒ 这是一个应当避免的浪费。**"
     "**★ ⇒ 纪律**：**下载任何文献前，先【在仓库里按 DOI 搜一遍】** —— "
     "**具体做法：`find . -name \"*<doi 后缀>*\"` 或 `grep -r <doi> --include=*.md`。**"
     "**★★ 这也说明一件事**：**`PLAN_D/raw/source_pdf/` 这个目录里有【我未索引】的文献** —— "
     "**本项目此前没有一份「已下载文献清单」。**"
     "**⇒ 接下来应当建立 `LITERATURE_LOCAL_INDEX.csv`（DOI → 本地路径 → 字节数 → SHA256），"
     "**否则这类重复下载还会发生。**",
     "PLAN_U_2_0/week6/u049/U049_DGDGA2020_FINAL_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1384",
     "【★★★★★★ ★★ **修正 DEC-1380：DGDGA2020 的 n 向量【不是】独立估计**】 "
     "**★ DEC-1380 原表述**：「这是本项目第 4 个 n 向量，为『n 随原子序数怎么变』提供**第 4 个独立估计**」"
     "**★★★ 修正为**：**「这是第 4 个 n 向量，但它与 Liu2022 **同组同源**（8 位共同作者），"
     "因此**不构成独立估计** —— 它提供的是【同组内的第二个测量】。」**"
     "**★ 因此四个 n 向量的【独立性】重新评估**："
     "**| # | 来源 | 独立性 |**"
     "**| ① | 本项目 1.0 的 Langmuir 指数（Nd，5 稀释剂） | 本项目自有 |**"
     "**| ② | CCR2023 的 log-log 斜率 | **独立（Colorado Mines 综述）** |**"
     "**| ③ | Cyanex 272 | **独立（Indiana Univ. Southeast，非 DGA）** |**"
     "**| ④ | DGDGA2020 | **❌ 与 Liu2022 同组 ⇒ 非独立** |**"
     "**★★ ⇒ 真正独立的 n 估计只有 **3 个**（本项目、CCR2023、Cyanex），不是 4 个。**",
     "PLAN_U_2_0/week6/u049/U049_DGDGA2020_FINAL_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1385",
     "【★★★★★★ ★★★ **纪律第二十九条：判定「新来源」时必须查【三件事】，"
     "而我只查了其中一件**】 "
     "**★★★ 本轮实证：我在 DEC-1379 只查了「配体是否重复」，漏了两件**："
     "**· **查了**：与 Flores 同配体（DMDODGA）✅；**"
     "**· **漏了**：与 Liu2022 同组（8 位共同作者）❌；**"
     "**· **漏了**：本地是否已有该 PDF（有，4 天前）❌。**"
     "**★★ ⇒ 纪律第二十九条**："
     "**「判定一个来源是否『新增且独立』，必须同时检查三件事："
     "① **作者/机构**（是否与已有来源同组）；"
     "② **配体/体系**（是否与已有来源同物）；"
     "③ **本地是否已有**（避免重复下载）。"
     "三者任一命中，就不能计为独立新增来源。」**"
     "**★ 三条支撑理由**："
     "**· ①是【最根本】的（同组 ⇒ 可能同批实验），但我总是最后才想到；**"
     "**· ②是【最容易查】的（配体名对得上），所以我总是只查它；**"
     "**· ③是【成本最低】的（一条 find 命令），但我从没做过。**"
     "**★★ 这与 DEC-1266/1267（两次来源计数错误）同族 —— **这是第三次**，"
     "而且这次是我自己刚刚犯的。**",
     "PLAN_U_2_0/week6/u049/U049_DGDGA2020_FINAL_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C857",
     "★★★ **teammate 核查推翻我上轮判断：DGDGA2020 与 Liu2022 同组同源（署名重叠 8 人）** —— "
     "**DGDGA2020 作者 10 人（Yaoyang Liu/Chuang Zhao/Zhibin Liu/Yu Zhou/Caishan Jiao/Meng Zhang/"
     "Hongguo Hou/Yang Gao/Hui He/Guoxin Tian，Harbin Engineering）vs Liu2022 作者 10 人 ⇒ "
     "共同作者 8 人 ⇒ 同机构+8 位共同作者 ⇒ 同组同源（远超 ≥3 人判据）** ⇒ "
     "**DGDGA2020 有两重不独立：①与 Flores 同配体 ②与 Liu2022 同组** ⇒ "
     "**★ 我上轮 DEC-1379 只看到「同配体」漏了「同组」；而这个漏检是 teammate 发现的**",
     "OBSERVED（重判）",
     "PLAN_U_2_0/week6/u049/U049_DGDGA2020_FINAL_VERDICT.md; DEC-1382",
     "★★★ 推翻上轮"),
    ("C858",
     "★★★ **teammate 发现我该自己知道的事：该 PDF 本地早已存在** —— "
     "**`PLAN_D/raw/source_pdf/s10967-020-07242-1.pdf`，1,312,596 字节，时间戳 2025-12-03 18:41（比本轮早 4 天）** ⇒ "
     "**我用 Sci-Hub 重复下载了同一篇 ⇒ 应避免的浪费** ⇒ "
     "**纪律：下载前先在仓库按 DOI 搜一遍（find -name 或 grep -r）** ⇒ "
     "**且暴露 `PLAN_D/raw/source_pdf/` 有我未索引的文献 ⇒ 应建立 LITERATURE_LOCAL_INDEX.csv**",
     "OBSERVED（资源浪费）",
     "PLAN_U_2_0/week6/u049/U049_DGDGA2020_FINAL_VERDICT.md; DEC-1383",
     "★★★ 重复下载"),
    ("C859",
     "★★ **修正 DEC-1380：DGDGA2020 的 n 向量不是独立估计** —— "
     "**原说「第 4 个独立估计」，改为「第 4 个 n 向量，但与 Liu2022 同组（8 共同作者）⇒ 不构成独立估计，"
     "是同组内第二个测量」** ⇒ **四个 n 向量独立性重评：①本项目自有 ②CCR2023 独立 ③Cyanex 独立（非DGA）"
     "④DGDGA2020 非独立** ⇒ **真正独立的 n 估计只有 3 个，不是 4 个**",
     "DERIVED（表述修正）",
     "PLAN_U_2_0/week6/u049/U049_DGDGA2020_FINAL_VERDICT.md; DEC-1384",
     "★★ 修正为3个"),
    ("C860",
     "★★★ **纪律第二十九条：判定「新来源」必须查三件事，我只查了一件** —— "
     "**查了：配体是否重复✅；漏了：①与 Liu2022 同组（8 人）②本地是否已有该 PDF** ⇒ "
     "**纪律：「判定来源是否新增且独立，必须同时查 ①作者/机构（同组？）②配体/体系（同物？）"
     "③本地是否已有（避免重复下载）；任一命中即不能计为独立新增」** ⇒ "
     "**三理由：①最根本但我总最后才想到 ②最容易查所以我只查它 ③成本最低但我从没做过** ⇒ "
     "**与 DEC-1266/1267 同族，这是第三次，且是我自己刚犯的**",
     "DERIVED（纪律建立）",
     "PLAN_U_2_0/week6/u049/U049_DGDGA2020_FINAL_VERDICT.md; DEC-1385",
     "★★★ 纪律第二十九条")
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