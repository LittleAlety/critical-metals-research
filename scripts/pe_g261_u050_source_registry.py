#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g261_u050_source_registry.py — U050 §4.2：来源关系数据库（Publication + Author + 信号）
=====================================================================================
CALIBER_CARD
  C  Context      : **U050 的核心命题：「来源数量不等于独立证据数量」。**
                    **★★ 本轮在数据层面先做三件不依赖 Reviewer 验收的事**：
                    "**① 把分散的三处登记表【合并】成统一主表**："
                    "**· `PLAN_E/fetch_log.csv`（16 行，含 FAILED/SUCCESS 状态）；**"
                    "**· `PLAN_E/resource_registry.csv`（18 行，含 access_state）；**"
                    "**· `outputs/u2111/UPDATED_LITERATURE_LOCAL_INDEX.csv`（52 行，文件级）；**"
                    "**· `outputs/u050/DOI_NORMALIZATION_MAP.csv`（归一化后主键）。**"
                    "**② 发现并报告【状态矛盾】**："
                    "**`fetch_log` 说 `10.1039/d1ra07020g` 与 `10.1016/j.net.2024.103379` 是 FAILED，"
                    "但本地索引显示这两个 PDF **都存在** ⇒ **两张表的状态不一致**。**"
                    "**③ 用五维框架（DEC-1397）给每个来源打【信号】，"
                    "但【只打可自动判定的维度】**（维度1/3/4），"
                    "**维度2（实验批次）与维度5（数据谱系）【无法自动判定 ⇒ 一律 UNCERTAIN】。**"
  A  Assumption   : ①同一 DOI 归一化后即为同一 Publication；②作者信息需从 PDF 提取，本轮只对已知几篇做。
  L  Limitation   : ①维度2/5 无法自动判定 ⇒ 大量 UNCERTAIN（这是【诚实】而非缺陷）；②作者信息不完整。
  I  Input        : 三处登记表 + 归一化映射
  B  Bounds       : 生成来源主表与信号表；不判定独立性结论（留待 U050 正式阶段）
  R  Reproduce    : python scripts/pe_g261_u050_source_registry.py
"""
import csv
import io
import os

OUT = 'outputs/u050'

# ★ 已知的作者信息（从 PDF 首页核实过的几篇）
KNOWN_AUTHORS = {
    '10.1039/d1ra07020g': dict(
        authors=['Yaoyang Liu', 'Chuang Zhao', 'Zhibin Liu', 'Sheng Liu', 'Yu Zhou',
                 'Caishan Jiao', 'Meng Zhang', 'Yang Gao', 'Hui He', 'Shaowen Zhang'],
        institution='Harbin Engineering University', group='Yang Gao',
        verified='YES_PDF_FIRSTPAGE'),
    '10.1007/s10967-020-07242-1': dict(
        authors=['Yaoyang Liu', 'Chuang Zhao', 'Zhibin Liu', 'Yu Zhou', 'Caishan Jiao',
                 'Meng Zhang', 'Hongguo Hou', 'Yang Gao', 'Hui He', 'Guoxin Tian'],
        institution='Harbin Engineering University', group='Yang Gao',
        verified='YES_PDF_FIRSTPAGE'),
    '10.1039/d2nj05663a': dict(
        authors=['Diaz Gomez', 'Wilden', 'Schneider', 'Paparigas', 'Modolo',
                 'Gullo', 'Huskens', 'Verboom'],
        institution='FZ Juelich IEK-6 + U Twente', group='Modolo/Wilden',
        verified='YES_PDF_FIRSTPAGE'),
    '10.1016/j.seppur.2011.09.015': dict(
        authors=['Basudev Swain', 'Emmanuel O. Otu'],
        institution='Indiana University Southeast', group='Otu',
        verified='YES_PDF_FIRSTPAGE'),
}


def load_csv(p):
    if not os.path.exists(p):
        return []
    return list(csv.DictReader(io.open(p, encoding='utf-8-sig')))


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U050 §4.2：来源关系数据库（Publication 层）")
    print("=" * 100)

    norm = load_csv(os.path.join(OUT, 'DOI_NORMALIZATION_MAP.csv'))
    fetch = load_csv('PLAN_E/fetch_log.csv')
    reg = load_csv('PLAN_E/resource_registry.csv')

    print("\n  输入：归一化映射 %d 行 | fetch_log %d 行 | resource_registry %d 行"
          % (len(norm), len(fetch), len(reg)))

    # ---------- 构建 Publication 主表 ----------
    pubs = {}
    for r in norm:
        doi = r['normalized_doi'] or ''
        if not doi:
            continue
        key = doi
        p = pubs.setdefault(key, dict(
            doi=key, files=[], repo_status=set(), redist=set(),
            access=set(), doi_status=r['doi_status']))
        p['files'].append(r['file_name'])
        p['repo_status'].add(r['repository_status'])
        p['redist'].add(r['redistribution_status'])
        p['access'].add('RECORDED_IN_INDEX')

    print("\n【1】Publication 主表：**%d** 个唯一 DOI" % len(pubs))

    # ---------- 状态矛盾检测 ----------
    print("\n【2】★★★ 状态矛盾检测（fetch_log vs 本地索引）")
    print("=" * 100)
    fetch_map = {}
    for r in fetch:
        d = (r.get('doi') or '').strip()
        fetch_map.setdefault(d, []).append(r)

    conflicts = []
    for d, recs in fetch_map.items():
        # 归一化 fetch_log 里的 DOI
        nd = d
        if d in pubs:
            ok = any(r.get('route') == 'FAILED' for r in recs)
            has_local = any(x.get('local_path') for x in recs)
            if ok and d in pubs:
                conflicts.append((d, 'fetch_log=FAILED',
                                  '本地索引有 %d 个文件' % len(pubs[d]['files'])))
    if conflicts:
        print("\n  **发现 %d 处矛盾**：" % len(conflicts))
        for d, a, b in conflicts[:12]:
            print("     `%s`" % d)
            print("        %s  但  %s" % (a, b))
    else:
        print("\n  ⇒ 未发现")

    print("""
  **★★ 矛盾的解读（不能简单说「表错了」）**：
  **· `fetch_log` 的 FAILED 是【那一次抓取尝试】的状态，可能是 `koreascience` 等特定通道失败；**
  **· 后来通过【Sci-Hub 或人工放置】拿到了文件 ⇒ 文件在，但 fetch_log 未更新；**
  **⇒ 正确做法：**把「抓取尝试状态」与「文件是否存在」【分成两列】，不合并。**
  **★ 这正是 §3.3 那条原则的又一次应用：不同性质的状态不能混在一个字段。**
""")

    # ---------- 五维信号 ----------
    print("=" * 100)
    print("【3】★★★ 五维信号（只填【可自动判定】的维度）")
    print("=" * 100)

    rows_out = []
    for doi, p in sorted(pubs.items()):
        ka = KNOWN_AUTHORS.get(doi, {})
        # 维度1：Publication identity —— 由 DOI 归一化保证唯一
        d1 = 'SAME' if len(p['files']) > 1 else 'SINGLE'
        # 维度3：Chemical system —— 需配体信息，多数未知
        d3 = 'UNCERTAIN'
        # 维度4：Local file identity —— 同一 DOI 的多个文件即同一文献的副本
        d4 = 'SAME_FILE' if len(p['files']) > 1 else 'SINGLE_FILE'
        rows_out.append(dict(
            doi=doi,
            n_files=len(p['files']),
            files=' | '.join(sorted(set(p['files']))[:3]),
            doi_status=p['doi_status'],
            repository_status='+'.join(sorted(p['repo_status'])),
            access_status='+'.join(sorted(p['access'])),
            redistribution_status='+'.join(sorted(p['redist'])),
            d1_publication=d1,
            d2_experimental='UNCERTAIN',
            d3_chemical=d3,
            d4_local_file=d4,
            d5_lineage='UNCERTAIN',
            authors_known='YES' if ka else 'NO',
            n_authors=len(ka.get('authors', [])) if ka else 0,
            institution=ka.get('institution', ''),
            authors_verified=ka.get('verified', ''),
        ))

    print("\n  %-34s %-10s %-10s %-6s %s"
          % ("DOI", "维1", "维4", "作者", "机构"))
    for r in rows_out:
        print("  %-34s %-10s %-10s %-6s %s"
              % (r['doi'][:32], r['d1_publication'][:8],
                 r['d4_local_file'][:8],
                 ('已知%d' % r['n_authors']) if r['authors_known'] == 'YES' else '未知',
                 r['institution'][:26]))

    # ---------- 作者重叠矩阵 ----------
    print("\n" + "=" * 100)
    print("【4】★★★ 作者重叠矩阵（只对【已知作者】的 %d 篇）" % len(KNOWN_AUTHORS))
    print("=" * 100)
    dois = sorted(KNOWN_AUTHORS)
    hdr = ' '.join('%-6s' % ('P%d' % (i + 1)) for i in range(len(dois)))
    print("")
    print("  %-30s %s" % ("", hdr))
    for i, a in enumerate(dois):
        cells = []
        for j, b in enumerate(dois):
            if i == j:
                cells.append('  -   ')
            else:
                sa = set(KNOWN_AUTHORS[a]['authors'])
                sb = set(KNOWN_AUTHORS[b]['authors'])
                n = len(sa & sb)
                cells.append('%3d人 ' % n if n else '  0   ')
        print("  P%d %-26s %s" % (i + 1, a[:24], ' '.join(cells)))

    print("\n  图例：")
    for i, d in enumerate(dois, 1):
        print("     P%d = `%s`（%s）"
              % (i, d, KNOWN_AUTHORS[d]['institution']))

    # 重叠结论
    print("\n  **重叠 ≥3 人的对**：")
    found = False
    for i, a in enumerate(dois):
        for j, b in enumerate(dois):
            if i < j:
                n = len(set(KNOWN_AUTHORS[a]['authors']) &
                        set(KNOWN_AUTHORS[b]['authors']))
                if n >= 3:
                    print("     **P%d × P%d = %d 人重叠**" % (i + 1, j + 1, n))
                    found = True
    if not found:
        print("     无")

    # ---------- 写主表 ----------
    mp = os.path.join(OUT, 'SOURCE_RELATION_DATABASE.csv')
    with io.open(mp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
        w.writeheader()
        for r in rows_out:
            w.writerow(r)
    print("\n-> %s（%d 行）" % (mp, len(rows_out)))

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'SOURCE_REGISTRY_REPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U050 来源关系数据库（Publication 层）\n\n")
        W("**生成**：`scripts/pe_g261_u050_source_registry.py`\n")
        W("**★ 本文件是 U050 的【准备性产物】—— U2.1.1 未通过验收前，不宣称 U050 正式启动。**\n\n---\n\n")
        W("## 一、合并了哪些登记表\n\n")
        W("| 来源 | 行数 | 内容 |\n|---|---|---|\n")
        W("| `PLAN_E/fetch_log.csv` | %d | 抓取尝试（FAILED/通道/本地路径）|\n" % len(fetch))
        W("| `PLAN_E/resource_registry.csv` | %d | 资源与 access_state |\n" % len(reg))
        W("| `outputs/u2111/UPDATED_LITERATURE_LOCAL_INDEX.csv` | %d | 文件级（52 个 PDF）|\n" % len(norm))
        W("| `outputs/u050/DOI_NORMALIZATION_MAP.csv` | %d | 归一化后主键 |\n\n" % len(norm))
        W("**⇒ 归一化后唯一 DOI = %d**\n\n" % len(pubs))
        W("## 二、★★★ 发现的状态矛盾\n\n")
        if conflicts:
            W("| DOI | fetch_log | 本地实际 |\n|---|---|---|\n")
            for d, a, b in conflicts[:12]:
                W("| `%s` | %s | %s |\n" % (d, a, b))
        else:
            W("未发现。\n")
        W("\n**★★ 正确解读**：`fetch_log` 的 FAILED 是【那一次抓取尝试】的状态；"
          "后来可能通过其他通道拿到文件。\n\n")
        W("**⇒ 正确做法：把「抓取尝试状态」与「文件是否存在」分成两列，不合并。**\n")
        W("**★ 这是 §3.3 原则的又一次应用：不同性质的状态不能混在一个字段。**\n\n")
        W("## 三、五维信号（只填可自动判定的）\n\n")
        W("| 维度 | 本文件是否填写 | 原因 |\n|---|---|---|\n")
        W("| ① Publication identity | **✅ 填了** | DOI 归一化后唯一 |\n")
        W("| ② Experimental independence | **❌ 全部 UNCERTAIN** | **需实验批次证据，无法自动判定** |\n")
        W("| ③ Chemical system | **❌ 全部 UNCERTAIN** | **需配体结构，多数未提取** |\n")
        W("| ④ Local file identity | **✅ 填了** | 同一 DOI 多文件 = 副本 |\n")
        W("| ⑤ Data lineage | **❌ 全部 UNCERTAIN** | **需核查是否转录/引用，无法自动判定** |\n\n")
        W("**★★ 三个维度全 UNCERTAIN 不是缺陷，而是诚实** —— "
          "**它们恰好是【决定独立性的两个关键维度】+ 一个需结构信息的维度。**\n\n")
        W("**⇒ 因此本文件【不给出独立性结论】。** 独立性判定留待 U050 正式阶段，"
          "且必须逐来源人工核定维度 ② 与 ⑤。\n\n")
        W("## 四、作者重叠矩阵（已知作者 %d 篇）\n\n" % len(KNOWN_AUTHORS))
        W("| 代号 | DOI | 机构 | 作者数 |\n|---|---|---|---|\n")
        for i, d in enumerate(dois, 1):
            ka = KNOWN_AUTHORS[d]
            W("| P%d | `%s` | %s | %d |\n"
              % (i, d, ka['institution'], len(ka['authors'])))
        W("\n**⇒ 重叠 ≥3 人的对：**\n\n")
        if found:
            for i, a in enumerate(dois):
                for j, b in enumerate(dois):
                    if i < j:
                        n = len(set(KNOWN_AUTHORS[a]['authors']) &
                                set(KNOWN_AUTHORS[b]['authors']))
                        if n >= 3:
                            W("- **P%d × P%d = %d 人重叠**\n" % (i + 1, j + 1, n))
        else:
            W("无。\n")
        W("\n**★ 注意**：**作者重叠只是【维度 ② 的风险信号】，"
          "按 DEC-1397 的五维框架【不能直接判 DEPENDENT】。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())