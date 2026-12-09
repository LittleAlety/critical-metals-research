# -*- coding: utf-8 -*-
"""对 DOI 反查结果加一道「主题合理性」终检，把明显跑题的降级。

CALIBER_CARD（zip 7 字段）
1. 量: 被降级的条数（整数）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅按关键词白名单过滤；**白名单在见到结果前定义**（稀土/锕系/萃取/分离/络合）。
5. 来源: outputs/c219/D16_REFERENCES_WITH_DOI.csv（同目录内原地更新）。
6. 独立 n: 独立单位 = 文献条目。
7. 阈值: 降级条件 = VERIFIED 且 标题**不含任何**化学主题关键词。

可复现: python scripts/c219_doi_theme_check.py
"""
import csv
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "outputs", "c219", "D16_REFERENCES_WITH_DOI.csv")

# 预定义白名单（在看到本轮结果之前就写好）
TOPIC = ["lanthan", "rare earth", "americ", "actin", "extract", "separat",
         "complex", "selectiv", "solvent", "nitrate", "f-element", "coordination",
         "trivalent", "europium", "neodymium", "ligand", "chelat"]


def main():
    rows = list(csv.DictReader(io.open(P, encoding="utf-8-sig")))
    cols = list(rows[0].keys())
    n = 0
    for r in rows:
        if r["status"] != "VERIFIED":
            continue
        t = (r.get("doi_title") or "").lower()
        if not any(k in t for k in TOPIC):
            old = r["doi"]
            r["status"] = "UNVERIFIED:TITLE_OFF_TOPIC"
            r["match_fields"] = "year+vol+page+journal OK but title off-topic (was %s)" % old
            r["doi"] = ""
            n += 1
            print(f"  降级 ref={r['ref']}: {old} | {t[:56]}")
    with io.open(P, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    ok = sum(1 for r in rows if r["status"] == "VERIFIED")
    print(f"\n降级 {n} 条；最终 VERIFIED {ok}/{len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
