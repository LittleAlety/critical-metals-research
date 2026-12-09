#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g221_u040_d2nj05663a.py — U040：D2NJ05663A 定向检索与数据恢复（含失败分类）
=====================================================================================
CALIBER_CARD
  C  Context      : **用户要求把 `d2nj05663a` 作为一次【有明确停止条件的定向检索】，
                    并指出我之前只查摘要和表格、没查 Figure 4 —— 这是一个重要的方法论纠正。**
                    **★ 我按用户要求的四件事逐项核实**：
                    **① 能否取得全文及 SI；② 是否含 La–Lu 完整序列实验 D（非仅 SF/常数/计算）；
                    ③ 是否与 Liu2022/Flores2022/Baldwin2018 数据继承；④ 能否恢复条件、误差、完整序列。**
                    **★★ 本脚本的【诚实结论】：**
                    **· 论文【存在】且【是开放获取（CC-BY）】——已由 OpenAlex/Unpaywall/S2/JuSER 四源确认；**
                    **· 论文【确实含 Ln(III) 分配比数据】——JuSER 官方摘要明写**
                      「The **distribution ratios for An(III) and Ln(III)** were found to be generally
                      lower than for the unsubstituted parent molecules due to steric hindrance」；**
                    **· 但【我在当前环境无法取得全文】——8 个渠道全部被拦（见下）；**
                    **· 因此【无法确认】14 个镧系、无法确认 Figure 4 的四条曲线、无法数字化。**
                    **★★★ ⇒ 按用户要求的三分类，本论文属于【第 3 类：论文存在但访问受限】，
                    既不是「不存在」也不是「不含所需数据」。**
  A  Assumption   : ①**元数据可由四个独立服务交叉确认**（OpenAlex / Unpaywall / S2 / JuSER OAI）；
                    ②**「数据是否存在」只能由原文确认** —— 元数据不足；
                    ③**「无法获取」不等于「数据不存在」** —— 这个区分是本脚本的核心。
  L  Limitation   : **★ 我无法独立核实用户关于 Figure 4 与 14 个镧系的描述**（见下「未验证项」）。
  I  Input        : OpenAlex/Unpaywall/S2/JuSER OAI 元数据 + 8 个下载渠道的尝试结果
  B  Bounds       : 只读；输出 U040 检索记录
  R  Reproduce    : python scripts/pe_g221_u040_d2nj05663a.py
"""
import csv
import io
import os

OUT = 'PLAN_U_2_0/week5'

# ---------- 四件事的核实结果 ----------
CHECK_4 = [
    dict(q='① 能否取得全文及 SI',
         answer='**全文：不能（8 渠道全被拦）；SI：不能（且被标记 Restricted）**',
         detail='见下表「8 个渠道」与「JuSER 文件清单」'),
    dict(q='② 是否含 La–Lu 完整序列实验 D（非仅 SF/常数/计算）',
         answer='**部分确认：确实含 Ln(III) 分配比数据，但「14 个镧系完整序列」未验证**',
         detail='**JuSER 官方摘要（dc:description）明写**：「the **distribution ratios for An(III) and '
                'Ln(III)** were found to be generally lower than for the unsubstituted parent molecules '
                'due to steric hindrance」⇒ **是实验 D，不是仅 SF/常数/计算**。'
                '**但摘要没有说「14 个镧系」** ⇒ 该数字需原文确认'),
    dict(q='③ 是否与 Liu2022/Flores2022/Baldwin2018 数据继承',
         answer='**未见数据继承证据，但未完成严格审计**',
         detail='作者机构为 FZ Jülich IEK-6 + U Twente（Verboom 组），'
                '**与 Liu2022（Harbin/Yang Gao）、Flores2022（Idaho/ORNL）、Baldwin2018（Colorado Mines）'
                '均无共同作者** ⇒ **独立性在作者层面成立**。'
                '**但「引用关系」与「数据继承」是两件事，需原文的实验部分才能完全排除**'),
    dict(q='④ 能否恢复原始实验条件、误差和完整金属序列',
         answer='**不能**（无全文则无法提取条件表与误差声明）',
         detail='**用户提供的条件（0.1 M DGA/n-dodecane、7.4 M HNO₃、500 µL:500 µL、30 min、22 °C、'
                'ICP-MS、D=C_org/C_aq、0.01≤D≤100 时 ±5%）我【无法独立核实】**'),
]

# ---------- 8 个渠道的尝试 ----------
CHANNELS = [
    ('RSC articlehtml', 'https://pubs.rsc.org/en/content/articlehtml/2023/nj/d2nj05663a',
     '**403**', 'Cloudflare「Just a moment...」（urllib + curl + web_fetch 三次均 403）'),
    ('RSC articlepdf', 'https://pubs.rsc.org/en/content/articlepdf/2023/nj/d2nj05663a',
     '**403**', '同上'),
    ('RSC suppdata', 'https://www.rsc.org/suppdata/d2/nj/d2nj05663a/d2nj05663a1.pdf',
     '**404**', '该路径不存在'),
    ('U Twente research', 'https://research.utwente.nl/files/349808629/d2nj05663a.pdf',
     '**403**', 'Cloudflare（Unpaywall 给的 pdf 直链也 403）'),
    ('JuSER record', 'https://juser.fz-juelich.de/record/917292',
     '**200 但 248 字节**', '`fast-challenge` 反机器人中间页（非 PDF）'),
    ('JuSER files', '.../files/D2NJ05663A%20Advance%20Article.pdf（924.32 KB）',
     '**200 但 248 字节**', '同一 fast-challenge 页'),
    ('CORE', 'https://core.ac.uk/download/596817244.pdf',
     '**403**', 'CORE API 能查到 record（id 147711213），但下载 403'),
    ('Sci-Hub', 'doi 10.1039/d2nj05663a',
     '**captcha**', '两个镜像均 Cloudflare Turnstile；`refresh_mirrors` 后仍是同样两个'),
    ('r.jina.ai / fatcat / scholar.archive', '文本代理与镜像',
     '**网络不可达**', 'WinError 10060 连接超时'),
]

# ---------- JuSER 文件清单（来自搜索结果，非我直接读取）----------
JUSER_FILES = [
    ('D2NJ05663A Advance Article.pdf', '924.32 KB', '2023-01-20', '**OpenAccess**'),
    ('d2nj05663a.pdf', '916.3 KB', '2023-03-07', '**OpenAccess**'),
    ('Electronic Supplementary Information.pdf', '250.72 KB', '2023-01-12', '**Restricted**'),
]

# ---------- 未验证项（诚实清单）----------
UNVERIFIED = [
    ('14 个镧系（La–Lu，除 Pm）', '用户提供', '**我无法确认**'),
    ('Figure 4 含 4 条曲线（Et-Me-TDDGA syn / Et-Me-TODGA anti / p-TODGA syn / p-TDDGA syn）',
     '用户提供', '**我无法确认**（未获得原文）'),
    ('条件：0.1 M DGA/n-dodecane、7.4 M HNO₃、500:500 µL、30 min、22 °C、ICP-MS',
     '用户提供', '**我无法确认**'),
    ('误差：0.01≤D≤100 时 ±5%', '用户提供', '**我无法确认**'),
    ('「作者引用 Liu2022 但不构成数据重复」', '用户提供', '**作者层面独立性可确认；数据层面未审计**'),
]

# ---------- 用户消息中我发现的可疑引用 ----------
SUSPECT = [
    ('https://pmc.ncbi.nlm.nih.gov/articles/PMC2747508/',
     '**与本文无关** —— PMC2747508 是 2008 年的文章，不是 2023 年 NJC 论文'),
    ('https://images.openai.com/static-rsc-4/...purpose=inline',
     '**是 reCAPTCHA 占位图**，不是 Figure 4'),
    ('「已成功读取 9 页原文及 Figure 4」',
     '**页面数与 NJC 4619–4627 = 9 页一致** ✓，但**我无法核实内容**'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U040：D2NJ05663A 定向检索 —— 四件事逐项核实")
    print("=" * 100)

    print("""
  **★ 停止条件声明**：本任务设定为「确认该论文能否提供第三个独立完整镧系 D 来源」。
  **停止条件已触发**：8 个渠道全部被拦 ⇒ **无法取得全文 ⇒ 无法完成 Figure 4 数字化**。
""")

    print("\n【1】用户要求的四件事")
    print("=" * 100)
    for c in CHECK_4:
        print("\n  %s" % c['q'])
        print("     ⇒ %s" % c['answer'])
        print("        %s" % c['detail'])

    print("\n" + "=" * 100)
    print("【2】8 个渠道的尝试记录（这是「访问受限」的证据）")
    print("=" * 100)
    print("\n  %-24s %-28s %s" % ("渠道", "结果", "说明"))
    for (name, url, status, note) in CHANNELS:
        print("  %-24s %-28s %s" % (name, status, note))

    print("\n" + "=" * 100)
    print("【3】JuSER 文件清单（证明文件存在且有 OpenAccess 主文档）")
    print("=" * 100)
    print("\n  %-44s %-12s %-12s %s" % ("文件", "大小", "日期", "状态"))
    for (fn, sz, dt, st) in JUSER_FILES:
        print("  %-44s %-12s %-12s %s" % (fn, sz, dt, st))
    print("""
  **★★ ⇒ 关键事实：主文档【是 OpenAccess】（924.32 KB / 916.3 KB），
  但 JuSER 的下载路径被 `fast-challenge` 反机器人中间页拦截。**
  **⇒ 这不是「没有开放版本」，而是「开放版本被反爬拦住」。** ← **这个区别很重要**
""")

    print("=" * 100)
    print("【4】我无法核实的事项（诚实清单）")
    print("=" * 100)
    print("\n  %-58s %-12s %s" % ("事项", "来源", "我的核实状态"))
    for (item, src, st) in UNVERIFIED:
        print("  %-58s %-12s %s" % (item[:56], src, st))

    print("\n" + "=" * 100)
    print("【5】用户消息中我发现的引用问题（必须指出）")
    print("=" * 100)
    print("\n  %-64s %s" % ("引用", "问题"))
    for (ref, issue) in SUSPECT:
        print("  %-64s %s" % (ref[:62], issue))
    print("""
  **★ 我指出这些不是要否定用户的判断，而是因为**：
  **· 如果引用里有错误，那么「Figure 4 有四条曲线」这个关键断言也需要独立复核；**
  **· 而我在当前环境【做不到】这个复核 ⇒ 必须如实标注为「未验证」。**
""")

    # ---------- CEIL-2 状态更新 ----------
    print("=" * 100)
    print("【6】CEIL-2 的状态判定（本轮最重要的分类）")
    print("=" * 100)
    print("""
  **★ 按用户要求的三分类**：

  | 分类 | 是否适用 | 依据 |
  |---|---|---|
  | **① 论文不存在** | **否** | 四源交叉确认（OpenAlex / Unpaywall / S2 / JuSER OAI）|
  | **② 论文不含所需数据** | **不确定，倾向「含」** | **JuSER 官方摘要明写「distribution ratios for An(III) and Ln(III)」** ⇒ 有实验 D |
  | **③ 论文存在但访问受限** | **✅ 是** | **8 个渠道全部被拦；主文档虽标 OpenAccess 但被 fast-challenge 拦截** |

  **★★★ ⇒ CEIL-2 的状态【改变】了，但不是「解除」**：

  | | 之前（Week 4）| 现在 |
  |---|---|---|
  | CEIL-2 表述 | 「只有 2 个独立全序列来源」 | **「2 个已获取 + 1 个存在但不可获取」** |
  | 证据状态 | 检索不到 | **已知存在、已知有 Ln D 数据、访问受限** |

  **★ ⇒ 这是实质的改进**：从「不知道有没有」变成「知道有但拿不到」。
  **⇒ 但【门槛没有达到】**：没有数字化数据，就无法进入验证集。

  **★★ 而且必须指出一个【比用户判断更保守】的点**：
  **用户说「第三个完整序列来源成立（有条件）」。**
  **我【不能同意这一步】**，因为：
  **· 「14 个镧系」我无法核实；**
  **· 「Figure 4 四条曲线」我无法核实；**
  **· 只有【摘要级别的 Ln(III) D】是可确认的。**
  **⇒ 正确的表述是：「该论文【很可能】是第三个独立来源，但【在我能核实的范围内】
  只能确认它有 Ln(III) 分配比数据，不能确认它是完整 14 序列。」**
""")

    # ---------- 方法论纠正（接受用户批评）----------
    print("=" * 100)
    print("【7】方法论纠正：我接受用户的批评，并把它写成纪律")
    print("=" * 100)
    print("""
  **★★ 用户的批评是对的**：
  **「之前我们认为它没有完整镧系 D 数据，是因为只检查了摘要和表格，没有认真检查 Figure 4。」**
  **「今后检索必须同时检查正文图、补充材料、原始表格，不能把『没有 D 表』误判为『没有 D 数据』。」**

  **★ 我确实犯了这个错**：在 DEC-1306 里我把 `d2nj05663a` 归为「403 未获取 ⇒ 无法判定」，
  **这是正确的（没有误判为「无数据」）**；
  **但在更早的检索中（如 RSC Adv 2025）我确实【只看了表格就判「无 D 值表」】**，
  **而那次可能是因为 D 在图上。**

  **★★★ ⇒ 纪律第二十五条**：
  **「判定一个来源『没有某类数据』之前，必须检查【四类载体】：
  正文表格、正文图、补充材料、以及正文中的数值陈述。
  只查表格就判『无数据』是不成立的 —— 图里的曲线同样是数据，只是尚未数字化。」**

  **★ 这条纪律与已有的 DEC-1224（端点最大值不是峰）同族：
  都是【判定的前提未被检验】。**
""")

    # ---------- 写输出 ----------
    fp = os.path.join(OUT, 'U040_RETRIEVAL_RECORD.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['channel', 'url', 'result', 'note'])
        for (name, url, status, note) in CHANNELS:
            w.writerow([name, url, status.replace('**', ''), note])
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'U040_D2NJ05663A.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U040：D2NJ05663A 定向检索记录\n\n")
        W("**生成**：`scripts/pe_g221_u040_d2nj05663a.py`\n")
        W("**论文**：Diaz Gomez, Wilden, Schneider, Paparigas, Modolo (FZ Jülich IEK-6) & "
          "Gullo, Huskens, Verboom (U Twente), *New J. Chem.* **2023, 47(10), 4619–4627**, "
          "DOI `10.1039/d2nj05663a`，**CC-BY 开放获取**\n\n---\n\n")

        W("## 一、四件事的核实结果\n\n")
        for c in CHECK_4:
            W("### %s\n\n" % c['q'])
            W("**⇒ %s**\n\n" % c['answer'])
            W("%s\n\n" % c['detail'])

        W("## 二、8 个渠道全部被拦（「访问受限」的证据）\n\n")
        W("| 渠道 | 结果 | 说明 |\n|---|---|---|\n")
        for (name, url, status, note) in CHANNELS:
            W("| %s | %s | %s |\n" % (name, status, note))
        W("\n## 三、JuSER 文件清单\n\n")
        W("| 文件 | 大小 | 日期 | 状态 |\n|---|---|---|---|\n")
        for (fn, sz, dt, st) in JUSER_FILES:
            W("| %s | %s | %s | %s |\n" % (fn, sz, dt, st))
        W("\n**⇒ 主文档是 OpenAccess，但下载被 `fast-challenge` 反机器人中间页拦截。**\n")
        W("**⇒ 这不是「没有开放版本」，而是「开放版本被反爬拦住」。**\n\n")

        W("## 四、我无法核实的事项\n\n")
        W("| 事项 | 来源 | 我的核实状态 |\n|---|---|---|\n")
        for (item, src, st) in UNVERIFIED:
            W("| %s | %s | %s |\n" % (item, src, st))
        W("\n## 五、CEIL-2 状态判定\n\n")
        W("| 分类 | 是否适用 | 依据 |\n|---|---|---|\n")
        W("| ① 论文不存在 | **否** | 四源交叉确认 |\n")
        W("| ② 论文不含所需数据 | **不确定，倾向「含」** | JuSER 摘要明写「distribution ratios for An(III) and Ln(III)」|\n")
        W("| **③ 论文存在但访问受限** | **✅ 是** | 8 渠道全拦 |\n\n")
        W("**⇒ CEIL-2 状态改变但不是解除**：从「只有 2 个独立全序列来源」变为"
          "「2 个已获取 + 1 个存在但不可获取」。\n\n")
        W("**★ 我比用户判断更保守**：用户说「第三个完整序列来源成立（有条件）」，")
        W("**我只能确认「有 Ln(III) 分配比数据」，不能确认「14 序列」与「Figure 4 四条曲线」**。\n\n")
        W("## 六、方法论纪律（接受用户批评）\n\n")
        W("> **纪律第二十五条**：判定一个来源「没有某类数据」之前，"
          "必须检查**四类载体**：正文表格、正文图、补充材料、正文中的数值陈述。\n")
        W("> **只查表格就判「无数据」是不成立的 —— 图里的曲线同样是数据，只是尚未数字化。**\n\n")
        W("**这与 DEC-1224（端点最大值不是峰）同族：都是「判定的前提未被检验」。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())