# -*- coding: utf-8 -*-
"""
u060_lead_parse_table8.py — 解析 1970 Table 8（修正版：按正确列边界）
=====================================================================================
CALIBER_CARD
  C  Context      : 溯源审计确认 PDF 真实。扫描定位 Table 8 在第 82 页。
                    **第一版解析失败**：把表头参数（XT~0.64, xSm/(xSm+xNd)~0.9）
                    当成数据，且把「Separation factors」段（行 100+）的数值
                    混入浓度列 ⇒ 算出 β=50953 这类荒谬值。
                    ★ **本版按原始文本的行号边界精确切分**：
                      行 6–23  = No. + HCl（9 行成对）
                      行 36–99 = 浓度（72 个数 = 9 行 × 8 列）
                      行 100+  = Separation factors（独立段，单独解析）
                    **教训：OCR 表格必须先定边界再取数，不能全文抓浮点。**
  A  Assumption   : ①行边界稳定（已人工核对 143 行）；②浓度单位 moles/L。
  L. Limitation   : ①仍为 OCR，个别数字有噪声（如 `0. 5.614`、`0.65.34`），
                    这些必须标出而非猜测；②只做 Table 8。
  I  Input        : ../scihub/osti_4102449_1970_ternary.pdf
  B  Bounds       : 只写 outputs/u060/
  E  Expectation  : 9 行 × (No, HCl, 水相4, 有机相4) + 分离因子段。
  R  Reproduce    : python scripts/u060/u060_lead_parse_table8.py
"""
import csv
import io
import os
import re

import pymupdf

OUT = os.path.join('outputs', 'u060')
PDF = os.path.join('..', 'scihub', 'osti_4102449_1970_ternary.pdf')
PAGE_T8 = 82

METALS = ['Sm', 'Nd', 'Ce']


def parse_float_token(tok):
    """解析单个 token 为浮点；含噪声的返回 (None, reason)"""
    t = tok.strip()
    # 纯浮点
    if re.fullmatch(r'\d+\.\d+', t):
        return float(t), None
    # 形如 `0. 5.614`（两个数粘在一起）——无法判断归属
    if re.fullmatch(r'\d+\.\s+\d+\.\d+', t):
        return None, 'GLUED_TWO_NUMBERS'
    # 形如 `0.65.34`（小数点重复）
    if re.fullmatch(r'\d+\.\d+\.\d+', t):
        return None, 'DOUBLE_DECIMAL'
    # 形如 `.o. 0717 4`
    if not re.fullmatch(r'[\d.\s]+', t):
        return None, 'OCR_GARBAGE'
    return None, 'UNPARSED'


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U060 Lead：解析 1970 Table 8（按行边界精确切分）")
    print("=" * 100)

    doc = pymupdf.open(PDF)
    raw = doc[PAGE_T8 - 1].get_text()
    doc.close()
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    print("  总非空行: %d" % len(lines))

    # ---------- 一、定位段边界 ----------
    def find_line(pred, start=0):
        for k in range(start, len(lines)):
            if pred(lines[k]):
                return k
        return -1

    i_no_hcl = find_line(lambda s: s.startswith('No.') and 'HCl' in s)
    i_aq_hdr = find_line(lambda s: 'Aqueous phase concentrations' in s)
    # ★ 必须从表头之后搜索，否则会命中标题里的 "separation factors"
    i_sep = find_line(
        lambda s: ('eparation factors' in s or 'SeEaration' in s
                   or 'Separation factors' in s)
        and 'Equilibrium data' not in s,
        start=i_aq_hdr + 1)
    print("  段边界: 'No. HCl' 行=%d ; 'Aqueous...' 行=%d ; 'Separation' 行=%d"
          % (i_no_hcl, i_aq_hdr, i_sep))
    assert i_no_hcl >= 0 and i_aq_hdr >= 0 and i_sep > i_aq_hdr, \
        '段边界识别失败'

    # ---------- 二、No. 与 HCl（成对）----------
    pair_lines = lines[i_no_hcl + 1:i_aq_hdr]
    nos, hcls, hcl_noise = [], [], []
    k = 0
    while k < len(pair_lines):
        s = pair_lines[k]
        if re.fullmatch(r'\d+', s):
            no = int(s)
            nxt = pair_lines[k + 1] if k + 1 < len(pair_lines) else ''
            val, why = parse_float_token(nxt)
            nos.append(no)
            if val is not None:
                hcls.append(val)
            else:
                hcls.append(None)
                hcl_noise.append((no, nxt, why))
            k += 2
        else:
            k += 1
    print("\n  No.: %s" % nos)
    print("  HCl: %s" % hcls)
    if hcl_noise:
        print("  ★ HCl 噪声: %s" % hcl_noise)

    # ---------- 三、浓度（72 个数）----------
    conc_lines = lines[i_aq_hdr + 1:i_sep]
    # 去掉列标题行
    header_words = {'Total RE', 'Srn', 'Nd', 'Ce', '(moles/1.)',
                    '(rnoles/1. )', 'Organic phase concentrations'}
    tokens = []
    for s in conc_lines:
        if s in header_words:
            continue
        tokens.append(s)

    print("\n  浓度段行数（去标题后）: %d" % len(tokens))
    print("  期望 72 个数（9 行 × 8 列）")

    # 展平为浮点列表，同时记录噪声位置
    vals, noise = [], []
    for idx, t in enumerate(tokens):
        # 一行可能含多个数（如 `0.0001377 0.00593`）
        parts = t.split()
        for pt in parts:
            v, why = parse_float_token(pt)
            vals.append(v)
            if v is None:
                noise.append((len(vals) - 1, pt, why))

    print("  解析出数值个数: %d（其中噪声 %d）" % (len(vals), len(noise)))
    if noise:
        print("  ★ 噪声位置: %s" % noise[:10])

    # ---------- 四、按 8 列 × 9 行重组 ----------
    print("\n" + "=" * 100)
    print("【四、按 8 列 × 9 行重组】")
    print("=" * 100)
    print("""
  ★ 列顺序（据原文表头）：水相 [Total RE, Sm, Nd, Ce]，
    有机相 [Total RE, Sm, Nd, Ce]。
  ★ OCR 是逐列堆叠，故前 9 个 = 水相 Total RE，接下来 9 个 = 水相 Sm，依此类推。
""")
    n_rows = 9
    col_names = ['aq_total', 'aq_Sm', 'aq_Nd', 'aq_Ce',
                 'org_total', 'org_Sm', 'org_Nd', 'org_Ce']
    if len(vals) < 8 * n_rows:
        print("  ★ 数值不足 %d 个（实得 %d），无法完整重组" % (8 * n_rows, len(vals)))
        print("  ⇒ 标记为 BLOCKED_BY_OCR，不做猜测")
        status = 'BLOCKED_BY_OCR'
        rows_out = []
    else:
        cols = {}
        for ci, cn in enumerate(col_names):
            cols[cn] = vals[ci * n_rows:(ci + 1) * n_rows]
        print("  %-10s %s" % ("列", "值"))
        for cn in col_names:
            print("    %-10s %s" % (cn, ['%.6g' % v if v is not None else 'N/A'
                                         for v in cols[cn]]))

        # 计算 D
        rows_out = []
        for r in range(n_rows):
            no = nos[r] if r < len(nos) else r + 1
            hcl = hcls[r] if r < len(hcls) else None
            d = {}
            ok = True
            for met in METALS:
                aq = cols['aq_' + met][r]
                org = cols['org_' + met][r]
                if aq is None or org is None or aq <= 0:
                    d[met] = None
                    ok = False
                else:
                    d[met] = org / aq
            rows_out.append(dict(no=no, hcl=hcl, D=d, ok=ok,
                                 aq_total=cols['aq_total'][r],
                                 org_total=cols['org_total'][r]))
        status = 'PARSED_WITH_NOISE' if noise else 'PARSED'

        print("\n  %-5s %-9s %-13s %-13s %-13s %-13s %s"
              % ("No", "HCl", "D_Sm", "D_Nd", "D_Ce", "beta(Sm/Nd)", "状态"))
        for row in rows_out:
            d = row['D']
            beta = (d['Sm'] / d['Nd']
                    if d['Sm'] is not None and d['Nd'] not in (None, 0)
                    else None)
            fmt = lambda x: '%.5f' % x if x is not None else 'N/A'
            print("  %-5d %-9s %-13s %-13s %-13s %-13s %s"
                  % (row['no'],
                     '%.4f' % row['hcl'] if row['hcl'] is not None else 'N/A',
                     fmt(d['Sm']), fmt(d['Nd']), fmt(d['Ce']), fmt(beta),
                     'OK' if row['ok'] else '含缺失'))

    # ---------- 五、分离因子段 ----------
    print("\n" + "=" * 100)
    print("【五、Separation factors 段（原文独立给出，用于交叉验证 D 之比）】")
    print("=" * 100)
    sep_tokens = []
    for s in lines[i_sep + 1:]:
        sep_tokens.extend(s.split())
    sep_vals = [v for v in (parse_float_token(t)[0] for t in sep_tokens)
                if v is not None]
    print("  解析出 %d 个数" % len(sep_vals))
    if len(sep_vals) >= 27:
        print("  按 9 行 × 3 列（β_Sm,Ce / β_Sm,Nd / β_Nd,Ce）重组：")
        for r in range(9):
            trio = sep_vals[r * 3:r * 3 + 3]
            print("    No.%d : β_Sm,Ce=%.4f  β_Sm,Nd=%.4f  β_Nd,Ce=%.4f"
                  % (r + 1, trio[0], trio[1], trio[2]))
        print("""
  **★★ 这是【交叉验证的金标准】：**
  **若我从浓度算出的 D_Sm/D_Nd 与原文的 β_Sm,Nd 一致 ⇒ 解析正确。**
""")
    else:
        print("  数不足 27，跳过重组")

    # ---------- 六、写 CSV ----------
    p = os.path.join(OUT, 'TABLE8_EXTRACTED.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['no', 'HCl_M', 'aq_total_M', 'org_total_M',
                    'D_Sm', 'D_Nd', 'D_Ce', 'beta_Sm_Nd',
                    'status', 'note'])
        for row in rows_out:
            d = row['D']
            beta = (d['Sm'] / d['Nd']
                    if d['Sm'] is not None and d['Nd'] not in (None, 0)
                    else None)
            w.writerow([row['no'],
                        '%.4f' % row['hcl'] if row['hcl'] is not None else '',
                        '%.6g' % row['aq_total'] if row['aq_total'] else '',
                        '%.6g' % row['org_total'] if row['org_total'] else '',
                        '%.5f' % d['Sm'] if d['Sm'] is not None else '',
                        '%.5f' % d['Nd'] if d['Nd'] is not None else '',
                        '%.5f' % d['Ce'] if d['Ce'] is not None else '',
                        '%.5f' % beta if beta is not None else '',
                        status, 'OCR；需与原文 β 交叉验证'])
    print("\n-> %s (%d 行)  状态=%s" % (p, len(rows_out), status))

    # 写噪声报告
    p2 = os.path.join(OUT, 'TABLE8_OCR_NOISE.csv')
    with io.open(p2, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['token_index', 'raw_token', 'reason'])
        for idx, tok, why in noise:
            w.writerow([idx, tok, why])
    print("-> %s (%d 处噪声)" % (p2, len(noise)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
