# -*- coding: utf-8 -*-
"""P04-10 逐篇扫描: 哪些表/段落真正含有"逐金属数值"。

CALIBER_CARD
1. 目的: 在 22 篇全文里机械地定位"某一行是金属元素、且同行有数值"的表, 以及正文里
         "Metal = 数值" 形式的句子。这是判断"能不能抽出逐金属 D"的唯一可靠依据。
2. 输入: outputs/p04/tables/*_tables.txt, outputs/p04/tables/*_sentences.txt
3. 输出: outputs/p04/PER_METAL_SCAN.csv, 控制台摘要
4. 单位: 原样, 不换算。
5. 口径:
   - "逐金属行" = 表格某行首格是镧系/钇/钪元素名或元素符号, 且该行至少还有 1 个数字。
   - "正文赋值句" = 句子中同时出现元素名和 "=" 后接数字。
   - **只做定位, 不做判读**: 有逐金属行 ≠ 该数值是 D。D 与否必须回原文语境判断。
6. 局限: XML 压平后合并单元格会错位(如 PMC11726182 Table 5 的表头只剩两格),
         故本扫描只能给"候选", 不能给"结论"。
7. 可复现: python scripts/p04_scan_per_metal.py
"""
import csv
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P04 = os.path.join(ROOT, "outputs", "p04")
TAB = os.path.join(P04, "tables")

ELEMENTS = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy",
            "Ho", "Er", "Tm", "Yb", "Lu", "Y", "Sc"]
EL_FULL = {"lanthanum": "La", "cerium": "Ce", "praseodymium": "Pr", "neodymium": "Nd",
           "promethium": "Pm", "samarium": "Sm", "europium": "Eu", "gadolinium": "Gd",
           "terbium": "Tb", "dysprosium": "Dy", "holmium": "Ho", "erbium": "Er",
           "thulium": "Tm", "ytterbium": "Yb", "lutecium": "Lu", "lutetium": "Lu",
           "yttrium": "Y", "scandium": "Sc"}
NUM = re.compile(r"[-−–]?\d+(?:\.\d+)?")
EL_CELL = re.compile(r"^\s*(?:" + "|".join(ELEMENTS) + r")\s*(?:\(?\s*(?:III|IV|3\+|III\))?)?\s*$")


def norm_cell(c):
    return c.replace("\u2212", "-").replace("\u2013", "-").strip()


def is_metal_cell(c):
    c = norm_cell(c)
    if EL_CELL.match(c):
        return c.split("(")[0].strip()
    low = c.lower().strip(" .")
    if low in EL_FULL:
        return EL_FULL[low]
    return None


def scan_tables(path):
    """返回 [(table_label, caption, [metals], sample_row, mode)]

    mode:
      METAL_IN_ROW    — 行首格是元素, 同行有数字 (纵向表)
      METAL_IN_HEADER — 表头(前 2 行)含元素, 且表里有数字 (横向表, 如 SF 表)
    """
    s = io.open(path, encoding="utf-8").read()
    out = []
    cur_label, cur_cap, cur_rows = None, "", []

    def flush():
        if not cur_rows:
            return
        # 纵向: 行首是元素
        metals, sample = [], ""
        for line in cur_rows:
            cells = [x.strip() for x in line.split("|")]
            if not cells:
                continue
            el = is_metal_cell(cells[0])
            if el and any(NUM.search(c) for c in cells[1:]):
                if el not in metals:
                    metals.append(el)
                if not sample:
                    sample = line[:160]
        if metals:
            out.append((cur_label or "?", cur_cap, metals, sample, "METAL_IN_ROW"))
            return
        # 横向: 前两行(表头)含元素
        hdr_metals = []
        for line in cur_rows[:2]:
            for c in [x.strip() for x in line.split("|")]:
                # 表头可能是 "Nd/Pr" 这种成对写法
                for part in re.split(r"[/,]| and ", c):
                    el = is_metal_cell(part)
                    if el and el not in hdr_metals:
                        hdr_metals.append(el)
        if hdr_metals and any(NUM.search(l) for l in cur_rows):
            out.append((cur_label or "?", cur_cap, hdr_metals, cur_rows[0][:160],
                        "METAL_IN_HEADER"))

    for line in s.splitlines():
        if line.startswith("### "):
            flush()
            cur_rows = []
            if line.startswith("### caption:"):
                cur_cap = line[len("### caption:"):].strip()
            else:
                cur_label = line[4:].strip()
        elif line.startswith("=====") or not line.strip():
            continue
        else:
            cur_rows.append(line)
    flush()
    return out


def scan_sentences(path):
    """正文里 'Metal ... = 数字' 的句子。"""
    if not os.path.exists(path):
        return []
    s = io.open(path, encoding="utf-8").read()
    hits = []
    for sent in s.split("\n\n"):
        sent = sent.strip()
        if not sent:
            continue
        els = [e for e in ELEMENTS if re.search(r"\b" + e + r"\b", sent)]
        if els and re.search(r"(?:log\s*)?D\s*=\s*[-−–]?\d|=\s*[-−–]?\d+\.\d+", sent):
            hits.append(sent[:200])
    return hits


def main():
    tfiles = sorted(f for f in os.listdir(TAB) if f.endswith("_tables.txt"))
    rows = []
    for fn in tfiles:
        pmcid = fn[:-len("_tables.txt")]
        tabs = scan_tables(os.path.join(TAB, fn))
        sents = scan_sentences(os.path.join(TAB, f"{pmcid}_sentences.txt"))
        rows.append({
            "pmcid": pmcid,
            "n_tables_with_per_metal_rows": len(tabs),
            "modes": ";".join(sorted({t[4] for t in tabs})),
            "tables_with_per_metal": " | ".join(f"{l}:{'+'.join(m)}" for l, c, m, s, md in tabs)[:400],
            "captions": " || ".join(c[:90] for l, c, m, s, md in tabs)[:500],
            "sample_row": (tabs[0][3] if tabs else ""),
            "n_body_assignment_sentences": len(sents),
            "body_sample": (sents[0][:180] if sents else ""),
            "verdict": ("HAS_PER_METAL_TABLE" if tabs else
                        ("BODY_ASSIGNMENT_ONLY" if sents else "NO_PER_METAL_DATA_FOUND")),
        })
    rows.sort(key=lambda r: (-r["n_tables_with_per_metal_rows"], r["pmcid"]))

    with io.open(os.path.join(P04, "PER_METAL_SCAN.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    from collections import Counter
    c = Counter(r["verdict"] for r in rows)
    sys.stdout.write(f"PER_METAL_SCAN.csv -> {len(rows)} 篇\n")
    sys.stdout.write(f"  {dict(c)}\n\n")
    for r in rows:
        sys.stdout.write(f"  {r['pmcid']}  {r['verdict']:24s} tables={r['n_tables_with_per_metal_rows']:>2} "
                         f"body={r['n_body_assignment_sentences']:>2}  "
                         f"{r['captions'][:70]}\n")


if __name__ == "__main__":
    main()
