# -*- coding: utf-8 -*-
"""P04-9 从缓存的 Europe PMC XML 中提取表格与关键数值句。

CALIBER_CARD
1. 目的: 把全文 XML 里的 <table-wrap> 与含 D/logD/分离因子/萃取率的句子结构化导出,
         供 Lead 逐篇判读, 避免人工翻 12 万字 XML。
2. 输入: outputs/p04/fulltext/*.xml (Europe PMC fullTextXML)
3. 输出: outputs/p04/tables/<PMCID>_tables.txt, outputs/p04/tables/<PMCID>_sentences.txt
4. 单位: 原样保留, 不做换算。
5. 口径: 只做"抽取", 不做"解释"。表格单元格原样输出, 数值单位与上下标可能丢失
         (XML 的 <sub>/<sup> 会被压平), 故必须在原文语境下判读。
6. 局限: 图形中的数据(x,y 散点)无法从 XML 取得 —— 只能拿到表格与正文数字。
         这是本项目"不做 WebPlotDigitizer"的已知边界。
7. 可复现: python scripts/p04_extract_tables.py
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P04 = os.path.join(ROOT, "outputs", "p04")
FT = os.path.join(P04, "fulltext")
OUT = os.path.join(P04, "tables")
os.makedirs(OUT, exist_ok=True)

from lxml import etree  # noqa: E402

KEYWORD = re.compile(
    r"(distribution\s+(?:coefficient|ratio)|separation\s+factor|log\s*D\b|logD\b|"
    r"extraction\s+(?:efficiency|percentage)|% ?E\b|D\s*=|α|alpha\s*=|selectivity)",
    re.I)


def txt(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def dump_tables(tree, pmcid):
    out = []
    for i, tw in enumerate(tree.iter("table-wrap"), 1):
        label = txt(tw.find("label")) if tw.find("label") is not None else f"Table {i}"
        cap = txt(tw.find("caption")) if tw.find("caption") is not None else ""
        out.append(f"\n{'='*90}\n### {label}\n### caption: {cap[:400]}\n{'='*90}")
        for tbl in tw.iter("table"):
            for tr in tbl.iter("tr"):
                cells = []
                for td in tr:
                    if td.tag not in ("td", "th"):
                        continue
                    cells.append(txt(td).replace("|", "/")[:40])
                if cells and any(c for c in cells):
                    out.append(" | ".join(cells))
    return "\n".join(out)


def dump_sentences(tree, pmcid):
    out = []
    for sec in tree.iter("sec"):
        title = txt(sec.find("title")) if sec.find("title") is not None else ""
        for p in sec.iter("p"):
            s = txt(p)
            if len(s) < 20:
                continue
            # 按句切分, 只保留命中的句子
            for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z(])", s):
                if KEYWORD.search(sent):
                    out.append(f"[{title[:40]}] {sent}")
    # 去重保序
    seen = set()
    uniq = []
    for s in out:
        k = s[:120]
        if k in seen:
            continue
        seen.add(k)
        uniq.append(s)
    return "\n\n".join(uniq)


def main():
    files = sorted(f for f in os.listdir(FT) if f.endswith(".xml"))
    if not files:
        sys.stdout.write("[SKIP] 没有缓存全文\n")
        return
    total_t = total_s = 0
    for fn in files:
        pmcid = fn[:-4]
        try:
            tree = etree.parse(os.path.join(FT, fn))
        except Exception as e:
            sys.stdout.write(f"  {pmcid} PARSE_ERROR {e}\n")
            continue
        t = dump_tables(tree, pmcid)
        s = dump_sentences(tree, pmcid)
        with io.open(os.path.join(OUT, f"{pmcid}_tables.txt"), "w", encoding="utf-8") as f:
            f.write(t)
        with io.open(os.path.join(OUT, f"{pmcid}_sentences.txt"), "w", encoding="utf-8") as f:
            f.write(s)
        n_tab = t.count("### Table") + t.count("### Fig") + len(re.findall(r"^### ", t, re.M))
        n_sent = len([x for x in s.split("\n\n") if x.strip()])
        total_t += n_tab
        total_s += n_sent
        sys.stdout.write(f"  {pmcid}  tables~{n_tab:>3}  key_sentences={n_sent:>4}  "
                         f"table_chars={len(t):>7,}  sent_chars={len(s):>7,}\n")
    sys.stdout.write(f"\n合计: {len(files)} 篇, 表块 {total_t}, 关键句 {total_s}\n")


if __name__ == "__main__":
    main()
