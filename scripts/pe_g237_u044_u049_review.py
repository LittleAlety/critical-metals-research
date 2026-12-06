#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g237_u044_u049_review.py — 对两个 teammate 交付的复核与裁决
=====================================================================================
CALIBER_CARD
  C  Context      : **两个 teammate 已交付：`aud` 的 U044 独立性审计、`lit` 的 U049 检索。**
                    **★★ 我逐份复核后，发现【三处必须指出的问题】**：
                    **① **U044 的 P5「数值指纹」是循环论证**："
                      "审计方的 P5 表格【直接复用了 Lead 在 U043 数字化的 14 个值】，"
                      "然后拿这同一个表格去「证明」独立性与无重叠** ——
                      **这是拿 A 证明 A。**
                    **② **U044 的残留风险表述与事实矛盾**：它说「full text could not be accessed "
                      "(Cloudflare challenge)」，但**我已在 U042 成功获取全文**
                      "（`freeze/main.pdf`，1,454,869 字节），并把该路径写进了交付说明。"
                      "**⇒ 它读了 `main.pdf`（P3 引用了 pages 8-9 的条件表），"
                      "却仍写「无法获取全文」——这是自相矛盾的。**
                    **③ **U049 的检索深度不足**："
                      "**它的 20 条查询全部是【宽泛关键词】，返回 107–58,167 条结果，"
                      "然后说「未找到」。** 这不是「文献中没有」，而是「查询式没有筛选力」。**
                      "**⇒ 不能据此支持 CEIL-1/CEIL-2 的「不存在」结论。**
  A  Assumption   : ①**U044 的 P1–P4 结论可以接受**（作者、配体、条件、引用的独立性论证扎实）；
                    ②**P5 必须重做** —— 用【不依赖 Lead 数字化】的独立性论证；
                    ③**U049 标注为「低置信度的未找到」，不能作为 CEIL 的证据。**
  L  Limitation   : ①我无法替审计方重读原文的每一个方法段；
                    ②U049 的补做需要更精确的查询式。
  I  Input        : u044/DATA_OVERLAP_VERDICT.md + u049/U049_SEARCH_RESULTS.md
  B  Bounds       : 只读；输出复核裁决
  R  Reproduce    : python scripts/pe_g237_u044_u049_review.py
"""
import io
import os

OUT = 'PLAN_U_2_0/week6/review'

# U044 的问题
U044_ISSUES = [
    dict(id='X1', severity='**严重（循环论证）**',
         issue='P5「数值指纹」直接复用了 Lead 在 U043 的数字化的 14 个值',
         evidence='审计报告的 §6 表格与 `u040_figure4_14points_VERIFIED.csv` 数值完全相同'
                  '（La −0.976 / Ce −0.358 / … / Lu −0.226）',
         why_bad='**用待检验的数据本身去证明该数据独立 ⇒ 这是同义反复。**'
                 'P5 本应检验「U040 的数值是否与训练集重叠」，'
                 '但若 U040 的数值来自 Lead 的数字化，则「无重叠」只说明【Lead 的数字化与训练集不同】，'
                 '**不能说明 U040 的原始数据独立于训练集。**',
         fix='**P5 应改为**：只比较【印刷值/公开可核对的量】与训练集，'
             '或【明确声明「P5 基于 Lead 的数字化，因此不构成独立证据」】，'
             '把独立性的重量放在 P1–P4 上。'),
    dict(id='X2', severity='**中等（自相矛盾）**',
         issue='残留风险写「full text could not be accessed (Cloudflare challenge)」，'
               '但全文已在 U042 获取',
         evidence='**`PLAN_U_2_0/week6/freeze/main.pdf`（1,454,869 字节、10 页）**；'
                  '且审计自己的 P3 引用了「pages 8-9」的条件表 ⇒ **它确实读了 PDF**',
         why_bad='**「无法获取全文」是 U042 之前的旧状态**（当时 8 个渠道失败）。'
                 '**U042 已用 `ris.utwente.nl/ws/portalfiles/portal/...` 成功获取。**'
                 '审计方可能沿用了旧结论而未核实。',
         fix='**修正为**：「全文已获取（`freeze/main.pdf`）；SI（Electronic Supplementary '
             'Information）仍被 JuSER 标记 Restricted，未获取」——**这才是准确的残留风险**。'),
    dict(id='X3', severity='**轻微（日期错误）**',
         issue='报告日期写「2024-01-22」',
         evidence='当前是 2026-12-07',
         why_bad='不影响结论，但**记录的日期必须准确**，否则时间线审计会乱。',
         fix='修正为 2026-12-07。'),
]

# U044 可以接受的部分
U044_OK = [
    ('P1 作者独立性', '**零共同作者**（FZ Jülich + U Twente vs Harbin / Idaho-ORNL / Colorado Mines）', '**可接受**'),
    ('P2 配体结构', '**Et-Me-TDDGA syn (5A) 是骨架取代的二非对映异构体纯品 + n-decyl 链**，'
                    '与 TODGA/THDGA 不同', '**可接受**'),
    ('P3 实验条件', '**7.4 M HNO₃ / n-dodecane / 0.1 M / 22 °C** vs Liu 3 M HNO₃/octanol-kerosene/0.024 M',
     '**可接受（且这是最关键的一层）**'),
    ('P4 引用血缘', '**ref 18（Liu2022）只出现在参考文献表，正文无引用** ⇒ 非数据源', '**可接受**'),
]

# U049 的问题
U049_ISSUES = [
    dict(id='Y1', severity='**严重（检索式无筛选力）**',
         issue='20 条查询全部是宽泛关键词，返回 107–58,167 条，然后判定「未找到」',
         evidence='如 `complete lanthanide series extraction` → 12,269 条；'
                  '`lanthanide extraction distribution ratio` → 16,759 条；'
                  '`rare earth extraction multi-element` → 58,167 条',
         why_bad='**「在 12,269 条里没找到」不等于「不存在」** —— '
                 '**它只是没有能力筛选。** 这种检索无法支撑「CEIL 解除条件在文献中不存在」的结论。',
         fix='**必须改用【结构性查询】**：'
             '① 施引网络（从已知全序列来源的 cites/cited-by 扩展）；'
             '② 精确词组检索（如 `"all lanthanides" AND "distribution ratio"`）；'
             '③ 综述的表格索引（综述常汇总多体系的全序列数据）。'),
    dict(id='Y2', severity='**中等（候选未定论）**',
         issue='方向 A 的 3 个候选、方向 B 的 2 个候选全部标「⚠ 需进一步核查全文」',
         evidence='候选包括 D2EHPA 体系、TBP 体系、monoacidic organophosphates、'
                  '8-Quinolinol、多组分系统',
         why_bad='**这些候选【可能真的命中】** —— 尤其 **D2EHPA 全镧系序列**在文献中是存在的'
                 '（本项目已见过 Turgeon 的 D2EHPA 估计常数）。**把它们留在「待查」等于没做完。**',
         fix='**逐个查 DOI + 可获取性**，至少判定「有无 ≥10 金属实验 D」。'),
    dict(id='Y3', severity='**轻微（额度问题未绕过）**',
         issue='OpenAlex HTTP 429（free daily budget used up）后未换渠道',
         evidence='报告自述「额度耗尽」',
         why_bad='还有 Unpaywall、CORE、Semantic Scholar、Crossref、PubMed 等未用尽。',
         fix='换渠道继续。'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 对 U044 与 U049 的复核裁决")
    print("=" * 100)

    # ---------- U044 ----------
    print("\n【1】U044 独立性审计：可接受的部分")
    print("=" * 100)
    print("\n  %-16s %-76s %s" % ("层级", "结论", "裁决"))
    for (layer, concl, verdict) in U044_OK:
        print("  %-16s %-76s %s" % (layer, concl[:74], verdict))

    print("\n【2】U044 的三处问题")
    print("=" * 100)
    for x in U044_ISSUES:
        print("\n  **%s：%s**" % (x['id'], x['severity']))
        print("     问题：%s" % x['issue'])
        print("     证据：%s" % x['evidence'])
        print("     为何重要：%s" % x['why_bad'])
        print("     修正：%s" % x['fix'])

    print("""
  **★★★ ⇒ 我对 U044 的最终裁决**：
  **· **P1–P4 可以接受**，足以支持 **「PROBABLY_INDEPENDENT」** 判定；**
  **· **P5 必须标记为「不构成独立证据」**（循环论证）；**
  **· **残留风险表述必须修正**（全文已获取，只有 SI 未获取）；**
  **· **判定维持 PROBABLY_INDEPENDENT，但不因 P5 而提高置信度** ——
    **置信度来自 P1–P4 的【结构性差异】，不来自数值指纹。**
""")

    # ---------- U049 ----------
    print("=" * 100)
    print("【3】U049 检索：三处问题")
    print("=" * 100)
    for y in U049_ISSUES:
        print("\n  **%s：%s**" % (y['id'], y['severity']))
        print("     问题：%s" % y['issue'])
        print("     证据：%s" % y['evidence'])
        print("     为何重要：%s" % y['why_bad'])
        print("     修正：%s" % y['fix'])

    print("""
  **★★★ ⇒ 我对 U049 的最终裁决**：
  **· 结论「未找到」【不能】作为 CEIL-1/CEIL-2 的证据** —— "
  "因为检索式没有筛选力、候选未定论、渠道未用尽；**
  **· **降级为「低置信度的未发现」**，并在 CEIL 的论证中标注："
  "**「文献中不存在」目前【没有】可靠检索支撑**。**
  **· **CEIL-1（UT07）与 CEIL-2（外部预测）的当前依据仍然只有【本项目已排除的 8 个候选】，
    而不是「全文献不存在」。**
""")

    # ---------- 写裁决 ----------
    md = os.path.join(OUT, 'U044_U049_REVIEW.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# 对 U044（独立性审计）与 U049（并行检索）的复核裁决\n\n")
        W("**生成**：`scripts/pe_g237_u044_u049_review.py`\n\n---\n\n")
        W("## 一、U044：可接受的部分\n\n")
        W("| 层级 | 结论 | 裁决 |\n|---|---|---|\n")
        for (layer, concl, verdict) in U044_OK:
            W("| %s | %s | %s |\n" % (layer, concl.replace('|', '/'), verdict))
        W("\n## 二、U044 的三处问题\n\n")
        for x in U044_ISSUES:
            W("### %s — %s\n\n" % (x['id'], x['severity']))
            W("**问题**：%s\n\n" % x['issue'])
            W("**证据**：%s\n\n" % x['evidence'])
            W("**为何重要**：%s\n\n" % x['why_bad'])
            W("**修正**：%s\n\n" % x['fix'])
        W("## 三、U044 的最终裁决\n\n")
        W("1. **P1–P4 可以接受**，足以支持 **PROBABLY_INDEPENDENT**；\n")
        W("2. **P5 必须标记为「不构成独立证据」**（循环论证）；\n")
        W("3. **残留风险表述必须修正**（全文已获取，只有 SI 未获取）；\n")
        W("4. **置信度来自 P1–P4 的结构性差异，不来自数值指纹。**\n\n")
        W("## 四、U049 的三处问题\n\n")
        for y in U049_ISSUES:
            W("### %s — %s\n\n" % (y['id'], y['severity']))
            W("**问题**：%s\n\n" % y['issue'])
            W("**证据**：%s\n\n" % y['evidence'])
            W("**为何重要**：%s\n\n" % y['why_bad'])
            W("**修正**：%s\n\n" % y['fix'])
        W("## 五、U049 的最终裁决\n\n")
        W("**「未找到」不能作为 CEIL-1/CEIL-2 的证据**：检索式没有筛选力、候选未定论、渠道未用尽。\n\n")
        W("**⇒ 降级为「低置信度的未发现」。**\n\n")
        W("**⇒ CEIL-1 与 CEIL-2 的当前依据仍然只有【本项目已排除的 8 个候选】，"
          "而不是「全文献不存在」。**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())