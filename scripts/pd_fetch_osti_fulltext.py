#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_fetch_osti_fulltext.py — 下载并检查 OSTI 公开全文
=============================================================
CALIBER_CARD
  C  Context      : OSTI 检索发现一篇 ORNL 论文有公开全文（osti_id 17419961），
                    主题为「镧系依赖的离子-萃取剂复合物自组装：反转还是排斥」——
                    直接关系到「结构 → 选择性」的机制问题。需取全文判断是否含可用的
                    表格数据（镧系序列 + 萃取剂 + 选择性）。
  A  Assumption   : OSTI 的 `servlets/purl/<id>` 返回可下载的 PDF（作者接受版本）。
  L  Limitation   : 只判断「是否含相关表格」，不做数据提取（那是下一轮的事）。
  I  Input        : OSTI purl 链接
  B  Bounds       : 下载到 PLAN_D/raw/literature/；只读
  E  Expectation  : PDF 落盘 + 文本层关键词命中统计
  R  Reproduce    : python scripts/pd_fetch_osti_fulltext.py
"""
import csv
import os
import re
import urllib.request
import urllib.error
import zlib

OUT_DIR = "PLAN_D/raw/literature"
UA = "CriticalMetalsResearch/0.3"

ITEMS = [
    ("17419961", "10.1021/acs.jpcb.6c03936",
     "Lanthanide-Dependent Self-Assembly of Ion-Extractant Complexes at Liquid Interfaces"),
]


def get(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return e.code, b"", ""
    except Exception as e:
        return None, str(e).encode(), ""


def pdf_text(data):
    """极简 PDF 文本层提取：解 FlateDecode 流并抽 Tj/TJ 字符串"""
    out = []
    for m in re.finditer(rb"stream\r?\n", data):
        start = m.end()
        end = data.find(b"endstream", start)
        if end < 0:
            continue
        raw = data[start:end]
        try:
            dec = zlib.decompress(raw)
        except Exception:
            continue
        for t in re.finditer(rb"\((?:\\.|[^\\()])*\)", dec):
            s = t.group(0)[1:-1]
            s = re.sub(rb"\\([()\\])", rb"\1", s)
            try:
                out.append(s.decode("latin-1"))
            except Exception:
                pass
    return " ".join(out)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    for osti, doi, title in ITEMS:
        url = "https://www.osti.gov/servlets/purl/%s" % osti
        st, data, ctype = get(url)
        print("\n" + "=" * 74)
        print("%s  (%s)" % (doi, title[:60]))
        print("  URL: %s" % url)
        print("  HTTP %s  %d bytes  Content-Type: %s" % (st, len(data), ctype))
        if st != 200 or not data.startswith(b"%PDF"):
            print("  → 未取得 PDF")
            rows.append(dict(osti_id=osti, doi=doi, title=title, http=st,
                             bytes=len(data), is_pdf="NO", path="",
                             ln_hits=0, table_hits=0, note="下载失败或非 PDF"))
            continue
        fn = "osti_%s_%s.pdf" % (osti, doi.replace("/", "_"))
        fp = os.path.join(OUT_DIR, fn)
        with open(fp, "wb") as f:
            f.write(data)
        txt = pdf_text(data)
        txt_path = os.path.join(OUT_DIR, fn.replace(".pdf", "_text.txt"))
        with open(txt_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        ln_hits = sum(len(re.findall(r"\b%s\b" % t, txt))
                      for t in ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb",
                                "Dy", "Ho", "Er", "Tm", "Yb", "Lu"])
        tbl = len(re.findall(r"Table\s+\d+", txt))
        print("  → 已保存 %s（%d B）" % (fn, len(data)))
        print("  → 文本层 %d 字符；Ln 元素出现 %d 次；表号出现 %d 次"
              % (len(txt), ln_hits, tbl))
        rows.append(dict(osti_id=osti, doi=doi, title=title, http=st,
                         bytes=len(data), is_pdf="YES", path=fp,
                         ln_hits=ln_hits, table_hits=tbl,
                         note="OSTI 公开作者接受版本"))

    fields = ["osti_id", "doi", "title", "http", "bytes", "is_pdf", "path",
              "ln_hits", "table_hits", "note"]
    csvp = os.path.join(OUT_DIR, "osti_fulltext_index.csv")
    with open(csvp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})
    print("\n-> %s" % csvp)


if __name__ == "__main__":
    main()
