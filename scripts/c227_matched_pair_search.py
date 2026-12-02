# -*- coding: utf-8 -*-
"""C227：全表搜索「matched pair」——只差醚氧、其它描述符全同的结构对。

CALIBER_CARD（zip 7 字段）
1. 量: 同组内、其余 14 个描述符全同但 n_ether 不同的结构对数。
2. 比较方向: ΔlogD = logD(高醚) − logD(低醚)。
3. 符号约定: log10 D。
4. 统计:
   - 在 C222 组键内，找结构对 (A,B)，要求其余 14 个描述符**完全相等**
     （MolWt 容差 0.5 Da，其余整数/分类精确相等）
   - 报告这类「真 matched pair」的数量与 ΔlogD
   - 分级放宽：严格（全部 14 同）/ 中等（允许 MolWt 差 ≤2 且 nRotB 同）/
     宽（只要求 nO 与 nN 同、nC 同）
5. 来源: 修正合并工作簿「修正后数据」（C222 过滤链）。
6. 独立 n: 独立单位 = DOI。
7. 阈值: 严格层 matched pair 数 = 0 即证明「醚氧效应在本数据不可测」。

可复现: python scripts/c227_matched_pair_search.py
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
OUT = os.path.join(ROOT, "outputs", "c227")

LANTH = {"La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}
S_AMIDE = Chem.MolFromSmarts("[NX3][CX3](=[OX1])")
S_ETHER = Chem.MolFromSmarts("[OD2]([#6])[#6]")
S_ESTER = Chem.MolFromSmarts("[CX3](=O)[OX2H0][#6]")
S_ANH = Chem.MolFromSmarts("[CX3](=O)[OX2][CX3](=O)")

KEYS = ["doi", "metal", "acid_name", "acid", "solvent", "f_solvent", "temp", "ligconc"]

# 用于判等的描述符
EQ_EXACT = ["MolLogP", "TPSA", "NumHDonors", "NumHAcceptors", "NumRotatableBonds",
            "RingCount", "FractionCSP3", "nO", "nN", "nS", "nP", "nC", "fr_amide"]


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
               "logD": math.log10(d), "smi": sid}
        rec.update(feats)
        rows.append(rec)
    wb.close()
    return rows


def group_units(rows):
    """返回 [(key, [unit dict...])]，每单位含中位数 logD 与描述符。"""
    gr = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in rows:
        gr[tuple(x[k] for k in KEYS)][x["structure_id"]].append(x)
    out = []
    for key, units in gr.items():
        recs = []
        for sid, rr in units.items():
            r0 = rr[0]
            rec = {k: r0[k] for k in EQ_EXACT}
            rec["MolWt"] = r0["MolWt"]
            rec["n_ether"] = r0["n_ether"]
            rec["logD"] = statistics.median(z["logD"] for z in rr)
            rec["sid"] = sid
            rec["n_rows"] = len(rr)
            recs.append(rec)
        out.append((key, recs))
    return out


def pair_match(a, b, level):
    """判断两结构是否在给定严格度下构成 matched pair（其余描述符同，仅 n_ether 异）。"""
    if a["n_ether"] == b["n_ether"]:
        return False
    if level == "strict":
        if abs(a["MolWt"] - b["MolWt"]) > 0.5:
            return False
        return all(a[k] == b[k] for k in EQ_EXACT)
    if level == "medium":
        if abs(a["MolWt"] - b["MolWt"]) > 2.0:
            return False
        return (a["NumRotatableBonds"] == b["NumRotatableBonds"]
            and a["nO"] == b["nO"]
            and a["nN"] == b["nN"]
            and a["nC"] == b["nC"])
    if level == "loose":
        return (a["nO"] == b["nO"] and a["nN"] == b["nN"] and a["nC"] == b["nC"])
    return False


def main():
    rows = collect()
    units = group_units(rows)
    print(f"结构级观测: {len(rows)}   组: {len(units)}")
    print()

    for level in ["strict", "medium", "loose"]:
        found = []
        for key, recs in units:
            for i in range(len(recs)):
                for j in range(i + 1, len(recs)):
                    if pair_match(recs[i], recs[j], level):
                        hi = recs[i] if recs[i]["n_ether"] > recs[j]["n_ether"] else recs[j]
                        lo = recs[j] if hi is recs[i] else recs[i]
                        found.append({
                            "doi": key[0], "metal": key[1], "acid": key[3],
                            "ether_hi": hi["n_ether"], "ether_lo": lo["n_ether"],
                            "logD_hi": hi["logD"], "logD_lo": lo["logD"],
                            "dlogD": hi["logD"] - lo["logD"],
                            "hi_sid": hi["sid"][:40], "lo_sid": lo["sid"][:40],
                        })
        print("=" * 90)
        print(f"【{level} 层】matched pair 数: {len(found)}")
        print("=" * 90)
        if found:
            ds = [f["dlogD"] for f in found]
            npos = sum(1 for d in ds if d > 0)
            nneg = sum(1 for d in ds if d < 0)
            print(f"  ΔlogD 中位 {statistics.median(ds):+.3f}  范围 [{min(ds):+.3f}, {max(ds):+.3f}]")
            print(f"  正 {npos} / 负 {nneg}   涉及 DOI {len({f['doi'] for f in found})}")
            for f in found[:8]:
                print(f"    {f['doi'][:38]:40s} {f['metal']:3s} ether {f['ether_lo']}→{f['ether_hi']}  ΔlogD={f['dlogD']:+.3f}")
        else:
            print("  ⇒ **没有任何 matched pair** —— 不存在「只差醚氧、其它不变」的对照")
        print()

    os.makedirs(OUT, exist_ok=True)
    # 保存 loose 层结果
    allf = []
    for level in ["strict", "medium", "loose"]:
        for key, recs in units:
            for i in range(len(recs)):
                for j in range(i + 1, len(recs)):
                    if pair_match(recs[i], recs[j], level):
                        hi = recs[i] if recs[i]["n_ether"] > recs[j]["n_ether"] else recs[j]
                        lo = recs[j] if hi is recs[i] else recs[i]
                        allf.append({"level": level, "doi": key[0], "metal": key[1],
                                     "dlogD": round(hi["logD"] - lo["logD"], 4),
                                     "ether_hi": hi["n_ether"], "ether_lo": lo["n_ether"]})
    p = os.path.join(OUT, "C227_MATCHED_PAIRS.csv")
    with io.open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["level", "doi", "metal", "dlogD", "ether_hi", "ether_lo"])
        w.writeheader()
        w.writerows(allf)
    print(f"已写 {p}（{len(allf)} 条）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
