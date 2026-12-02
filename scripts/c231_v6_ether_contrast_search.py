# -*- coding: utf-8 -*-
"""C231：在 v6 数值层中系统搜索「同 DOI 同条件、醚氧数不同」的配体对。

CALIBER_CARD（zip 7 字段）
1. 量: 同 (DOI, 酸, 溶剂, 温度, 配体浓度) 内 n_ether 不同的配体对数；
        以及这些对的其它描述符差异（判断是否可归因）。
2. 比较方向: ΔlogD = 中位logD(高醚) − 中位logD(低醚)。
3. 符号约定: log10 D。
4. 统计:
   - 只用 v6 两个「数值可用」层：TABLE_SOURCE_PILOT + PROVISIONAL_PRIOR_NUMERIC
   - 条件键 = (doi, acid_norm, acid_M, solvent_norm, temp_C, ligand_M)
   - 组内两配体 n_ether 不同才算候选
   - **按其它描述符差异排序**，看最接近的对照能做到多近
   - 不做显著性检验（样本小、非随机）
5. 来源: SAFE_REE_Research_Archive_v6 的 table_source_pilot.csv + prior_numeric_provisional.csv
6. 独立 n: 独立单位 = DOI。
7. 阈值: 若「最接近的对照」在 MolWt 上差 >2 Da 或 TPSA 差 >2，则记为「非洁净对照」。

可复现: python scripts/c231_v6_ether_contrast_search.py
"""
import csv
import io
import math
import os
import statistics
import sys
import collections

from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors

RDLogger.DisableLog("rdApp.*")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V6 = r"F:/偷偷做点东西/_v6/v6"
OUT = os.path.join(ROOT, "outputs", "c231")

S_AMIDE = Chem.MolFromSmarts("[NX3][CX3](=[OX1])")
S_ETHER = Chem.MolFromSmarts("[OD2]([#6])[#6]")
S_ESTER = Chem.MolFromSmarts("[CX3](=O)[OX2H0][#6]")
S_ANH = Chem.MolFromSmarts("[CX3](=O)[OX2][CX3](=O)")

KEYS = ["v6_doi_split_group", "v6_acid_norm", "v6_acid_M",
        "v6_solvent_norm", "v6_temp_C", "v6_ligand_M"]


def s(v):
    return "" if v is None else str(v).strip()


def desc(smi):
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return None
    ether = 0
    if not (m.HasSubstructMatch(S_ESTER) or m.HasSubstructMatch(S_ANH)):
        ether = len(m.GetSubstructMatches(S_ETHER))
    return {
        "n_ether": ether,
        "n_amide": len(m.GetSubstructMatches(S_AMIDE)),
        "MolWt": Descriptors.MolWt(m),
        "TPSA": Descriptors.TPSA(m),
        "nO": sum(a.GetSymbol() == "O" for a in m.GetAtoms()),
        "nN": sum(a.GetSymbol() == "N" for a in m.GetAtoms()),
        "nC": sum(a.GetSymbol() == "C" for a in m.GetAtoms()),
        "nRotB": Descriptors.NumRotatableBonds(m),
        "Ring": Descriptors.RingCount(m),
        "canonical": Chem.MolToSmiles(m, canonical=True),
    }


def load(layer_file, admit):
    path = os.path.join(V6, layer_file)
    rows = []
    with io.open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows


def main():
    rows = []
    for fn in ["table_source_pilot.csv", "prior_numeric_provisional.csv"]:
        p = os.path.join(V6, fn)
        n0 = len(rows)
        with io.open(p, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                rows.append(r)
        print(f"{fn}: {len(rows)-n0} 行")
    print(f"合计: {len(rows)} 行")

    cache = {}
    recs = []
    missing = collections.Counter()
    for r in rows:
        smi = s(r.get("v6_canonical_smiles"))
        if smi not in cache:
            cache[smi] = desc(smi) if smi else None
        d = cache[smi]
        if d is None:
            missing["no_or_bad_smiles"] += 1
            continue
        try:
            D = float(s(r.get("v6_D_numeric")))
        except (TypeError, ValueError):
            missing["no_D"] += 1
            continue
        if D <= 0:
            missing["D_nonpos"] += 1
            continue
        key = tuple(s(r.get(k)) for k in KEYS)
        if any(k in ("", "nan") for k in key):
            missing["incomplete_condition"] += 1
            continue
        recs.append({"key": key, "doi": s(r.get("v6_doi_split_group")),
                     "name": s(r.get("Extractant_Name")),
                     "logD": math.log10(D), "smiles": smi, **d})
    print(f"可用: {len(recs)} 行; 缺项: {dict(missing)}")

    gr = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in recs:
        gr[x["key"]][x["canonical"]].append(x)

    cand = []
    for key, units in gr.items():
        if len(units) < 2:
            continue
        items = []
        for sid, rr in units.items():
            items.append({
                "sid": sid, "name": rr[0]["name"],
                "logD": statistics.median(z["logD"] for z in rr),
                "n": len(rr),
                **{k: rr[0][k] for k in ["n_ether", "n_amide", "MolWt", "TPSA",
                                         "nO", "nN", "nC", "nRotB", "Ring"]},
            })
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = items[i], items[j]
                if a["n_ether"] == b["n_ether"]:
                    continue
                hi, lo = (a, b) if a["n_ether"] > b["n_ether"] else (b, a)
                cand.append({
                    "doi": key[0], "acid": f'{key[1]}:{key[2]}', "solvent": key[3],
                    "temp": key[4], "ligM": key[5],
                    "hi_name": hi["name"], "lo_name": lo["name"],
                    "d_ether": hi["n_ether"] - lo["n_ether"],
                    "d_MolWt": hi["MolWt"] - lo["MolWt"],
                    "d_TPSA": hi["TPSA"] - lo["TPSA"],
                    "d_nO": hi["nO"] - lo["nO"],
                    "d_nN": hi["nN"] - lo["nN"],
                    "d_nC": hi["nC"] - lo["nC"],
                    "d_nAmide": hi["n_amide"] - lo["n_amide"],
                    "d_ring": hi["Ring"] - lo["Ring"],
                    "dlogD": hi["logD"] - lo["logD"],
                })

    print(f"\n**同条件、醚氧数不同的配体对: {len(cand)}**")
    if not cand:
        print("⇒ 没有任何候选")
        return 0

    # 按“其它描述符总差异”排序，找最接近的对照
    def dissimilarity(c):
        return (abs(c["d_MolWt"]) / 50.0 + abs(c["d_TPSA"]) / 20.0
                + abs(c["d_nC"]) / 5.0 + abs(c["d_nN"]) + abs(c["d_nAmide"]) * 2
                + abs(c["d_ring"]))

    cand.sort(key=dissimilarity)
    print(f'\n{"DOI":34s} {"高醚→低醚":30s} {"Δether":>6s} {"ΔMolWt":>8s} {"ΔTPSA":>7s} {"ΔnC":>4s} {"ΔlogD":>7s}')
    for c in cand[:20]:
        pair = f'{c["hi_name"][:14]}→{c["lo_name"][:14]}'
        print(f'{c["doi"][:32]:34s} {pair:30s} {c["d_ether"]:6d} {c["d_MolWt"]:+8.1f} '
              f'{c["d_TPSA"]:+7.1f} {c["d_nC"]:+4d} {c["dlogD"]:+7.2f}')

    clean = [c for c in cand if abs(c["d_MolWt"]) <= 2 and abs(c["d_TPSA"]) <= 2
             and abs(c["d_nC"]) <= 1 and c["d_nAmide"] == 0 and abs(c["d_ring"]) == 0]
    print(f'\n**「洁净对照」（MolWt≤2 且 TPSA≤2 且 nC≤1 且 酰胺数同 且 环数同）: {len(clean)}**')
    if clean:
        for c in clean:
            print(f'  {c["doi"][:40]} {c["hi_name"]} vs {c["lo_name"]}  ΔlogD={c["dlogD"]:+.3f}')
    else:
        print("  ⇒ 没有任何洁净对照 —— 醚氧的变化总是伴随其它结构变化")

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "C231_ETHER_CONTRAST_CANDIDATES.csv")
    cols = ["doi", "acid", "solvent", "temp", "ligM", "hi_name", "lo_name",
            "d_ether", "d_MolWt", "d_TPSA", "d_nO", "d_nN", "d_nC",
            "d_nAmide", "d_ring", "dlogD"]
    with io.open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(cand)
    print(f"\n已写 {p}（{len(cand)} 条）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
