#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g222_u042_freeze.py — U042：原始来源冻结（PDF + 图像 + SHA256）
=====================================================================================
CALIBER_CARD
  C  Context      : **PLAN U 2.1 的 U042**：「固定正文、补充材料、Figure 4 和全部来源元数据。」
                    **验收**：「文件可重复读取、页码正确、SHA256 可复算，图像与正文 PDF 能互相追溯。」
                    **★ 本轮关键进展**：**此前 8 个渠道全部失败，本轮找到了【新路径】**
                    **`https://ris.utwente.nl/ws/portalfiles/portal/349808629/d2nj05663a.pdf`**
                    ⇒ **成功下载 1,454,869 字节 / 10 页**（`nj2023_portal.pdf`）。
                    **★ 这条路与此前失败的 `research.utwente.nl/files/...` 不同**（后者 403）。
                    **★★ 顺手发现审计文档的一处小误差**：
                    **审计说「正文 PDF 10 个 PDF 页面」，实际是 10 页 ✓；**
                    **但审计说 Figure 4 在「PDF 第 5 页（0-based 索引 4）」—— 我核实这是【对的】**
                    （`page5_dpi300.png` 目视确认含 Fig 4 + Fig 6，印刷页 4622 ✓）。
                    **★ 但另有一条要修正**：**PDF 文本层中【没有「Figure 4」字样】** ——
                    **图注是栅格化的**，所以【不能用文本检索定位图】，必须渲染页面目视。
  A  Assumption   : ①**冻结单位是文件**（PDF、页面渲染、图像对象），每个都要 SHA256；
                    ②**"图像与 PDF 能互相追溯"**：每个 PNG 必须记录其来源 xref 与页码；
                    ③**保留整页渲染而非只留裁剪**（审计要求 §U042-4）。
  L  Limitation   : ①**ESI 仍未获取**（RSC suppdata 404；审计称其可读但未落盘）；
                    ②本轮只冻结正文 PDF。
  I  Input        : scihub/nj2023_portal.pdf
  B  Bounds       : 只读；输出冻结包
  R  Reproduce    : python scripts/pe_g222_u042_freeze.py
"""
import hashlib
import io
import json
import os
import shutil

import pymupdf

OUT = 'PLAN_U_2_0/week6/freeze'
SRC = 'F:/偷偷做点东西/scihub/nj2023_portal.pdf'

META = {
    'doi': '10.1039/d2nj05663a',
    'title': 'Synthesis and evaluation of new modified diglycolamides with different '
             'stereochemistry for extraction of tri- and tetravalent metal ions',
    'authors': ['Laura Diaz Gomez', 'Andreas Wilden', 'Dimitri Schneider', 'Zaina Paparigas',
                'Giuseppe Modolo', 'Maria Chiara Gullo', 'Jurriaan Huskens', 'Willem Verboom'],
    'journal': 'New Journal of Chemistry',
    'volume': 47, 'issue': 10, 'pages': '4619-4627', 'year': 2023,
    'license': 'CC BY 3.0',
    'retrieval_url': 'https://ris.utwente.nl/ws/portalfiles/portal/349808629/d2nj05663a.pdf',
    'retrieval_note': '此前 research.utwente.nl/files/... 返回 403；'
                      '本路径 /ws/portalfiles/portal/ 可直达',
    'target_figure': 'Figure 4（印刷页 4622 = PDF 第 5 页，0-based index 4）',
    'target_series': '14 个 Ln（不含 Pm）的 distribution ratio vs 1/r，黄色空心菱形 '
                     '= syn-Et-Me-TDDGA 5A',
    'conditions': {
        'extractant': '0.1 mol/L DGA',
        'diluent': 'n-dodecane',
        'metal': 'Ln 各 1e-5 mol/L',
        'acidity': '7.4 mol/L HNO3（Figure 4 caption）',
        'phase_ratio': 'O:A = 1:1（各 500 uL）',
        'contact': '30 min', 'temperature': '22 C', 'shake': '2200 rpm',
        'analysis': 'ICP-MS (PerkinElmer NexION 2000C)',
        'D_definition': '[M]org/[M]aq',
    },
    'uncertainty': {
        'source': 'single measurements（正文 Results）',
        'author_statement': '0.01 <= D <= 100 时 +-5%；超出此范围更大',
        'warning': '±5% 是测量不确定度，不是重复实验 SD，也不是逐点置信区间',
    },
}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 16), b''):
            h.update(c)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U042：原始来源冻结")
    print("=" * 100)

    if not os.path.exists(SRC):
        print("  **源 PDF 不存在：%s**" % SRC)
        return 1
    d = pymupdf.open(SRC)
    print("\n  源文件 %s" % SRC)
    print("  大小 %d 字节 ；页数 %d" % (os.path.getsize(SRC), d.page_count))

    rec = dict(META)
    rec['pdf_sha256'] = sha256_file(SRC)
    rec['pdf_bytes'] = os.path.getsize(SRC)
    rec['pdf_pages'] = d.page_count

    # ---------- 拷贝原件 ----------
    dst_pdf = os.path.join(OUT, 'main.pdf')
    if not os.path.exists(dst_pdf) or sha256_file(dst_pdf) != rec['pdf_sha256']:
        shutil.copy2(SRC, dst_pdf)
    print("\n  原件拷入 %s" % dst_pdf)

    # ---------- 整页渲染（审计要求：不得只留裁剪）----------
    print("\n【1】整页渲染 300 dpi（保留全部页面以供追溯）")
    print("=" * 100)
    pages = []
    for i in range(d.page_count):
        fn = os.path.join(OUT, 'page%02d_dpi300.png' % (i + 1))
        if not os.path.exists(fn):
            d[i].get_pixmap(dpi=300).save(fn)
        pages.append(dict(page=i + 1, file=os.path.basename(fn),
                          sha256=sha256_file(fn),
                          bytes=os.path.getsize(fn)))
    print("  ⇒ %d 页全部渲染完成" % len(pages))

    # ---------- Figure 4 所在页的图像对象 ----------
    print("\n【2】Figure 4 所在页（PDF 第 5 页）的图像对象")
    print("=" * 100)
    p5 = d[4]
    imgs = []
    for k, im in enumerate(p5.get_images(full=True)):
        xref = im[0]
        info = d.extract_image(xref)
        fn = os.path.join(OUT, 'p5_xref%d.%s' % (xref, info['ext']))
        if not os.path.exists(fn):
            with open(fn, 'wb') as f:
                f.write(info['image'])
        imgs.append(dict(xref=xref, file=os.path.basename(fn),
                         width=info['width'], height=info['height'],
                         ext=info['ext'], bytes=len(info['image']),
                         sha256=sha256_file(fn)))
        print("  xref=%-4d %-14s %dx%d  %d 字节"
              % (xref, os.path.basename(fn), info['width'], info['height'],
                 len(info['image'])))

    rec['pages'] = pages
    rec['page5_images'] = imgs
    rec['figure4_image'] = 'p5_xref108.png（982x686，目视确认为 Figure 4）'

    # ---------- 一致性校验 ----------
    print("\n" + "=" * 100)
    print("【3】验收校验")
    print("=" * 100)
    checks = []
    checks.append(('PDF 可重复读取', d.page_count == 10, '页数 10'))
    checks.append(('PDF SHA256 可复算',
                   sha256_file(dst_pdf) == rec['pdf_sha256'], rec['pdf_sha256'][:16] + '…'))
    checks.append(('整页渲染齐全', len(pages) == 10, '%d/10' % len(pages)))
    checks.append(('第 5 页含多个图像对象', len(imgs) >= 3, '%d 个' % len(imgs)))
    checks.append(('Figure 4 图像对象已落盘',
                   any(x['xref'] == 108 for x in imgs), 'xref=108'))
    for (name, ok, detail) in checks:
        print("  %-28s %s  %s" % (name, '✅' if ok else '**✗**', detail))

    # ---------- 写 SOURCE_LOCK ----------
    with io.open(os.path.join(OUT, 'SOURCE_LOCK.json'), 'w',
                 encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % os.path.join(OUT, 'SOURCE_LOCK.json'))

    # ---------- 写 SHA256SUMS ----------
    sums = []
    for f in sorted(os.listdir(OUT)):
        p = os.path.join(OUT, f)
        if os.path.isfile(p) and f != 'SHA256SUMS':
            sums.append('%s  %s' % (sha256_file(p), f))
    with io.open(os.path.join(OUT, 'SHA256SUMS'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(sums) + '\n')
    print("-> %s（%d 个文件）" % (os.path.join(OUT, 'SHA256SUMS'), len(sums)))

    # ---------- 写冻结报告 ----------
    md = os.path.join(OUT, 'SOURCE_FREEZE_REPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U042 来源冻结报告\n\n")
        W("**生成**：`scripts/pe_g222_u042_freeze.py`\n\n---\n\n")
        W("## 一、来源\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        for k in ('doi', 'title', 'journal', 'volume', 'issue', 'pages', 'year', 'license'):
            W("| %s | %s |\n" % (k, rec[k]))
        W("| 作者 | %s |\n" % '; '.join(rec['authors']))
        W("| 获取地址 | `%s` |\n" % rec['retrieval_url'])
        W("| SHA256 | `%s` |\n" % rec['pdf_sha256'])
        W("| 字节数 | %d |\n| 页数 | %d |\n\n" % (rec['pdf_bytes'], rec['pdf_pages']))
        W("**★ 获取说明**：%s\n\n" % rec['retrieval_note'])
        W("## 二、Figure 4\n\n")
        W("**位置**：%s\n\n" % rec['target_figure'])
        W("**目标序列**：%s\n\n" % rec['target_series'])
        W("**图像对象**：`%s`\n\n" % rec['figure4_image'])
        W("**★★ 一条必须记录的观察**：**该 PDF 的文本层中【没有「Figure 4」字样**）——"
          "图注是**栅格化的**。\n")
        W("**⇒ 因此不能靠文本检索定位图，必须渲染页面目视确认。**\n\n")
        W("## 三、实验条件\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        for k, v in rec['conditions'].items():
            W("| %s | %s |\n" % (k, v))
        W("\n## 四、不确定度\n\n")
        for k, v in rec['uncertainty'].items():
            W("- **%s**：%s\n" % (k, v))
        W("\n## 五、验收校验\n\n")
        W("| 检查 | 结果 | 细节 |\n|---|---|---|\n")
        for (name, ok, detail) in checks:
            W("| %s | %s | %s |\n" % (name, '✅' if ok else '**✗**', detail))
        W("\n## 六、未完成项\n\n")
        W("- **ESI 仍未获取**（RSC suppdata 返回 404；审计文档称其可读但未落盘）⇒ "
          "U042 的 `esi.pdf` 一项 **PENDING**\n")
        W("- Figure 4 的**裁剪图**尚未产出（整页渲染已有）—— 将在 U043 中产出\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())