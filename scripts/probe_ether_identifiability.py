# -*- coding: utf-8 -*-
"""检验新数据集（all_data_*.csv）能否支撑 D16 无法支撑的核心对照：
同一 DOI 内是否同时含「有醚氧」与「无醚氧」的**酰胺类**配体。

CALIBER_CARD（zip 7 字段）
1. 量: 配体数 / 有 SMILES 的配体数 / 含酰胺的配体数 / 其中含醚氧的比例；
        以及「同一 DOI 内同时含两组」的 DOI 个数。
2. 比较方向: 不适用（本脚本只做可识别性前置检查，不估效应）。
3. 符号约定: SMILES 用 RDKit 子结构匹配；醚氧定义 = 脂肪族醚 `[#6]-O-[#6]`（排除酯/酸酐/羰基）。
4. 统计: **只计数与分组重叠，不估计任何效应量** ⇒ 不构成「看结果后改设计」。
5. 来源: F:/偷偷做点东西/关键金属数据资料等24项文件/all_data_*.csv 的 `Extractant_SMILES` 列。
6. 独立 n: 独立单位 = **DOI（文献来源）**；配体数按 SMILES 去重。
7. 阈值: 判定门槛 = 「至少 1 个 DOI 同时含两组」为可识别前提（与 C215b 同口径）。

可复现: python scripts/probe_ether_identifiability.py
"""
import collections
import csv
import glob
import io
import os
import sys

DIR = r"F:/偷偷做点东西/关键金属数据资料等24项文件"

AMIDE = "[NX3][CX3](=[OX1])"
# 脂肪族醚：碳-氧-碳，且氧不是羰基氧、不是酯氧
ETHER = "[OD2]([#6])[#6]"
ESTER = "[CX3](=O)[OX2H0][#6]"
ANHYDRIDE = "[CX3](=O)[OX2][CX3](=O)"


def s(v):
    return "" if v is None else str(v).strip()


def main():
    try:
        from rdkit import Chem
        from rdkit import RDLogger
        RDLogger.DisableLog("rdApp.*")
    except ImportError:
        print("RDKit 未安装，无法做子结构匹配")
        return 2

    rows = []
    for f in sorted(glob.glob(os.path.join(DIR, "all_data_*.csv"))):
        with io.open(f, encoding="utf-8", errors="ignore") as fh:
            rows += list(csv.DictReader(fh))

    amide_pat = Chem.MolFromSmarts(AMIDE)
    ether_pat = Chem.MolFromSmarts(ETHER)
    ester_pat = Chem.MolFromSmarts(ESTER)
    anh_pat = Chem.MolFromSmarts(ANHYDRIDE)

    # 按 SMILES 去重，记录每个 SMILES 出现在哪些 DOI
    smi_dois = collections.defaultdict(set)
    smi_name = {}
    for r in rows:
        smi = s(r.get("Extractant_SMILES"))
        doi = s(r.get("DOI"))
        if not smi or smi in ("-", "nan"):
            continue
        smi_dois[smi].add(doi)
        smi_name.setdefault(smi, s(r.get("Extractant_Name")))

    print(f"有 SMILES 的不同配体: {len(smi_dois)}")
    print()

    info = {}
    bad = 0
    for smi in smi_dois:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            bad += 1
            continue
        is_amide = m.HasSubstructMatch(amide_pat)
        is_ester = m.HasSubstructMatch(ester_pat)
        is_anh = m.HasSubstructMatch(anh_pat)
        is_ether = m.HasSubstructMatch(ether_pat) and not is_ester and not is_anh
        info[smi] = {"amide": is_amide, "ether": is_ether}

    print(f"SMILES 可解析: {len(info)}  （失败 {bad}）")
    n_amide = sum(1 for v in info.values() if v["amide"])
    n_amide_ether = sum(1 for v in info.values() if v["amide"] and v["ether"])
    n_amide_noether = sum(1 for v in info.values() if v["amide"] and not v["ether"])
    print(f"  含酰胺: {n_amide}")
    print(f"    其中含醚氧（且非酯/酸酐）: {n_amide_ether}")
    print(f"    其中无醚氧: {n_amide_noether}")
    print()

    # 核心：同一 DOI 内是否同时含两组
    doi_amide_ether = collections.defaultdict(lambda: {"ether": set(), "noether": set()})
    for smi, v in info.items():
        if not v["amide"]:
            continue
        for doi in smi_dois[smi]:
            if not doi:
                continue
            key = "ether" if v["ether"] else "noether"
            doi_amide_ether[doi][key].add(smi)

    both = [(d, v) for d, v in doi_amide_ether.items() if v["ether"] and v["noether"]]
    both.sort(key=lambda x: -(len(x[1]["ether"]) * len(x[1]["noether"])))

    print("=" * 70)
    print("★ 核心检验：同一 DOI 内是否同时含「有醚氧」与「无醚氧」的酰胺配体")
    print("=" * 70)
    print(f"含酰胺配体的 DOI 数: {len(doi_amide_ether)}")
    print(f"**同时含两组的 DOI 数: {len(both)}**")
    if both:
        print()
        print(f"{'DOI':50s} {'有醚':>4s} {'无醚':>4s}")
        print("-" * 62)
        for d, v in both[:15]:
            print(f"{d[:48]:50s} {len(v['ether']):4d} {len(v['noether']):4d}")
        print()
        print("⇒ **可识别性前提满足**：这些 DOI 内可以做「有醚 vs 无醚」的来源内对照")
    else:
        print()
        print("⇒ 仍不满足：没有任何单一 DOI 同时含两组")

    return 0


if __name__ == "__main__":
    sys.exit(main())
