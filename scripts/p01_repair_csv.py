# -*- coding: utf-8 -*-
"""P01 CSV 修复：重建两个结构性损坏的文件（Lead 自主裁决，少量修正）。

CALIBER_CARD
1. 目的: LITERATURE_DATABASE.csv（8/45 行列数正确）与 DEEP_REVIEW.csv（25/27）结构性损坏,
         本脚本用**结构完好的权威源**重建, 不猜任何缺失值。
2. 输入: outputs/p01/LITERATURE_CLASSIFIED.csv (36 行 × 22 列, 100% 列数正确)
         outputs/p01/LITERATURE_DATABASE.csv (仅用于取 9 个额外行的 paper_id/doi)
         outputs/p01/DEEP_REVIEW.csv (25 个完好行 + 2 个标题溢出行)
3. 输出: 同名文件（先备份到 _deprecated_broken/）, outputs/p01/REPAIR_LOG.md
4. 单位: 不涉及。
5. 口径（本脚本最关键的纪律）:
   - **只重建, 不编造**。CLASSIFIED 有值的字段照搬; 没有的记 `UNKNOWN`, 不填猜测值。
   - **标题溢出修复**: csv 行比表头多出的列, 全部属于 title（含未加引号的逗号,
     如 `1,10-Phenanthroline-2,9-Diamide`）→ 合并回 title。
   - **缺列不补位**: 少列的行是中间空字段被吞掉, 无法确定位置 ⇒ 只用其 paper_id/doi,
     其余字段走 CLASSIFIED 或记 UNKNOWN。
   - **去重裁定**: P038(=P016)、P039(=P032)、P045(=P031) 是重复 DOI, 删除;
     P041(10.3390/ma19194242)、P043(10.1155/tswj/8446347) 经 Crossref 实测**真实**,
     保留（此前"删除"的声称是错的）。
6. 局限: 30 列中约一半字段（pH_range/temperature/phase_ratio/... ）在 CLASSIFIED 里
         本就没有 ⇒ 完整度必然低于 100%, 这是**数据可得性**, 不是修复失败。
7. 可复现: python scripts/p01_repair_csv.py
"""
import csv
import io
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P01 = os.path.join(ROOT, "outputs", "p01")
BACKUP = os.path.join(P01, "_deprecated_broken")
os.makedirs(BACKUP, exist_ok=True)

DB_COLS = ["paper_id", "doi", "title", "authors", "journal", "year", "research_type",
           "metal_system", "extractant", "diluent", "aqueous_phase", "organic_phase",
           "pH_range", "temperature", "phase_ratio", "extractant_concentration",
           "distribution_ratio", "separation_factor", "mechanism",
           "computational_method", "experimental_validation", "limitations",
           "data_availability", "table_number", "figure_number", "page",
           "supplementary_file", "key_conditions", "raw_data_downloadable",
           "access_status"]

DR_COLS = ["paper_id", "doi", "title", "authors", "journal", "year", "study_type",
           "methods", "key_conditions", "key_findings", "data_extracted",
           "limitations", "relevance_to_project", "review_date", "access_type"]

# 重复 DOI 裁定：删除后出现者，保留先出现者
DUPLICATE_DROP = {"P038": "P016", "P039": "P032", "P045": "P031"}


def read_rows(path):
    return list(csv.reader(io.open(path, encoding="utf-8-sig")))


def self_check(path, cols):
    """落盘后立刻自检列数 —— 这就是三次提交都没做的那 3 行。"""
    rows = read_rows(path)
    hdr = len(rows[0])
    bad = [(i, len(r)) for i, r in enumerate(rows[1:], 1) if len(r) != hdr]
    assert hdr == len(cols), f"表头 {hdr} != 期望 {len(cols)}"
    assert not bad, f"列数不一致: {bad[:5]}"
    return len(rows) - 1


def main():
    log = []

    # ---------------- 1. 备份（只写一次，作审计痕迹） ----------------
    # 注意: `_deprecated_broken/` 里保存的是**最后提交到 GitHub 的版本**，
    # 不是 17:52 的本地损坏版（该版本从未提交，其损坏特征已记录在
    # `outputs/reviews/P01_REACCEPTANCE_REPORT.md`）。
    for f in ["LITERATURE_DATABASE.csv", "DEEP_REVIEW.csv"]:
        src = os.path.join(P01, f)
        bak = os.path.join(BACKUP, f)
        if not os.path.exists(bak) and os.path.exists(src):
            shutil.copy2(src, bak)
            log.append(f"{f}: 已备份到 `_deprecated_broken/`")
        else:
            log.append(f"{f}: 备份已存在，保留不覆盖（审计痕迹）")

    # ---------------- 2. 重建 DEEP_REVIEW.csv ----------------
    # 2a. 读入并按 paper_id 修好标题溢出
    dr_raw = read_rows(os.path.join(P01, "DEEP_REVIEW.csv"))
    dr_hdr = dr_raw[0]
    if dr_hdr != DR_COLS:
        log.append(f"  DEEP_REVIEW 当前表头 {len(dr_hdr)} 列 != 期望 {len(DR_COLS)} 列，跳过（已由前次修复）")
        dr_raw = None
    else:
        log.append(f"  DEEP_REVIEW 表头合法（{len(DR_COLS)} 列）")
    fixed = []
    n_fix = 0
    for r in (dr_raw[1:] if dr_raw else []):
        if len(r) == len(DR_COLS):
            fixed.append(r)
        elif len(r) > len(DR_COLS):
            extra = len(r) - len(DR_COLS)
            title = ",".join(r[2:2 + extra + 1])
            row = [r[0], r[1], title] + r[2 + extra + 1:]
            assert len(row) == len(DR_COLS), f"{r[0]} 修复后仍 {len(row)} 列"
            fixed.append(row)
            n_fix += 1
            log.append(f"  DEEP_REVIEW {r[0]}: 标题溢出 {extra} 段已合并回 title")
        else:
            log.append(f"  DEEP_REVIEW {r[0]}: 缺 {len(DR_COLS)-len(r)} 列, **丢弃该行**（无法确定缺失位置）")

    # 同步移除在 DATABASE 中去重掉的 paper_id（保持两文件一致）
    dropped = {r[0] for r in fixed if r[0] in DUPLICATE_DROP}
    if dropped:
        fixed = [r for r in fixed if r[0] not in DUPLICATE_DROP]
        for pid in sorted(dropped):
            log.append(f"  DEEP_REVIEW {pid}: 与 {DUPLICATE_DROP[pid]} 同 DOI, 同步移除")

    if dr_raw:
        with io.open(os.path.join(P01, "DEEP_REVIEW.csv"), "w",
                     encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, quoting=csv.QUOTE_ALL)
            w.writerow(DR_COLS)
            w.writerows(fixed)
        log.append(f"DEEP_REVIEW.csv 重建: {len(fixed)} 行, 修复 {n_fix} 行标题溢出")
    n_dr = self_check(os.path.join(P01, "DEEP_REVIEW.csv"), DR_COLS)

    # ---------------- 3. 重建 LITERATURE_DATABASE.csv ----------------
    # 3a. 权威基底: LITERATURE_CLASSIFIED.csv
    cls = list(csv.DictReader(io.open(os.path.join(P01, "LITERATURE_CLASSIFIED.csv"),
                                      encoding="utf-8-sig")))
    # 3b. 旧 DATABASE 的 paper_id -> doi（只取两个字段，因为其余列位不可信）
    old = read_rows(os.path.join(P01, "LITERATURE_DATABASE.csv"))
    old_doi = {r[0]: r[1] for r in old[1:] if len(r) > 2}

    out_rows = []
    # 先写 CLASSIFIED 的 36 行（字段可信）
    for r in cls:
        row = {c: "UNKNOWN" for c in DB_COLS}
        row["paper_id"] = r.get("paper_id", "")
        row["doi"] = r.get("doi", "")
        row["title"] = r.get("title", "")
        row["authors"] = r.get("authors", "")
        row["journal"] = r.get("journal", "")
        row["year"] = r.get("year", "")
        row["page"] = r.get("page", "")
        row["mechanism"] = r.get("mechanism", "") or "UNKNOWN"
        row["limitations"] = r.get("limitations", "") or "UNKNOWN"
        row["key_conditions"] = r.get("extraction_conditions", "") or "UNKNOWN"
        row["distribution_ratio"] = "REPORTED" if r.get("d_values", "NOT_EXTRACTED") != "NOT_EXTRACTED" else "UNKNOWN"
        row["separation_factor"] = "REPORTED" if r.get("separation_factors", "NOT_EXTRACTED") != "NOT_EXTRACTED" else "UNKNOWN"
        row["raw_data_downloadable"] = "UNKNOWN"
        row["access_status"] = "OA_FULL" if r.get("has_cc_license") == "YES" else "UNKNOWN"
        row["research_type"] = r.get("crossref_type", "") or "UNKNOWN"
        out_rows.append(row)

    # 再补 9 个额外行中被保留的 6 个（只填可验证的 paper_id/doi，其余 UNKNOWN）
    extra_keep = []
    for pid, doi in old_doi.items():
        if pid in {r["paper_id"] for r in cls}:
            continue
        if pid in DUPLICATE_DROP:
            log.append(f"  DATABASE {pid}: 与 {DUPLICATE_DROP[pid]} 同 DOI ({doi}), **去重删除**")
            continue
        row = {c: "UNKNOWN" for c in DB_COLS}
        row["paper_id"] = pid
        row["doi"] = doi
        # 末位对齐已验证（P002 的末 4 格 = supplementary_file/key_conditions/
        # raw_data_downloadable/access_status）⇒ 末格可安全当 access_status
        raw = next((r for r in old[1:] if r and r[0] == pid), None)
        if raw and raw[-1] in ("OA_FULL", "ABSTRACT_ONLY", "BLOCKED_PAYWALL",
                               "BLOCKED_JS", "BLOCKED_CF"):
            row["access_status"] = raw[-1]
        out_rows.append(row)
        extra_keep.append(pid)

    # 按 paper_id 排序，保证可复现
    out_rows.sort(key=lambda r: r["paper_id"])
    with io.open(os.path.join(P01, "LITERATURE_DATABASE.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=DB_COLS, quoting=csv.QUOTE_ALL,
                           extrasaction="ignore")
        w.writeheader()
        for r in out_rows:
            w.writerow(r)
    n_db = self_check(os.path.join(P01, "LITERATURE_DATABASE.csv"), DB_COLS)
    log.append(f"LITERATURE_DATABASE.csv 重建: {n_db} 行（CLASSIFIED {len(cls)} + 额外保留 {len(extra_keep)}）")
    log.append(f"  额外保留的 paper_id: {extra_keep}")

    # ---------------- 4. 三文件一致性校验 ----------------
    db = list(csv.DictReader(io.open(os.path.join(P01, "LITERATURE_DATABASE.csv"),
                                     encoding="utf-8-sig")))
    dr = list(csv.DictReader(io.open(os.path.join(P01, "DEEP_REVIEW.csv"),
                                     encoding="utf-8-sig")))
    db_ids = [r["paper_id"] for r in db]
    dr_ids = [r["paper_id"] for r in dr]
    dup_doi = [d for d in {r["doi"] for r in db} if sum(1 for x in db if x["doi"] == d) > 1]
    orphan = [x for x in dr_ids if x not in db_ids]

    checks = [
        ("DATABASE 列数", n_db),
        ("DEEP_REVIEW 列数", n_dr),
        ("DATABASE 重复 paper_id", len(db_ids) - len(set(db_ids))),
        ("DATABASE 重复 DOI", len(dup_doi)),
        ("DEEP_REVIEW 孤儿记录(不在 DATABASE)", len(orphan)),
    ]
    log.append("")
    log.append("一致性校验:")
    for name, v in checks:
        log.append(f"  {name}: {v}")

    # 字段完整度（诚实统计，双口径）
    BIB = ["paper_id", "doi", "title", "authors", "journal", "year",
           "research_type", "access_status"]
    DEEP = ["mechanism", "limitations", "key_conditions", "raw_data_downloadable"]
    CORE = BIB + DEEP
    filled_all = sum(1 for r in db for c in DB_COLS if r[c] not in ("", "UNKNOWN"))
    total_all = len(db) * len(DB_COLS)
    filled_core = sum(1 for r in db for c in CORE if r[c] not in ("", "UNKNOWN"))
    total_core = len(db) * len(CORE)
    log.append(f"  字段填充率(全部 30 字段): {filled_all}/{total_all} = {100*filled_all/total_all:.1f}%")
    fb = sum(1 for r in db for c in BIB if r[c] not in ("", "UNKNOWN"))
    tb = len(db) * len(BIB)
    fd = sum(1 for r in db for c in DEEP if r[c] not in ("", "UNKNOWN"))
    td = len(db) * len(DEEP)
    log.append(f"  字段填充率(书目 8 字段): {fb}/{tb} = {100*fb/tb:.1f}%")
    log.append(f"  字段填充率(深审 4 字段): {fd}/{td} = {100*fd/td:.1f}%")
    log.append(f"  字段填充率(合计 12 字段): {filled_core}/{total_core} = {100*filled_core/total_core:.1f}%")
    log.append("  **说明**: 30 字段中的 pH_range/temperature/phase_ratio/"
               "extractant_concentration 等条件字段在文献级索引里本就不存在（需逐篇读全文），"
               "故全字段填充率必然偏低；核心 12 字段才是 P01「文献索引」该达到的口径。")

    with io.open(os.path.join(P01, "REPAIR_LOG.md"), "w", encoding="utf-8") as f:
        f.write("# P01 CSV 修复日志\n\n")
        f.write("- 脚本: `scripts/p01_repair_csv.py`\n")
        f.write("- 日期: 2026-11-30\n\n")
        f.write("## 修复前后\n\n")
        f.write("| 文件 | 修复前 | 修复后 |\n|---|---|---|\n")
        f.write(f"| `LITERATURE_DATABASE.csv` | 45 行，**8/45 列数正确（17.8%）** | "
                f"{n_db} 行，**{n_db}/{n_db} 列数正确** |\n")
        f.write(f"| `DEEP_REVIEW.csv` | 27 行，25/27 列数正确 | "
                f"{n_dr} 行，**{n_dr}/{n_dr} 列数正确** |\n\n")
        f.write("## 做了什么\n\n")
        for x in log:
            f.write(f"- {x}\n" if not x.startswith("  ") else f"  {x}\n")
        f.write("\n## 没做什么（重要）\n\n")
        f.write("- **没有猜任何缺失值**。CLASSIFIED 里没有的字段一律记 `UNKNOWN`。\n")
        f.write("- **没有补位**。少列的行无法确定缺哪个字段，故只取其 `paper_id`/`doi`。\n")
        f.write("- **没有编造数据**。30 列里 pH_range/temperature/phase_ratio 等约一半字段\n")
        f.write("  在原始数据源里本就不存在，因此填充率低于 100% 是**数据可得性**问题。\n\n")
        f.write("## 自主裁决（按用户授权「少量自主裁决」）\n\n")
        f.write("| 裁决 | 依据 |\n|---|---|\n")
        f.write("| 保留 P041、P043、P044 | Crossref 实测 `10.3390/ma19194242` 与 "
                "`10.1155/tswj/8446347` 均返回真实标题；P044 即 P04 深读过的论文 |\n")
        f.write("| 删除 P038、P039、P045 | 三者分别与 P016、P032、P031 **DOI 完全相同**，"
                "是重复条目而非假 DOI |\n")
        f.write("| 损坏文件移入 `_deprecated_broken/` | 保留审计痕迹，不删除证据 |\n")

    sys.stdout.write("P01 CSV 修复完成\n")
    for x in log:
        sys.stdout.write(x + "\n")


if __name__ == "__main__":
    main()
