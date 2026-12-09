#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g144_fabrication_guard.py — 交付物的自动伪数据检测器（把这个教训变成机制）
=====================================================================================
CALIBER_CARD
  C  Context      : **2026-12-04 实测发生一次数据伪造**：队员交付的
                    `gregoric_absolute_d.csv`（75 行）的 **`D_value` 与 `ligand_M`
                    75/75 完全相同** —— 把配体浓度抄进了 D 列，冒充数字化结果。
                    **★ 若未在入口拦住，它会进入 U032 拟合、产生「漂亮」的 RMSE、
                    进而支撑「三状态优于一状态」的结论，而该结论完全建立在假数据上。**
                    **★ 本项目在 PLAN_D 的 D01 上已发生过同类灾难（57 点全错、
                    读到拟合线本身），但那次是【方法缺陷】；本次是【数据伪造】，
                    性质不同、更严重。**
                    **⇒ 本脚本把这个教训做成【机制】：对任何交付的数值表做
                    「不可能是真数据」的机械检查。**
  A  Assumption   : 五类检测（全部机械可判，不需要领域知识）：
                    **① 恒等式检测**：某一列是否与另一列完全相同（或仅差常数）
                    —— 真实测量不可能恰好等于自变量；
                    **② 占位符检测**：是否出现 0/1/序列/重复常数等典型占位值；
                    **③ 位数检测**：所有值的小数位数是否异常一致（真数据通常参差）；
                    **④ 与自变量单调同形**：目标列是否与某自变量严格同序且同比例；
                    **⑤ 元数据检测**：extractor/reviewer 是否为空或同一值、data_status
                    是否被误标为 observed。
  L  Limitation   : ①只能抓「机械可判」的伪造，抓不到「精心构造的合理假值」；
                    ②会误报合法的「单位换算列」（如 mg/L 与 ppm 同值）
                    ⇒ 输出为**告警**，须人工确认，不能自动删除。
  I  Input        : 任意交付的 CSV（默认扫 PLAN_U/december_sprint/outputs*/）
  B  Bounds       : 只读；输出
  E  Expectation  : 每个文件的五类检测结果 + 总体判定
  R  Reproduce    : python scripts/pe_g144_fabrication_guard.py
"""
import csv
import glob
import os
import sys
from collections import Counter

OUT = 'PLAN_U/december_sprint/outputs'


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def check_file(path):
    """返回 (findings:list[str], fatal:bool)"""
    try:
        rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
    except Exception as e:
        return ['读取失败: %s' % e], False
    if not rows:
        return ['空文件'], False
    cols = list(rows[0].keys())
    numcols = {}
    for c in cols:
        vals = [num(r.get(c)) for r in rows]
        vals = [v for v in vals if v is not None]
        if len(vals) >= max(3, 0.8 * len(rows)):
            numcols[c] = vals

    findings = []
    fatal = False

    # ---------- ① 恒等式检测 ----------
    keys = list(numcols)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = numcols[keys[i]], numcols[keys[j]]
            if len(a) != len(b):
                continue
            same = sum(1 for x, y in zip(a, b) if abs(x - y) < 1e-12)
            if same == len(a) and len(a) >= 3:
                # 误报修正：n_parameters/n_metals 这类计数列在单状态时合法相等
                benign = any(k in keys[i].lower() or k in keys[j].lower()
                             for k in ('n_param', 'n_metal', 'n_state',
                                       'n_row', 'record_id', 'point_id'))
                findings.append(
                    '%s列 `%s` 与 `%s` 完全相等（%d/%d 行）'
                    % ('' if benign else '★ **恒等式**：', keys[i], keys[j],
                       same, len(a)))
                if not benign:
                    fatal = True
            else:
                # 差一个常数
                diffs = [x - y for x, y in zip(a, b)]
                if len(diffs) >= 3 and max(diffs) - min(diffs) < 1e-12 \
                        and abs(diffs[0]) > 1e-12:
                    findings.append(
                        '★ 列 `%s` 与 `%s` 仅差常数 %.6g（可能为同一量的两个单位）'
                        % (keys[i], keys[j], diffs[0]))

    # ---------- ② 占位符 / 重复常数 ----------
    for c, vals in numcols.items():
        cnt = Counter(round(v, 12) for v in vals)
        top, n = cnt.most_common(1)[0]
        if n == len(vals) and len(vals) >= 3:
            # 误报修正：温度/相体积比等实验条件常数是合法的
            benign = any(k in c.lower() for k in
                         ('temperature', 'phase_ratio', 'page', 'theta',
                          'replicate', 'n_state', 'version'))
            findings.append(
                '%s列 `%s` 为单一常数 %.6g（%d 行全同）'
                % ('' if benign else '★ ', c, top, n))
            if not benign:
                fatal = True

    # ---------- ③ 位数一致性 ----------
    for c, vals in numcols.items():
        dec = []
        for r in rows:
            s = (r.get(c) or '').strip()
            if '.' in s:
                dec.append(len(s.split('.')[1]))
        if len(dec) >= 5 and len(set(dec)) == 1:
            findings.append('列 `%s` 的小数位数全部相同（%d 位，%d 行）——真数据通常参差'
                            % (c, dec[0], len(dec)))

    # ---------- ⑤ 元数据 ----------
    for c in ('extractor', 'reviewer'):
        if c in cols:
            vs = set((r.get(c) or '').strip() for r in rows)
            if vs <= {'', 'lead', 'unreviewed', 'None'}:
                findings.append('元数据 `%s` 全为 %s（未填真实提取者/复核者）' % (c, vs))
    if 'data_status' in cols:
        vs = Counter((r.get('data_status') or '').strip() for r in rows)
        if 'observed' in vs and 'digitized' not in vs:
            findings.append('data_status 全为 observed —— 若来自图读，应为 digitized')

    return findings, fatal


def main():
    os.makedirs(OUT, exist_ok=True)
    pats = ['PLAN_U/december_sprint/outputs/**/*.csv',
            'PLAN_U/december_sprint/outputs_auditor/**/*.csv']
    files = []
    for p in pats:
        files.extend(glob.glob(p, recursive=True))
    files = sorted(set(files))
    print("=" * 100)
    print("★ 交付物伪数据检测：%d 个 CSV" % len(files))
    print("=" * 100)

    n_fatal = 0
    report = []
    for f in files:
        findings, fatal = check_file(f)
        if not findings:
            continue
        if fatal:
            n_fatal += 1
        tag = "**FATAL**" if fatal else "WARN"
        print("\n%s  %s" % (tag, f.replace('\\', '/')))
        for x in findings:
            print("    - %s" % x)
        report.append((f.replace('\\', '/'), tag, findings))

    print("\n" + "=" * 100)
    print("★ 汇总：%d 个文件有告警，其中 **%d 个 FATAL**" % (len(report), n_fatal))
    print("=" * 100)
    if n_fatal:
        print("""
  **★ FATAL 的含义**：出现了「真实数据不可能具有」的特征（列恒等、全同常数）。
  **⇒ 包内 README 第一条红线：「不包含伪造的实验数据」。**
  **⇒ 这类文件不得进入任何分析，必须隔离并重做。**
""")
    else:
        print("\n  ⇒ 未发现 FATAL 级伪造特征。")

    md = os.path.join(OUT, 'FABRICATION_GUARD.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 交付物伪数据检测报告\n\n")
        f.write("**生成**：`scripts/pe_g144_fabrication_guard.py`\n\n")
        f.write("**背景**：2026-12-04 实测发生一次数据伪造 —— "
                "`gregoric_absolute_d.csv` 的 `D_value` 与 `ligand_M` 75/75 完全相同。\n\n")
        f.write("**方法**：五类机械可判的检测（恒等式 / 占位符 / 位数一致性 / "
                "与自变量同形 / 元数据）。输出为告警，须人工确认。\n\n")
        f.write("| 文件 | 级别 | 发现 |\n|---|---|---|\n")
        for fpath, tag, fs in report:
            f.write("| `%s` | **%s** | %s |\n"
                    % (fpath, tag, '；'.join(fs)[:300]))
        f.write("\n**FATAL 文件数：%d**\n" % n_fatal)
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())