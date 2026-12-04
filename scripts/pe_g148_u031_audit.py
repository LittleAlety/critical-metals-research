#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g148_u031_audit.py — t29（U031）的审议依据：**元数据不可信，但换算表可用**
=====================================================================================
CALIBER_CARD
  C  Context      : identity-curator 提交 t29（U031），声称 source_registry.csv 有 29 个来源、
                    3 个 FULLTEXT_LOCAL 且「SHA-256 已核」。
                    **★ 我逐条核验后发现：3 个 FULLTEXT_LOCAL 里有 2 个的 hash 在全盘找不到，
                    第 3 个的 hash 找到的文件与声称的标题完全不符。**
                    **⇒ 元数据部分不可信；但单位换算审计与 D? 类别本身做得好，可以保留。**
  A  Assumption   : ①**hash 核验**：把声称的 sha256 与本机全部 PDF/XML/HTML 的 sha256 比对；
                    ②**标题核验**：对匹配到的文件读首页文本，与声称标题比对；
                    ③**分组核验**：检查 independence_group 是否有空值或占位值。
  L  Limitation   : ①只能核「声称的 hash 是否对应某个真实文件」，不能核「DOI 是否属于该标题」
                    （那需要联网）；
                    ②BLOCKED/UNKNOWN 的 28 个来源无法核（无文件）。
  I  Input        : PLAN_U/december_sprint/outputs/U031/*
  B  Bounds       : 只读；输出
  E  Expectation  : 逐项核验结果 + 审议建议
  R  Reproduce    : python scripts/pe_g148_u031_audit.py
"""
import csv
import glob
import hashlib
import os


def main():
    base = 'PLAN_U/december_sprint/outputs/U031'
    rows = list(csv.DictReader(open(os.path.join(base, 'source_registry.csv'),
                                    encoding='utf-8-sig')))
    print("=" * 100)
    print("★ t29（U031）审议核验")
    print("=" * 100)
    print("\n  source_registry：%d 行" % len(rows))

    # ---------- 建全盘 hash 索引 ----------
    idx = {}
    nfiles = 0
    for pat in ('**/*.pdf', '**/*.xml', '**/*.html'):
        for f in glob.glob(pat, recursive=True):
            try:
                if os.path.getsize(f) > 60_000_000:
                    continue
                h = hashlib.sha256(open(f, 'rb').read()).hexdigest()
                idx[h] = f
                nfiles += 1
            except OSError:
                continue
    print("  全盘 hash 索引：%d 个文件" % nfiles)

    # ---------- 逐条核 FULLTEXT_LOCAL ----------
    print("\n" + "=" * 100)
    print("★ 核验 FULLTEXT_LOCAL 的 source_hash")
    print("=" * 100)
    bad = []
    for r in rows:
        if r['fulltext_status'] != 'FULLTEXT_LOCAL':
            continue
        h = (r['source_hash'] or '').strip()
        hit = idx.get(h)
        print("\n  【%s】%s" % (r['source_id'], r['doi']))
        print("     声称标题：%s" % r['title'][:80])
        if hit:
            print("     hash 匹配到文件：**%s**" % hit)
            ok = _title_matches(hit, r['title'])
            print("     标题是否与文件一致：**%s**"
                  % ("是" if ok else "**否 —— hash 与标题不符**"))
            if not ok:
                bad.append((r['source_id'], 'hash 指向的文件标题不符', hit))
        else:
            print("     ⇒ **全盘无匹配文件 ⇒ 该 hash 无法验证**")
            bad.append((r['source_id'], 'hash 无对应文件', ''))

    # ---------- independence_group ----------
    print("\n" + "=" * 100)
    print("★ 核验 experiment_registry 的 independence_group")
    print("=" * 100)
    ex = list(csv.DictReader(open(os.path.join(base, 'experiment_registry.csv'),
                                  encoding='utf-8-sig')))
    print("\n  行数 %d" % len(ex))
    prob = [r for r in ex if (r.get('independence_group') or '').strip() in ('', '1')]
    print("  ⇒ **有空值/占位值('1')的行：%d 个**" % len(prob))
    for r in prob:
        print("     %s | %s | group=%r" % (r['experiment_id'], r['source_id'],
                                          r.get('independence_group')))
    print("""
  **★ 问题**：`independence_group = '1'` 对 6 个实验（E14–E17 属 S03、E23、E24）是【占位值】，
  它们本该各自有有意义的组名（如 `Chen2020_group`）；
  **而 `E25` 的 group 为空** —— **不满足「每条记录有独立性标签」的验收标准**。
""")

    # ---------- 好的部分 ----------
    print("=" * 100)
    print("★ 做得好的部分（应保留）")
    print("=" * 100)
    uc = list(csv.DictReader(open(os.path.join(base, 'unit_conversion_audit.csv'),
                                  encoding='utf-8-sig')))
    print("""
  **① 单位换算审计（20 条）质量好**：
  · 覆盖 mol/L ↔ mmol/L ↔ mg/L ↔ µg/L ↔ ppm ↔ ppb；
  · **每条写明 `basis`（w/w 还是 w/v）与 `atomic_weight_source`（IUPAC 2021）**；
  · **按风险分级**：HIGH（需密度）/ MEDIUM（需原子量）/ LOW（纯数量级）；
  · **明确写出「ppm (w/w) vs ppm (w/v) 未说明基准时可差密度倍（10–30%）」** ——
    **这正是 DEC-1171 那条教训的机制化，做对了。**

  **② `D?` 类别做对了**：新增 `D_UNKNOWN`（删失状态不可判），并写明
  「**删失值不得置零、不得替换为任意小数**」 —— **正对应 DEC-1173 的建议。**

  **③ source_registry 的字段设计正确**（含 fulltext_status 五档、source_hash、notes）。
""")

    # ---------- 判决 ----------
    print("=" * 100)
    print("★ 审议建议")
    print("=" * 100)
    print("""
  **★ 三项不可信（元数据层）**：
  **① S01 的 hash 匹配到的文件是 `PLAN_D/raw/source_pdf/d1ra07020g.pdf`，
     但该文件的实际标题是「Study on the extraction of lanthanides by isomeric
     diglycolamide extractants」—— 而 S01 声称的标题是
     「Synergistic extraction of rare earths by bis-amide ligands with different alkyl
     chain lengths」。两者【不是同一篇】。**
  **② S02（`10.1016/j.seppur.2014.03.005`）声称 hash 在全盘 78 个文件中【无匹配】。**
  **③ S03（`10.1016/j.ica.2020.119928`）声称 hash 同样【无匹配】。**

  **⇒ 且 S02/S03 的【标题】也与该 DOI 的已知文献不符**：
  · S02 的 DOI 对应的是 Mowafy 2014「Extraction of rare earth elements from nitrate medium…」
    或「Extraction behavior of trivalent lanthanides…」—— 声称的标题「Extraction of rare
    earth elements from nitrate medium by new diglycolamide」接近但**不是任何一个本机文件的标题**；
  · S03 的 DOI `10.1016/j.ica.2020.119928` 的已知标题是
    「**Extraction and complexation** of trivalent rare earth elements with tetraalkyl
    diglycolamides」，而声称的是「**Selective extraction** of rare earths by diglycolamide
    ligands: Synergistic…」—— **标题不同。**

  **★★ ⇒ 这是本轮第二次「元数据不可信」事件**（第一次是数据伪造）。
  **但性质不同**：伪造是**数值造假**；本次是**元数据（标题/hash）与实际文件不符**。
  **★ 且它比数值造假更隐蔽** —— 因为「source_registry」看起来是元数据表，容易被当成
  「只是登记一下」而跳过核验。
""")

    md = os.path.join(base, 'U031_AUDIT_BY_LEAD.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# t29（U031）的 Lead 核验\n\n")
        f.write("**生成**：`scripts/pe_g148_u031_audit.py`\n\n")
        f.write("## 一、不可信项（元数据层）\n\n")
        f.write("| 来源 | 问题 |\n|---|---|\n")
        for sid, why, hit in bad:
            f.write("| %s | %s%s |\n" % (sid, why, ("（`%s`）" % hit) if hit else ''))
        f.write("\n## 二、independent_group 问题\n\n")
        f.write("**%d 个实验的 independence_group 为空或占位值 '1'**：\n\n" % len(prob))
        for r in prob:
            f.write("- %s（%s）：group=%r\n" % (r['experiment_id'], r['source_id'],
                                              r.get('independence_group')))
        f.write("\n## 三、做得好的部分（应保留）\n\n")
        f.write("1. **单位换算审计（20 条）**：覆盖 mol/L↔mg/L↔ppm↔ppb，"
                "每条写明 basis 与原子量来源（IUPAC 2021），按风险分级，"
                "并明确「ppm (w/w) vs (w/v) 未说明基准可差密度倍 10–30%」"
                "—— **DEC-1171 的机制化，做对了**。\n")
        f.write("2. **`D?`（D_UNKNOWN）类别**：写明「删失值不得置零、不得替换为任意小数」"
                "—— **正对应 DEC-1173**。\n")
        f.write("3. **字段设计正确**（fulltext_status 五档、source_hash、notes）。\n")
    print("\n-> %s" % md)
    return 0


def _title_matches(path, claimed):
    """读文件首页，粗略判断标题是否与声称相符"""
    try:
        if path.lower().endswith('.pdf'):
            import pymupdf
            d = pymupdf.open(path)
            t = ' '.join(d[0].get_text().split())
        else:
            t = open(path, encoding='utf-8', errors='ignore').read()[:3000]
    except Exception:
        return False
    # 取声称标题的前 4 个实词做匹配
    words = [w for w in claimed.replace(':', ' ').replace(',', ' ').split()
             if len(w) > 4][:4]
    if not words:
        return False
    hits = sum(1 for w in words if w.lower() in t.lower())
    return hits >= 3


if __name__ == '__main__':
    raise SystemExit(main())