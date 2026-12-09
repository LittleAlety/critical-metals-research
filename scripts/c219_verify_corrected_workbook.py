# -*- coding: utf-8 -*-
"""核验「稀土溶剂萃取数据_文献修正合并版.xlsx」的修正声明是否属实。

CALIBER_CARD（zip 7 字段）
1. 量: 行数 / 列数 / DOI 有效性 / SMILES 归一化 / 修正记录条目数。
2. 比较方向: 不适用（核验，不做 A/B）。
3. 符号约定: obsDvaluesValue 为线性 D。
4. 统计: 仅计数与集合比对；**逐项核对用户的 5 条修正声明**。
5. 来源: C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx
         + 原目录 F:/偷偷做点东西/关键金属数据资料等24项文件/all_data_*.csv
6. 独立 n: 独立单位 = DOI（文献来源）。
7. 阈值: 合格线 = 每条声明都能被数据证实或证伪，不留「无法判断」。

可复现: python scripts/c219_verify_corrected_workbook.py
"""
import collections
import csv
import glob
import io
import os
import re
import sys

import openpyxl

XLSX = r"C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx"
OLDDIR = r"F:/偷偷做点东西/关键金属数据资料等24项文件"

BAD_DOI = "10.1021/jacs.5c19738"


def s(v):
    return "" if v is None else str(v).strip()


def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True)

    # ---------- 表1 修正后数据 ----------
    ws = wb["修正后数据"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    ix = {c: i for i, c in enumerate(h)}
    rows = []
    for r in it:
        if r[ix["exp_id"]] is None:
            continue
        rows.append(r)
    print("=" * 70)
    print("【声明 0】22,444 行 / 三张表")
    print("=" * 70)
    print(f"  sheets: {wb.sheetnames}")
    print(f"  修正后数据行数: {len(rows):,}  （声明 22,444）  "
          f"{'✅' if len(rows) == 22444 else '❌'}")
    print()

    # ---------- 声明 1: 16,846 个单元格的 DOI 被错误拼接 ----------
    n_orig_bad = sum(1 for r in rows if BAD_DOI in s(r[ix["原DOI"]]))
    n_new_bad = sum(1 for r in rows if BAD_DOI in s(r[ix["DOI_修正后"]]))
    print("=" * 70)
    print("【声明 1】16,846 个单元格被错误拼接数据集出处 DOI，已全部清除")
    print("=" * 70)
    print(f"  原DOI 列含 {BAD_DOI}: {n_orig_bad:,} 行"
          f"  {'✅ 与声明 16,846 一致' if n_orig_bad == 16846 else '⚠ 与声明不符'}")
    print(f"  DOI_修正后 列仍含该 DOI: {n_new_bad} 行  "
          f"{'✅ 已清除' if n_new_bad == 0 else '❌ 未清除干净'}")
    print()

    # ---------- 声明 2: 两个无效 DOI 被修正 ----------
    print("=" * 70)
    print("【声明 2】两个无效 DOI 已更正")
    print("=" * 70)
    all_doi = collections.Counter(s(r[ix["DOI_修正后"]]) for r in rows if s(r[ix["DOI_修正后"]]))
    bad1_old = "10.1002/slct.202202610ChemistrySelect2022"
    bad1_new = "10.1002/slct.202202610"
    bad2_old = "10.1021/acssuschemeng.4c06166x"
    bad2_new = "10.1021/acssuschemeng.4c06166"
    print(f"  修正后表中仍含 `{bad1_old}`: "
          f"{sum(1 for r in rows if bad1_old in s(r[ix['DOI_修正后']]))} 行")
    print(f"  修正后表中含 `{bad1_new}`: {all_doi.get(bad1_new, 0)} 行")
    print(f"  修正后表中仍含 `{bad2_old}`: "
          f"{sum(1 for r in rows if bad2_old in s(r[ix['DOI_修正后']]))} 行")
    print(f"  修正后表中含 `{bad2_new}`: {all_doi.get(bad2_new, 0)} 行")
    print()

    # ---------- 声明 3: DOI 文献核验表 124 条 ----------
    ws2 = wb["DOI文献核验表"]
    it2 = ws2.iter_rows(values_only=True)
    h2 = list(next(it2))
    vr = [r for r in it2 if any(x is not None for x in r)]
    print("=" * 70)
    print("【声明 3】DOI 文献核验表 124 条")
    print("=" * 70)
    print(f"  核验表表头: {h2}")
    print(f"  核验表数据行: {len(vr)}  （声明 124）  "
          f"{'✅' if len(vr) == 124 else '⚠'}")
    print()

    # ---------- 声明 4: SMILES 归一化 ----------
    print("=" * 70)
    print("【声明 4】SMILES 全部 RDKit 规范化，同名配体全表统一")
    print("=" * 70)
    try:
        from rdkit import Chem, RDLogger
        from rdkit.Chem import rdMolDescriptors
        RDLogger.DisableLog("rdApp.*")
    except ImportError:
        print("  RDKit 未安装，跳过")
        return 2

    name2smi = collections.defaultdict(set)
    smi_invalid = 0
    n_smi = 0
    for r in rows:
        nm = s(r[ix["Extractant_Name"]])
        sm = s(r[ix["配体SMILES_修正后"]])
        if not nm or not sm or sm == "-":
            continue
        n_smi += 1
        if sm not in name2smi[nm]:
            name2smi[nm].add(sm)

    # 规范化检查：CanonicalSMILES 应等于自身
    non_canon = 0
    checked = 0
    for smi_set in name2smi.values():
        for smi in smi_set:
            m = Chem.MolFromSmiles(smi)
            checked += 1
            if m is None:
                smi_invalid += 1
                continue
            can = Chem.MolToSmiles(m)
            if can != smi:
                non_canon += 1

    multi_smi_names = {k: v for k, v in name2smi.items() if len(v) > 1}
    print(f"  有 SMILES 的行: {n_smi:,}")
    print(f"  不同配体名: {len(name2smi)}")
    print(f"  **同名配体却有多个 SMILES 的名字: {len(multi_smi_names)}**  "
          f"{'✅ 已统一' if not multi_smi_names else '❌ 未统一'}")
    if multi_smi_names:
        for k, v in list(multi_smi_names.items())[:5]:
            print(f"    {k[:44]}: {len(v)} 个")
    print(f"  SMILES 解析失败: {smi_invalid}")
    print(f"  非 RDKit 规范形式: {non_canon} / {checked}")

    # DHOA / TBP 是否补齐
    for nm_check in ["DHOA", "TBP"]:
        found = [k for k in name2smi if nm_check.lower() in k.lower()]
        print(f"  含 '{nm_check}' 的配体名: {found[:3] if found else '❌ 未找到'}")
    print()

    # ---------- 声明 5: 修正记录 ----------
    ws3 = wb["修正记录"]
    it3 = ws3.iter_rows(values_only=True)
    h3 = list(next(it3))
    rec = [r for r in it3 if any(x is not None for x in r)]
    print("=" * 70)
    print("【声明 5】修正记录表")
    print("=" * 70)
    print(f"  表头: {h3}")
    print(f"  条目: {len(rec)}  （声明 13 行，含表头则 {len(rec)} 条数据）")
    for r in rec:
        print(f"    - {s(r[0])[:70]}")
    print()

    wb.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
