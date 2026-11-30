# -*- coding: utf-8 -*-
"""按 zip 的 7 字段标准检查各脚本的 CALIBER_CARD 符合性。

CALIBER_CARD
1. 量: 本脚本统计「字段命中数」（0–7 的整数），无单位。
2. 比较方向: 不适用（这是元审计，不比较 A/B）。
3. 符号约定: log 底数不适用；「命中」定义为该字段的同义词出现在脚本 docstring 中。
4. 统计: 只做描述性计数，不做检验；**不对「符合率」做推断**。
5. 来源: zip `05_TEMPLATES/CALIBER_CARD_TEMPLATE.md` 的 7 项定义；输入为本仓库 `scripts/*.py`。
6. 独立 n: 独立单位 = **脚本**（不是行数）。
7. 阈值: 预定义「missing = 0」为合格线；本脚本只报告，不判 PASS/FAIL。

输出: outputs/CALIBER_CARD_CONFORMANCE.csv + 控制台报告
可复现: python scripts/check_caliber_card_conformance.py
"""
import csv
import glob
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TRIPLE_D = '"' * 3
TRIPLE_S = "'" * 3

# zip 的 7 个必填字段及其同义词
FIELDS = {
    "量": ["量:", "测量量", "1. 量", "量：", "quantity"],
    "比较方向": ["比较方向", "A/B", "方向:", "正负号", "方向："],
    "符号约定": ["符号约定", "log 底", "log10", "alpha", "α", "删失"],
    "统计": ["统计", "检验", "CI", "置信区间", "重采样", "bootstrap", "power", "多重检验"],
    "来源": ["来源", "DOI", "hash", "SHA", "表/图", "SI"],
    "独立n": ["独立 n", "独立n", "独立单位", "independent", "独立样本", "独立单元"],
    "阈值": ["阈值", "threshold", "α=0.05", "判定", "cutoff", "敏感"],
}


def get_docstring(text):
    """取文件开头的 docstring（不用正则，避免回溯爆炸）。"""
    lines = text.split("\n")
    i = 0
    while i < len(lines) and (lines[i].startswith("#") or not lines[i].strip()):
        i += 1
    if i >= len(lines):
        return ""
    head = lines[i].strip()
    for q in (TRIPLE_D, TRIPLE_S):
        if head.startswith(q):
            rest = "\n".join(lines[i:])
            end = rest.find(q, len(q))
            return rest[len(q):end] if end > 0 else rest[:4000]
    return ""


def main():
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, "scripts", "*.py"))):
        name = os.path.basename(f)
        txt = io.open(f, encoding="utf-8", errors="ignore").read()
        doc = get_docstring(txt)
        has_cc = "CALIBER_CARD" in doc or "CALIBER_CARD" in txt
        hit = {k: any(w in doc for w in ws) for k, ws in FIELDS.items()}
        n_hit = sum(hit.values())
        rows.append({
            "script": name,
            "has_caliber_card": "Y" if has_cc else "N",
            "fields_hit": n_hit,
            "missing_fields": ";".join(k for k, v in hit.items() if not v) or "",
            **{f"has_{k}": "Y" if v else "N" for k, v in hit.items()},
        })

    out = os.path.join(ROOT, "outputs", "CALIBER_CARD_CONFORMANCE.csv")
    cols = ["script", "has_caliber_card", "fields_hit", "missing_fields"] + \
           [f"has_{k}" for k in FIELDS]
    with io.open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    print(f"扫描 {len(rows)} 个脚本")
    n_has = sum(1 for r in rows if r["has_caliber_card"] == "Y")
    print(f"  有 CALIBER_CARD: {n_has}")
    print()
    print(f"{'脚本':44s} {'有CC':>4s} {'命中/7':>6s}  缺")
    print("-" * 92)
    for r in sorted(rows, key=lambda x: (-int(x["fields_hit"]), x["script"])):
        print(f"{r['script']:44s} {r['has_caliber_card']:>4s} "
              f"{int(r['fields_hit']):>4d}/7  {r['missing_fields'][:42]}")
    print()
    # 必须区分「有 CALIBER_CARD 的脚本」与「全部脚本」
    with_cc = [r for r in rows if r["has_caliber_card"] == "Y"]
    full_all = [r for r in rows if r["fields_hit"] == 7]
    full_cc = [r for r in with_cc if r["fields_hit"] == 7]
    print(f"全部脚本:        {len(rows)}")
    print(f"有 CALIBER_CARD: {len(with_cc)}")
    print(f"  **其中 7/7**:  {len(full_cc)}/{len(with_cc)}"
          f"   ({100*len(full_cc)/max(len(with_cc),1):.0f}%)")
    print(f"无 CALIBER_CARD: {len(rows)-len(with_cc)}"
          f"   （其中 {len(full_all)-len(full_cc)} 个仅因同义词巧合命中 7/7，不代表合规）")
    print(f"已写 {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
