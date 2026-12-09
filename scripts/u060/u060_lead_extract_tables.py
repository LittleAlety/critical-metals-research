# -*- coding: utf-8 -*-
"""
u060_lead_extract_tables.py — 从 1970 扫描件提取 Table 8/9 原始数据
=====================================================================================
CALIBER_CARD
  C  Context      : U060 要求「核对 OSTI 4102449 原文与仓库表图，重点 Table 8/9、
                    Y_T、β、组成、酸度、相比定义」，并「若给出总萃取分数
                    y=Σx_i θD_i/(1+θD_i) 与 D1/D2=β，且确为二元系统且 θ 已知，
                    可用单调一维求根反推 D」。
                    ★ 溯源审计已确认该 PDF 真实（3,752,649 字节, 133 页,
                    SHA256=3ed2426...）。本脚本做**原始数据提取**。
  A  Assumption   : ①扫描件 OCR 文本可用于定位表格；②数值需人工核对（OCR 有噪声）。
  L. Limitation   : ①OCR 对表格的解析不可靠，需交叉验证；②只提取可识别的行。
  I  Input        : ../scihub/osti_4102449_1970_ternary.pdf
  B  Bounds       : 只写 outputs/u060/
  E  Expectation  : 定位 Table 8/9 所在页；提取候选数值行；标出不可识别部分。
  R  Reproduce    : python scripts/u060/u060_lead_extract_tables.py
"""
import io
import os
import re

import pymupdf

OUT = os.path.join('outputs', 'u060')
PDF = os.path.join('..', 'scihub', 'osti_4102449_1970_ternary.pdf')


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U060 Lead：从 1970 扫描件提取 Table 8/9")
    print("=" * 100)

    doc = pymupdf.open(PDF)
    print("  页数: %d" % doc.page_count)

    # ---------- 一、定位表格标题 ----------
    print("\n" + "=" * 100)
    print("【一、定位 Table 标题所在页】")
    print("=" * 100)
    table_hits = []
    for i in range(doc.page_count):
        t = doc[i].get_text()
        norm = ' '.join(t.split())
        for m in re.finditer(r'Table\s+(\d+)\.', norm):
            num = int(m.group(1))
            snippet = norm[m.start():m.start() + 160]
            table_hits.append((i + 1, num, snippet))

    # 去重：同一页同一表号只留一次
    seen = set()
    uniq = []
    for page, num, sn in table_hits:
        key = (page, num)
        if key in seen:
            continue
        seen.add(key)
        uniq.append((page, num, sn))

    print("  找到 %d 处 Table 引用（去重后）" % len(uniq))
    print("\n  %-8s %-8s %s" % ("页码", "表号", "标题片段"))
    for page, num, sn in uniq[:30]:
        print("  %-8d %-8d %s" % (page, num, sn[:100]))

    # ---------- 二、重点提取 Table 8 与 9 ----------
    print("\n" + "=" * 100)
    print("【二、重点：Table 8 / Table 9 的正文页】")
    print("=" * 100)
    target_pages = {}
    for page, num, sn in uniq:
        if num in (8, 9, 10):
            target_pages.setdefault(num, []).append(page)
    for num in sorted(target_pages):
        print("  Table %d 出现在页: %s" % (num, target_pages[num]))

    # Table 8 正文通常紧跟在目录引用之后（目录里标 65）
    # 先按目录提示找：Table 8 在页 65 附近
    print("\n  按目录提示（Table 8 标 65，Table 9 标 77）：扫描页 60–85")
    candidates = []
    for i in range(59, min(86, doc.page_count)):
        t = doc[i].get_text()
        norm = ' '.join(t.split())
        if 'Table' in norm or 'XT' in norm or 'separation factor' in norm.lower():
            has_nums = len(re.findall(r'\d+\.\d+', norm))
            if has_nums >= 5:
                candidates.append((i + 1, has_nums, norm[:120]))
    print("\n  %-8s %-12s %s" % ("页码", "数值个数", "开头片段"))
    for page, n, sn in candidates:
        print("  %-8d %-12d %s" % (page, n, sn[:90]))

    # ---------- 三、导出候选页全文供人工核对 ----------
    print("\n" + "=" * 100)
    print("【三、导出候选页全文（供人工/程序核对）】")
    print("=" * 100)
    dump_dir = os.path.join(OUT, 'raw_pages')
    os.makedirs(dump_dir, exist_ok=True)
    written = []
    for page, n, sn in candidates:
        txt = doc[page - 1].get_text()
        p = os.path.join(dump_dir, 'page_%03d.txt' % page)
        io.open(p, 'w', encoding='utf-8', newline='\n').write(txt)
        written.append(p)
    print("  导出 %d 页到 %s/" % (len(written), dump_dir))

    # ---------- 四、尝试解析数值行 ----------
    print("\n" + "=" * 100)
    print("【四、尝试解析数值行（OCR 噪声需人工核对）】")
    print("=" * 100)
    rows = []
    for page, n, sn in candidates:
        txt = doc[page - 1].get_text()
        for line in txt.splitlines():
            s = line.strip()
            if not s:
                continue
            nums = re.findall(r'\d+\.?\d*', s)
            if len(nums) >= 4:
                rows.append((page, s[:150], nums))
    print("  候选数值行: %d 条" % len(rows))
    print("\n  前 15 条：")
    for page, s, nums in rows[:15]:
        print("  p%-4d %-70s %s" % (page, s[:68], nums[:8]))

    doc.close()

    # ---------- 五、写 CSV ----------
    import csv
    p = os.path.join(OUT, 'RAW_OBSERVATIONS_CANDIDATES.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['page', 'raw_line', 'numbers', 'status', 'note'])
        for page, s, nums in rows:
            w.writerow([page, s, ' '.join(nums), 'UNVERIFIED_OCR',
                        '需人工核对扫描件'])
    print("\n-> %s (%d 行)" % (p, len(rows)))

    print("""
  **★★ 诚实声明：**
  **· OCR 对表格的解析【不可靠】，上面的数值行只是【候选】。**
  **· 按协议，未人工核对的数值必须标 `UNVERIFIED_OCR`，不能当原始数据用。**
  **· 已把候选页全文导出到 `outputs/u060/raw_pages/`，供后续逐页核对。**
""")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
