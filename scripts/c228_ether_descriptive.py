# -*- coding: utf-8 -*-
"""C228：含醚配体 vs 不含醚配体的描述性对比（明确不称「效应」）。

CALIBER_CARD（zip 7 字段）
1. 量: 同 DOI 同组内，「含醚」与「不含醚」两组配体的中位 logD 差（ΔlogD）。
2. 比较方向: ΔlogD = 中位logD(含醚) − 中位logD(不含醚)；正值表示含醚组 logD 更高。
3. 符号约定: log10 D。
4. 统计:
   - 只保留「同组内两组都存在且各≥1个结构」的组
   - 报每组的 ΔlogD、结构数；统计 ΔlogD 分布与符号数
   - **必须同时报「两组在其它 14 个描述符上的差」**，用以说明这不是「只差醚氧」
   - **不做显著性检验**（不是随机分配，是观察分组）
   - 按 DOI 汇总，报 DOI 间一致性
5. 来源: 修正合并工作簿「修正后数据」（C222 过滤链）。
6. 独立 n: 独立单位 = DOI。
7. 阈值: 不设显著性门槛（描述性）；只报「方向一致 DOI 数 / 总 DOI 数」。

可复现: python scripts/c228_ether_descriptive.py
"""
import collections
import csv
import io
import math
import os
import statistics
import sys

import openpyxl
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors

RDLogger.DisableLog("rdApp.*")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = r"C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx"
OUT = os.path.join(ROOT, "outputs", "c228")

LANTH = {"La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}
S_AMIDE = Chem.MolFromSmarts("[NX3][CX3](=[OX1])")
S_ETHER = Chem.MolFromSmarts("[OD2]([#6])[#6]")
S_ESTER = Chem.MolFromSmarts("[CX3](=O)[OX2H0][#6]")
S_ANH = Chem.MolFromSmarts("[CX3](=O)[OX2][CX3](=O)")

NAMES = ["MolWt", "MolLogP", "TPSA", "NumHDonors", "NumHAcceptors",
         "NumRotatableBonds", "RingCount", "FractionCSP3", "nO", "nN",
         "nS", "nP", "nC", "fr_amide", "n_ether"]
KEYS = ["doi", "metal", "acid_name", "acid", "solvent", "f_solvent", "temp", "ligconc"]


def s(v):
    return "" if v is None else str(v).strip()


def desc(m):
    ether = 0
    if not (m.HasSubstructMatch(S_ESTER) or m.HasSubstructMatch(S_ANH)):
        ether = len(m.GetSubstructMatches(S_ETHER))
    return {"MolWt": Descriptors.MolWt(m), "MolLogP": Descriptors.MolLogP(m),
            "TPSA": Descriptors.TPSA(m), "NumHDonors": Descriptors.NumHDonors(m),
            "NumHAcceptors": Descriptors.NumHAcceptors(m),
            "NumRotatableBonds": Descriptors.NumRotatableBonds(m),
            "RingCount": Descriptors.RingCount(m),
            "FractionCSP3": Descriptors.FractionCSP3(m),
            "nO": sum(a.GetSymbol() == "O" for a in m.GetAtoms()),
            "nN": sum(a.GetSymbol() == "N" for a in m.GetAtoms()),
            "nS": sum(a.GetSymbol() == "S" for a in m.GetAtoms()),
            "nP": sum(a.GetSymbol() == "P" for a in m.GetAtoms()),
            "nC": sum(a.GetSymbol() == "C" for a in m.GetAtoms()),
            "fr_amide": len(m.GetSubstructMatches(S_AMIDE)), "n_ether": ether}


def collect():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb["修正后数据"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    ix = {n: i for i, n in enumerate(h)}
    cache = {}
    rows = []
    for r in it:
        if r[ix["exp_id"]] is None:
            continue
        if s(r[ix["Metal_Name"]]) not in LANTH:
            continue
        try:
            d = float(s(r[ix["obsDvaluesValue"]]))
        except (TypeError, ValueError):
            continue
        if d <= 0 or d < 1e-12:
            continue
        smi = s(r[ix["配体SMILES_修正后"]])
        if not smi:
            continue
        if smi not in cache:
            m = Chem.MolFromSmiles(smi)
            cache[smi] = None if m is None else (desc(m), Chem.MolToSmiles(m, canonical=True))
        if cache[smi] is None:
            continue
        feats, sid = cache[smi]
        try:
            av = float(s(r[ix["Acid_Concentration_M"]]).replace("M", "").strip())
        except (TypeError, ValueError):
            continue
        if av <= 0 or av > 15.8:
            continue
        rec = {"doi": s(r[ix["DOI_修正后"]]) or "<MISSING>", "structure_id": sid,
               "metal": s(r[ix["Metal_Name"]]),
               "acid_name": s(r[ix["Acid_Name"]]) or "<MISSING>",
               "acid": s(r[ix["Acid_Concentration_M"]]),
               "solvent": s(r[ix["Solvent_Name"]]) or "<MISSING>",
               "f_solvent": s(r[ix["f_Solvent_Name"]]) or "<MISSING>",
               "temp": s(r[ix["obsTempsValue"]]) + ":" + s(r[ix["obsTempUnit"]]),
               "ligconc": s(r[ix["Extractant_Concentration_M"]]) or "<MISSING>",
               "logD": math.log10(d)}
        rec.update(feats)
        rows.append(rec)
    wb.close()
    return rows


def main():
    rows = collect()
    gr = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in rows:
        gr[tuple(x[k] for k in KEYS)][x["structure_id"]].append(x)

    recs = []
    for key, units in gr.items():
        ether_u, noether_u = [], []
        for sid, rr in units.items():
            rec = {n: statistics.median(z[n] for z in rr) for n in NAMES}
            rec["logD"] = statistics.median(z["logD"] for z in rr)
            (ether_u if rec["n_ether"] > 0 else noether_u).append(rec)
        if not ether_u or not noether_u:
            continue
        me = statistics.median(r["logD"] for r in ether_u)
        mn = statistics.median(r["logD"] for r in noether_u)
        # 结构差异：两组中位数在各描述符上的差
        diffs = {}
        for n in NAMES:
            diffs[n] = statistics.median(r[n] for r in ether_u) - statistics.median(r[n] for r in noether_u)
        recs.append({"doi": key[0], "metal": key[1], "acid": key[3],
                     "n_ether_group": len(ether_u), "n_noether_group": len(noether_u),
                     "logD_ether": me, "logD_noether": mn, "dlogD": me - mn, **{f"d_{k}": v for k, v in diffs.items()}})

    print(f"结构级观测: {len(rows)}   组: {len(gr)}")
    print(f"**同组内同时含「含醚」与「不含醚」配体的组: {len(recs)}**")
    print()

    if not recs:
        print("⇒ 无可用组")
        return 0

    ds = [r["dlogD"] for r in recs]
    npos = sum(1 for d in ds if d > 0)
    nneg = sum(1 for d in ds if d < 0)
    nzero = len(ds) - npos - nneg
    print("=" * 96)
    print("【ΔlogD = 含醚组 − 不含醚组】（描述性，不是效应量）")
    print("=" * 96)
    print(f"  组数 {len(ds)}  中位 ΔlogD {statistics.median(ds):+.3f}  范围 [{min(ds):+.3f}, {max(ds):+.3f}]")
    print(f"  正 {npos} / 负 {nneg} / 零 {nzero}")
    dois = sorted({r['doi'] for r in recs})
    print(f"  涉及 DOI {len(dois)}")
    # 每个 DOI 的方向
    perdoi = collections.defaultdict(list)
    for r in recs:
        perdoi[r["doi"]].append(r["dlogD"])
    print()
    print(f'{"DOI":50s} {"组":>3s} {"中位ΔlogD":>10s} {"方向":>6s}')
    for doi in sorted(perdoi):
        v = perdoi[doi]
        med = statistics.median(v)
        print(f'{doi[:48]:50s} {len(v):3d} {med:+10.3f} {"+" if med>0 else "-" if med<0 else "0":>6s}')

    print()
    print("=" * 96)
    print("【★ 两组在其它描述符上的差（说明不是「只差醚氧」）】")
    print("=" * 96)
    print(f'{"描述符":22s} {"中位差(含醚−不含醚)":>20s} {"方向一致组数*":>14s}')
    for n in ["nO", "MolWt", "NumRotatableBonds", "TPSA", "MolLogP", "nC", "nN", "RingCount"]:
        k = f"d_{n}"
        vals = [r[k] for r in recs]
        med = statistics.median(vals)
        same = sum(1 for v in vals if (v > 0) == (med > 0) and v != 0)
        print(f'{n:22s} {med:+20.3f} {same:>10d}/{len(vals)}')
    print("  *「方向一致组数」= 该描述符差的方向与其中位差同号的组数")

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "C228_ETHER_DESCRIPTIVE.csv")
    cols = ["doi", "metal", "acid", "n_ether_group", "n_noether_group",
            "logD_ether", "logD_noether", "dlogD"] + [f"d_{n}" for n in NAMES]
    with io.open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(recs)
    print(f"\n已写 {p}（{len(recs)} 组）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
