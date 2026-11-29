#!/usr/bin/env python3
# REV-15 审计：提取 R06 ref=5 的数据，验证 W37 声称
import os, collections, statistics
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (59, 60, "Pr/Nd"),
         (64, 65, "Gd/Tb"), (62, 63, "Sm/Eu"), (63, 64, "Eu/Gd")]

def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    rows = []
    for sheet in ["training set", "validation set"]:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        I = {h: i for i, h in enumerate(hdr) if h}
        for r in it:
            if r[I["log_D"]] is None:
                continue
            if r[I["reference"]] != 5:
                continue
            rows.append(dict(
                fp=tuple(r[0:2048]),
                ligand=r[I["ligand c.c./mM"]],
                acid=float(r[I["acid c.c./M"]]),
                T=float(r[I["temperature"]]),
                ra=float(r[I["volume ratio of solvent a"]]),
                rb=float(r[I["volume ratio of solvent b"]]),
                logD=float(r[I["log_D"]]),
                el=int(r[I["Atomic Number_metal "]]),
                mw=float(r[I["MolWt"]] or 0),
                fr_amide=float(r[I["fr_amide"]] or 0),
                fr_ether=float(r[I["fr_ether"]] or 0),
                fr_Ar_N=float(r[I["fr_Ar_N"]] or 0),
                NumHeteroatoms=float(r[I["NumHeteroatoms"]] or 0),
                NumHAcceptors=float(r[I["NumHAcceptors"]] or 0),
            ))
    
    print("=" * 80)
    print("ref=5 的原始数据")
    print("=" * 80)
    
    # 配体去重
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)
    print(f"\n唯二配体（n={len(fpd)}）:")
    for fp, r in fpd.items():
        print(f"  MW={r['mw']:.0f}, fr_amide={r['fr_amide']:.0f}, "
              f"fr_ether={r['fr_ether']:.0f}, fr_Ar_N={r['fr_Ar_N']:.0f}, "
              f"杂原子={r['NumHeteroatoms']:.0f}, H受体={r['NumHAcceptors']:.0f}")
    
    # 条件
    conds = set((r["acid"], r["T"], r["ra"], r["rb"]) for r in rows)
    print(f"\n条件: {conds}")
    
    # 金属对
    print("\n=== 每对金属的 ΔlogD ===")
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])
    
    for a, b, nm in PAIRS:
        print(f"\n{nm}:")
        for fp in fpd:
            d = None
            for k, p in pk.items():
                if k[0] == fp and a in p and b in p:
                    d = statistics.mean(p[a]) - statistics.mean(p[b])
                    break
            if d is not None:
                print(f"  配体 {fp[:8]}... Δ = {d:+.3f}")
    
    # 统计 4/6 翻转
    print("\n=== 4/6 翻转验证 ===")
    flips = 0
    for a, b, nm in PAIRS:
        ds = {}
        for fp in fpd:
            for k, p in pk.items():
                if k[0] == fp and a in p and b in p:
                    ds[fp] = statistics.mean(p[a]) - statistics.mean(p[b])
                    break
        if len(ds) == 2:
            fps = list(ds.keys())
            d1, d2 = ds[fps[0]], ds[fps[1]]
            flipped = (d1 > 0.02) != (d2 > 0.02) and (abs(d1) > 0.02 and abs(d2) > 0.02)
            print(f"  {nm}: {d1:+.3f} vs {d2:+.3f} → {'翻转' if flipped else '同向'}")
            if flipped:
                flips += 1
    print(f"\n  总计: {flips}/6 对翻转")
    
    # 分子量差异
    mws = [r["mw"] for r in fpd.values()]
    print(f"\n=== 分子量核对 ===")
    print(f"  MWs: {sorted(mws)}")
    if len(mws) == 2:
        print(f"  差值: {abs(mws[0] - mws[1]):.0f} Da")
        print(f"  预期差值 (C18H20N2O3 - C17H18N2O2): 30 Da")
        print(f"  吻合: {abs(abs(mws[0] - mws[1]) - 30) < 1}")

if __name__ == "__main__":
    main()
