# -*- coding: utf-8 -*-
"""
u37_inventory.py — U3.7 第一阶段：本地文献清点与 SHA256 登记
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U3.7 要求「先检查仓库当前 main 和研究分支，读取现有数据登记与哈希，
                    避免重复劳动」，并要求「所有输入必须有 SHA256」。
                    ★ 本脚本清点 `../scihub/` 与 `scihub/` 下全部 PDF，
                    记录 SHA256、页数、是否可提取文本层，并标注可能满足 P0 的候选。
  A  Assumption   : 本地 PDF 为用户有权访问的资料；不上传至公开仓库（只登记哈希与元数据）。
  L. Limitation   : ①只清点本地已有文件，不联网检索；②页数/文本层需 pymupdf 解析。
  I  Input        : ../scihub/*.pdf, scihub/*.pdf
  B  Bounds       : 只写 research/raw_literature/u37/ 与 outputs/u37/
  E  Expectation  : U37_LOCAL_PDF_INVENTORY.csv，含 sha256/页数/文本层/推测主题。
  R  Reproduce    : python scripts/u37/u37_inventory.py
"""
import csv
import hashlib
import io
import os

OUT = os.path.join('research', 'raw_literature', 'u37')
OUT2 = os.path.join('outputs', 'u37')

# 已知/可推测的 DOI 或主题映射（依据文件名；仅供索引，不作为结构证据）
HINTS = {
    'zhao2026_net_dmdodga.pdf': ('10.1016/j.net.2024.103379(?)', 'DMDODGA 硝酸体系'),
    '10_1016_j_net_2024_103379.pdf': ('10.1016/j.net.2024.103379', '候选1：支链DGA'),
    '10_1016_j_net_2025_103927.pdf': ('10.1016/j.net.2025.103927', '同刊另一篇'),
    'd5ra00815h_2025.pdf': ('10.1039/D5RA00815H', '候选2：不对称DGA'),
    'zhao2025_net_branched.pdf': ('(net 2025 branched)', '支链DGA'),
    'stamberga2020_sar.pdf': ('(SAR)', '结构-活性关系，多配体'),
    'Structure Activity Relationship Approach toward the Improved Separation of Rare-Earth Elements Using Diglycolamides.pdf':
        ('(SAR)', '结构-活性关系，多配体'),
    'ravi2015_CO_ratio.pdf': ('(C:O ratio)', '同C:O比多配体'),
    'Solvent extraction behavior of trivalent metal ions in diglycolamides having same carbon to oxygen ratio.pdf':
        ('(C:O ratio)', '同C:O比多配体'),
    'ravi2012_tuning.pdf': ('(tuning)', '配体调谐'),
    'ravi2013_unsym.pdf': ('(unsym)', '不对称DGA'),
    'sasaki2015_alkyl.pdf': ('(alkyl)', '烷基取代效应'),
    'The Effect of Alkyl Substituents on Actinide and Lanthanide Extraction by Diglycolamide Compounds.pdf':
        ('(alkyl)', '烷基取代效应'),
    'swami2018_nd.pdf': ('(Nd)', 'Nd 配位'),
    'strain2020_lanthanide_contraction.pdf': ('(contraction)', '镧系收缩'),
    'jstage_serdj_2013_MODGA_HNO3_HCl_H2SO4.pdf': ('(MODGA)', 'MODGA 多酸'),
    'chalmers520335_TODGA_SF.pdf': ('(TODGA SF)', 'TODGA 分离因子'),
    'Extraction behavior of trivalent lanthanides from nitric acid medium by selected structurally related diglycolamides as novel extractants.pdf':
        ('(structurally related)', '多结构相关DGA'),
    '(2020) Extraction and stripping behaviors of 14 lanthanides from nitric acid medium by N,Nâ-dimethyl-N,Nâ-dioctyl diglycolamide.pdf':
        ('(14 Ln, DMDODGA)', '14镧系单配体'),
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(OUT2, exist_ok=True)
    rows = []
    for d in ('../scihub', 'scihub'):
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.lower().endswith('.pdf'):
                continue
            p = os.path.join(d, fn)
            sz = os.path.getsize(p)
            h = sha256(p)
            n_pages = None
            has_text = None
            try:
                import pymupdf
                doc = pymupdf.open(p)
                n_pages = doc.page_count
                # 抽查前 5 页字符数
                chars = 0
                for i in range(min(5, n_pages)):
                    chars += len(doc[i].get_text())
                has_text = chars > 300
                doc.close()
            except Exception as e:
                has_text = 'ERR:%s' % str(e)[:40]
            hint = HINTS.get(fn, ('', ''))
            rows.append(dict(
                dir=d.replace('../', 'UP_'), filename=fn, bytes=sz,
                sha256=h, pages=n_pages, text_layer=has_text,
                guessed_doi=hint[0], topic=hint[1]))

    p = os.path.join(OUT, 'U37_LOCAL_PDF_INVENTORY.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['dir', 'filename', 'bytes', 'sha256',
                                          'pages', 'text_layer', 'guessed_doi',
                                          'topic'])
        w.writeheader()
        w.writerows(rows)

    print("=" * 100)
    print("★ U3.7 本地 PDF 清点")
    print("=" * 100)
    print("  文件数: %d" % len(rows))
    print()
    print("  %-58s %-9s %-6s %-8s %s"
          % ("文件", "字节", "页", "文本层", "推测主题"))
    for r in rows:
        print("  %-58s %-9d %-6s %-8s %s"
              % (r['filename'][:56], r['bytes'],
                 r['pages'] if r['pages'] else '-',
                 ('Y' if r['text_layer'] is True else
                  ('N' if r['text_layer'] is False else 'ERR')),
                 r['topic'][:24]))
    print()
    print("-> %s" % p)

    # 生成 SHA256SUMS
    p2 = os.path.join(OUT, 'U37_INPUT_SHA256SUMS')
    with io.open(p2, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# U3.7 输入文献 SHA256（本地 PDF，不上传公开仓库）\n")
        f.write("# 生成: 2026-12-09\n\n")
        for r in rows:
            f.write("%s  %s/%s\n" % (r['sha256'], r['dir'], r['filename']))
    print("-> %s" % p2)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())