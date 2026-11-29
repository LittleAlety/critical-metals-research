#!/usr/bin/env python3
# REV-16 审计：检查 Nd/Dy LORO 的 ref 分布
import os, collections, statistics
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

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
            d = dict(
                fp=tuple(r[0:2048]),
                ref=r[I["reference"]],
                acid=r[I["acid c.c./M"]],
                T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]],
                rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]),
                el=int(r[I["Atomic Number_metal "]]),
            )
            for k in ["fr_amide", "fr_ether"]:
                v = r[I[k]] if k in I else 0
                try:
                    d[k] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[k] = 0.0
            rows.append(d)
    
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)
    
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])
    
    # Nd/Dy 的观测
    obs = []
    for k, p in pk.items():
        if 60 in p and 66 in p:
            d0 = fpd.get(k[1])
            if d0 and d0["fr_amide"] >= 1:
                cls = "ether" if d0["fr_ether"] > 0 else "noether"
                obs.append((k[0], cls, statistics.mean(p[60]) - statistics.mean(p[66])))
    
    # ref 分布
    ref_dist = collections.Counter(r for r, _, _ in obs)
    print("Nd/Dy 观测数:", len(obs))
    print("Ref 数:", len(ref_dist))
    print("\nRef 分布（观测数 / ref）:")
    for ref, cnt in sorted(ref_dist.items()):
        print(f"  ref {ref}: {cnt} 个观测")
    
    # 每 ref 的类别分布
    print("\n每 ref 的类别分布:")
    ref_cls = collections.defaultdict(lambda: collections.Counter())
    for r, c, _ in obs:
        ref_cls[r][c] += 1
    for ref in sorted(ref_cls):
        print(f"  ref {ref}: {dict(ref_cls[ref])}")
    
    # 每 ref 的方向
    print("\n每 ref 的 ΔlogD 中位（按类别）:")
    ref_deltas = collections.defaultdict(lambda: collections.defaultdict(list))
    for r, c, d in obs:
        ref_deltas[r][c].append(d)
    for ref in sorted(ref_deltas):
        print(f"  ref {ref}:", end="")
        for cls in ["ether", "noether"]:
            if ref_deltas[ref][cls]:
                med = statistics.median(ref_deltas[ref][cls])
                print(f"  {cls}={med:+.3f}", end="")
        print()

if __name__ == "__main__":
    main()
