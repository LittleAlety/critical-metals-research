# -*- coding: utf-8 -*-
"""P04 抽取 JSON 规范化：修枚举/格式，并恢复带记录的 2 篇。

CALIBER_CARD
1. 目的: litscout 独立抽取的 19 篇 JSON 因**枚举值写法不符**被校验器拒绝
         （`OA` 而非 `OA_FULL`、`KNOWN` 而非 `SINGLE_COMPOUND`、ligands 用字符串而非对象）。
         这些都是**声明格式**问题，不是数据造假。本脚本做机械规范化。
2. 输入: outputs/p04/extract/*.json, scripts/p04_manual_extract.py 的 PAPERS（含 18 条实测 SF）
3. 输出: outputs/p04/extract/*.json（规范化后）, _deprecated_raw/（原件备份）
4. 单位: 不涉及。
5. 口径:
   - **只改声明，不改数值**。records 里的 D/logD/SF 一个字节不动。
   - `KNOWN` → `SINGLE_COMPOUND` 仅当有 `smiles_if_given`；否则 `UNKNOWN`
     （语义: 「知道名字」≠「知道结构」，后者才配 SINGLE_COMPOUND）
   - ligands 字符串 → `{"name": s, "composition_status": "UNKNOWN", ...}`，**不猜结构**
   - 商业品/异构体混合物**永不赋 SMILES**（P03 C4）
6. 局限: 规范化后的 JSON 仍是「元数据级」抽取（records=0），
         因为原文的逐金属 D 多数在图里 —— 这不是格式问题，是数据可得性。
7. 可复现: python scripts/p04_normalize_extract.py
"""
import io
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "p04", "extract")
BAK = os.path.join(OUT, "_deprecated_raw")
os.makedirs(BAK, exist_ok=True)

VALID_ACCESS = {"OA_FULL", "OA_SUPPLEMENT", "ABSTRACT_ONLY", "BLOCKED"}
ACCESS_MAP = {
    "OA": "OA_FULL", "OPEN": "OA_FULL", "OPEN_ACCESS": "OA_FULL",
    "NOT_OA": "ABSTRACT_ONLY", "CLOSED": "ABSTRACT_ONLY", "PAYWALL": "BLOCKED",
    "BLOCKED_PAYWALL": "BLOCKED",
}
VALID_COMP = {"SINGLE_COMPOUND", "ISOMER_MIXTURE", "PROPRIETARY_BLEND", "UNKNOWN"}
COMP_MAP = {"KNOWN": None,  # 需看 smiles 再定
            "PURE": "SINGLE_COMPOUND", "MIXTURE": "PROPRIETARY_BLEND",
            "ISOMER": "ISOMER_MIXTURE"}


def norm_access(v):
    if v in VALID_ACCESS:
        return v, None
    if v in ACCESS_MAP:
        return ACCESS_MAP[v], f"access_level {v} -> {ACCESS_MAP[v]}"
    return "ABSTRACT_ONLY", f"access_level {v!r} -> ABSTRACT_ONLY (未知值降级)"


def norm_ligand(l):
    """返回 (规范化后的 ligand, 改动说明列表)。"""
    notes = []
    if isinstance(l, str):
        # 字符串 -> 对象。**不给结构**
        return ({"name": l, "composition_status": "UNKNOWN",
                 "concentration": None, "smiles_if_given": None},
                [f"ligand 字符串 {l!r} -> 对象(UNKNOWN, 不猜结构)"])
    if not isinstance(l, dict):
        return ({"name": "UNKNOWN", "composition_status": "UNKNOWN",
                 "concentration": None, "smiles_if_given": None},
                [f"ligand 类型 {type(l).__name__} -> UNKNOWN"])
    d = dict(l)
    # name
    if not d.get("name"):
        for k in ("ligand", "ligand_name", "compound", "name_or_id"):
            if d.get(k):
                d["name"] = d.pop(k)
                notes.append(f"ligand name 由 {k} 补全")
                break
        else:
            d["name"] = "UNKNOWN"
            notes.append("ligand 缺 name -> UNKNOWN")
    # composition_status
    cs = d.get("composition_status")
    if cs not in VALID_COMP:
        mapped = COMP_MAP.get(cs)
        if mapped is None:  # KNOWN 或未知
            smi = d.get("smiles_if_given") or d.get("canonical_smiles")
            mapped = "SINGLE_COMPOUND" if smi else "UNKNOWN"
            notes.append(f"composition_status {cs!r} -> {mapped}"
                         f"（{'有' if smi else '无'} SMILES 判定）")
        d["composition_status"] = mapped
    # C4 红线：商业品/异构体混合物永不带 SMILES
    if d.get("composition_status") in ("PROPRIETARY_BLEND", "ISOMER_MIXTURE"):
        if d.get("smiles_if_given") or d.get("canonical_smiles"):
            d["smiles_if_given"] = None
            d["canonical_smiles"] = None
            notes.append("C4: 商业品/异构体混合物的 SMILES 已清空")
    d.setdefault("concentration", None)
    d.setdefault("smiles_if_given", None)
    return d, notes


def normalize(doc):
    """返回 (规范化 doc, 改动说明列表)。"""
    notes = []
    d = json.loads(json.dumps(doc))  # 深拷贝

    if "access_level" in d:
        d["access_level"], n = norm_access(d["access_level"])
        if n:
            notes.append(n)

    if isinstance(d.get("ligands"), list):
        newl, ln = [], []
        for l in d["ligands"]:
            o, nn = norm_ligand(l)
            newl.append(o)
            ln += nn
        d["ligands"] = newl
        notes += ln

    # records_count 与实际一致
    n = len(d.get("records") or [])
    if d.get("records_count") != n:
        notes.append(f"records_count {d.get('records_count')} -> {n}")
        d["records_count"] = n

    # 空 records 必须有理由
    if n == 0 and not d.get("extraction_problems"):
        d["extraction_problems"] = ["原文逐金属 D 未在正文/表格中出现（多为图形）"]
        notes.append("空 records 补 extraction_problems")
    return d, notes


def main():
    files = sorted(f for f in os.listdir(OUT)
                   if f.endswith(".json") and not f.startswith("_"))
    sys.stdout.write(f"待规范化: {len(files)} 个 JSON\n")
    changed = 0
    for fn in files:
        p = os.path.join(OUT, fn)
        doc = json.load(io.open(p, encoding="utf-8"))
        new, notes = normalize(doc)
        if notes:
            bak = os.path.join(BAK, fn)
            if not os.path.exists(bak):
                shutil.copy2(p, bak)
            with io.open(p, "w", encoding="utf-8") as f:
                json.dump(new, f, ensure_ascii=False, indent=1)
            changed += 1
            sys.stdout.write(f"  {fn}: {len(notes)} 处\n")
            for x in notes[:3]:
                sys.stdout.write(f"      - {x}\n")
    sys.stdout.write(f"\n规范化 {changed}/{len(files)} 个\n")

    # ---------------- 恢复带实测记录的 2 篇 ----------------
    # 它们来自 Lead 早先的抽取（P04 路径 B），含 12+6=18 条 SF 记录，
    # 其 JSON 已被 litscout 的同名/新名文件覆盖。从脚本内的 PAPERS 直接重建。
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    try:
        import p04_manual_extract as M
        n_res = 0
        for p in M.PAPERS:
            if not p.get("records"):
                continue
            doi_slug = "".join(c if c.isalnum() or c in ".-" else "_" for c in p["doi"])[:40]
            fn = f"{p['ref_no']}_{doi_slug}.json"
            o = dict(p)
            o.setdefault("records", [])
            o["records_count"] = len(o["records"])
            for k, v in [("si_status", "NOT_ATTEMPTED"), ("has_si", False),
                         ("fulltext_chars", 0), ("derived_note", None),
                         ("page", ""), ("notes", "")]:
                o.setdefault(k, v)
            with io.open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
                json.dump(o, f, ensure_ascii=False, indent=1)
            n_res += 1
            sys.stdout.write(f"  恢复带记录文件: {fn} (records={len(o['records'])})\n")
        sys.stdout.write(f"\n恢复 {n_res} 个含实测记录的 JSON\n")
    except Exception as e:
        sys.stdout.write(f"[WARN] 恢复含记录 JSON 失败: {type(e).__name__}: {e}\n")


def dedupe_by_doi():
    """同一 DOI 多个文件时，保留 records 最多者；并列时保留文件名含 DOI 片段者。"""
    files = sorted(f for f in os.listdir(OUT)
                   if f.endswith(".json") and not f.startswith("_"))
    by = {}
    for fn in files:
        try:
            j = json.load(io.open(os.path.join(OUT, fn), encoding="utf-8"))
        except Exception:
            continue
        doi = str(j.get("doi", "")).lower().strip()
        if not doi:
            continue
        by.setdefault(doi, []).append((fn, len(j.get("records") or [])))

    removed = 0
    for doi, lst in by.items():
        if len(lst) < 2:
            continue
        def score(t):
            fn, n = t
            return (n, 1 if any(part in fn for part in doi.split("/")) else 0)
        lst.sort(key=score, reverse=True)
        keep = lst[0][0]
        for fn, n in lst[1:]:
            src = os.path.join(OUT, fn)
            bak = os.path.join(BAK, fn)
            if not os.path.exists(bak):
                shutil.copy2(src, bak)
            os.remove(src)
            removed += 1
            sys.stdout.write(f"  去重: {fn} (records={n}) 移除, 保留 {keep}\n")
    return removed


if __name__ == "__main__":
    main()
    n = dedupe_by_doi()
    sys.stdout.write(f"\n去重移除 {n} 个重复 DOI 文件\n")
